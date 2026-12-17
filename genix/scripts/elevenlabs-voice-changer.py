"""Convert a recorded speech or singing performance with ElevenLabs Voice Changer v2."""

import argparse
from pathlib import Path

import aiohttp
from elevenlabs_media import (
    TIMEOUT,
    api,
    api_json,
    check_output,
    identifier,
    input_file,
    run,
    save_media,
)

MODEL = "eleven_voice_changer_v2"
ACCENTS = ("american", "british", "australian", "canadian", "indian", "nigerian", "scottish", "south_african")
FORMATS = (
    "mp3_22050_32", "mp3_24000_48", "mp3_44100_32", "mp3_44100_64", "mp3_44100_96",
    "mp3_44100_128", "mp3_44100_192", "wav_8000", "wav_16000", "wav_22050", "wav_24000",
    "wav_32000", "wav_44100", "wav_48000", "opus_48000_32", "opus_48000_64",
    "opus_48000_96", "opus_48000_128", "opus_48000_192",
)  # fmt: skip


def conversion_fields(args: argparse.Namespace) -> dict[str, str]:
    fields = {"model_id": MODEL, "voice_changer_mode": args.mode}
    if args.mode == "singing":
        if any(
            x is not None
            for x in (args.target_accent, args.accent_strength, args.melody_strength, args.cadence_strength)
        ):
            raise ValueError("Accent, melody and cadence controls apply only to speech")
    elif args.pitch_shift_semitones is not None:
        raise ValueError("--pitch-shift-semitones requires --mode singing")

    if args.target_accent:
        fields["target_accent"] = args.target_accent
        if args.accent_strength is None:
            fields["accent_strength"] = "1"
    for name, low, high in (
        ("pitch_shift_semitones", -24, 24),
        ("accent_strength", 0, 1),
        ("melody_strength", 0, 1),
        ("cadence_strength", 0, 1),
        ("seed", 0, 4294967295),
    ):
        value = getattr(args, name)
        if value is not None:
            if not low <= value <= high:
                raise ValueError(f"--{name.replace('_', '-')} must be between {low} and {high}")
            fields[name] = str(value)
    if args.remove_background_noise:
        fields["remove_background_noise"] = "true"
    return fields


async def change_voice(args: argparse.Namespace) -> Path:
    fields = conversion_fields(args)
    source = input_file(args.source)
    extension = "." + args.format.split("_")[0]
    output = Path(args.output).expanduser() if args.output else Path(f"changed_voice{extension}")
    if output.suffix.lower() != extension:
        raise ValueError(f"Use a {extension} output path for --format {args.format}")
    check_output(output, source)

    async with aiohttp.ClientSession(timeout=TIMEOUT) as session:
        voice_id = args.voice_id
        if args.voice_search is not None:
            query = args.voice_search.strip()
            if not query:
                raise ValueError("Provide a non-empty voice search")
            result = await api_json(session, "GET", "/v2/voices", params={"search": query, "page_size": 1})
            if not result.get("voices"):
                raise ValueError("No matching voice in your workspace. Try another search or use --voice-id")
            voice_id = result["voices"][0]["voice_id"]
        voice_id = identifier(voice_id, "voice ID")
        print(f"Converting {args.mode} with {MODEL}, voice {voice_id}...", flush=True)
        form = aiohttp.FormData(fields)
        with source.open("rb") as audio:
            form.add_field("audio", audio, filename=source.name)
            async with api(
                session,
                "POST",
                f"/v1/voice-changer/{voice_id}",
                params={"output_format": args.format},
                data=form,
            ) as response:
                await save_media(response, output, args.format)
    return output


async def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("source", help="Local audio file, up to 5 minutes")
    voice = parser.add_mutually_exclusive_group(required=True)
    voice.add_argument("-v", "--voice-id", help="Target ElevenLabs voice ID")
    voice.add_argument("-s", "--voice-search", help="Use the first matching workspace voice")
    parser.add_argument("--mode", choices=("speech", "singing"), default="speech")
    parser.add_argument("--pitch-shift-semitones", type=float, help="Singing only, -24 to 24")
    parser.add_argument(
        "--target-accent", choices=ACCENTS, help="Speech only, implies full strength unless specified"
    )
    parser.add_argument("--accent-strength", type=float, help="Speech accent transfer, 0-1")
    parser.add_argument("--melody-strength", type=float, help="Target speech intonation, 0-1")
    parser.add_argument("--cadence-strength", type=float, help="Target speech timing, 0-1, may change duration")
    parser.add_argument("--remove-background-noise", action="store_true", help="Enable audio isolation")
    parser.add_argument("--seed", type=int, help="Best-effort reproducibility, 0-4294967295")
    parser.add_argument("-f", "--format", choices=FORMATS, default="mp3_44100_128", help="Default: mp3_44100_128")
    parser.add_argument("-o", "--output", help="Output file (default: changed_voice.mp3, .wav or .opus)")
    await change_voice(parser.parse_args())


if __name__ == "__main__":
    run(main)
