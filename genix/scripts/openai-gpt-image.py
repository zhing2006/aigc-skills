"""
OpenAI GPT Image - Text/Image to Image Generation

Supported models:
  - gpt-image-2.6-flare (default): fast iteration. OpenAI reports image
    generation about 50% faster than 2.5, at the same token rates.
  - gpt-image-2.6-sunburst: detailed visual work; keeps details more consistent
    from one edit to the next. Slower than flare.
  - gpt-image-2.5-flare, gpt-image-2.5-sunburst: previous generation, still
    supported.
  - openai/<2.5 or 2.6 model>: prefixed variants for compatible API gateways;
    sent to the API unchanged.
  - google/gemini-nano-banana-2.1, bytedance-seed/seedream-5-5,
    microsoft/mai-image-2.7, microsoft/mai-image-2.7-flash: other vendors'
    image models served by a compatible API gateway (such as LiteLLM) on the
    same images endpoint; sent to the API unchanged. They take the prompt,
    input images, size and n; the OpenAI-only options do not apply to them.
  - gpt-image-2: older generation, still supported.
  - gpt-image-1.5, gpt-image-1, gpt-image-1-mini: deprecated by OpenAI
    (shutdown 2026-12-01 / 2026-10-23 / 2026-12-01, replacement gpt-image-2).
Supported sizes:
  - gpt-image-1.x: 1024x1024, 1536x1024 (landscape), 1024x1536 (portrait), auto
  - gpt-image-2 / 2.5 / 2.6: any WxH where both edges are multiples of 16,
    the long:short ratio is at most 3:1, the long edge is at most 3840, and the
    total pixel count is between 655,360 and 8,294,400. Above 2560x1440 is
    experimental. "auto" (default) lets the routing layer decide.
Supported quality: auto, high, medium, low; xhigh and max on gpt-image-2.5 / 2.6
Max input images: 16 (for image edit)

gpt-image-2.6 only:
  - complexity (low / medium / high, server default high): how much the model
    plans before rendering, independent of quality.
  - output_format=svg: text-to-image only, n=1, static vector XML.
  - output_format=gif: text-to-image only, with frame_count and
    frame_duration_ms. Both SVG and GIF may require preview access.
Markup-guided edits (--markup) work on gpt-image-2.5 and 2.6: a transparent PNG
annotation layer, the same size as the first input image.

Notes:
  - gpt-image-2, 2.5 and 2.6 do not accept input_fidelity (always high).
  - background=transparent / opaque are fully supported on gpt-image-2.5. On
    gpt-image-2, transparent is still a preview (since 2026-08). Transparent
    output requires output_format png or webp.
  - During the gpt-image-2 preview, opaque regions come back with alpha 252-254
    instead of 255 and edges can carry a grey halo. Pass --normalize-alpha to
    clip the near-opaque alpha back to 255.
"""

import argparse
import asyncio
import base64
import io
import os
import sys
from pathlib import Path

import aiofiles
import httpx2
from dotenv import load_dotenv
from openai import AsyncOpenAI, AsyncAzureOpenAI


MODEL_GPT_IMAGE_2 = "gpt-image-2"
MODEL_GPT_IMAGE_2_5_FLARE = "gpt-image-2.5-flare"
MODEL_GPT_IMAGE_2_5_SUNBURST = "gpt-image-2.5-sunburst"
MODEL_OPENAI_GPT_IMAGE_2_5_FLARE = "openai/gpt-image-2.5-flare"
MODEL_OPENAI_GPT_IMAGE_2_5_SUNBURST = "openai/gpt-image-2.5-sunburst"
MODEL_GPT_IMAGE_2_6_FLARE = "gpt-image-2.6-flare"
MODEL_GPT_IMAGE_2_6_SUNBURST = "gpt-image-2.6-sunburst"
MODEL_OPENAI_GPT_IMAGE_2_6_FLARE = "openai/gpt-image-2.6-flare"
MODEL_OPENAI_GPT_IMAGE_2_6_SUNBURST = "openai/gpt-image-2.6-sunburst"
MODEL_GOOGLE_NANO_BANANA_2_1 = "google/gemini-nano-banana-2.1"
MODEL_BYTEDANCE_SEEDREAM_5_5 = "bytedance-seed/seedream-5-5"
MODEL_MICROSOFT_MAI_IMAGE_2_7 = "microsoft/mai-image-2.7"
MODEL_MICROSOFT_MAI_IMAGE_2_7_FLASH = "microsoft/mai-image-2.7-flash"
DEFAULT_MODEL = MODEL_GPT_IMAGE_2_6_FLARE

