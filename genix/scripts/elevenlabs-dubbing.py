"""Dub audio or video into one or more languages using ElevenLabs Dubbing v2.5."""

import argparse
import asyncio
import re
import shutil
import sys
from contextlib import ExitStack
from pathlib import Path

import aiohttp
from elevenlabs_media import (
    TIMEOUT,
    api_json,
    check_output,
    check_url,
    identifier,
    input_file,
    run,
    save_media,
    temporary_output,
)
from yarl import URL

MODEL = "dubbing_v2.5"
PROJECTS = "/v1/dubbing/project"
POLL_SECONDS = 5
# Validate all requested languages before the first billable request.
# https://elevenlabs.io/docs/overview/capabilities/dubbing#supported-languages
TARGETS = {
    "af", "ak", "am", "ar", "ar-EG", "as", "az", "be", "bg", "bo", "bs", "ca", "ceb", "cmn",
    "cs", "cy", "da", "de", "dgo", "el", "en", "en-AU", "en-CA", "en-GB", "en-US", "es", "es-AR", "es-CL",
    "es-ES", "es-MX", "et", "eu", "fa", "fi", "fil", "fr", "fr-CA", "fr-FR", "gl", "gu", "ha", "he",
    "hi", "hr", "hu", "hy", "id", "is", "it", "ja", "jv", "ka", "ki", "kk", "kn", "ko",
    "ky", "lg", "lt", "lv", "mk", "ml", "mn", "mr", "ms", "my", "ne", "nl", "no", "nso",
    "pa", "pl", "pt", "pt-BR", "pt-PT", "rn", "ro", "ru", "rw", "sd", "sk", "sl", "sq", "ss",
    "st", "su", "sv", "sw", "ta", "te", "tg", "th", "tn", "tr", "ts", "ug", "uk", "ur",
    "uz", "ve", "vi", "war", "wo", "yo", "yue", "zh", "zh-TW", "zu",
}  # fmt: skip


def language(value: str) -> str:
    base, dash, region = value.strip().partition("-")
    tag = base.lower() + dash + region.upper()
    if tag not in TARGETS:
        raise ValueError(f"Unsupported Dubbing v2.5 target '{tag}'. Use e.g. zh, yue, en, ja or es-MX")
    return tag


def ffmpeg_path() -> str:
    binary = shutil.which("ffmpeg")
    if binary:
        return binary
    try:
        from imageio_ffmpeg import get_ffmpeg_exe

        return get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        raise ValueError("Video output requires FFmpeg on PATH or the optional imageio-ffmpeg package") from None


async def mux_video(ffmpeg: str, video: Path, audio: Path, output: Path) -> None:
    # Copy the picture stream without re-encoding. Only the dubbed soundtrack is included.
    with temporary_output(output) as tmp:
        proc = await asyncio.create_subprocess_exec(
            ffmpeg,
            "-nostdin",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(video.resolve()),
            "-i",
            str(audio.resolve()),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            str(tmp),
        )
        try:
            if await proc.wait():
                raise RuntimeError(f"FFmpeg could not mux {output.name}. The FLAC track is still available")
        finally:
            if proc.returncode is None:
                proc.kill()
                await proc.wait()
    print(f"Saved: {output}")


async def create_project(session, args, source: Path | None, first: str) -> dict:
    form = aiohttp.FormData(default_to_multipart=True)
    form.add_field("model_id", MODEL)
    form.add_field("target_language", first)
    if args.source_language:
        form.add_field("source_language", args.source_language)
    if args.reference:
        form.add_field("reference", args.reference)

    with ExitStack() as stack:
        if source:
            form.add_field("file", stack.enter_context(source.open("rb")), filename=source.name)
        else:
            form.add_field("source_url", args.source)
        print(f"Creating {MODEL} project. The first language ({first}) is charged on creation.", flush=True)
        project = await api_json(session, "POST", PROJECTS, data=form)
    project_id = identifier(project["project_id"], "project ID")
    print(f"Project ID: {project_id}   Resume with --project-id {project_id}", flush=True)
    return project


def check_status(item: dict, label: str, pending: tuple[str, ...], done: str) -> bool:
    status = item["status"]
    if status in pending:
        return False
    if status != done:
        reason = (item.get("error") or {}).get("error") or ""
        detail = f" ({reason})" if re.fullmatch(r"[\w.-]+", reason) else ""
        raise RuntimeError(f"{label}: {status}{detail}")
    for warning in item.get("warnings", []):
        if warning.get("type") == "voices_not_permitted":
            print(f"Warning: {label} used replacement voices for some speakers", file=sys.stderr)
    return True


