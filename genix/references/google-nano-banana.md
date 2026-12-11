# Google Nano Banana Image Generation

Text-to-Image, Image-to-Image, transparent RGBA cutout/layering, hard-mask editing, direct upscaling (up to 8K), editable layered SVG, and promptable dense visual perception (depth, normals, segmentation) using Google's Nano Banana models (`google-genai>=3.8.0`).

## Usage

```bash
{python} {skill_dir}/scripts/google-nano-banana.py "prompt" [options]
```

## Arguments

| Argument | Required | Description |
| -------- | -------- | ----------- |
| `prompt` | Yes (optional for `--task upscale`) | Text prompt for generation, editing, or visual perception |

## Options

| Option | Default | Description |
| ------ | ------- | ----------- |
| `-i`, `--images` | None | Input image file paths (max 14 including `--mask`) |
| `--mask` | None | Binary PNG mask for hard-mask editing (**Nano Banana 3 only**; marks first `-i` image as `BASE_IMAGE` and mask as `MASK`) |
| `-m`, `--model` | `gemini-nano-banana-3` | Model ID |
| `-a`, `--aspect-ratio` | `1:1` (text-to-image only) | Output aspect ratio; omit on edits to preserve input ratio, and cannot combine with custom `WIDTHxHEIGHT` or `--task upscale` |
| `-r`, `--resolution` | `1K` (`2K` for `upscale`) | Preset (`512`, `1K`, `2K`, `4K`, `8K`) or custom `WIDTHxHEIGHT` e.g. `1536x768` (`512`, `8K`, `WIDTHxHEIGHT` are **Nano Banana 3 only**) |
| `-b`, `--background` | None | Background mode: `auto`, `opaque`, `transparent` (**Nano Banana 3 only**; native RGBA PNG) |
| `-t`, `--task` | None | Specialized task: `upscale` (2K/4K/8K) or `svg_layering` (**Nano Banana 3 only**) |
| `--thinking-level` | None (model default: `medium`) | Reasoning effort: `minimal`, `medium`, `high` (**Nano Banana 3 only**; `high` recommended for layer decomposition, depth, normals, segmentation) |
| `--person-generation` | None | Policy: `allow_all`, `allow_adult`, `allow_none` |
| `--output-mime-type` | `image/png` (Vertex AI only) | `image/png`, `image/jpeg`, `image/webp` (ignored in Gemini Developer API and `svg_layering`) |
| `--compression-quality` | None | JPEG quality `1-100` (Vertex AI + `image/jpeg` only) |
| `-s`, `--search` | false | Enable Google Image Search grounding (Nano Banana 3 / 2.1 / 2) |
| `-o`, `--output` | `generated_image.png` (`.svg` for `svg_layering`) | Output path; multi-layer responses save as `<stem>_1.png`, `<stem>_2.png`, ...; `svg_layering` saves `.svg` plus raster preview |

## Supported Models

| Model | Code Name | Notes |
| ----- | --------- | ----- |
| `gemini-nano-banana-3` | Nano Banana 3 | **Default** (GA). Native RGBA transparency, hard-mask editing, raster layer decomposition, `upscale` up to 8K, `svg_layering`, custom `WIDTHxHEIGHT`, `--thinking-level`, promptable depth/normals/segmentation. Requires Vertex AI `location="global"` (auto-applied by script) |
| `gemini-nano-banana-2.1` | Nano Banana 2.1 | Previous generation fast model |
| `gemini-3.1-flash-image` | Nano Banana 2 | GA fast model (`gemini-3.1-flash-image-preview` kept as alias) |
| `gemini-3-pro-image` | Nano Banana Pro | Pro model (`gemini-3-pro-image-preview` kept as alias); no extended aspect ratios or Image Search |

## Supported Aspect Ratios & Resolutions

- **Base aspect ratios (all models)**: `1:1`, `2:3`, `3:2`, `3:4`, `4:3`, `4:5`, `5:4`, `9:16`, `16:9`, `21:9`
- **Extended aspect ratios (Nano Banana 3 / 2.1 / 2)**: `4:1`, `1:4`, `8:1`, `1:8`
- **Preset resolutions**: `512` (NB3), `1K`, `2K`, `4K`, `8K` (NB3)
- **Custom dimensions (NB3 only)**: `<width>x<height>` (e.g., `1536x768`); mutually exclusive with `-a/--aspect-ratio`

## Nano Banana 3 Specialized Workflows

### Native Transparent Background (`-b transparent`)
Use `-b transparent` to generate or isolate assets with a true 32-bit RGBA alpha channel (PNG).

### Binary Hard-Mask Editing (`--mask`)
Pass an **opaque** base image with `-i base.png` and a matching-size binary PNG mask with `--mask mask.png` (white = editable region, black = preserved pixels; transparent pixels in the base image are rejected by the API). The script validates dimensions/opacity and tags the base image as `BASE_IMAGE` and the mask as `MASK` via `Part.image_metadata`.