SUPPORTED_MODELS = [
    MODEL_GPT_IMAGE_2_6_FLARE,
    MODEL_GPT_IMAGE_2_6_SUNBURST,
    MODEL_OPENAI_GPT_IMAGE_2_6_FLARE,
    MODEL_OPENAI_GPT_IMAGE_2_6_SUNBURST,
    MODEL_GPT_IMAGE_2_5_FLARE,
    MODEL_GPT_IMAGE_2_5_SUNBURST,
    MODEL_OPENAI_GPT_IMAGE_2_5_FLARE,
    MODEL_OPENAI_GPT_IMAGE_2_5_SUNBURST,
    MODEL_GPT_IMAGE_2,
    MODEL_GOOGLE_NANO_BANANA_2_1,
    MODEL_BYTEDANCE_SEEDREAM_5_5,
    MODEL_MICROSOFT_MAI_IMAGE_2_7,
    MODEL_MICROSOFT_MAI_IMAGE_2_7_FLASH,
    "gpt-image-1.5",
    "gpt-image-1",
    "gpt-image-1-mini",
]
GPT_IMAGE_2_5_MODELS = {
    MODEL_GPT_IMAGE_2_5_FLARE,
    MODEL_GPT_IMAGE_2_5_SUNBURST,
    MODEL_OPENAI_GPT_IMAGE_2_5_FLARE,
    MODEL_OPENAI_GPT_IMAGE_2_5_SUNBURST,
}
# gpt-image-2.6 exclusives: complexity, SVG and GIF output
GPT_IMAGE_2_6_MODELS = {
    MODEL_GPT_IMAGE_2_6_FLARE,
    MODEL_GPT_IMAGE_2_6_SUNBURST,
    MODEL_OPENAI_GPT_IMAGE_2_6_FLARE,
    MODEL_OPENAI_GPT_IMAGE_2_6_SUNBURST,
}
# Other vendors' models behind a compatible gateway. The gateway maps the
# request onto the vendor's own API, so OpenAI's size rules and its quality and
# background options do not apply; the size string is forwarded as written.
GATEWAY_VENDOR_MODELS = {
    MODEL_GOOGLE_NANO_BANANA_2_1,
    MODEL_BYTEDANCE_SEEDREAM_5_5,
    MODEL_MICROSOFT_MAI_IMAGE_2_7,
    MODEL_MICROSOFT_MAI_IMAGE_2_7_FLASH,
}
# Shared by 2.5 and 2.6: quality xhigh / max and markup-guided edits
FLARE_SUNBURST_MODELS = GPT_IMAGE_2_5_MODELS | GPT_IMAGE_2_6_MODELS
FLARE_SUNBURST_ONLY_QUALITY = {"xhigh", "max"}
# Models that share gpt-image-2's arbitrary WxH size rules
ARBITRARY_SIZE_MODELS = FLARE_SUNBURST_MODELS | {MODEL_GPT_IMAGE_2}
# OpenAI shutdown dates; the replacement for all three is gpt-image-2
DEPRECATED_MODELS = {
    "gpt-image-1": "2026-10-23",
    "gpt-image-1-mini": "2026-12-01",
    "gpt-image-1.5": "2026-12-01",
}
GPT_IMAGE_1_X_SIZES = ["1024x1024", "1536x1024", "1024x1536", "auto"]
SUPPORTED_QUALITY = ["auto", "max", "xhigh", "high", "medium", "low"]
SUPPORTED_COMPLEXITY = ["low", "medium", "high"]
SUPPORTED_FORMATS = ["png", "jpeg", "webp", "gif", "svg"]
# Generation-only formats exclusive to gpt-image-2.6
GPT_IMAGE_2_6_ONLY_FORMATS = ("gif", "svg")
SUPPORTED_BACKGROUNDS = ["auto", "transparent", "opaque"]
MAX_INPUT_IMAGES = 16

# The API requires an SVG author model.
DEFAULT_SVG_MODEL = "gpt-6.1-sol"
SVG_REASONING_EFFORTS = ["none", "minimal", "low", "medium", "high", "xhigh", "max"]

# GIF frame bounds. OpenAI's guide says frame_count 2-64 and frame_duration_ms
# 20-2000; SDK 3.46 says frame_count 2-16 with no duration floor. Only the
# shared lower bounds are enforced here; the API rejects anything else.
GIF_MIN_FRAMES = 2
GIF_MIN_FRAME_DURATION_MS = 1