async def existing_targets(session, project: dict) -> dict[str, dict]:
    """Look up all IDs, including earlier attempts, before allowing an explicit addition."""
    base = f"{PROJECTS}/{project['project_id']}/language"
    targets = {}
    for value in project["language_ids"]:
        lang_id = identifier(value, "language ID")
        item = await api_json(session, "GET", f"{base}/{lang_id}")
        tag = language(item["target_language"])
        previous = targets.get(tag)
        if previous is None or previous["status"] == "failed":
            targets[tag] = item
        elif item["status"] != "failed":
            raise RuntimeError(f"Multiple active targets for {tag}. Check the project before continuing")
    return targets


async def queue_languages(
    session: aiohttp.ClientSession,
    args: argparse.Namespace,
    source: Path | None,
    requested: list[str],
    additions: list[str],
) -> tuple[str, dict[str, dict]]:
    if args.project_id is not None:
        project_id = identifier(args.project_id, "project ID")
        project = await api_json(session, "GET", f"{PROJECTS}/{project_id}")
        if project["project_id"] != project_id or project.get("model_id") != MODEL:
            raise ValueError(f"Expected a {MODEL} project with ID {project_id}")
        check_status(project, "Project", ("queued", "preparing"), "ready")
        targets = await existing_targets(session, project)
        for tag in requested:
            if tag not in targets:
                raise ValueError(f"No existing target for {tag}. Use --add-language {tag} to queue a paid dub")
        selected = requested + additions or list(targets)
        targets = {tag: targets[tag] for tag in selected if tag in targets}
    else:
        project = await create_project(session, args, source, requested[0])
        project_id = project["project_id"]
        check_status(project, "Project", ("queued", "preparing"), "ready")
        ids = project.get("language_ids", [])
        if len(ids) != 1:
            raise RuntimeError("Expected one queued language. Check the existing project with --project-id")
        targets = {requested[0]: {"language_id": identifier(ids[0], "language ID"), "status": "queued"}}
        additions = requested[1:]

    # The API queues targets even during source preparation. Never retry a POST automatically.
    for tag in additions:
        if tag in targets and targets[tag]["status"] != "failed":
            print(f"Reusing existing {tag} target")
            continue
        print(f"Queuing {tag} on {project_id} (billable)...", flush=True)
        targets[tag] = await api_json(
            session, "POST", f"{PROJECTS}/{project_id}/language", json={"target_language": tag}
        )
    if not targets:
        raise ValueError("This project has no language targets. Use --add-language to queue one")
    for tag, item in targets.items():
        print(f"{tag}: {identifier(item['language_id'], 'language ID')} ({item['status']})", flush=True)
    return project_id, targets


async def download(session, url: str, output: Path) -> None:
    check_url(url)
    # Preserve the signed query string byte-for-byte, without the ElevenLabs header.
    async with session.get(URL(url, encoded=True)) as response:
        await save_media(response, output)


async def finish_language(
    session: aiohttp.ClientSession,
    project_id: str,
    tag: str,
    item: dict,
    directory: Path,
    subtitles: bool,
    video: Path | None,
    ffmpeg: str | None,
) -> None:
    path = f"{PROJECTS}/{project_id}/language/{item['language_id']}"
    while not check_status(item, tag, ("queued", "processing"), "completed"):
        await asyncio.sleep(POLL_SECONDS)
        item = await api_json(session, "GET", path)
        if language(item["target_language"]) != tag:
            raise RuntimeError(f"Unexpected target language for {tag}")
    outputs = item.get("outputs") or {}
    if not outputs.get("lossless_audio"):
        raise RuntimeError(f"No FLAC download available for {tag}")
    audio = directory / f"{tag}.flac"
    await download(session, outputs["lossless_audio"], audio)
    if video and ffmpeg:
        await mux_video(ffmpeg, video, audio, directory / f"{tag}.mp4")
    if subtitles:
        if outputs.get("subtitles"):
            await download(session, outputs["subtitles"], directory / f"{tag}.vtt")
        else:
            print(f"Warning: no subtitles available for {tag}", file=sys.stderr)


