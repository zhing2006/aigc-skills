"""
Google Nano Banana Image Generation - Text/Image to Image Generation & Editing

Supported models:
  - gemini-nano-banana-3 (Nano Banana 3, default, GA)
  - gemini-nano-banana-2.1 (Nano Banana 2.1)
  - gemini-3.1-flash-image (Nano Banana 2, GA)
  - gemini-3.1-flash-image-preview (Nano Banana 2, legacy preview alias)
  - gemini-3-pro-image (Nano Banana Pro, GA)
  - gemini-3-pro-image-preview (Nano Banana Pro, legacy preview alias)

Supported aspect ratios:
  1:1, 2:3, 3:2, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9,
  4:1, 1:4, 8:1, 1:8 (Nano Banana 3 / 2.1 / 2)

Supported resolutions:
  Preset tiers: 512 (NB3), 1K, 2K, 4K, 8K (NB3)
  Custom pixels: <width>x<height> e.g. 1536x768 (NB3 only; cannot combine with --aspect-ratio)

Nano Banana 3 features (requires google-genai>=3.8.0):
  - Native transparent backgrounds (--background auto|opaque|transparent)
  - Specialized tasks (--task upscale|svg_layering)
  - Binary PNG hard-mask editing (--mask mask.png with -i base.png)
  - Reasoning depth control (--thinking-level minimal|medium|high)
  - Multi-output saving for raster layer decomposition (3-6 RGBA PNGs) and SVG + preview PNG
  - Promptable dense visual perception (depth maps, surface normals, instance segmentation)
"""

import argparse
import asyncio
import io
import mimetypes
import os
import re
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image


SUPPORTED_MODELS = [
    "gemini-nano-banana-3",            # Nano Banana 3 (default, GA)
    "gemini-nano-banana-2.1",          # Nano Banana 2.1
    "gemini-3.1-flash-image",          # Nano Banana 2 (GA)
    "gemini-3.1-flash-image-preview",  # Nano Banana 2 (legacy preview alias)
    "gemini-3-pro-image",              # Nano Banana Pro (GA)
    "gemini-3-pro-image-preview",      # Nano Banana Pro (legacy preview alias)
]
NB3_MODELS = ("gemini-nano-banana-3",)
BASE_ASPECT_RATIOS = [
    "1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4",
    "9:16", "16:9", "21:9",
]
EXTENDED_ASPECT_RATIOS = ["4:1", "1:4", "8:1", "1:8"]
SUPPORTED_ASPECT_RATIOS = BASE_ASPECT_RATIOS + EXTENDED_ASPECT_RATIOS
EXTENDED_AR_MODELS = (
    "gemini-nano-banana-3",
    "gemini-nano-banana-2.1",
    "gemini-3.1-flash-image",
    "gemini-3.1-flash-image-preview",
)
SEARCH_SUPPORTED_MODELS = EXTENDED_AR_MODELS

PRESET_RESOLUTIONS = ("512", "1K", "2K", "4K", "8K")
NB3_ONLY_RESOLUTIONS = ("512", "8K")
UPSCALE_RESOLUTIONS = ("2K", "4K", "8K")
CUSTOM_SIZE_RE = re.compile(r"^[1-9]\d*x[1-9]\d*$", re.IGNORECASE)

BACKGROUND_MODES = {
    "auto": types.Background.AUTO,
    "opaque": types.Background.OPAQUE,
    "transparent": types.Background.TRANSPARENT,
}
TASK_MODES = {
    "upscale": types.ImageTask.UPSCALE,
    "svg_layering": types.ImageTask.SVG_LAYERING,
}
THINKING_LEVELS = {
    "minimal": types.ThinkingLevel.MINIMAL,
    "medium": types.ThinkingLevel.MEDIUM,
    "high": types.ThinkingLevel.HIGH,
}
PERSON_GENERATION_MODES = {
    "allow_all": "ALLOW_ALL",
    "allow_adult": "ALLOW_ADULT",
    "allow_none": "ALLOW_NONE",
}
OUTPUT_MIME_TYPES = ("image/png", "image/jpeg", "image/webp")
MIME_TO_EXT = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/webp": ".webp",
    "image/svg+xml": ".svg",
}

