"""
Tripo Rig - Auto-rig 3D models and apply preset animations using Tripo API

Pipeline: riggable pre-check -> rig (skeleton + skin weights) -> optional
animation retargeting (preset animations baked into the output file).
"""

import argparse
import asyncio
import os
import shutil
import sys
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv
from tripo3d import TaskStatus, TripoClient, TripoError
from tripo3d.models import Animation, RigSpec, RigType

RIG_V1 = "v1.0-20240301"  # biped only, separate preset:biped:* library
RIG_V2_5 = "v2.5-20260210"  # non-humanoid creatures
RIG_V3 = "v3.0-20260909"  # recommended for humanoids, extra skeleton specs
SUPPORTED_RIG_VERSIONS = [RIG_V1, RIG_V2_5, RIG_V3]
SUPPORTED_RIG_TYPES = [
    "biped",
    "quadruped",
    "hexapod",
    "octopod",
    "avian",
    "serpentine",
    "aquatic",
    "others",
]
SUPPORTED_SPECS = ["tripo", "mixamo", "actorcore", "unity", "unreal", "vrm"]
RIG_V3_ONLY_SPECS = ["actorcore", "unity", "unreal", "vrm"]
MAX_ANIMATIONS = 5
SUPPORTED_FORMATS = ["glb", "fbx"]
SUPPORTED_ANIMATIONS = [
    "idle",
    "walk",
    "run",
    "dive",
    "climb",
    "jump",
    "slash",
    "shoot",
    "hurt",
    "fall",
    "turn",
    "quadruped:walk",
    "hexapod:walk",
    "octopod:walk",
    "serpentine:march",
    "aquatic:march",
]


def resolve_tripo_base_url() -> str | None:
    """Resolve the Tripo apiv3 host from the environment.

    Legacy v2 URLs (``https://api.tripo3d.{ai,com}/v2/openapi``) are mapped to
    their apiv3 host so existing ``.genix.env`` files keep working.
    """
    url = (
        os.environ.get("TRIPO_API_V3_BASE_URL")
        or os.environ.get("TRIPO_API_BASE_URL")
        or ""
    ).strip().rstrip("/")
    if not url:
        return None
    host = urlparse(url).hostname or ""
    if host.startswith("api.tripo3d."):
        return f"https://openapi.{host.removeprefix('api.')}"
    return url.removesuffix("/v2/openapi").removesuffix("/v3")


def create_tripo_client(api_key: str) -> TripoClient:
    """Create an apiv3 client honoring the configured endpoint."""
    base_url = resolve_tripo_base_url()
    if base_url:
        print(f"Using Tripo API base URL: {base_url}")
    return TripoClient(api_key=api_key, v3_base_url=base_url)


def select_rig_version(rig_type: str, spec: str, model_version: str | None) -> str:
    """Pick (or validate) the rig model for a skeleton.

    The model is always sent explicitly: when it is omitted the apiv3 server
    falls back to a default it then rejects as invalid.
    """
    if model_version is None:
        # v3.0 for humanoids (and 'others'), v2.5 for the other creatures
        return RIG_V3 if rig_type in ("biped", "others") else RIG_V2_5

    if model_version == RIG_V1 and rig_type != "biped":
        raise ValueError(
            f"Rig model {RIG_V1} only supports biped; use {RIG_V2_5} or {RIG_V3} "
            f"for rig type '{rig_type}'"
        )
    needs_v3 = rig_type == "others" or (rig_type == "biped" and spec in RIG_V3_ONLY_SPECS)
    if needs_v3 and model_version != RIG_V3:
        raise ValueError(
            f"Spec '{spec}' / rig type '{rig_type}' requires rig model {RIG_V3}"
        )
    return model_version


