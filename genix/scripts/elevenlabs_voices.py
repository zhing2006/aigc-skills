"""Common CLI options and read-only lookup for ElevenLabs custom voices."""

import argparse
import json

import aiohttp
from elevenlabs_media import api_json, identifier


def add_voice_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("-n", "--name", required=True, help="Display name of the new voice in ElevenLabs")
    parser.add_argument("-d", "--description", help="Voice description")
    parser.add_argument(
        "--label",
        action="append",
        default=[],
        metavar="KEY=VALUE",
        help="Metadata, e.g. --label language=zh --label gender=female (repeatable)",
    )


def voice_metadata(args: argparse.Namespace) -> tuple[str, dict[str, str]]:
    name = args.name.strip()
    if not name:
        raise ValueError("Voice name cannot be blank")
    labels = {}
    for value in args.label:
        key, _, text = value.partition("=")
        key = key.strip()
        if not key or not text.strip() or key in labels:
            raise ValueError("Use --label KEY=VALUE with non-empty values and unique keys")
        labels[key] = text.strip()
    return name, labels


def add_list_command(commands: argparse._SubParsersAction, category: str) -> None:
    parser = commands.add_parser("list", help=f"List your own {category} voices with their Voice IDs")
    parser.add_argument("--all-owned", action="store_true", help="Include your own voices of every category")


async def list_owned(session: aiohttp.ClientSession, category: str | None) -> None:
    """Exclude library copies and workspace voices owned by someone else."""
    params = {"voice_type": "personal", "page_size": 100, "include_total_count": "false"}
    if category:
        params["category"] = category
    output = {}
    seen = set()
    while True:
        page = await api_json(session, "GET", "/v2/voices", params=params)
        for item in page["voices"]:
            if item.get("is_owner") is not True or (category and item.get("category") != category):
                continue
            voice_id = identifier(item["voice_id"], "voice ID")
            output[voice_id] = {
                "name": item.get("name"),
                "voice_id": voice_id,
                "category": item.get("category"),
                "labels": item.get("labels") or {},
            }
            verification = item.get("voice_verification") or {}
            for field in ("requires_verification", "is_verified"):
                if isinstance(verification.get(field), bool):
                    output[voice_id][field] = verification[field]
        if not page["has_more"]:
            break
        token = page.get("next_page_token")
        if not token or token in seen:
            raise RuntimeError("ElevenLabs returned a missing or repeated voice page token")
        seen.add(token)
        params["next_page_token"] = token
    print(json.dumps(list(output.values()), ensure_ascii=False, indent=2))
