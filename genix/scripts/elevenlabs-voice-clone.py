"""Create an ElevenLabs Instant Voice Clone from authorized recordings of a single speaker."""

import argparse
import json
import sys
from contextlib import ExitStack
from pathlib import Path

import aiohttp
from elevenlabs_media import TIMEOUT, api_json, identifier, input_file, run
from elevenlabs_voices import (
    add_list_command,
    add_voice_options,
    list_owned,
    voice_metadata,
)

AUDIO_TYPES = {
    ".mp3": "audio/mpeg",
    ".wav": "audio/wav",
    ".m4a": "audio/mp4",
    ".aac": "audio/aac",
    ".flac": "audio/flac",
    ".ogg": "audio/ogg",
    ".opus": "audio/ogg",
    ".webm": "audio/webm",
}


def sample_files(paths: list[str]) -> list[Path]:
    samples = []
    for path in paths:
        sample = input_file(path)
        if sample.suffix.lower() not in AUDIO_TYPES:
            raise ValueError(f"Unsupported sample extension. Choose from {', '.join(AUDIO_TYPES)}")
        if any(sample.samefile(previous) for previous in samples):
            raise ValueError(f"Duplicate audio sample: {sample.name}")
        samples.append(sample)
    return samples


async def clone_voice(session: aiohttp.ClientSession, args: argparse.Namespace) -> None:
    name, labels = voice_metadata(args)
    samples = sample_files(args.samples)
    form = aiohttp.FormData()
    form.add_field("name", name)
    if labels:
        form.add_field("labels", json.dumps(labels, ensure_ascii=False))
    if args.description:
        form.add_field("description", args.description)
    if args.remove_background_noise:
        form.add_field("remove_background_noise", "true")

    with ExitStack() as stack:
        for sample in samples:
            form.add_field(
                "files",
                stack.enter_context(sample.open("rb")),
                filename=sample.name,
                content_type=AUDIO_TYPES[sample.suffix.lower()],
            )
        result = await api_json(session, "POST", "/v1/voices/add", data=form)

    voice_id = identifier(result["voice_id"], "voice ID")
    match = result.get("library_voice_match")
    pending = True if match else result.get("requires_verification")
    if not isinstance(pending, bool):
        pending = None
    print(json.dumps({"voice_id": voice_id, "name": name, "requires_verification": pending}, ensure_ascii=False))
    if pending is None:
        print("Unknown verification status. Check the voice in ElevenLabs before use.", file=sys.stderr)
    elif pending:
        print(
            "Complete verification in ElevenLabs before using this Voice ID. Do not upload it again.",
            file=sys.stderr,
        )
    if match:
        print("ElevenLabs reported a protected Voice Library match. No library voice was added.", file=sys.stderr)


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("create", help="Upload samples and add one Instant Voice Clone to your account")
    create.add_argument("samples", nargs="+", help="One or more local audio files from the same speaker")
    add_voice_options(create)
    create.add_argument("--remove-background-noise", action="store_true", help="Isolate speech in noisy samples")
    add_list_command(commands, "cloned")
    args = parser.parse_args()

    async with aiohttp.ClientSession(timeout=TIMEOUT) as session:
        if args.command == "list":
            await list_owned(session, None if args.all_owned else "cloned")
        else:
            await clone_voice(session, args)


if __name__ == "__main__":
    run(main)