async def rig_model(
    task_id: str,
    rig_type: str | None = None,
    spec: str = "tripo",
    model_version: str | None = None,
    out_format: str = "glb",
    animations: list[str] | None = None,
    rig_task_id: str | None = None,
    skip_check: bool = False,
    with_geometry: bool = True,
    animate_in_place: bool = False,
    output_path: str | None = None,
) -> Path:
    """
    Rig a 3D model and optionally apply preset animations.

    Args:
        task_id: The task ID of the original model
        rig_type: Skeleton type (auto-detected by pre-check when omitted)
        spec: Rig specification (tripo/mixamo/actorcore/unity/unreal/vrm)
        model_version: Rig model version (auto-selected from rig type/spec when omitted)
        out_format: Output format, "glb" or "fbx"
        animations: Preset animation names to retarget after rigging (max 5)
        rig_task_id: Existing rig task ID (skip check + rig, retarget only)
        skip_check: Skip the riggable pre-check
        with_geometry: Export the animation together with the mesh
        animate_in_place: Keep the animation in place (no root motion)
        output_path: Output file path (optional)

    Returns:
        Path to the rigged/animated model file
    """
    api_key = os.environ.get("TRIPO_API_KEY")
    if not api_key:
        raise ValueError("TRIPO_API_KEY environment variable is not set")
    if animations and len(animations) > MAX_ANIMATIONS:
        raise ValueError(f"At most {MAX_ANIMATIONS} animations can be applied at once")

    async with create_tripo_client(api_key) as client:
        if rig_task_id:
            print(f"Reusing rig task: {rig_task_id}")
            final_task = None
        else:
            detected_rig_type = None
            if not skip_check:
                print(f"Checking if model is riggable: {task_id}")
                check_task_id = await client.check_riggable(task_id)
                check_task = await client.wait_for_task(check_task_id, verbose=True)
                if check_task.status != TaskStatus.SUCCESS:
                    raise RuntimeError(
                        f"Riggable check failed with status: {check_task.status}"
                    )
                if not check_task.output.riggable:
                    raise RuntimeError(
                        "Model is not riggable. Rigging works best on character-like "
                        "models (biped/quadruped etc.) in a neutral pose."
                    )
                # SDK returns rig_type as a raw string despite the enum annotation
                detected = check_task.output.rig_type
                detected_rig_type = getattr(detected, "value", detected)
                print(
                    "Model is riggable "
                    f"(detected rig type: {detected_rig_type or 'unknown'})"
                )

            effective_rig_type = rig_type or detected_rig_type or "biped"
            effective_model = select_rig_version(effective_rig_type, spec, model_version)
            print(
                f"Rigging model (rig type: {effective_rig_type}, spec: {spec}, "
                f"model: {effective_model})..."
            )
            rig_task_id = await client.rig(
                task_id,
                model=effective_model,
                rig_type=RigType(effective_rig_type),
                spec=RigSpec(spec),
                out_format=out_format,
            )
            print(f"Rig task submitted: {rig_task_id}")

            rig_task = await client.wait_for_task(rig_task_id, verbose=True)
            if rig_task.status != TaskStatus.SUCCESS:
                raise RuntimeError(f"Rigging failed with status: {rig_task.status}")

            print("Model rigging completed!")
            print(f"Rig task ID: {rig_task_id}")
            print(
                "  (reuse it to apply more animations without re-rigging: "
                f"tripo-rig.py {task_id} --rig-task-id {rig_task_id} "
                "--animations <name> ...)"
            )
            final_task = rig_task

        if animations:
            anim_enums = [Animation(f"preset:{name}") for name in animations]
            if len(anim_enums) == 1:
                anim_kwargs = {"animation": anim_enums[0]}
            else:
                anim_kwargs = {"animations": anim_enums}
            # Only send options that differ from the apiv3 defaults
            # (export_with_geometry=true, animate_in_place=false)
            if not with_geometry:
                anim_kwargs["export_with_geometry"] = False
            if animate_in_place:
                anim_kwargs["animate_in_place"] = True
            print(f"Retargeting animations: {', '.join(animations)}")
            retarget_task_id = await client.retarget(
                rig_task_id, out_format=out_format, **anim_kwargs
            )
            print(f"Retarget task submitted: {retarget_task_id}")

            final_task = await client.wait_for_task(retarget_task_id, verbose=True)
            if final_task.status != TaskStatus.SUCCESS:
                raise RuntimeError(
                    f"Animation retargeting failed with status: {final_task.status}"
                )

            print("Animation retargeting completed!")

        # Determine output directory
        if output_path:
            out_file = Path(output_path)
            download_dir = out_file.parent if out_file.parent != Path() else Path(".")
        else:
            download_dir = Path(".")

        download_dir.mkdir(parents=True, exist_ok=True)

        downloaded = await client.download_task_models(final_task, str(download_dir))

        # Find the main model file
        model_file = None
        for model_type in ["model", "pbr_model", "base_model"]:
            # apiv3 returns one model file; pbr_model aliases the same path
            if model_file is None and downloaded.get(model_type):
                model_file = Path(downloaded[model_type])
                print(f"Downloaded {model_type}: {model_file}")

        for model_type, file_path in downloaded.items():
            if model_type not in ["model", "pbr_model", "base_model"] and file_path:
                print(f"Downloaded {model_type}: {file_path}")

        if model_file:
            if output_path:
                final_path = Path(output_path)
            else:
                ext = model_file.suffix
                base_name = "animated" if animations else "rigged"
                final_path = download_dir / f"{base_name}{ext}"

                counter = 1
                while final_path.exists():
                    final_path = download_dir / f"{base_name}_{counter}{ext}"
                    counter += 1

            if model_file != final_path:
                shutil.move(str(model_file), str(final_path))

            print(f"Model saved to: {final_path}")
            return final_path

        raise RuntimeError("No model file was downloaded")


