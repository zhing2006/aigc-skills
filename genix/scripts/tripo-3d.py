"""
Tripo 3D - Text/Image/Multi-view to 3D Model Generation

Supported modes: text-to-3d, image-to-3d, multiview-to-3d
Supported versions: v3.1-20260211, v3.0-20250812, v2.5-20250123, P2-20260801, P1-20260311
Supported output formats: GLTF, USDZ, FBX, OBJ, STL, 3MF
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

SUPPORTED_VERSIONS = [
    "v3.1-20260211",
    "v3.0-20250812",
    "v2.5-20250123",
    "P2-20260801",
    "P1-20260311",
]
P_SERIES_VERSIONS = ["P2-20260801", "P1-20260311"]
QUAD_VERSIONS = ["v3.1-20260211", "v3.0-20250812", "P2-20260801"]
# geometry_quality / smart_low_poly need H-series v3.0+
LEGACY_VERSIONS = ["v2.5-20250123"]
# Documented face_limit ranges, keyed by (model_version, quad)
P_SERIES_FACE_LIMITS = {
    ("P1-20260311", False): (50, 20000),
    ("P2-20260801", False): (48, 50000),
    ("P2-20260801", True): (48, 25000),
}
# Fixed face_limit ranges for smart_low_poly, keyed by quad
SMART_LOW_POLY_FACE_LIMITS = {False: (500, 20000), True: (500, 10000)}
SUPPORTED_FORMATS = ["GLTF", "USDZ", "FBX", "OBJ", "STL", "3MF"]
SUPPORTED_TEXTURE_QUALITY = ["standard", "detailed", "extreme"]
SUPPORTED_GEOMETRY_QUALITY = ["standard", "detailed"]
DEFAULT_NEGATIVE_PROMPT = "low quality, blurry, deformed, extra limbs, multiple heads"
MULTIVIEW_ORDER = ("front", "left", "back", "right")
MISSING_MULTIVIEW_SLOT = "-"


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


def parse_multiview_slot(value: str) -> str | None:
    """Convert the CLI placeholder for an omitted multiview image to None."""
    return None if value == MISSING_MULTIVIEW_SLOT else value


def validate_multiview_images(
    images: list[str | None],
) -> list[str | None]:
    """Validate and normalize Tripo's fixed [front, left, back, right] slots."""
    if len(images) != len(MULTIVIEW_ORDER):
        raise ValueError(
            "Multiview mode requires exactly 4 image slots in the order "
            "front, left, back, right; use '-' for an omitted non-front view"
        )

    normalized = [image if image else None for image in images]
    if normalized[0] is None:
        raise ValueError("The front image is required for multiview mode")
    if sum(image is not None for image in normalized) < 2:
        raise ValueError("Multiview mode requires at least 2 images")

    return normalized


def validate_model_options(
    model_version: str,
    texture_quality: str,
    geometry_quality: str,
    face_limit: int | None,
    quad: bool,
    smart_low_poly: bool,
) -> None:
    """Reject option combinations the chosen model does not support."""
    if model_version not in SUPPORTED_VERSIONS:
        raise ValueError(
            f"Unsupported version: {model_version}. Supported: {SUPPORTED_VERSIONS}"
        )
    if texture_quality not in SUPPORTED_TEXTURE_QUALITY:
        raise ValueError(
            f"Unsupported texture quality: {texture_quality}. "
            f"Supported: {SUPPORTED_TEXTURE_QUALITY}"
        )
    if geometry_quality not in SUPPORTED_GEOMETRY_QUALITY:
        raise ValueError(
            f"Unsupported geometry quality: {geometry_quality}. "
            f"Supported: {SUPPORTED_GEOMETRY_QUALITY}"
        )

    is_p_series = model_version in P_SERIES_VERSIONS
    if is_p_series and smart_low_poly:
        raise ValueError(
            f"{model_version} does not support --smart-low-poly "
            "(P-series models are inherently optimized for low-poly)"
        )
    if is_p_series and geometry_quality != "standard":
        raise ValueError(
            f"{model_version} does not support --geometry-quality (quality is pre-optimized)"
        )
    if model_version in LEGACY_VERSIONS and (geometry_quality != "standard" or smart_low_poly):
        raise ValueError(
            f"{model_version} does not support --geometry-quality or --smart-low-poly "
            "(requires v3.0-20250812 or newer)"
        )
    if quad and model_version not in QUAD_VERSIONS:
        raise ValueError(
            f"--quad is not supported by {model_version}. Supported: {QUAD_VERSIONS}"
        )

    if face_limit is None:
        return
    if is_p_series:
        limits = P_SERIES_FACE_LIMITS[(model_version, quad)]
    elif smart_low_poly:
        limits = SMART_LOW_POLY_FACE_LIMITS[quad]
    else:
        return
    if not limits[0] <= face_limit <= limits[1]:
        mesh = "quad" if quad else "triangle"
        mode = "smart low-poly " if smart_low_poly else ""
        raise ValueError(
            f"{model_version} {mode}{mesh} face_limit must be between "
            f"{limits[0]} and {limits[1]}"
        )