MAX_INPUT_IMAGES = 14
DEFAULT_MODEL = "gemini-nano-banana-3"


def _normalize_resolution(resolution: str) -> tuple[str, bool]:
    """Normalize resolution string and return (normalized_value, is_custom_dimensions)."""
    raw = resolution.strip()
    if CUSTOM_SIZE_RE.match(raw):
        return raw.lower(), True
    upper = raw.upper()
    if upper in PRESET_RESOLUTIONS:
        return upper, False
    raise ValueError(
        f"Unsupported resolution: {resolution}. "
        f"Use one of {list(PRESET_RESOLUTIONS)} or custom <width>x<height> (e.g. 1536x768)."
    )


def _guess_image_mime(path: Path) -> str:
    mime, _ = mimetypes.guess_type(path.name)
    if mime and mime.startswith("image/"):
        return mime
    with Image.open(path) as img:
        fmt = (img.format or "PNG").upper()
    return {
        "PNG": "image/png",
        "JPEG": "image/jpeg",
        "JPG": "image/jpeg",
        "WEBP": "image/webp",
    }.get(fmt, "image/png")


def _build_image_part(
    path: Path,
    reference_type: types.ImageReferenceType | None = None,
) -> types.Part:
    data = path.read_bytes()
    mime_type = _guess_image_mime(path)
    metadata = (
        types.ImageMetadata(reference_type=reference_type)
        if reference_type is not None
        else None
    )
    return types.Part(
        inline_data=types.Blob(data=data, mime_type=mime_type),
        image_metadata=metadata,
    )


def _save_raster_bytes(data: bytes, mime_type: str, target: Path) -> str:
    """Save raster bytes to target, re-encoding only if extension mismatches MIME."""
    target.parent.mkdir(parents=True, exist_ok=True)
    expected_ext = MIME_TO_EXT.get(mime_type, ".png")
    target_ext = target.suffix.lower()

    with Image.open(io.BytesIO(data)) as pil_img:
        info = f"{pil_img.size[0]}x{pil_img.size[1]}, {pil_img.mode}"
        if not target_ext or target_ext == expected_ext or (
            target_ext in (".jpg", ".jpeg") and expected_ext == ".jpg"
        ):
            target.write_bytes(data)
        else:
            save_img = pil_img
            if target_ext in (".jpg", ".jpeg") and save_img.mode in ("RGBA", "LA", "P"):
                save_img = save_img.convert("RGB")
            save_img.save(target)
    return info


def _indexed_path(base: Path, index: int, ext: str | None = None) -> Path:
    suffix = ext if ext is not None else (base.suffix or ".png")
    return base.with_name(f"{base.stem}_{index}{suffix}")