async def main():
    parser = argparse.ArgumentParser(
        description="Auto-rig 3D models and apply preset animations using Tripo API"
    )
    parser.add_argument(
        "task_id",
        type=str,
        help="Task ID of the original model (from tripo-3d.py)",
    )
    parser.add_argument(
        "--rig-type",
        type=str,
        default=None,
        choices=SUPPORTED_RIG_TYPES,
        help="Skeleton type (default: auto-detected by the riggable pre-check)",
    )
    parser.add_argument(
        "--spec",
        type=str,
        default="tripo",
        choices=SUPPORTED_SPECS,
        help="Rig specification: tripo for preset animations, mixamo for Mixamo "
        "pipelines; actorcore/unity/unreal/vrm need rig model "
        f"{RIG_V3} (default: tripo; only applies to biped)",
    )
    parser.add_argument(
        "-m", "--model",
        type=str,
        default=None,
        choices=SUPPORTED_RIG_VERSIONS,
        help=f"Rig model version (default: auto - {RIG_V3} for biped/others, "
        f"{RIG_V2_5} for other creatures; {RIG_V1} is biped only)",
    )
    parser.add_argument(
        "--format",
        type=str,
        default="glb",
        choices=SUPPORTED_FORMATS,
        dest="out_format",
        help="Output format (default: glb)",
    )
    parser.add_argument(
        "--animations",
        type=str,
        nargs="+",
        default=None,
        choices=SUPPORTED_ANIMATIONS,
        help=f"Preset animations to apply after rigging (max {MAX_ANIMATIONS})",
    )
    parser.add_argument(
        "--rig-task-id",
        type=str,
        default=None,
        help="Existing rig task ID: skip rigging and only retarget animations "
        "(requires --animations)",
    )
    parser.add_argument(
        "--skip-check",
        action="store_true",
        help="Skip the riggable pre-check",
    )
    parser.add_argument(
        "--no-geometry",
        action="store_true",
        help="Export only the animated skeleton, without the mesh (retarget only)",
    )
    parser.add_argument(
        "--animate-in-place",
        action="store_true",
        help="Keep the animation in place, no root motion (retarget only)",
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Output file path (default: rigged.glb, or animated.glb "
        "when --animations is given)",
    )

    args = parser.parse_args()

    if args.rig_task_id and not args.animations:
        parser.error("--rig-task-id requires --animations (retarget-only mode)")
    if args.rig_task_id and (args.rig_type or args.model or args.skip_check):
        parser.error(
            "--rig-task-id skips rigging; it cannot be combined with "
            "--rig-type, --model or --skip-check"
        )
    if not args.animations and (args.no_geometry or args.animate_in_place):
        parser.error(
            "--no-geometry and --animate-in-place only apply when --animations is given"
        )
    if args.animations and len(args.animations) > MAX_ANIMATIONS:
        parser.error(f"--animations accepts at most {MAX_ANIMATIONS} names")
    if args.rig_type:
        try:
            select_rig_version(args.rig_type, args.spec, args.model)
        except ValueError as e:
            parser.error(str(e))

    try:
        await rig_model(
            task_id=args.task_id,
            rig_type=args.rig_type,
            spec=args.spec,
            model_version=args.model,
            out_format=args.out_format,
            animations=args.animations,
            rig_task_id=args.rig_task_id,
            skip_check=args.skip_check,
            with_geometry=not args.no_geometry,
            animate_in_place=args.animate_in_place,
            output_path=args.output,
        )
    except (TripoError, OSError, ValueError, RuntimeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    load_dotenv(dotenv_path=".genix.env", override=True)
    asyncio.run(main())
