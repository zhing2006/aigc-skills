"""
ElevenLabs Text Scribe - Audio and Video to Text

Supported model: scribe_v2 (batch transcription only)
Input: Local audio/video file or HTTPS media URL
Output: JSON with timestamps and speaker IDs, or plain UTF-8 text
"""

import argparse
import asyncio
import os
import re
import sys
from contextlib import ExitStack
from pathlib import Path
from urllib.parse import urlsplit

import aiofiles
import httpx
from dotenv import load_dotenv
from elevenlabs.client import AsyncElevenLabs
from elevenlabs.core.api_error import ApiError
from elevenlabs.types import SpeechToTextChunkResponseModel

SUPPORTED_MODELS = ["scribe_v2"]
DEFAULT_MODEL = "scribe_v2"
SUPPORTED_OUTPUT_FORMATS = ["json", "txt"]
SUPPORTED_TIMESTAMPS = ["word", "character"]
MAX_FILE_SIZE = 5_000_000_000
REQUEST_TIMEOUT = 600.0


async def transcribe_audio(
    source: str,
    model_id: str = DEFAULT_MODEL,
    language_code: str | None = None,
    diarize: bool = True,
    num_speakers: int | None = None,
    tag_audio_events: bool = True,
    timestamps_granularity: str = "word",
    keyterms: list[str] | None = None,
    output_format: str = "json",
    output_path: str | None = None,
) -> Path:
    """Transcribe one audio/video source using Scribe v2 and save the result.

    JSON preserves the SDK response, including detected language, words,
    timestamps and speaker IDs. TXT saves only the recognized text. This is a
    batch request: it waits for the transcript, without webhooks or streaming.
    """
    if model_id not in SUPPORTED_MODELS:
        raise ValueError(f"Unsupported model: {model_id}. Supported: {SUPPORTED_MODELS}")
    if output_format not in SUPPORTED_OUTPUT_FORMATS:
        raise ValueError(f"Unsupported output format: {output_format}. Supported: {SUPPORTED_OUTPUT_FORMATS}")
    if timestamps_granularity not in SUPPORTED_TIMESTAMPS:
        raise ValueError(f"Unsupported timestamps granularity: {timestamps_granularity}")
    if num_speakers is not None:
        if not diarize:
            raise ValueError("--num-speakers requires diarization; remove --no-diarize")
        if isinstance(num_speakers, bool) or not isinstance(num_speakers, int) or not 1 <= num_speakers <= 32:
            raise ValueError("Number of speakers must be an integer between 1 and 32")
    if language_code is not None:
        language_code = language_code.strip().lower()
        if not re.fullmatch(r"[a-z]{2,3}", language_code):
            raise ValueError("Language code must be a 2- or 3-letter ISO-639 code (e.g. en, zh, eng)")
    if keyterms is not None:
        if not 1 <= len(keyterms) <= 1000:
            raise ValueError("Provide between 1 and 1000 keyterms")
        keyterms = [term.strip() for term in keyterms]
        for term in keyterms:
            if not term or len(term) > 50 or len(term.split()) > 5:
                raise ValueError("Each keyterm must contain 1-50 characters and at most 5 words")
            if any(char in term for char in "<>{}[]\\"):
                raise ValueError("Keyterms must not contain < > { } [ ] or backslashes")

    if not source.strip():
        raise ValueError("Input source must not be empty")
    audio_path = None
    request_fields = {
        "model_id": model_id,
        "diarize": diarize,
        "tag_audio_events": tag_audio_events,
        "timestamps_granularity": timestamps_granularity,
        "webhook": False,
        "use_multi_channel": False,
    }
    if "://" in source:
        url = urlsplit(source)
        if url.scheme != "https" or not url.hostname or url.username or url.password:
            raise ValueError("Media URL must use HTTPS with a host and no embedded credentials")
        request_fields["source_url"] = source
    else:
        audio_path = Path(source).expanduser()
        if not audio_path.is_file():
            raise ValueError(f"Input is not a file: {audio_path}")
        file_size = audio_path.stat().st_size
        if file_size == 0 or file_size >= MAX_FILE_SIZE:
            raise ValueError("Input file must be non-empty and smaller than 5 GB")

    if language_code is not None:
        request_fields["language_code"] = language_code
    if num_speakers is not None:
        request_fields["num_speakers"] = num_speakers
    if keyterms is not None:
        request_fields["keyterms"] = keyterms

    output_file = Path(output_path).expanduser() if output_path else Path(f"transcript.{output_format}")
    if audio_path is not None and (
        output_file.resolve() == audio_path.resolve()
        or (output_file.exists() and output_file.samefile(audio_path))
    ):
        raise ValueError("Output file must not overwrite the input media")
    if output_file.exists() and not output_file.is_file():
        raise ValueError(f"Output path is not a file: {output_file}")

    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        raise ValueError("ELEVENLABS_API_KEY environment variable is not set")
    output_file.parent.mkdir(parents=True, exist_ok=True)

    # Do not print signed URLs, API keys, or the contents of the transcript.
    source_label = str(audio_path) if audio_path is not None else "HTTPS media URL"
    print(f"Transcribing {source_label} (model: {model_id}, format: {output_format})...")
    if keyterms:
        print("Note: keyterm prompting incurs an additional API charge.")

    # Keep the file open until the upload completes and close the HTTP client on errors too.
    with ExitStack() as stack:
        if audio_path is not None:
            request_fields["file"] = stack.enter_context(audio_path.open("rb"))
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as http_client:
            client = AsyncElevenLabs(
                api_key=api_key, httpx_client=http_client, timeout=REQUEST_TIMEOUT,
            )
            result = await client.speech_to_text.convert(**request_fields)

    if not isinstance(result, SpeechToTextChunkResponseModel):
        raise TypeError("Expected a completed single transcript, not a webhook or multichannel response")
    if output_format == "json":
        content = result.model_dump_json(indent=2, exclude_none=True)
    else:
        content = result.text
    async with aiofiles.open(output_file, "w", encoding="utf-8") as f:
        await f.write(content + "\n")

    print(f"Transcript saved to: {output_file}")
    return output_file