# Markup annotation layer limits
MARKUP_MAX_PIXELS = 16_777_216
MARKUP_MAX_BYTES = 50 * 1024 * 1024
# EXIF orientations that rotate the image by 90 degrees (swap width and height)
EXIF_ORIENTATION_TAG = 0x0112
EXIF_ROTATED_ORIENTATIONS = {5, 6, 7, 8}

# gpt-image-2 / gpt-image-2.5 size constraints (see module docstring)
GPT_IMAGE_2_EDGE_MULTIPLE = 16
GPT_IMAGE_2_MAX_EDGE = 3840
GPT_IMAGE_2_MAX_RATIO = 3.0
GPT_IMAGE_2_MIN_PIXELS = 655_360
GPT_IMAGE_2_MAX_PIXELS = 8_294_400  # 3840x2160
GPT_IMAGE_2_EXPERIMENTAL_PIXELS = 3_686_400  # above 2560x1440 is experimental

# Alpha at or above this value is treated as "meant to be fully opaque".
ALPHA_OPAQUE_THRESHOLD = 250

# Output formats that carry an alpha channel
ALPHA_FORMATS = ("png", "webp")

JPEG_SUFFIXES = (".jpg", ".jpeg")
SUFFIX_TO_FORMAT = {
    ".png": "png",
    ".jpg": "jpeg",
    ".jpeg": "jpeg",
    ".webp": "webp",
    ".gif": "gif",
    ".svg": "svg",
}


def validate_size(model: str, size: str) -> None:
    """Validate the size parameter against the model's supported set."""
    if size == "auto":
        return

    if model in ARBITRARY_SIZE_MODELS:
        validate_gpt_image_2_size(model, size)
        return

    if model in GATEWAY_VENDOR_MODELS:
        parts = size.split("x")
        if len(parts) != 2 or not all(p.isdigit() and int(p) > 0 for p in parts):
            raise ValueError(
                f"Invalid size for {model}: {size}. Expected 'auto' or 'WIDTHxHEIGHT'."
            )
        return

    if model.startswith("gpt-image-1"):
        if size not in GPT_IMAGE_1_X_SIZES:
            raise ValueError(
                f"Unsupported size for {model}: {size}. Supported: {GPT_IMAGE_1_X_SIZES}"
            )
        return

    raise ValueError(f"Unknown model for size validation: {model}")


def validate_gpt_image_2_size(model: str, size: str) -> None:
    """Validate an explicit WxH size against the gpt-image-2 family's constraints.

    The 2.5 and 2.6 Flare / Sunburst models share these rules with
    gpt-image-2; `model` is only used to label the error messages.
    """
    # No leniency on whitespace: the size string is forwarded to the API verbatim,
    # so anything we accept here has to be something the API accepts too.
    parts = size.lower().split("x")
    if len(parts) != 2 or not all(p.isdigit() for p in parts):
        raise ValueError(
            f"Invalid size for {model}: {size}. Expected 'auto' or 'WIDTHxHEIGHT' "
            f"(e.g. 1536x864)."
        )

    width, height = (int(p) for p in parts)
    if width <= 0 or height <= 0:
        raise ValueError(f"Invalid size for {model}: {size}. Both edges must be positive.")

    if width % GPT_IMAGE_2_EDGE_MULTIPLE or height % GPT_IMAGE_2_EDGE_MULTIPLE:
        raise ValueError(
            f"Invalid size for {model}: {size}. Both edges must be multiples of "
            f"{GPT_IMAGE_2_EDGE_MULTIPLE}."
        )

    long_edge, short_edge = max(width, height), min(width, height)
    if long_edge > GPT_IMAGE_2_MAX_EDGE:
        raise ValueError(
            f"Invalid size for {model}: {size}. The long edge must be at most "
            f"{GPT_IMAGE_2_MAX_EDGE}px."
        )

    if long_edge / short_edge > GPT_IMAGE_2_MAX_RATIO:
        raise ValueError(
            f"Invalid size for {model}: {size}. The aspect ratio must be between "
            f"1:3 and 3:1."
        )

    pixels = width * height
    if pixels < GPT_IMAGE_2_MIN_PIXELS:
        raise ValueError(
            f"Invalid size for {model}: {size} ({pixels:,} pixels). At least "
            f"{GPT_IMAGE_2_MIN_PIXELS:,} pixels are required."
        )
    if pixels > GPT_IMAGE_2_MAX_PIXELS:
        raise ValueError(
            f"Invalid size for {model}: {size} ({pixels:,} pixels). At most "
            f"{GPT_IMAGE_2_MAX_PIXELS:,} pixels are supported."
        )

    if pixels > GPT_IMAGE_2_EXPERIMENTAL_PIXELS:
        print(
            f"Warning: {size} is {pixels:,} pixels, above the "
            f"{GPT_IMAGE_2_EXPERIMENTAL_PIXELS:,} (2560x1440) threshold OpenAI marks as "
            f"experimental. Generation may be slower or fail."
        )


