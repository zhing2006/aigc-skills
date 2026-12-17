"""Preview original voices with ElevenLabs Voice Design v4, then save a selected candidate."""

import argparse
import base64
import binascii
import json
import sys
from pathlib import Path
from uuid import uuid4

import aiohttp
from elevenlabs_media import (
    TIMEOUT,
    api_json,
    identifier,
    input_file,
    run,
    temporary_output,
    validate_media,
)
from elevenlabs_voices import (
    add_list_command,
    add_voice_options,
    list_owned,
    voice_metadata,
)

MODEL = "eleven_ttv_v4"
FORMAT = "mp3_44100_128"


def description(value: str | None) -> str:
    if not isinstance(value, str) or not 20 <= len(value.strip()) <= 1000:
        raise ValueError("Voice description must contain 20-1000 characters")
    return value.strip()


def preview_request(args: argparse.Namespace) -> dict:
    body = {
        "model_id": MODEL,
        "voice_description": description(args.prompt),
        "auto_generate_text": args.preview_text is None,
        "stream_previews": False,
        "should_enhance": args.enhance,
    }
    if args.preview_text is not None:
        if not args.preview_text.strip() or not 100 <= len(args.preview_text) <= 1000:
            raise ValueError(
                "Provide 100-1000 characters of preview text, or omit --preview-text for automatic text"
            )
        body["text"] = args.preview_text
    for field, low, high in (("guidance_scale", 2.5, 7.5), ("quality", -1, 1), ("seed", 0, 2147483647)):
        value = getattr(args, field)
        if value is not None:
            if not low <= value <= high:
                raise ValueError(f"--{field.replace('_', '-')} must be between {low} and {high}")
            body[field] = value
    return body


def write_manifest(path: Path, data: dict) -> None:
    with temporary_output(path) as tmp:
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


async def preview(session: aiohttp.ClientSession, args: argparse.Namespace) -> None:
    body = preview_request(args)
    folder = Path(args.output_dir).expanduser() if args.output_dir else Path(f"voice_design_{uuid4().hex[:10]}")
    folder.mkdir(parents=True, exist_ok=True)
    manifest = folder / "previews.json"
    if manifest.exists() or any(folder.glob("preview_*.mp3")):
        raise ValueError(
            "This directory already contains previews. Use create to save one or choose a new directory"
        )

    result = await api_json(
        session, "POST", "/v1/text-to-voice/design", params={"output_format": FORMAT}, json=body
    )
    previews = result.get("previews")
    if not isinstance(previews, list) or not previews:
        raise RuntimeError("Voice Design returned no previews")
    entries = []
    for index, item in enumerate(previews, 1):
        entries.append(
            {
                "index": index,
                "generated_voice_id": identifier(item["generated_voice_id"], "preview ID"),
                "file": f"preview_{index}.mp3",
                "duration_secs": item.get("duration_secs"),
                "language": item.get("language"),
            }
        )

    # Keep the candidate IDs even if writing one of the audio files fails.
    write_manifest(
        manifest,
        {
            "model_id": MODEL,
            "voice_description": body["voice_description"],
            "text": result.get("text", body.get("text")),
            "previews": entries,
        },
    )
    print(f"Preview manifest: {manifest}", flush=True)
    for item, entry in zip(previews, entries, strict=True):
        path = folder / entry["file"]
        try:
            audio = base64.b64decode(item["audio_base_64"], validate=True)
        except (binascii.Error, TypeError) as exc:
            raise RuntimeError(f"Invalid preview audio for {entry['file']}") from exc
        with temporary_output(path) as tmp:
            tmp.write_bytes(audio)
            validate_media(tmp, FORMAT)
        print(f"{entry['index']}. {path}  generated_voice_id={entry['generated_voice_id']}")


async def create_voice(session: aiohttp.ClientSession, args: argparse.Namespace) -> None:
    name, labels = voice_metadata(args)
    voice_description = args.description
    preview_id = args.generated_voice_id
    if args.manifest is not None:
        if args.index is None or args.index < 1:
            raise ValueError("Select a preview with --index starting at 1")
        manifest = input_file(args.manifest)
        data = json.loads(manifest.read_text(encoding="utf-8-sig"))
        if (
            not isinstance(data, dict)
            or data.get("model_id") != MODEL
            or not isinstance(data.get("previews"), list)
        ):
            raise ValueError("Expected a Voice Design v4 previews.json file")
        if args.index > len(data["previews"]):
            raise ValueError(f"Choose an index between 1 and {len(data['previews'])}")
        entry = data["previews"][args.index - 1]
        if not isinstance(entry, dict) or entry.get("index") != args.index:
            raise ValueError("Preview index does not match the manifest")
        if entry.get("voice_id"):
            saved = identifier(entry["voice_id"], "saved voice ID")
            print("This preview was already saved. Returning its recorded Voice ID.", file=sys.stderr)
            print(json.dumps({"voice_id": saved, "name": entry.get("voice_name")}, ensure_ascii=False))
            return
        preview_id = entry["generated_voice_id"]
        if voice_description is None:
            voice_description = data.get("voice_description")
    elif args.index is not None:
        raise ValueError("--index requires --manifest")

    body = {
        "voice_name": name,
        "voice_description": description(voice_description),
        "generated_voice_id": identifier(preview_id, "preview ID"),
    }
    if labels:
        body["labels"] = labels
    result = await api_json(session, "POST", "/v1/text-to-voice", json=body)
    voice_id = identifier(result["voice_id"], "voice ID")
    print(json.dumps({"voice_id": voice_id, "name": name}, ensure_ascii=False), flush=True)
    if args.manifest is not None:
        entry.update(voice_id=voice_id, voice_name=name)
        try:
            write_manifest(manifest, data)
        except OSError:
            print(
                "Voice saved, but the manifest could not be updated. Keep the Voice ID and do not retry.",
                file=sys.stderr,
            )


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    design = commands.add_parser("preview", help="Generate MP3 candidates and a selection manifest (billable)")
    design.add_argument("prompt", help="Voice description, 20-1000 characters")
    design.add_argument(
        "-t", "--preview-text", help="Exact sample script, 100-1000 characters (default: automatic)"
    )
    design.add_argument("--guidance-scale", type=float, help="Prompt adherence, 2.5-7.5 (default: 5)")
    design.add_argument("--quality", type=float, help="Quality versus variety, -1 to 1")
    design.add_argument("--seed", type=int, help="Generation seed, 0-2147483647")
    design.add_argument("--enhance", action="store_true", help="Ask ElevenLabs to expand the description")
    design.add_argument("-o", "--output-dir", help="Directory for previews.json and MP3s (default: unique folder)")

    save = commands.add_parser("create", help="Save one selected preview to your ElevenLabs account")
    selection = save.add_mutually_exclusive_group(required=True)
    selection.add_argument("--manifest", help="Path to previews.json from preview")
    selection.add_argument("--generated-voice-id", help="Preview ID from ElevenLabs, requires --description")
    save.add_argument("--index", type=int, help="One-based candidate number when using --manifest")
    add_voice_options(save)
    add_list_command(commands, "generated")
    args = parser.parse_args()

    async with aiohttp.ClientSession(timeout=TIMEOUT) as session:
        if args.command == "list":
            await list_owned(session, None if args.all_owned else "generated")
        elif args.command == "preview":
            await preview(session, args)
        else:
            await create_voice(session, args)


if __name__ == "__main__":
    run(main)