async def main():
    parser = argparse.ArgumentParser(
        description="Transcribe audio or video using ElevenLabs Scribe v2 (batch only)"
    )
    parser.add_argument("source", help="Local audio/video file or HTTPS media URL")
    parser.add_argument(
        "-m", "--model", default=DEFAULT_MODEL, choices=SUPPORTED_MODELS,
        help=f"Transcription model (default: {DEFAULT_MODEL})",
    )
    parser.add_argument("--language-code", help="ISO-639 language code, e.g. en or zh (default: auto-detect)")
    parser.add_argument(
        "--diarize", action=argparse.BooleanOptionalAction, default=True,
        help="Identify speakers (default: enabled; disable with --no-diarize)",
    )
    parser.add_argument("--num-speakers", type=int, help="Maximum expected speakers (1-32; requires diarization)")
    parser.add_argument(
        "--tag-audio-events", action=argparse.BooleanOptionalAction, default=True,
        help="Tag sounds such as laughter (default: enabled; disable with --no-tag-audio-events)",
    )
    parser.add_argument(
        "--timestamps-granularity", choices=SUPPORTED_TIMESTAMPS, default="word",
        help="Timestamp detail in JSON output (default: word)",
    )
    parser.add_argument(
        "--keyterm", action="append", dest="keyterms",
        help="Word or short phrase to recognize more accurately; repeatable (additional API charge)",
    )
    parser.add_argument(
        "-f", "--format", choices=SUPPORTED_OUTPUT_FORMATS, default="json",
        help="Output format (default: json; txt saves only the transcript text)",
    )
    parser.add_argument("-o", "--output", help="Output file path (default: transcript.<format>)")
    args = parser.parse_args()

    try:
        await transcribe_audio(
            source=args.source,
            model_id=args.model,
            language_code=args.language_code,
            diarize=args.diarize,
            num_speakers=args.num_speakers,
            tag_audio_events=args.tag_audio_events,
            timestamps_granularity=args.timestamps_granularity,
            keyterms=args.keyterms,
            output_format=args.format,
            output_path=args.output,
        )
    except (ApiError, httpx.HTTPError, OSError, ValueError, TypeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    load_dotenv(dotenv_path=".genix.env", override=True)
    asyncio.run(main())