def clip_alpha(image_bytes: bytes, output_format: str) -> bytes:
    """
    Clip near-opaque alpha back to 255.

    During the gpt-image-2 transparency preview, regions that should be fully
    opaque come back with alpha 252-254, which lets the backdrop bleed through
    when the asset is composited. Returns the bytes unchanged when the image has
    no alpha channel or already looks clean.
    """
    from PIL import Image

    with Image.open(io.BytesIO(image_bytes)) as img:
        if img.mode != "RGBA":
            return image_bytes

        alpha = img.getchannel("A")
        _, high = alpha.getextrema()
        if high == 255 or high < ALPHA_OPAQUE_THRESHOLD:
            # Nothing to clip: already fully opaque somewhere, or genuinely
            # semi-transparent throughout (clipping would alter the artwork).
            return image_bytes

        img.putalpha(alpha.point(lambda a: 255 if a >= ALPHA_OPAQUE_THRESHOLD else a))
        buffer = io.BytesIO()
        if output_format == "webp":
            # Pillow's WebP encoder is lossy by default, which would degrade the
            # entire RGB layer for the sake of an alpha-only fix. exact=True also
            # keeps the RGB values hidden under fully transparent pixels.
            img.save(buffer, format="WEBP", lossless=True, exact=True)
        else:
            img.save(buffer, format="PNG")
        print(f"Normalized alpha: clipped max alpha {high} -> 255")
        return buffer.getvalue()


def match_output_format(image_bytes: bytes, output_format: str) -> bytes:
    """
    Re-encode the image when the API returned a different format than requested.

    Gateway-served vendor models choose their own encoding (Seedream answers
    with JPEG), and the file is named after the requested
    format, so a mismatch would leave JPEG data in a .png file.
    """
    from PIL import Image

    with Image.open(io.BytesIO(image_bytes)) as img:
        actual = (img.format or "").lower()
        if actual == output_format:
            return image_bytes

        buffer = io.BytesIO()
        if output_format == "jpeg":
            img.convert("RGB").save(buffer, format="JPEG", quality=95)
        elif output_format == "webp":
            img.save(buffer, format="WEBP", lossless=True)
        else:
            img.save(buffer, format="PNG")
        print(f"Re-encoded {actual or 'unknown'} response as {output_format}")
        return buffer.getvalue()


def validate_markup(markup_path: str, first_image_path: str) -> None:
    """
    Check a markup annotation layer against OpenAI's documented requirements.

    The layer must be a PNG with transparent pixels whose size matches the first
    input image after EXIF orientation; both stay within 16,777,216 pixels and
    the layer file within 50 MB.
    """
    from PIL import Image

    path = Path(markup_path)
    if not path.exists():
        raise FileNotFoundError(f"Markup file not found: {markup_path}")
    if path.stat().st_size > MARKUP_MAX_BYTES:
        raise ValueError(f"Markup file exceeds {MARKUP_MAX_BYTES // (1024 * 1024)} MB: {markup_path}")

    with Image.open(path) as overlay:
        if overlay.format != "PNG":
            raise ValueError(f"Markup must be a PNG annotation layer, got {overlay.format}: {markup_path}")
        overlay_size = overlay.size
        min_alpha, _ = overlay.convert("RGBA").getchannel("A").getextrema()
        if min_alpha == 255:
            raise ValueError(
                f"Markup must have transparent pixels: {markup_path} is fully opaque. "
                f"Draw the annotations on a transparent layer."
            )

    with Image.open(first_image_path) as base:
        width, height = base.size
        if base.getexif().get(EXIF_ORIENTATION_TAG, 1) in EXIF_ROTATED_ORIENTATIONS:
            width, height = height, width

    for label, (w, h) in (("First input image", (width, height)), ("Markup", overlay_size)):
        if w * h > MARKUP_MAX_PIXELS:
            raise ValueError(
                f"{label} is {w}x{h} ({w * h:,} pixels); markup edits allow at most "
                f"{MARKUP_MAX_PIXELS:,} pixels."
            )

    if overlay_size != (width, height):
        raise ValueError(
            f"Markup size {overlay_size[0]}x{overlay_size[1]} must match the first input "
            f"image ({width}x{height} after EXIF orientation)."
        )