async def dub_media(args: argparse.Namespace) -> None:
    requested = [language(tag) for tag in args.target_language]
    additions = [language(tag) for tag in args.add_language]
    if len(set(requested + additions)) != len(requested + additions):
        raise ValueError("Specify each target language only once")
    if args.project_id is None and (not requested or additions):
        raise ValueError("New projects require -t LANGUAGE. --add-language is for existing projects")
    if args.project_id and (args.source_language or args.reference):
        raise ValueError("--source-language and --reference are only available on new projects")
    if args.source_language and not re.fullmatch(r"[A-Za-z]{2,3}(?:-[A-Za-z]{2,4}){0,2}", args.source_language):
        raise ValueError("Use a source language tag such as zh or en, or omit it for auto-detection")
    if args.reference and len(args.reference) > 500:
        raise ValueError("--reference accepts up to 500 characters")
    if args.timeout <= 0:
        raise ValueError("--timeout must be positive")
    if args.no_wait and (args.video or args.original_video or args.subtitles or args.output_dir):
        raise ValueError("Specify output options when resuming, without --no-wait")

    source = None
    if args.source is not None:
        if "://" in args.source:
            check_url(args.source)
        else:
            source = input_file(args.source)
            if source.stat().st_size > 3 * 1024**3:
                raise ValueError("Source file exceeds the 3 GiB upload limit")

    video = source if args.video else None
    if args.original_video is not None:
        video = input_file(args.original_video)
    if args.video and not video:
        raise ValueError("Use --original-video PATH to mux an HTTPS source or a resumed project")
    ffmpeg = ffmpeg_path() if video else None
    directory = Path(args.output_dir).expanduser() if args.output_dir else None

    def check_destination(folder: Path, tags: list[str]) -> None:
        for tag in tags:
            check_output(folder / f"{tag}.flac", source, video)
            if video:
                check_output(folder / f"{tag}.mp4", source, video)
            if args.subtitles:
                check_output(folder / f"{tag}.vtt", source, video)

    # Check user-selected paths before submitting anything billable.
    if directory and (requested or additions):
        check_destination(directory, requested + additions)

    async with aiohttp.ClientSession(timeout=TIMEOUT) as session:
        project_id, targets = await queue_languages(session, args, source, requested, additions)
        if args.no_wait:
            return
        if not directory or not (requested or additions):
            directory = directory or Path(f"dubbed_{project_id}")
            check_destination(directory, list(targets))

        try:
            async with asyncio.timeout(args.timeout):
                results = await asyncio.gather(
                    *(
                        finish_language(session, project_id, tag, item, directory, args.subtitles, video, ffmpeg)
                        for tag, item in targets.items()
                    ),
                    return_exceptions=True,
                )
        except TimeoutError:
            raise RuntimeError(f"Timed out. Resume with --project-id {project_id}") from None

        failed = []
        for tag, result in zip(targets, results):
            if isinstance(result, Exception):
                failed.append(tag)
                message = str(result) if isinstance(result, (ValueError, RuntimeError)) else type(result).__name__
                print(f"Error for {tag}: {message}", file=sys.stderr)
        if failed:
            raise RuntimeError(f"Check {', '.join(failed)} with --project-id {project_id}")


async def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("source", nargs="?", help="Local audio/video or HTTPS media URL. Creates a billable project")
    mode.add_argument("--project-id", help="Resume without submitting a new project")
    parser.add_argument(
        "-t",
        "--target-language",
        action="append",
        default=[],
        help="Target tag, repeatable. On resume, selects existing targets only",
    )
    parser.add_argument(
        "--add-language",
        action="append",
        default=[],
        help="Queue a missing or failed language on --project-id (billable, repeatable)",
    )
    parser.add_argument("--source-language", help="Source language tag (default: auto-detect)")
    parser.add_argument("--reference", help="Project label, up to 500 characters")
    parser.add_argument("--no-wait", action="store_true", help="Print IDs and exit without waiting or downloading")
    parser.add_argument("--timeout", type=int, default=3600, help="Seconds to wait for outputs (default: 3600)")
    parser.add_argument("-o", "--output-dir", help="Destination for language files (default: dubbed_PROJECT_ID)")
    parser.add_argument("--subtitles", action="store_true", help="Download WebVTT subtitles when available")
    parser.add_argument("--video", action="store_true", help="Also mux each FLAC into the local video as MP4")
    parser.add_argument("--original-video", help="Mux with this local video, e.g. on resume (implies --video)")
    await dub_media(parser.parse_args())


if __name__ == "__main__":
    run(main)