async def generate_image(
    prompt: str = "",
    images: list[str] | None = None,
    mask: str | None = None,
    model_id: str = DEFAULT_MODEL,
    aspect_ratio: str | None = None,
    resolution: str | None = None,
    background: str | None = None,
    task: str | None = None,
    thinking_level: str | None = None,
    person_generation: str | None = None,
    output_mime_type: str | None = None,
    compression_quality: int | None = None,
    search: bool = False,
    output_path: str | None = None,
) -> list[Path]:
    if model_id not in SUPPORTED_MODELS:
        raise ValueError(f"Unsupported model: {model_id}. Supported: {SUPPORTED_MODELS}")

    is_nb3 = model_id in NB3_MODELS

    if task is not None:
        task = task.lower()
        if task not in TASK_MODES:
            raise ValueError(f"Unsupported task: {task}. Supported: {list(TASK_MODES)}")
        if not is_nb3:
            raise ValueError(f"--task is only supported with Nano Banana 3 ({NB3_MODELS[0]})")

    if not prompt.strip() and task != "upscale":
        raise ValueError("Prompt is required unless --task upscale is specified.")

    if background is not None:
        background = background.lower()
        if background not in BACKGROUND_MODES:
            raise ValueError(
                f"Unsupported background: {background}. Supported: {list(BACKGROUND_MODES)}"
            )
        if not is_nb3:
            raise ValueError(f"--background is only supported with Nano Banana 3 ({NB3_MODELS[0]})")

    if thinking_level is not None:
        thinking_level = thinking_level.lower()
        if thinking_level not in THINKING_LEVELS:
            raise ValueError(
                f"Unsupported thinking level: {thinking_level}. Supported: {list(THINKING_LEVELS)}"
            )
        if not is_nb3:
            raise ValueError(
                f"--thinking-level is only supported with Nano Banana 3 ({NB3_MODELS[0]})"
            )

    if person_generation is not None:
        person_generation = person_generation.lower()
        if person_generation not in PERSON_GENERATION_MODES:
            raise ValueError(
                f"Unsupported person-generation: {person_generation}. "
                f"Supported: {list(PERSON_GENERATION_MODES)}"
            )

    if output_mime_type is not None:
        output_mime_type = output_mime_type.lower()
        if output_mime_type not in OUTPUT_MIME_TYPES:
            raise ValueError(
                f"Unsupported output-mime-type: {output_mime_type}. "
                f"Supported: {list(OUTPUT_MIME_TYPES)}"
            )

    if compression_quality is not None:
        if not (1 <= compression_quality <= 100):
            raise ValueError("--compression-quality must be between 1 and 100.")
        if output_mime_type != "image/jpeg":
            raise ValueError("--compression-quality is only supported with --output-mime-type image/jpeg.")

    if mask is not None:
        if not is_nb3:
            raise ValueError(f"--mask is only supported with Nano Banana 3 ({NB3_MODELS[0]})")
        if not images:
            raise ValueError("--mask requires at least one base image via -i/--images.")

    total_input_images = (len(images) if images else 0) + (1 if mask else 0)
    if total_input_images > MAX_INPUT_IMAGES:
        raise ValueError(
            f"Too many input images (including mask): {total_input_images}. Maximum: {MAX_INPUT_IMAGES}"
        )

    if task == "upscale":
        if not images:
            raise ValueError("--task upscale requires at least one input image via -i/--images.")
        if aspect_ratio is not None:
            raise ValueError("--aspect-ratio is not supported with --task upscale.")

    # Resolve resolution default & validate
    if resolution is None:
        resolution = "2K" if task == "upscale" else "1K"
    norm_res, is_custom_size = _normalize_resolution(resolution)

    if is_custom_size:
        if not is_nb3:
            raise ValueError(
                f"Custom pixel dimensions ({norm_res}) are only supported with Nano Banana 3 ({NB3_MODELS[0]})"
            )
        if aspect_ratio is not None:
            raise ValueError("Cannot specify --aspect-ratio when using custom pixel dimensions.")
    elif norm_res in NB3_ONLY_RESOLUTIONS and not is_nb3:
        raise ValueError(
            f"Resolution '{norm_res}' is only supported with Nano Banana 3 ({NB3_MODELS[0]})"
        )

    if task == "upscale" and not is_custom_size and norm_res not in UPSCALE_RESOLUTIONS:
        raise ValueError(
            f"--task upscale requires resolution in {list(UPSCALE_RESOLUTIONS)} (got {norm_res})."
        )

    # Validate aspect ratio
    if aspect_ratio is not None:
        if aspect_ratio not in SUPPORTED_ASPECT_RATIOS:
            raise ValueError(
                f"Unsupported aspect ratio: {aspect_ratio}. Supported: {SUPPORTED_ASPECT_RATIOS}"
            )
        if aspect_ratio in EXTENDED_ASPECT_RATIOS and model_id not in EXTENDED_AR_MODELS:
            raise ValueError(
                f"Aspect ratio {aspect_ratio} is not supported on {model_id}. "
                f"Use Nano Banana 3 or Nano Banana 2."
            )
    elif not is_custom_size and task != "upscale" and not images:
        # Preserve default 1:1 for pure text-to-image; keep input ratio for image editing/perception.
        aspect_ratio = "1:1"

    if search and model_id not in SEARCH_SUPPORTED_MODELS:
        raise ValueError(
            f"Image Search grounding is not supported on {model_id}. "
            f"Use Nano Banana 3 or Nano Banana 2."
        )

    use_vertex_ai = os.environ.get("USE_VERTEX_AI", "false").lower() == "true"
    if use_vertex_ai:
        project = os.environ.get("GOOGLE_CLOUD_PROJECT")
        if not project:
            raise ValueError("GOOGLE_CLOUD_PROJECT environment variable is not set")
        location = os.environ.get("GOOGLE_CLOUD_LOCATION", "global")
        if is_nb3 and location != "global":
            print(
                f"Note: {model_id} requires Vertex AI location 'global' "
                f"(overriding '{location}')."
            )
            location = "global"

        client = genai.Client(vertexai=True, project=project, location=location)
    else:
        api_key = os.environ.get("GOOGLE_CLOUD_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_CLOUD_API_KEY environment variable is not set")

        client = genai.Client(api_key=api_key)

    # Build contents with prompt and optional images/mask
    contents: list = []
    if prompt.strip():
        contents.append(prompt)

    if images:
        for idx, image_path in enumerate(images):
            path = Path(image_path)
            if not path.exists():
                raise FileNotFoundError(f"Image file not found: {image_path}")
            if mask is not None and idx == 0:
                contents.append(_build_image_part(path, types.ImageReferenceType.BASE_IMAGE))
            else:
                contents.append(_build_image_part(path))

    if mask is not None:
        mask_path = Path(mask)
        if not mask_path.exists():
            raise FileNotFoundError(f"Mask file not found: {mask}")
        if _guess_image_mime(mask_path) != "image/png":
            raise ValueError(f"Mask must be a PNG file (got {mask_path.name}).")
        base_path = Path(images[0])
        with Image.open(base_path) as base_img, Image.open(mask_path) as mask_img:
            if base_img.size != mask_img.size:
                raise ValueError(
                    f"Mask dimensions ({mask_img.size[0]}x{mask_img.size[1]}) must match "
                    f"base image dimensions ({base_img.size[0]}x{base_img.size[1]})."
                )
            if "A" in base_img.getbands():
                min_alpha, _ = base_img.getchannel("A").getextrema()
                if min_alpha < 255:
                    raise ValueError(
                        "Binary mask editing requires an opaque base image (found transparent pixels in "
                        f"{base_path.name}). Flatten onto an opaque background first."
                    )
        contents.append(_build_image_part(mask_path, types.ImageReferenceType.MASK))

    # Build ImageConfig
    image_config_kwargs: dict = {
        "image_size": norm_res,
    }
    if aspect_ratio is not None:
        image_config_kwargs["aspect_ratio"] = aspect_ratio
    if background is not None:
        image_config_kwargs["background"] = BACKGROUND_MODES[background]
    if task is not None:
        image_config_kwargs["task"] = TASK_MODES[task]
    if person_generation is not None:
        image_config_kwargs["person_generation"] = PERSON_GENERATION_MODES[person_generation]

    # output_mime_type / output_compression_quality are Vertex AI only, and must not
    # override svg_layering's image/svg+xml output.
    if use_vertex_ai and task != "svg_layering":
        image_config_kwargs["output_mime_type"] = output_mime_type or "image/png"
        if compression_quality is not None:
            image_config_kwargs["output_compression_quality"] = compression_quality

    config_kwargs: dict = {
        "response_modalities": ["TEXT", "IMAGE"],
        "image_config": types.ImageConfig(**image_config_kwargs),
    }

    if thinking_level is not None:
        config_kwargs["thinking_config"] = types.ThinkingConfig(
            thinking_level=THINKING_LEVELS[thinking_level]
        )

    if search:
        config_kwargs["tools"] = [
            types.Tool(
                google_search=types.GoogleSearch(
                    search_types=types.SearchTypes(image_search=types.ImageSearch())
                )
            )
        ]

    config = types.GenerateContentConfig(**config_kwargs)

    # Summary log before generation
    if prompt.strip():
        print(f"Prompt: {prompt}")
    summary_parts = [f"model: {model_id}", f"size: {norm_res}"]
    if aspect_ratio:
        summary_parts.append(f"ar: {aspect_ratio}")
    if background:
        summary_parts.append(f"bg: {background}")
    if task:
        summary_parts.append(f"task: {task}")
    if mask:
        summary_parts.append(f"mask: {mask}")
    if thinking_level:
        summary_parts.append(f"thinking: {thinking_level}")
    if search:
        summary_parts.append("image search grounding")
    print(f"Generating ({', '.join(summary_parts)})...")

    default_name = "generated_image.svg" if task == "svg_layering" else "generated_image.png"
    output_file = Path(output_path) if output_path else Path(default_name)

    # Use non-streaming API to avoid aiohttp "Chunk too big" error
    # when receiving large inline image data
    response = await client.aio.models.generate_content(
        model=model_id,
        contents=contents,
        config=config,
    )

    svg_blobs: list[bytes] = []
    raster_blobs: list[tuple[bytes, str]] = []

    if response.parts:
        for part in response.parts:
            if getattr(part, "thought", False):
                continue
            if part.text is not None:
                print(part.text)
            elif part.inline_data is not None and part.inline_data.data:
                mime = (part.inline_data.mime_type or "image/png").lower()
                if mime == "image/svg+xml":
                    svg_blobs.append(part.inline_data.data)
                else:
                    raster_blobs.append((part.inline_data.data, mime))

    saved_files: list[Path] = []

    # Save SVG outputs (e.g. --task svg_layering)
    if svg_blobs:
        svg_base = (
            output_file
            if output_file.suffix.lower() == ".svg"
            else output_file.with_suffix(".svg")
        )
        svg_base.parent.mkdir(parents=True, exist_ok=True)
        for idx, data in enumerate(svg_blobs, start=1):
            target = svg_base if len(svg_blobs) == 1 else _indexed_path(svg_base, idx, ".svg")
            target.write_bytes(data)
            saved_files.append(target)
            print(f"SVG saved to: {target} ({len(data)} bytes)")

        # Save accompanying raster preview(s) alongside SVG
        for idx, (data, mime) in enumerate(raster_blobs, start=1):
            ext = MIME_TO_EXT.get(mime, ".png")
            if output_file.suffix.lower() != ".svg" and len(raster_blobs) == 1:
                target = output_file
            elif len(raster_blobs) == 1:
                target = output_file.with_name(f"{output_file.stem}_preview{ext}")
            else:
                target = output_file.with_name(f"{output_file.stem}_preview_{idx}{ext}")
            info = _save_raster_bytes(data, mime, target)
            saved_files.append(target)
            print(f"Preview image saved to: {target} ({info})")
    elif raster_blobs:
        if len(raster_blobs) == 1:
            data, mime = raster_blobs[0]
            info = _save_raster_bytes(data, mime, output_file)
            saved_files.append(output_file)
            print(f"Image saved to: {output_file} ({info})")
        else:
            # Multi-image output (e.g. raster layer decomposition returning 3-6 RGBA PNGs)
            for idx, (data, mime) in enumerate(raster_blobs, start=1):
                ext = output_file.suffix or MIME_TO_EXT.get(mime, ".png")
                target = _indexed_path(output_file, idx, ext)
                info = _save_raster_bytes(data, mime, target)
                saved_files.append(target)
                print(f"Layer/Image {idx} saved to: {target} ({info})")
    else:
        raise RuntimeError("No image or SVG data returned in model response.")

    return saved_files