async def generate_image(
    prompt: str,
    images: list[str] | None = None,
    model: str = DEFAULT_MODEL,
    size: str = "auto",
    quality: str = "auto",
    output_format: str = "png",
    background: str = "auto",
    n: int = 1,
    output_path: str | None = None,
    normalize_alpha: bool = False,
    complexity: str | None = None,
    frame_count: int | None = None,
    frame_duration_ms: int | None = None,
    markup: str | None = None,
    svg_model: str | None = None,
    svg_reasoning: str | None = None,
) -> list[Path]:
    """
    Generate image(s) using OpenAI GPT Image API.

    Args:
        prompt: Text prompt for image generation (max 32000 characters)
        images: List of local image file paths for editing (max 16)
        model: Model to use (gpt-image-2.6-flare, gpt-image-2.6-sunburst,
               gpt-image-2.5-flare, gpt-image-2.5-sunburst, gpt-image-2,
               gpt-image-1.5, gpt-image-1, gpt-image-1-mini). The 2.5 and 2.6
               models also accept an openai/ prefix, sent unchanged. A gateway
               can also serve google/gemini-nano-banana-2.1,
               bytedance-seed/seedream-5-5, microsoft/mai-image-2.7 and
               microsoft/mai-image-2.7-flash here.
        size: Output size. "auto" (default) omits the param so the model decides.
              For gpt-image-1.x: 1024x1024, 1536x1024, 1024x1536, auto.
              For gpt-image-2 / 2.5 / 2.6: any WxH within the documented
              constraints (both edges multiples of 16, ratio 1:3-3:1, long edge
              <= 3840, 655,360-8,294,400 pixels).
        quality: Image quality (auto, high, medium, low; xhigh and max on
                 gpt-image-2.5 / 2.6 only)
        output_format: Output format (png, jpeg, webp; gif and svg on
                       gpt-image-2.6 text-to-image only)
        background: Background type (auto, transparent, opaque)
        n: Number of images to generate (1-10; SVG requires 1)
        output_path: Output file path (optional)
        normalize_alpha: Clip near-opaque alpha (252-254) back to 255
        complexity: Planning effort before rendering (low, medium, high;
                    gpt-image-2.6 only). None omits it (server default high).
        frame_count: GIF frame count (GIF output only; server default 9)
        frame_duration_ms: GIF delay per frame in ms (GIF output only;
                           server default 200)
        markup: Transparent PNG annotation layer for the first input image
                (edit mode, gpt-image-2.5 / 2.6 only)
        svg_model: Text model that authors the SVG from the reference image
                   (the API requires one; None uses DEFAULT_SVG_MODEL)
        svg_reasoning: Reasoning effort for the SVG author (None uses its default)

    Returns:
        List of paths to generated image files
    """
    if model not in SUPPORTED_MODELS:
        raise ValueError(f"Unsupported model: {model}. Supported: {SUPPORTED_MODELS}")

    if model in DEPRECATED_MODELS:
        print(
            f"Warning: {model} is scheduled for shutdown on {DEPRECATED_MODELS[model]}; "
            f"OpenAI recommends {MODEL_GPT_IMAGE_2} as the replacement."
        )

    # Normalize before validating, since the validated value is what gets sent.
    size = size.strip().lower()
    validate_size(model, size)

    if quality not in SUPPORTED_QUALITY:
        raise ValueError(f"Unsupported quality: {quality}. Supported: {SUPPORTED_QUALITY}")

    if quality in FLARE_SUNBURST_ONLY_QUALITY and model not in FLARE_SUNBURST_MODELS:
        raise ValueError(
            f"Quality '{quality}' is only supported by {sorted(FLARE_SUNBURST_MODELS)}; "
            f"{model} tops out at 'high'."
        )

    if complexity is not None:
        if complexity not in SUPPORTED_COMPLEXITY:
            raise ValueError(
                f"Unsupported complexity: {complexity}. Supported: {SUPPORTED_COMPLEXITY}"
            )
        if model not in GPT_IMAGE_2_6_MODELS:
            raise ValueError(
                f"Complexity is only supported by {sorted(GPT_IMAGE_2_6_MODELS)}, not {model}."
            )

    if output_format not in SUPPORTED_FORMATS:
        raise ValueError(f"Unsupported format: {output_format}. Supported: {SUPPORTED_FORMATS}")

    if output_format in GPT_IMAGE_2_6_ONLY_FORMATS:
        if model not in GPT_IMAGE_2_6_MODELS:
            raise ValueError(
                f"{output_format.upper()} output is only supported by "
                f"{sorted(GPT_IMAGE_2_6_MODELS)}, not {model}."
            )
        if images:
            raise ValueError(
                f"{output_format.upper()} output is only available for text-to-image; "
                f"drop -i/--images."
            )
        if output_format == "svg" and n != 1:
            raise ValueError("SVG output requires -n 1.")

    if output_format == "svg":
        svg_model = svg_model or DEFAULT_SVG_MODEL
        if svg_reasoning is not None and svg_reasoning not in SVG_REASONING_EFFORTS:
            raise ValueError(
                f"Unsupported SVG reasoning effort: {svg_reasoning}. Supported: {SVG_REASONING_EFFORTS}"
            )
    elif svg_model or svg_reasoning:
        raise ValueError("--svg-model and --svg-reasoning require --format svg.")

    if output_format != "gif" and (frame_count is not None or frame_duration_ms is not None):
        raise ValueError("--frame-count and --frame-duration-ms require --format gif.")
    if frame_count is not None and frame_count < GIF_MIN_FRAMES:
        raise ValueError(f"Invalid frame count: {frame_count}. At least {GIF_MIN_FRAMES} frames are required.")
    if frame_duration_ms is not None and frame_duration_ms < GIF_MIN_FRAME_DURATION_MS:
        raise ValueError(f"Invalid frame duration: {frame_duration_ms} ms. Must be positive.")

    if markup:
        if not images:
            raise ValueError("--markup requires edit mode: pass the image to edit with -i.")
        if model not in FLARE_SUNBURST_MODELS:
            raise ValueError(
                f"Markup-guided edits are only supported by {sorted(FLARE_SUNBURST_MODELS)}, "
                f"not {model}."
            )
        if not Path(images[0]).exists():
            raise FileNotFoundError(f"Image file not found: {images[0]}")
        validate_markup(markup, images[0])

    if background not in SUPPORTED_BACKGROUNDS:
        raise ValueError(f"Unsupported background: {background}. Supported: {SUPPORTED_BACKGROUNDS}")

    if model in GATEWAY_VENDOR_MODELS:
        if quality != "auto":
            raise ValueError(f"--quality is an OpenAI option; {model} does not take it.")
        if background != "auto":
            raise ValueError(f"--background is an OpenAI option; {model} does not take it.")

    if images and len(images) > MAX_INPUT_IMAGES:
        raise ValueError(f"Too many input images: {len(images)}. Maximum: {MAX_INPUT_IMAGES}")

    if n < 1 or n > 10:
        raise ValueError(f"Invalid n value: {n}. Must be between 1 and 10")

    # Transparent background requires png or webp
    if background == "transparent" and output_format not in ALPHA_FORMATS:
        raise ValueError(f"Transparent background requires png or webp format, not {output_format}")

    # The output extension is used verbatim, so reconcile it with --format here:
    # a .jpg name would strip the alpha channel in many viewers.
    if output_path:
        out_suffix = Path(output_path).suffix.lower()
        if background == "transparent" and out_suffix in JPEG_SUFFIXES:
            raise ValueError(
                f"Transparent background cannot be saved as {out_suffix}. "
                f"Use a .png or .webp output path."
            )
        expected_format = SUFFIX_TO_FORMAT.get(out_suffix)
        if expected_format and expected_format != output_format:
            print(
                f"Warning: output path ends in {out_suffix} but --format is "
                f"{output_format}; the file will contain {output_format} data."
            )

    if normalize_alpha and output_format not in ALPHA_FORMATS:
        print(f"Warning: --normalize-alpha has no effect with --format {output_format}.")

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable is not set")

    api_base = os.environ.get("OPENAI_API_BASE", "https://api.openai.com/v1")
    if os.environ.get("USE_AZURE_OPENAI", "false").lower() == "true":
        api_version = os.environ.get("AZURE_OPENAI_API_VERSION", "2025-04-01-preview")
        client = AsyncAzureOpenAI(api_key=api_key, api_version=api_version, azure_endpoint=api_base)
        print("Using Azure OpenAI endpoint.")
    else:
        client = AsyncOpenAI(api_key=api_key, base_url=api_base)
        print("Using OpenAI endpoint.")

    # Print info before generation
    print(f"Prompt: {prompt}")
    details = [model, size, quality, output_format]
    if complexity:
        details.append(f"complexity={complexity}")
    if markup:
        details.append("markup")
    if svg_model:
        details.append(f"svg author={svg_model}" + (f"/{svg_reasoning}" if svg_reasoning else ""))
    print(f"Generating {n} image(s) ({', '.join(details)})...")

    output_files: list[Path] = []

    # Build kwargs; omit `size` when auto and the 2.6 options when unset so the
    # server defaults apply (and older models never see them).
    common_kwargs: dict = {"model": model, "prompt": prompt, "n": n}
    if model not in GATEWAY_VENDOR_MODELS:
        common_kwargs["quality"] = quality
        common_kwargs["output_format"] = output_format
        common_kwargs["background"] = background
    if size != "auto":
        common_kwargs["size"] = size
    if complexity:
        common_kwargs["complexity"] = complexity
    if frame_count is not None:
        common_kwargs["frame_count"] = frame_count
    if frame_duration_ms is not None:
        common_kwargs["frame_duration_ms"] = frame_duration_ms
    if output_format == "svg":
        svg_options: dict = {"model": svg_model}
        if svg_reasoning:
            svg_options["reasoning"] = {"effort": svg_reasoning}
        common_kwargs["svg"] = svg_options

    if images:
        # Image edit mode
        image_files = []
        markup_file = None
        try:
            for image_path in images:
                path = Path(image_path)
                if not path.exists():
                    raise FileNotFoundError(f"Image file not found: {image_path}")
                image_files.append(open(path, "rb"))
            edit_kwargs = dict(common_kwargs)
            if markup:
                markup_file = open(markup, "rb")
                edit_kwargs["markup"] = markup_file

            response = await client.images.edit(
                image=image_files if len(image_files) > 1 else image_files[0],
                **edit_kwargs,
            )
        finally:
            for f in image_files:
                f.close()
            if markup_file is not None:
                markup_file.close()
    else:
        # Text to image mode
        response = await client.images.generate(**common_kwargs)

    # Billing is per token and OpenAI's cost calculator does not cover the
    # Flare / Sunburst models, so surface the actual consumption.
    usage = getattr(response, "usage", None)
    if usage is not None:
        print(
            f"Tokens: input={getattr(usage, 'input_tokens', '?')}, "
            f"output={getattr(usage, 'output_tokens', '?')}"
        )
    # SVG output is authored by a separate model, billed at its own rates.
    svg_usage = getattr(response, "svg_usage", None)
    if svg_usage is not None:
        print(
            f"SVG author tokens ({getattr(svg_usage, 'model', '?')}): "
            f"input={getattr(svg_usage, 'input_tokens', '?')}, "
            f"output={getattr(svg_usage, 'output_tokens', '?')}, "
            f"reasoning={getattr(svg_usage, 'reasoning_tokens', '?')}"
        )

    # Save generated images. The API may return either b64_json or url depending
    # on endpoint/model (Azure's gpt-image-2 routing sometimes returns url).
    http_client: "httpx2.AsyncClient | None" = None
    try:
        for i, image_data in enumerate(response.data):
            if output_path:
                if n > 1:
                    base_path = Path(output_path)
                    file_path = base_path.parent / f"{base_path.stem}_{i+1}{base_path.suffix}"
                else:
                    file_path = Path(output_path)
            else:
                suffix = f"_{i+1}" if n > 1 else ""
                file_path = Path(f"generated_image{suffix}.{output_format}")

            if getattr(image_data, "b64_json", None):
                image_bytes = base64.b64decode(image_data.b64_json)
            elif getattr(image_data, "url", None):
                if http_client is None:
                    http_client = httpx2.AsyncClient(timeout=120)
                resp = await http_client.get(image_data.url)
                resp.raise_for_status()
                image_bytes = resp.content
            else:
                raise ValueError(f"Image response item {i} has neither b64_json nor url")

            if model in GATEWAY_VENDOR_MODELS:
                image_bytes = await asyncio.to_thread(match_output_format, image_bytes, output_format)

            if normalize_alpha and output_format in ALPHA_FORMATS:
                image_bytes = await asyncio.to_thread(clip_alpha, image_bytes, output_format)

            async with aiofiles.open(file_path, "wb") as f:
                await f.write(image_bytes)

            output_files.append(file_path)
            print(f"Image saved to: {file_path}")
    finally:
        if http_client is not None:
            await http_client.aclose()

    return output_files