async def generate_3d_model(
    prompt: str | None = None,
    image: str | None = None,
    images: list[str | None] | None = None,
    negative_prompt: str | None = None,
    model_version: str = "v3.1-20260211",
    texture_quality: str = "standard",
    geometry_quality: str = "standard",
    face_limit: int | None = None,
    texture: bool = True,
    pbr: bool = True,
    quad: bool = False,
    smart_low_poly: bool = False,
    enable_image_autofix: bool = False,
    export_uv: bool = True,
    output_format: str | None = None,
    output_path: str | None = None,
) -> Path:
    """
    Generate 3D model using Tripo API.

    Args:
        prompt: Text prompt for text-to-3d generation
        image: Single image path for image-to-3d generation
        images: Exactly four multiview slots in the order front (0°), left (90°),
            back (180°), right (270°). Use None for an omitted non-front view. At
            least two slots must contain images. "left"/"right" are the character's
            own sides, not the viewer's: in the left image the face points to the
            image's left edge, in the right image it points to the right edge
        negative_prompt: Negative prompt (text-to-3d only)
        model_version: Model version to use
        texture_quality: Texture quality (standard/detailed/extreme)
        geometry_quality: Geometry quality (standard/detailed)
        face_limit: Maximum number of faces
        texture: Generate texture (False also disables PBR)
        pbr: Generate PBR material
        quad: Output a quad mesh (forces FBX output)
        smart_low_poly: Generate low-poly meshes with hand-crafted topology
        enable_image_autofix: Optimize input image for better results (image mode only)
        export_uv: Whether to perform UV unwrapping during generation
        output_format: Output format for conversion (GLTF/USDZ/FBX/OBJ/STL/3MF)
        output_path: Output file path (optional)

    Returns:
        Path to the generated model file
    """
    api_key = os.environ.get("TRIPO_API_KEY")
    if not api_key:
        raise ValueError("TRIPO_API_KEY environment variable is not set")

    # Determine mode
    if images is not None:
        mode = "multiview"
        images = validate_multiview_images(images)
    elif image:
        mode = "image"
    elif prompt:
        mode = "text"
    else:
        raise ValueError("Must provide prompt, image, or images")

    validate_model_options(
        model_version, texture_quality, geometry_quality, face_limit, quad, smart_low_poly
    )
    is_p_series = model_version in P_SERIES_VERSIONS

    if output_format and output_format not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported format: {output_format}. Supported: {SUPPORTED_FORMATS}"
        )

    # PBR forces texture on the server side, so a texture-less model must drop PBR too
    if not texture:
        pbr = False

    # Validate input files
    if image:
        image_path = Path(image)
        if not image_path.exists():
            raise FileNotFoundError(f"Image file not found: {image}")

    if images is not None:
        for img in images:
            if img is None:
                continue
            img_path = Path(img)
            if not img_path.exists():
                raise FileNotFoundError(f"Image file not found: {img}")

    print(f"Mode: {mode}-to-3d")
    if prompt:
        print(f"Prompt: {prompt}")
    if negative_prompt:
        print(f"Negative prompt: {negative_prompt}")
    print(f"Model version: {model_version}")
    if is_p_series:
        print(f"P-series low-poly mode (face_limit: {face_limit or 'auto'})")
    elif smart_low_poly:
        print(f"Smart low-poly: enabled (face_limit: {face_limit or 'auto'})")
    if quad:
        print("Quad mesh: enabled (output is FBX)")
    if texture:
        print(f"Texture quality: {texture_quality}", end="")
    else:
        print("Texture: disabled", end="")
    if not is_p_series:
        print(f", Geometry quality: {geometry_quality}")
    else:
        print()
    print("Generating 3D model...")

    async with create_tripo_client(api_key) as client:
        # --- Common params (all models) ---
        model_kwargs = {
            "model_version": model_version,
            "face_limit": face_limit,
            "texture": texture,
            "pbr": pbr,
            "texture_quality": texture_quality,
            "quad": quad,
            "export_uv": export_uv,
        }
        # --- Standard (H-series) params, not applicable to P-series ---
        if not is_p_series:
            model_kwargs["geometry_quality"] = geometry_quality
            model_kwargs["smart_low_poly"] = smart_low_poly

        if mode == "text":
            task_id = await client.text_to_model(
                prompt=prompt, negative_prompt=negative_prompt, **model_kwargs
            )
        elif mode == "image":
            task_id = await client.image_to_model(
                image=image, enable_image_autofix=enable_image_autofix, **model_kwargs
            )
        else:  # multiview: omitted slots stay None so views keep their positions
            task_id = await client.multiview_to_model(images=images, **model_kwargs)

        print(f"Task submitted: {task_id}")

        # Wait for task completion
        task = await client.wait_for_task(task_id, verbose=True)

        if task.status != TaskStatus.SUCCESS:
            raise RuntimeError(f"Task failed with status: {task.status}")

        print("Model generation completed!")

        # Determine output directory for downloading
        # If output_path has no extension or is an existing directory, treat as directory
        if output_path:
            out_file = Path(output_path)
            if out_file.is_dir() or not out_file.suffix:
                download_dir = out_file
                output_path = None  # will generate filename automatically
            else:
                download_dir = out_file.parent if out_file.parent != Path() else Path(".")
        else:
            download_dir = Path(".")

        download_dir.mkdir(parents=True, exist_ok=True)

        # Convert format if requested
        if output_format:
            print(f"Converting to {output_format} format...")
            convert_task_id = await client.convert_model(
                original_model_task_id=task_id,
                format=output_format,
            )
            convert_task = await client.wait_for_task(convert_task_id, verbose=True)

            if convert_task.status != TaskStatus.SUCCESS:
                raise RuntimeError(
                    f"Format conversion failed with status: {convert_task.status}"
                )

            # Download converted model
            downloaded = await client.download_task_models(convert_task, str(download_dir))
        else:
            # Download original model
            downloaded = await client.download_task_models(task, str(download_dir))

        # Find the main model file (prefer: model > pbr_model > base_model)
        model_file = None
        for model_type in ["model", "pbr_model", "base_model"]:
            # apiv3 returns one model file; pbr_model aliases the same path
            if model_file is None and downloaded.get(model_type):
                model_file = Path(downloaded[model_type])
                print(f"Downloaded {model_type}: {model_file}")

        # Print any other downloaded files
        for model_type, file_path in downloaded.items():
            if model_type not in ["model", "pbr_model", "base_model"] and file_path:
                print(f"Downloaded {model_type}: {file_path}")

        if model_file:
            # Determine final output path
            if output_path:
                # User specified output path
                final_path = Path(output_path)
                if final_path.suffix.lower() != model_file.suffix.lower():
                    print(
                        f"Warning: the downloaded model is {model_file.suffix.upper()[1:]} "
                        f"but is being saved as {final_path.name}; use a "
                        f"'{model_file.suffix}' extension to match the actual format",
                        file=sys.stderr,
                    )
            else:
                # Generate default name based on mode
                if mode == "text":
                    base_name = "text_to_3d"
                elif mode == "image":
                    base_name = "image_to_3d"
                else:
                    base_name = "multiview_to_3d"

                ext = model_file.suffix
                final_path = download_dir / f"{base_name}{ext}"

                # Avoid overwriting
                counter = 1
                while final_path.exists():
                    final_path = download_dir / f"{base_name}_{counter}{ext}"
                    counter += 1

            # Move/rename to final path
            if model_file != final_path:
                shutil.move(str(model_file), str(final_path))

            print(f"Model saved to: {final_path}")
            return final_path

        raise RuntimeError("No model file was downloaded")