### Direct Upscaling (`-t upscale`)
Upsample an existing image to `2K`, `4K`, or `8K` without changing its composition. Do not pass `-a/--aspect-ratio`; `prompt` is optional.

### Editable Layered SVG (`-t svg_layering`)
Returns a self-contained editable `image/svg+xml` (with live `<text>` and `<g>` groups) alongside a flattened PNG preview. Both files are saved automatically.

### Promptable Dense Visual Perception & Raster Layer Decomposition
In `google-genai`, **depth maps, 3D surface normals, instance segmentation, and raster layer decomposition are prompt-driven** (not separate SDK enum values). Pass the single input image via `-i`, omit `-a` to preserve pixel alignment, and set `--thinking-level high`:

- **Camera-space 3D surface normals**: Request a 1:1 pixel-aligned camera-space normal map (`+x right, +y up, +z toward viewer`, camera-facing light blue `(128, 128, 255)`).
- **Metric depth map**: Request a 1:1 pixel-aligned grayscale depth map (nearer brighter, farther darker, no baked lighting/textures).
- **Instance / object segmentation**: Request a pixel-aligned flat-color segmentation mask or isolated object cutout with `-b transparent`.
- **Raster layer decomposition**: Request separating an image into 3–6 full-canvas RGBA PNG layers with occluded backgrounds inpainted; the script saves each returned layer as `<stem>_1.png`, `<stem>_2.png`, etc.

## Prompt Best Practices

1. **Use Natural Language**: Write full sentences as if briefing an artist, not keyword lists.
2. **Be Specific**: Specify materiality, camera lens, composition, and exact text/hex colors when needed.
3. **Preserve Alignment on Perception / Layer Tasks**: State explicitly `aligned 1:1 pixel-for-pixel with the input image, preserving exact framing and silhouette` and use `--thinking-level high`.
4. **Reference Consistency**: Pass 1–5 reference images via `-i` and specify what must stay identical.

## Examples

### Text-to-Image with Custom Dimensions

```bash
{python} {skill_dir}/scripts/google-nano-banana.py "A sleek matte black wireless earbuds case on white marble, soft diffused studio lighting, minimal product shot." -r 1536x768 -o earbuds.png
```

### Native Transparent Cutout

```bash
{python} {skill_dir}/scripts/google-nano-banana.py "A cel-shaded anime potion bottle with glowing blue liquid, clean line art, studio flat lighting." -b transparent -r 2K -o potion.png
```

### Hard-Mask Editing

```bash
{python} {skill_dir}/scripts/google-nano-banana.py "Replace the masked area with a small ceramic pot of fresh basil, matching the room lighting." -i kitchen.png --mask kitchen_mask.png -r 2K -o kitchen_edited.png
```

### Direct 4K / 8K Upscale

```bash
{python} {skill_dir}/scripts/google-nano-banana.py -i artwork.png -t upscale -r 4K -o artwork_4k.png
```

### Editable Layered SVG

```bash
{python} {skill_dir}/scripts/google-nano-banana.py "A minimalist geometric mountain badge logo with the text 'ALPINE' below it in bold sans-serif." -t svg_layering -a 1:1 -r 2K -o badge.svg
```

### Dense Perception (Normal / Depth Map)

```bash
{python} {skill_dir}/scripts/google-nano-banana.py "Generate a camera-space 3D surface normal map aligned 1:1 with every pixel of this image (+x right, +y up, +z toward viewer; camera-facing is light blue 128,128,255), with no baked shadows or albedo texture." -i scene.png --thinking-level high -r 2K -o scene_normal.png
```

```bash
{python} {skill_dir}/scripts/google-nano-banana.py "Output a 1:1 pixel-aligned grayscale depth map of this image where nearer surfaces are brighter and farther surfaces are darker." -i scene.png --thinking-level high -r 2K -o scene_depth.png
```

### Raster Layer Decomposition

```bash
{python} {skill_dir}/scripts/google-nano-banana.py "Decompose this illustration into separate full-canvas transparent RGBA layers (background, midground, foreground character), inpainting occluded regions behind foreground elements." -i scene.png -b transparent --thinking-level high -r 2K -o layer.png
```

### Image Search Grounding

```bash
{python} {skill_dir}/scripts/google-nano-banana.py "The Sydney Opera House at golden hour with dramatic clouds, wide-angle architectural photography." -s -a 16:9 -r 2K -o sydney_opera.png
```

## Environment Variables

Configure in `.genix.env`:
- **Gemini Developer API**: `GOOGLE_CLOUD_API_KEY` (`USE_VERTEX_AI=false`)
- **Vertex AI**: `USE_VERTEX_AI=true`, `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION=global` (script automatically uses `global` for `gemini-nano-banana-3`)