async def main():
    parser = argparse.ArgumentParser(
        description="Generate images using OpenAI GPT Image API"
    )
    parser.add_argument(
        "prompt",
        type=str,
        help="Text prompt for image generation (max 32000 characters)",
    )
    parser.add_argument(
        "-i", "--images",
        type=str,
        nargs="*",
        help=f"Input image file paths for editing (max {MAX_INPUT_IMAGES})",
    )
    parser.add_argument(
        "-m", "--model",
        type=str,
        default=DEFAULT_MODEL,
        choices=SUPPORTED_MODELS,
        help=(
            f"Model to use (default: {DEFAULT_MODEL}). Flare is the fast model, "
            f"Sunburst the most capable one for precise edits; 2.6 is the current "
            f"generation, 2.5 the previous one. The 2.5 and 2.6 models accept an "
            f"openai/ prefix for compatible API gateways (sent unchanged); "
            f"google/gemini-nano-banana-2.1, bytedance-seed/seedream-5-5, "
            f"microsoft/mai-image-2.7 and microsoft/mai-image-2.7-flash are other "
            f"vendors' models served by such a gateway; "
            f"gpt-image-1.x are deprecated by OpenAI"
        ),
    )
    parser.add_argument(
        "-s", "--size",
        type=str,
        default="auto",
        help=(
            "Output size (default: auto - omit to let model decide). "
            "gpt-image-1.x accepts: 1024x1024, 1536x1024, 1024x1536, auto. "
            "gpt-image-2, 2.5 and 2.6 accept any WIDTHxHEIGHT with both edges "
            "multiples of 16, ratio 1:3-3:1, long edge <= 3840, and "
            "655,360-8,294,400 total pixels."
        ),
    )
    parser.add_argument(
        "-q", "--quality",
        type=str,
        default="auto",
        choices=SUPPORTED_QUALITY,
        help=(
            "Image quality (default: auto). xhigh and max are only accepted by the "
            "2.5 and 2.6 Flare / Sunburst models; other models top out at high"
        ),
    )
    parser.add_argument(
        "--complexity",
        type=str,
        default=None,
        choices=SUPPORTED_COMPLEXITY,
        help=(
            "How much the model plans before rendering, independent of quality "
            "(gpt-image-2.6 only; omitted by default, server default high). "
            "low suits focused edits, high dense text and complex layouts"
        ),
    )
    parser.add_argument(
        "-f", "--format",
        type=str,
        default="png",
        choices=SUPPORTED_FORMATS,
        dest="output_format",
        help=(
            "Output format (default: png). gif and svg are gpt-image-2.6 "
            "text-to-image only; svg requires -n 1"
        ),
    )
    parser.add_argument(
        "--frame-count",
        type=int,
        default=None,
        help="GIF frame count (--format gif only; server default 9)",
    )
    parser.add_argument(
        "--frame-duration-ms",
        type=int,
        default=None,
        help="GIF delay per frame in milliseconds (--format gif only; server default 200)",
    )
    parser.add_argument(
        "--svg-model",
        type=str,
        default=None,
        help=(
            "Text model that writes the SVG from the reference image, billed at its "
            f"own token rates (--format svg only; default: {DEFAULT_SVG_MODEL})"
        ),
    )
    parser.add_argument(
        "--svg-reasoning",
        type=str,
        default=None,
        choices=SVG_REASONING_EFFORTS,
        help="Reasoning effort for the SVG author (default: the author model's default)",
    )
    parser.add_argument(
        "--markup",
        type=str,
        default=None,
        help=(
            "Transparent PNG annotation layer marking where to edit the first -i "
            "image; same size as that image (gpt-image-2.5 / 2.6 edit mode only)"
        ),
    )
    parser.add_argument(
        "-b", "--background",
        type=str,
        default="auto",
        choices=SUPPORTED_BACKGROUNDS,
        help="Background type (default: auto). transparent requires png or webp",
    )
    parser.add_argument(
        "--normalize-alpha",
        action="store_true",
        help=(
            "Clip near-opaque alpha (252-254) back to 255, working around a known "
            "gpt-image-2 transparency preview defect. Only affects png and webp"
        ),
    )
    parser.add_argument(
        "-n", "--number",
        type=int,
        default=1,
        help="Number of images to generate (1-10, default: 1)",
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Output file path (default: generated_image.png)",
    )

    args = parser.parse_args()

    try:
        await generate_image(
            prompt=args.prompt,
            images=args.images,
            model=args.model,
            size=args.size,
            quality=args.quality,
            output_format=args.output_format,
            background=args.background,
            n=args.number,
            output_path=args.output,
            normalize_alpha=args.normalize_alpha,
            complexity=args.complexity,
            frame_count=args.frame_count,
            frame_duration_ms=args.frame_duration_ms,
            markup=args.markup,
            svg_model=args.svg_model,
            svg_reasoning=args.svg_reasoning,
        )
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    load_dotenv(dotenv_path=".genix.env", override=True)
    asyncio.run(main())