async def main():
    parser = argparse.ArgumentParser(
        description="Generate and edit images using Google Nano Banana (Gemini Image)"
    )
    parser.add_argument(
        "prompt",
        type=str,
        nargs="?",
        default="",
        help="Text prompt for image generation/editing (optional for --task upscale)",
    )
    parser.add_argument(
        "-i", "--images",
        type=str,
        nargs="*",
        help=f"Input image file paths (max {MAX_INPUT_IMAGES} including --mask)",
    )
    parser.add_argument(
        "--mask",
        type=str,
        default=None,
        help="Binary PNG mask path for hard-mask editing (Nano Banana 3 only; requires -i)",
    )
    parser.add_argument(
        "-m", "--model",
        type=str,
        default=DEFAULT_MODEL,
        choices=SUPPORTED_MODELS,
        help=f"Model to use (default: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "-a", "--aspect-ratio",
        type=str,
        default=None,
        choices=SUPPORTED_ASPECT_RATIOS,
        help="Aspect ratio (default: 1:1 for text-to-image; omit to preserve input ratio or use custom WxH)",
    )
    parser.add_argument(
        "-r", "--resolution",
        type=str,
        default=None,
        help="Output resolution: 512 (NB3), 1K, 2K, 4K, 8K (NB3), or custom WIDTHxHEIGHT e.g. 1536x768 (NB3)",
    )
    parser.add_argument(
        "-b", "--background",
        type=str,
        default=None,
        choices=list(BACKGROUND_MODES),
        help="Background transparency mode: auto, opaque, transparent (Nano Banana 3 only)",
    )
    parser.add_argument(
        "-t", "--task",
        type=str,
        default=None,
        choices=list(TASK_MODES),
        help="Specialized image task: upscale or svg_layering (Nano Banana 3 only)",
    )
    parser.add_argument(
        "--thinking-level",
        type=str,
        default=None,
        choices=list(THINKING_LEVELS),
        help="Reasoning effort: minimal, medium, high (Nano Banana 3 only; high recommended for layers/depth/normals)",
    )
    parser.add_argument(
        "--person-generation",
        type=str,
        default=None,
        choices=list(PERSON_GENERATION_MODES),
        help="Person generation policy: allow_all, allow_adult, allow_none",
    )
    parser.add_argument(
        "--output-mime-type",
        type=str,
        default=None,
        choices=list(OUTPUT_MIME_TYPES),
        help="Output MIME type on Vertex AI (default: image/png; ignored in Gemini Developer API and svg_layering)",
    )
    parser.add_argument(
        "--compression-quality",
        type=int,
        default=None,
        help="JPEG compression quality 1-100 (Vertex AI + --output-mime-type image/jpeg only)",
    )
    parser.add_argument(
        "-s", "--search",
        action="store_true",
        help="Enable Google Image Search grounding (Nano Banana 3 / 2)",
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Output file path (default: generated_image.png, or .svg for --task svg_layering)",
    )

    args = parser.parse_args()

    try:
        await generate_image(
            prompt=args.prompt,
            images=args.images,
            mask=args.mask,
            model_id=args.model,
            aspect_ratio=args.aspect_ratio,
            resolution=args.resolution,
            background=args.background,
            task=args.task,
            thinking_level=args.thinking_level,
            person_generation=args.person_generation,
            output_mime_type=args.output_mime_type,
            compression_quality=args.compression_quality,
            search=args.search,
            output_path=args.output,
        )
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    load_dotenv(dotenv_path=".genix.env", override=True)
    asyncio.run(main())
