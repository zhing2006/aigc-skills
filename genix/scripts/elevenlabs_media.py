"""Shared HTTP and file handling for ElevenLabs media conversions."""

import asyncio
import os
import re
import sys
import wave
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit

import aiofiles
import aiohttp
from dotenv import load_dotenv

API_BASE = "https://api.elevenlabs.io"
TIMEOUT = aiohttp.ClientTimeout(total=1800, connect=30, sock_read=600)


def identifier(value: str, label: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise ValueError(f"Invalid or missing {label}")
    return value


def check_url(value: str) -> None:
    url = urlsplit(value)
    if url.scheme != "https" or not url.hostname or url.username is not None or url.password is not None:
        raise ValueError("Expected an HTTPS media URL without embedded credentials")


def input_file(path: str) -> Path:
    if "://" in path:
        raise ValueError("Expected a local media file path")
    source = Path(path).expanduser()
    if not source.is_file() or not source.stat().st_size:
        raise ValueError(f"Expected a non-empty media file: {source}")
    return source


def check_output(output: Path, *sources: Path | None) -> None:
    if output.exists() and not output.is_file():
        raise ValueError(f"Output is not a file: {output}")
    if output.exists() and any(src and output.samefile(src) for src in sources):
        raise ValueError(f"Output would overwrite input media: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)


@contextmanager
def temporary_output(output: Path):
    """Publish a complete file, keeping the previous output intact on failure."""
    with NamedTemporaryFile(dir=output.parent, suffix=output.suffix, delete=False) as tmp:
        path = Path(tmp.name)
    try:
        yield path
        if not path.stat().st_size:
            raise RuntimeError(f"Empty media response for {output.name}")
        path.replace(output)
    finally:
        path.unlink(missing_ok=True)


def validate_media(path: Path, output_format: str | None) -> None:
    """Reject HTTP 200 error pages and mismatched media before replacing an output."""
    with path.open("rb") as stream:
        header = stream.read(64)
    if not header:
        raise RuntimeError("Empty media response")
    suffix = path.suffix.lower()
    if suffix == ".wav":
        try:
            with wave.open(str(path), "rb") as wav:
                if output_format and wav.getframerate() != int(output_format.split("_")[1]):
                    raise RuntimeError(f"Unexpected WAV sample rate for {output_format}")
                if not wav.readframes(1):
                    raise RuntimeError("Empty WAV audio")
        except (wave.Error, EOFError) as exc:
            raise RuntimeError("Invalid WAV response") from exc
    elif suffix == ".flac" and not header.startswith(b"fLaC"):
        raise RuntimeError("Invalid FLAC response")
    elif suffix == ".vtt" and not header.removeprefix(b"\xef\xbb\xbf").startswith(b"WEBVTT"):
        raise RuntimeError("Invalid WebVTT response")
    elif suffix == ".opus" and b"OpusHead" not in header:
        raise RuntimeError("Invalid Opus response")
    elif suffix == ".mp3" and not (header.startswith(b"ID3") or int.from_bytes(header[:2]) >> 5 == 0x7FF):
        raise RuntimeError("Invalid MP3 response")


async def save_media(response: aiohttp.ClientResponse, output: Path, output_format: str | None = None) -> None:
    if response.status != 200 or response.content_type in ("application/json", "text/html"):
        raise RuntimeError(f"Invalid media response for {output.name} (HTTP {response.status})")
    with temporary_output(output) as path:
        async with aiofiles.open(path, "wb") as stream:
            async for chunk in response.content.iter_chunked(256 * 1024):
                await stream.write(chunk)
        validate_media(path, output_format)
    print(f"Saved: {output}")


@asynccontextmanager
async def api(session: aiohttp.ClientSession, method: str, path: str, **kwargs):
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        raise ValueError("ELEVENLABS_API_KEY environment variable is not set")
    # Never send the key to signed storage URLs or follow redirects with it.
    async with session.request(
        method, API_BASE + path, headers={"xi-api-key": key}, allow_redirects=False, **kwargs
    ) as response:
        if not 200 <= response.status < 300:
            # Error messages can echo a signed source URL or other private input.
            code = ""
            try:
                detail = (await response.json(content_type=None)).get("detail")
                if isinstance(detail, dict):
                    status = detail.get("status") or detail.get("code")
                    if isinstance(status, str) and re.fullmatch(r"[\w.-]+", status):
                        code = f" ({status})"
            except (ValueError, AttributeError):
                pass
            raise RuntimeError(f"ElevenLabs {method} {path} failed: HTTP {response.status}{code}")
        yield response


async def api_json(session: aiohttp.ClientSession, method: str, path: str, **kwargs) -> dict:
    async with api(session, method, path, **kwargs) as response:
        data = await response.json()
        if not isinstance(data, dict):
            raise TypeError("Expected a JSON object from ElevenLabs")
        return data


def run(main) -> None:
    load_dotenv(dotenv_path=".genix.env", override=True)
    try:
        asyncio.run(main())
    except (aiohttp.ClientError, TimeoutError) as exc:
        # HTTP client exceptions may contain credentials or full signed URLs.
        sys.exit(f"Network error ({type(exc).__name__}). Check job status before resubmitting.")
    except (OSError, RuntimeError, ValueError, TypeError, KeyError) as exc:
        sys.exit(f"Error: {exc}")
    except KeyboardInterrupt:
        sys.exit("Interrupted. Check job status before resubmitting.")