async def main():
    parser = argparse.ArgumentParser(
        description="Generate 3D models using Tripo API"
    )
    parser.add_argument(
        "prompt",
        type=str,
        nargs="?",
        default=None,
        help="Text prompt for text-to-3d generation",
    )
    parser.add_argument(
        "-i", "--image",
        type=str,
        default=None,
        help="Single image path for image-to-3d generation",
    )
    parser.add_argument(
        "--images",
        type=parse_multiview_slot,
        nargs=4,
        default=None,
        metavar=("FRONT", "LEFT", "BACK", "RIGHT"),
        help=(
            "Exactly four multiview slots in order: front (0deg), left (90deg), "
            "back (180deg), right (270deg); use '-' for an omitted non-front view "
            "and provide at least two images. 'left'/'right' are the character's own "
            "sides, NOT the viewer's"
        ),
    )
    parser.add_argument(
        "--negative-prompt",
        type=str,
        default=None,
        help=f"Negative prompt (text-to-3d only, default: '{DEFAULT_NEGATIVE_PROMPT}')",
    )
    parser.add_argument(
        "-m", "--model",
        type=str,
        default="v3.1-20260211",
        choices=SUPPORTED_VERSIONS,
        help="Model version (default: v3.1-20260211)",
    )
    parser.add_argument(
        "--texture-quality",
        type=str,
        default="standard",
        choices=SUPPORTED_TEXTURE_QUALITY,
        help="Texture quality (default: standard; extreme = 8K textures, extra credits)",
    )
    parser.add_argument(
        "--geometry-quality",
        type=str,
        default="standard",
        choices=SUPPORTED_GEOMETRY_QUALITY,
        help="Geometry quality (default: standard; v3.0+ H-series only)",
    )
    parser.add_argument(
        "--face-limit",
        type=int,
        default=None,
        help="Maximum number of faces (P1: 50~20000; P2: 48~50000, quad 48~25000; "
        "smart low-poly: 500~20000, quad 500~10000)",
    )
    parser.add_argument(
        "--quad",
        action="store_true",
        help="Output a quad mesh instead of triangles (forces FBX output; "
        f"supported: {', '.join(QUAD_VERSIONS)})",
    )
    parser.add_argument(
        "--format",
        type=str,
        default=None,
        choices=SUPPORTED_FORMATS,
        dest="output_format",
        help="Output format for conversion (default: keep original GLB, or FBX with --quad)",
    )
    parser.add_argument(
        "--smart-low-poly",
        action="store_true",
        help="Generate low-poly meshes with hand-crafted topology (v3.0+ H-series only)",
    )
    parser.add_argument(
        "--enable-image-autofix",
        action="store_true",
        help="Optimize input image for better generation results (image mode only)",
    )
    parser.add_argument(
        "--no-export-uv",
        action="store_true",
        help="Skip UV unwrapping during generation (faster, smaller model; UV handled during texturing)",
    )
    parser.add_argument(
        "--no-texture",
        action="store_true",
        help="Do not generate texture (also disables PBR)",
    )
    parser.add_argument(
        "--no-pbr",
        action="store_true",
        help="Do not generate PBR material",
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Output file path (default: text_to_3d.glb / image_to_3d.glb / "
        "multiview_to_3d.glb; .fbx with --quad)",
    )

    args = parser.parse_args()

    # Validate input
    if not args.prompt and not args.image and not args.images:
        parser.error("Must provide prompt, --image, or --images")

    if args.negative_prompt and not args.prompt:
        parser.error("--negative-prompt requires a prompt (text-to-3d mode)")

    # Apply default negative prompt only for text-to-3d mode
    negative_prompt = args.negative_prompt
    if args.prompt and negative_prompt is None:
        negative_prompt = DEFAULT_NEGATIVE_PROMPT

    try:
        await generate_3d_model(
            prompt=args.prompt,
            image=args.image,
            images=args.images,
            negative_prompt=negative_prompt,
            model_version=args.model,
            texture_quality=args.texture_quality,
            geometry_quality=args.geometry_quality,
            face_limit=args.face_limit,
            texture=not args.no_texture,
            pbr=not args.no_pbr,
            quad=args.quad,
            smart_low_poly=args.smart_low_poly,
            enable_image_autofix=args.enable_image_autofix,
            export_uv=not args.no_export_uv,
            output_format=args.output_format,
            output_path=args.output,
        )
    except (TripoError, OSError, ValueError, RuntimeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    load_dotenv(dotenv_path=".genix.env", override=True)
    asyncio.run(main())
