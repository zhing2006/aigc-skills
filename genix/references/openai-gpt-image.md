# OpenAI GPT Image

Text-to-Image and Image-to-Image generation using OpenAI's GPT Image models.

## Contents

- [Usage](#usage)
- [Supported Models](#supported-models)
- [GPT Image 2.6 Features](#gpt-image-26-features)
- [Model-Specific Notes](#model-specific-notes)
- [Prompt Best Practices](#prompt-best-practices)
- [Examples](#examples)
- [Environment Variables](#environment-variables)

## Usage

```bash
{python} {skill_dir}/scripts/openai-gpt-image.py "prompt" [options]
```

## Arguments

| Argument | Required | Description |
| -------- | -------- | ----------- |
| `prompt` | Yes | Text prompt for image generation (max 32000 characters) |

## Options

| Option | Default | Description |
| ------ | ------- | ----------- |
| `-i`, `--images` | None | Input image file paths for editing (max 16) |
| `-m`, `--model` | `gpt-image-2.6-flare` | Model to use |
| `-s`, `--size` | `auto` | Output size (`auto` omits the param so the model decides) |
| `-q`, `--quality` | `auto` | Image quality (`xhigh` / `max` only on gpt-image-2.5 / 2.6) |
| `--complexity` | omitted (server default `high`) | Planning before rendering: `low` / `medium` / `high` (gpt-image-2.6 only) |
| `-f`, `--format` | `png` | Output format (`gif` / `svg` only on gpt-image-2.6 text-to-image) |
| `--frame-count` | omitted (server default `9`) | GIF frame count (`-f gif` only) |
| `--frame-duration-ms` | omitted (server default `200`) | GIF delay per frame in ms (`-f gif` only) |
| `--svg-model` | `gpt-6.1-sol` | Text model that writes the SVG (`-f svg` only) |
| `--svg-reasoning` | author model's default | SVG author reasoning: `none` / `minimal` / `low` / `medium` / `high` / `xhigh` / `max` (`-f svg` only) |
| `--markup` | None | Transparent PNG annotation layer marking where to edit the first `-i` image (gpt-image-2.5 / 2.6) |
| `-b`, `--background` | `auto` | Background type (`transparent` requires png or webp) |
| `--normalize-alpha` | off | Clip near-opaque alpha (252-254) back to 255 (png/webp only) |
| `-n`, `--number` | `1` | Number of images to generate (1-10; `-f svg` requires 1) |
| `-o`, `--output` | `generated_image.png` | Output file path |

## Supported Models

| Model | Positioning | Notes |
| ----- | ----------- | ----- |
| `gpt-image-2.6-flare` | **Default.** Fast iteration | OpenAI reports image generation about 50% faster than 2.5, from about 6 seconds per image, at the same token rates. Adds `complexity`, SVG and GIF output |
| `gpt-image-2.6-sunburst` | Detailed visual work and precise edits | Keeps details more consistent from one edit to the next at `medium` / `high` quality. Same new features as 2.6 Flare; slower than Flare |
| `gpt-image-2.5-flare` | Previous generation, fast | Still supported, with dated snapshots (`-2026-09-08`) and Batch API access, which 2.6 does not have yet |
| `gpt-image-2.5-sunburst` | Previous generation, most capable | Still supported. Supports `xhigh` / `max` and markup like 2.6, but not `complexity`, SVG or GIF |
| `gpt-image-2` | Previous generation | Still supported, not deprecated. Text rendering, multilingual, neutral color fidelity, custom sizes up to 4K. Transparent background is preview-only here |
| `gpt-image-1.5` | Deprecated | Shutdown 2026-12-01; OpenAI's replacement is `gpt-image-2`. Last model with configurable `input_fidelity` |
| `gpt-image-1` | Deprecated | Shutdown 2026-10-23; replacement `gpt-image-2` |
| `gpt-image-1-mini` | Deprecated | Shutdown 2026-12-01; replacement `gpt-image-2` |

Both 2.6 models were released on 2026-11-04 and have no dated snapshot yet; both 2.5 models were released on 2026-09-08 (snapshot suffix `-2026-09-08`). The script accepts the aliases only, which track OpenAI's latest snapshot. It prints a warning when a deprecated model is used.

For compatible API gateways that require a provider prefix, the script also accepts `openai/gpt-image-2.6-flare`, `openai/gpt-image-2.6-sunburst`, `openai/gpt-image-2.5-flare` and `openai/gpt-image-2.5-sunburst`. These variants use the same validation as their unprefixed counterparts, including `xhigh` / `max` and the 2.6-only options. The full model name is sent to the API unchanged; configure `OPENAI_API_BASE` and `OPENAI_API_KEY` for a gateway that supports it.

A gateway such as LiteLLM can also serve other vendors' image models on the same images endpoint. The script accepts four of them, sent to the API unchanged:

| Model | Vendor | Notes |
| ----- | ------ | ----- |
| `google/gemini-nano-banana-2.1` | Google | Returns PNG |
| `bytedance-seed/seedream-5-5` | ByteDance | Returns JPEG by URL; the script re-encodes it to the requested `-f` format |
| `microsoft/mai-image-2.7` | Microsoft | Not yet run through this script |
| `microsoft/mai-image-2.7-flash` | Microsoft | Faster variant; not yet run through this script |

These four take the prompt, `-s`, `-n`, `-f` and `-o` only. Whatever encoding a model returns, the saved file is in the `-f` format. `-s` is `auto` or a `WIDTHxHEIGHT` forwarded as written, without OpenAI's size rules. `-q` and `-b` must stay at `auto`, and `--complexity`, `--markup`, GIF and SVG are rejected, as on every model outside the 2.5 / 2.6 family. Text-to-image is verified through a LiteLLM gateway for the Google and ByteDance models only; the Microsoft models and editing with `-i` on any of the four have not been tried. Use them as fallbacks when a GPT Image model is unavailable or refuses a prompt.

**Note**: If the user does not specify a model, use `gpt-image-2.6-flare` as default.

### Choosing between Flare and Sunburst

- **Flare** when speed matters: drafts, social and creator content, many variations (`-n`), thumbnails, high-volume runs.
- **Sunburst** when the result has to be right: production campaign creative, polished product imagery, precise multi-turn edits, complex multi-reference composites, fine print detail.
- **2.6 or 2.5**: prefer 2.6 — same price, faster, and the only generation with `complexity`, SVG and GIF. Fall back to 2.5 when a pinned dated snapshot or the Batch API is required, or when a 2.5 workflow already meets the bar and its output must not change.
- **Migrating a `gpt-image-2` workflow**: if the current output already meets the bar, try Flare first and confirm that quality holds while latency drops. If `gpt-image-2` falls short on a complex use case, try Sunburst first; once it passes, run Flare with the same prompt and inputs and only switch if quality stays acceptable.
- The same `quality` label does not mean the same image quality or response time across models. Compare with the quality held constant, then tune.

## Supported Sizes

### gpt-image-1.x

- `1024x1024` - Square (default)
- `1536x1024` - Landscape
- `1024x1536` - Portrait
- `auto` - Let the model decide

### gpt-image-2, 2.5 and 2.6

`gpt-image-2` and the 2.5 / 2.6 Flare and Sunburst models share the same rules. Accepts `auto` (default) or any custom `WIDTHxHEIGHT` that satisfies all of:

| Constraint | Value |
| ---------- | ----- |
| Edge multiple | Both width and height divisible by `16` |
| Aspect ratio | Between `1:3` and `3:1` (inclusive) |
| Long edge | At most `3840px` |
| Total pixels | Between `655,360` and `8,294,400` |

Common choices: `1024x1024` (square), `1536x1024` / `2048x1152` (landscape), `1024x1536` (portrait), `2048x2048`, `3840x2160` (4K).

Anything above `3,686,400` pixels (the 2560x1440 threshold) is marked experimental by OpenAI — the script prints a warning but still submits the request. Generation is slower and more likely to fail at those sizes.

The script omits `size` from the API call when it's `auto`, so the default just works. With `auto`, bias the aspect ratio via the prompt (e.g. `"portrait composition"`, `"wide landscape"`).

## Supported Quality

- `auto` - Automatically select best quality (default)
- `max` - Highest tier (gpt-image-2.5 / 2.6 only; slowest, most tokens)
- `xhigh` - One tier above high (gpt-image-2.5 / 2.6 only)
- `high` - High quality
- `medium` - Medium quality
- `low` - Low quality

`xhigh` and `max` exist only on the 2.5 and 2.6 Flare / Sunburst models (including their `openai/` variants); the script rejects them on every other model.

**Note**: If the user does not specify quality, use `auto` as default.

### Tuning order

1. Pick the model first (see above), then tune quality. When comparing models, hold `quality` constant.
2. If the output falls short, step up one tier at a time. Once it passes, try a lower tier to see whether latency can be recovered.
3. Reserve `xhigh` / `max` for a specific unmet requirement (fine print, dense infographics, packaging text) that still fits the latency budget. A higher tier is not guaranteed to improve every prompt.
4. Billing is per output token and higher tiers use more tokens per image. Token rates for 2.5 and 2.6 match `gpt-image-2`, but OpenAI's `gpt-image-2` cost calculator does not estimate their consumption. The script prints `Tokens: input=..., output=...` after each call — relay it when cost matters.
5. On 2.6, `complexity` is a separate knob from `quality`; see [Complexity](#complexity).

## Supported Formats

- `png` - PNG format (default, supports transparency)
- `jpeg` - JPEG format
- `webp` - WebP format (supports transparency)
- `gif` - Animated GIF (gpt-image-2.6 text-to-image only; see [Animated GIF](#animated-gif))
- `svg` - Static vector SVG (gpt-image-2.6 text-to-image only; see [SVG](#svg))

## Supported Backgrounds

- `auto` - Model decides (default)
- `transparent` - Transparent background (requires png or webp)
- `opaque` - Solid background

`gpt-image-2.5-flare` and `gpt-image-2.5-sunburst` support `opaque` and `transparent` as a regular feature, on both text-to-image and image edit. The 2.6 models return transparent output too (verified on 2.6 Flare in this skill). On `gpt-image-2`, transparent output is still a preview (since 2026-08-20). `gpt-image-1.5` and `gpt-image-1` support it too but are scheduled for shutdown. The alpha channel is built into generation rather than cut out afterwards, so it holds up better on glass, smoke, and fine strands of hair than a background-removal tool would.

### Prompting for transparency

**Do not mention the background in the prompt.** The `background` parameter handles it; describing a backdrop ("on a white surface", "studio background") fights the parameter and the model may paint one anyway. Describe only the subject, then add framing cues like `"sticker die-cut style"` or `"isolated product shot"` if you want tight cropping.

### Known preview defects (gpt-image-2)

Two issues are widely reported during the `gpt-image-2` preview (community-reported, not officially acknowledged — OpenAI may fix them at any time):

1. **Opaque regions are not fully opaque.** Alpha in solid areas comes back as 252-254 (usually 253) instead of 255, so a very dark or very light backdrop bleeds through when the asset is composited. `--normalize-alpha` fixes this by clipping alpha ≥ 250 up to 255. It is a no-op when the image already contains a 255 pixel or is semi-transparent throughout, so it never flattens intentional soft edges.
2. **Grey halo at the edges.** The RGB layer under the cutout carries a grey border slightly wider than the alpha mask. This is *not* fixed by `--normalize-alpha`. If it shows up, either re-run with a prompt that puts a deliberate outline on the subject, or erode the alpha mask by 1-2px in an image editor.

**Workflow requirement for `gpt-image-2`**: before running the script with `-m gpt-image-2 -b transparent`, tell the user about both defects and ask whether to add `--normalize-alpha`. Do not enable it silently.

**gpt-image-2.6**: the near-opaque defect has been observed on 2.6 Flare in this skill (a solid sticker came back with max alpha 254). Add `--normalize-alpha` to transparent runs on 2.6 up front; it is a no-op when the output already contains a 255 pixel or is translucent by design, so it is safe to leave on. Still check the delivered file as below, and watch for the grey edge halo, which the flag does not fix.

**gpt-image-2.5**: OpenAI lists transparent output as a regular (non-preview) feature on both 2.5 models and early adopters report cleaner cutouts, but whether the two preview defects above are gone has not yet been confirmed in this skill. Do not add `--normalize-alpha` up front. Run the alpha check below on the first transparent result. The defect is present only when the subject should contain solid areas *and* the max alpha lands in 250-254: then clip the existing file in place (see below) instead of regenerating, tell the user the defect persists on 2.5, and add `--normalize-alpha` to further transparent runs in the same session. A max alpha below 250 is not the defect — the artwork is deliberately translucent.

### Checking the alpha channel

Whatever the model, check the delivered file rather than trusting the parameter:

- Confirm the file really has an alpha channel (`RGBA`) instead of a painted white or checkerboard backdrop.
- Inspect hair, glass, shadows, and object edges — those are where a cutout fails first.
- Read the alpha range: `{python} -c "from PIL import Image; im=Image.open('out.png'); print(im.mode, im.getchannel('A').getextrema())"`. For a subject with solid areas, expect `RGBA (0, 255)`.
- Interpret the max alpha together with what the subject is:
  - `255` — clean, nothing to do.
  - `250`-`254` on a subject that should be solid (a mug, a mascot, a logo) — the near-opaque defect. Fix the file you already have; do not regenerate, which costs tokens and changes the picture:
    `{python} -c "from PIL import Image; p='out.png'; im=Image.open(p).convert('RGBA'); im.putalpha(im.getchannel('A').point(lambda v: 255 if v >= 250 else v)); im.save(p, **({'lossless': True, 'exact': True} if p.lower().endswith('.webp') else {}))"`
    This is the same clip that `--normalize-alpha` applies at generation time.
  - Below `250`, or a subject that is translucent by design (smoke, glass, a veil, a ghost) — not a defect. `--normalize-alpha` would leave such a file untouched anyway; keep it as is.
- Keep PNG lossless; do not recompress a transparent PNG through a lossy step.

### Transparency in edit mode

Passing an RGBA image to `-i` and asking the model to preserve the see-through areas does not work — edit output is a hard cutout, and the input's alpha is not carried over. Generate transparent assets from scratch instead of editing an existing transparent PNG.

### Output path must carry alpha

The output extension is used verbatim, so `-b transparent -o sticker.jpg` is rejected. Use a `.png` or `.webp` path. A mismatch between `--format` and the output extension (e.g. `-f webp -o out.png`) only prints a warning — the bytes written match `--format`, not the filename.

## GPT Image 2.6 Features

### Complexity

`--complexity` sets how much the model plans before rendering. It is separate from `--quality`, which controls rendering, and has no separate fee. Only the 2.6 models accept it; the script rejects it on every other model.

| Level | Use for |
| ----- | ------- |
| `low` | Focused edits: swapping a background, changing a sign, a single label |
| `medium` | Scenes with several elements or constraints |
| `high` | Server default when omitted. Dense text, complex layouts, relationships between many objects |

Higher complexity adds latency and can introduce unwanted changes, so compare results for the task. Leave it omitted unless there is a reason: for a quick edit, try `low`; if a dense layout falls apart, the default `high` is already in effect and the next knob is `quality`.

### Markup-Guided Edits

`--markup PATH` passes an annotation layer that shows *where* a change goes; the prompt says *what* changes. Works on the 2.5 and 2.6 Flare / Sunburst models, in edit mode only.

- The layer is a PNG with transparent pixels, the same width and height as the **first** `-i` image (after EXIF orientation). Additional `-i` images are references.
- Limits: at most 16,777,216 pixels for the first image and for the layer; the layer file at most 50 MB. The script checks all of this before the request.
- Draw bold outlines, arrows or fills in a saturated color (red works well). The marks themselves are not painted into the result.
- Refer to the marks in the prompt: `"Add a small yellow sun inside the circled area. Keep everything else unchanged."`
- If the user describes a region instead of supplying a layer, build one with Pillow:
  `{python} -c "from PIL import Image, ImageDraw; w,h=Image.open('photo.png').size; o=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(o).rectangle((x0,y0,x1,y1), outline=(255,0,0,255), width=10); o.save('markup.png')"`
  replacing `x0,y0,x1,y1` with the region's pixel box.
- With `-s auto`, the edited image may come back larger than the input (a 1024x640 input returned 1586x992 in testing). Pass the input size with `-s` when the output must match it and the size meets the constraints above.

### Animated GIF

`-f gif` returns an animated GIF. 2.6 text-to-image only; GIF edits are not supported.

- `--frame-count`: server default 9. OpenAI's guide documents 2-64 frames and SDK 3.46 documents 2-16, so stay within 2-16 unless the account is known to accept more. The script only enforces the minimum of 2.
- `--frame-duration-ms`: server default 200, rounded to 10 ms. Stay within 20-2000 ms.
- Frame count, frame size and `-n` share one pixel budget per request. If the API rejects the request, lower `--frame-count`, the size or `-n`.
- Cost scales with the frame count: 3 frames at `-q low` and `1024x640` used about 1,600 output tokens, against about 450 for one still.
- GIF does not support transparent background or `--normalize-alpha`.
- Describe the motion over time in the prompt (`"a red ball bouncing once on a grey floor"`); keep it short and loopable.
- GIF output may require preview access for the model. If the API refuses it on access grounds, tell the user instead of retrying.

### SVG

`-f svg` returns a static vector SVG. 2.6 text-to-image only, with `-n 1`. SVG edits are not supported, and an SVG is not a valid `-i` input.

- The API first renders a reference image with the image model, then a text model (the SVG author) writes the SVG from it. `--quality` and `--complexity` apply to the reference image.
- The API requires an author model; the script sends `--svg-model gpt-6.1-sol` unless another is given. `--svg-reasoning` sets the author's reasoning effort; omit it to use the author model's default.
- Billing: the image model's rate for the reference image plus the author model's own rate for its tokens. The script prints both, e.g. `SVG author tokens (gpt-6.1-sol): input=2253, output=775, reasoning=0`.
- The output has editable paths, shapes and colors — no scripts, external resources or embedded rasters. Best for icons, logos and flat illustrations; photographic prompts do not translate well.
- `-b transparent` and `--normalize-alpha` do not apply; leave the background out of the prompt if it should be empty.

## Model-Specific Notes

| Aspect | gpt-image-2.6-flare | gpt-image-2.6-sunburst | gpt-image-2.5-flare / sunburst | gpt-image-2 | gpt-image-1.5 |
| ------ | ------------------- | ---------------------- | ------------------------------ | ----------- | ------------- |
| Default in this skill | Yes | No | No | No | No |
| Status | Current | Current | Previous, still supported | Current | Deprecated, shutdown 2026-12-01 |
| Recommended `--size` | `auto`, or any `WxH` meeting the constraints | Same as flare | Same | Same | `1024x1024` or pick from fixed set |
| Max resolution | `3840x2160` (above 2560x1440 experimental) | Same | Same | Same | 1536 long edge |
| Quality tiers | `auto`, `low`, `medium`, `high`, `xhigh`, `max` | Same | Same | Up to `high` | Up to `high` |
| `--complexity` | Yes | Yes | No | No | No |
| GIF / SVG output | Yes | Yes | No | No | No |
| `--markup` | Yes | Yes | Yes | No | No |
| Latency | Fastest (about 50% faster than 2.5) | Slower than 2.6 Flare | 2.5 Flare about half of gpt-image-2 | Baseline | — |
| `background=transparent` | Supported; near-opaque defect observed | Supported | Supported (png/webp) | Preview (png/webp) | Supported |
| `input_fidelity` | Not accepted (always high) | Same | Same | Same | Configurable |
| Snapshots / Batch | Alias only, no Batch | Same | Dated snapshot, Batch | Dated snapshot | — |
| Strengths | Speed, iteration, GIF / SVG | Edit consistency, fine detail | Pinned, stable output | Text rendering, multilingual, neutral colors | Mature, stable transparency |

## Prompt Best Practices

### Prompt Structure

Use layered structure for best results:

```txt
Scene: [environment/background]
Subject: [main focus with specific details]
Details: [materials, textures, colors]
Constraints: [what to preserve, what to change]
```

Or use this formula:

```txt
A [medium] of [subject] in [environment], [specific visual characteristics]. [Lighting description]. [Composition/camera]. [Style reference].
```

Any readable format works — a short sentence, a descriptive paragraph, a JSON-like block, an instruction list, or tags. There is no special syntax; pick whatever is easiest to maintain and iterate on.

### Key Principles

1. **Be Specific, Not Generic**: Concrete details beat buzzwords
   - ❌ `"A beautiful landscape, 8K ultra-HD, masterpiece"`
   - ✅ `"A misty mountain valley at dawn with golden light filtering through pine trees, reflecting off a still lake. Wide-angle landscape photography."`

2. **Use Layered Structure**: Organize as Scene → Subject → Details → Constraints
   - Use line breaks or labels to reduce confusion
   - Limit to 3-5 key elements per prompt

3. **Prioritize Lighting**: Be specific about light direction and quality
   - ✅ `"Rim lighting from behind creating a golden halo effect"`
   - ❌ `"Good lighting"`

4. **Use Camera/Composition Terms**: These guide realism better than quality buzzwords
   - `"Shot with 35mm lens, shallow depth of field"`
   - `"Bird's eye view", "eye-level perspective", "close-up macro shot"`
   - Camera specs are cues for how the image should look, not a guarantee. When you need realism, say `"photorealistic"` explicitly and name materials, colors, and the medium.

5. **Iterate Instead of Overloading**: Generate base image, then refine
   - `"Make the lighting warmer, keep the subject unchanged"`
   - `"Preserve the car's geometry, change only the texture"`

6. **Describe People and Actions**: Say how a person is framed and what they are doing
   - Framing: `"full body visible, feet included"`, `"tight head-and-shoulders portrait"`
   - Gaze and interaction: `"looking straight into the camera"`, `"holding the mug with both hands"`

### Avoiding Grainy, Dirty and Cluttered Output

GPT Image models, 2.5 included, tend to return images that look grainy and dirty (speckles, grime, muddy shadows) or cluttered (every corner filled with small detail competing for attention). Most of it comes from the prompt: when asked for detail, texture or cinematic drama, the model fills every pixel. A higher quality tier does not fix this; change the wording first.

1. **Drop the words that invite texture.** `film grain`, `grainy`, `gritty`, `analog`, `weathered`, `worn`, `scuffed`, `grime`, `dust`, `smoke`, `haze`, `particles`, `ultra-detailed`, `hyper-detailed`, `micro details`, `intricate textures`, `realistic texture`, `8K`, `masterpiece`. The worst combination is cinematic + ultra-detailed + film grain. A still from a cinematic trailer is fine as a style; just do not pile texture words on top of it.
2. **Cut the element count, not the subject's identity.** Keep the scene to the subject plus a few large background shapes, and name what must not appear (`"no birds, no flags, no statues, no other people"`): the model fills empty space on its own. While trimming, keep the props that make the subject recognizable listed explicitly, or they disappear along with the clutter.
3. **Tell the model where the detail goes.** Add this sentence verbatim: `"The main subject should have refined and precise details. Keep the background clean, simple, low-noise, and secondary."` Then name the few places that get fine detail and describe everything else as large smooth surfaces. Render the background as `"large, simple, softly out-of-focus shapes"`.
4. **Describe a clean finish in positive terms.** `"smooth, clean surfaces; fabric folds shaped by large soft gradients; crisp, clean edges; low texture density; clean color grading, smooth tonal transitions"`. For shadows, `"deep, clean shadows"` or `"deep but never muddy"`.
5. **Close with a short blacklist.** `"No grain, no speckles, no dirty texture, no dust or particles, no smoke, no haze, no harsh glow, no oversharpening."` On 2.5, negative wording alone has little effect; it backs up steps 1-4 but cannot replace them.
6. **Fix the prompt and regenerate.** When the grain comes from the wording, editing the dirty image keeps its defects, and chains of edits drift and can add new artifacts (a fine scale-like grid has been reported on 2.5). Correct the prompt and generate again from scratch.

### Text Rendering Tips

- Put the exact wording in quotes: `"the sign reads 'Fresh and clean'"`; use CAPS if it should be uppercase
- Specify placement, size, and typography: `"Centered at the bottom, white bold sans-serif on black, high contrast"`
- Spell tricky names character-by-character: `"O-P-E-N-A-I"`
- Say `"render the text exactly once"` and `"no extra text"` to avoid duplicates and stray captions
- Test simple phrases before complex layouts, and check the spelling in the output before delivering it

### Edits: Separate the Change from the Constraints

- Name the single change and freeze everything else: `"Change only the label text to 'Summer Blend'. Keep the bottle geometry, lighting, layout, colors, and background unchanged."`
- List what must survive explicitly: identity, geometry, layout, lighting, labels, pose, skin tone
- One change per call. For several changes, feed the previous output back in with `-i` and make the next change
- Restate the invariants on every iteration — repeated edits can drift even when each step looked fine
- Faces and products: `"Do not change her face, facial features, skin tone, body shape, pose, or identity in any way"`
- If a region must stay pixel-identical, composite the approved edit back into the original in an image editor instead of relying on the prompt alone

### Lighting Tips

| Mood | Lighting Description |
| ---- | -------------------- |
| Warm | "Golden hour sunlight", "warm ambient glow" |
| Cool | "Blue hour twilight", "cool overcast light" |
| Dramatic | "Rim lighting from behind", "harsh directional spotlight", "chiaroscuro" |
| Soft | "Diffused overcast light", "soft box lighting eliminating harsh shadows" |
| Studio | "Three-point lighting setup", "professional studio strobes" |

### Style Modifiers

| Category | Examples |
| -------- | -------- |
| Photography | "Professional studio photography", "35mm film", "macro shot", "85mm portrait lens" |
| Digital Art | "Concept art", "matte painting", "3D render", "digital illustration" |
| Traditional | "Oil painting", "watercolor wash", "charcoal sketch", "ink drawing" |
| Commercial | "E-commerce product shot", "editorial photography", "advertising campaign" |
| Stylized | "Anime style", "Pixar aesthetic", "comic book art", "vintage poster" |

### Reference Images (Image-to-Image)

- Provide up to 16 reference images; the first one is the primary image
- Assign each image a role by number and purpose: `"Image 1 is the subject. Image 2 defines the art style. Image 3 supplies the jacket. Image 4 is the background."`
- Describe what elements to use from each image
- Be explicit about what to preserve vs modify
- Use action words: "edit", "add", "transform" (not "combine" or "merge")

### Result Checklist

Before delivering, check the output against the request:

- Is required text accurate and legible? Are diagram labels and relationships correct?
- Do identities, product shapes, labels, and reference details remain intact?
- Did the edit change only what was requested?
- If transparency was required, does the file carry a real alpha channel rather than a painted background?

## Examples

> All examples below use the default `gpt-image-2.6-flare` unless `-m` is given. Sizes must be 16-multiples within the ratio and pixel limits documented above; omit `-s` to let the model choose.

### Fast Draft, Then Final

Iterate on composition at `low`, then re-run the approved prompt at `high`:

```bash
{python} {skill_dir}/scripts/openai-gpt-image.py "A cozy reading nook by a rain-streaked window, oversized armchair, stacked books, a steaming mug on the sill. Warm lamp light, soft focus, editorial interior photography." -q low -o nook_draft.png
{python} {skill_dir}/scripts/openai-gpt-image.py "A cozy reading nook by a rain-streaked window, oversized armchair, stacked books, a steaming mug on the sill. Warm lamp light, soft focus, editorial interior photography." -q high -o nook_final.png
```

### Provider-Prefixed Variants

When `OPENAI_API_BASE` points to a compatible gateway supporting these model names:

```bash
{python} {skill_dir}/scripts/openai-gpt-image.py "A cozy reading nook, warm lamp light, editorial interior photography." -m openai/gpt-image-2.6-flare -o nook.png
{python} {skill_dir}/scripts/openai-gpt-image.py "Change only the label text to 'Summer Blend'. Keep everything else unchanged." -m openai/gpt-image-2.6-sunburst -i product.png -q max -o product_relabel.png
```

Other vendors' models on the same gateway:

```bash
{python} {skill_dir}/scripts/openai-gpt-image.py "A cozy reading nook, warm lamp light, editorial interior photography." -m google/gemini-nano-banana-2.1 -o nook.png
{python} {skill_dir}/scripts/openai-gpt-image.py "A cozy reading nook, warm lamp light, editorial interior photography." -m bytedance-seed/seedream-5-5 -s 2048x2048 -o nook.png
{python} {skill_dir}/scripts/openai-gpt-image.py "A cozy reading nook, warm lamp light, editorial interior photography." -m microsoft/mai-image-2.7 -o nook.png
```

### Precision Edit with Sunburst

A focused, single-change edit — `--complexity low` keeps the model from replanning the rest of the image:

```bash
{python} {skill_dir}/scripts/openai-gpt-image.py "Change only the label text on the bottle to 'Summer Blend'. Keep the bottle geometry, cap, lighting, reflections, layout, and background exactly as they are. No other text." -m gpt-image-2.6-sunburst -i product.png --complexity low -o product_relabel.png
```

### Markup-Guided Edit

`markup.png` is a transparent PNG the same size as `kitchen.png`, with a red outline around the area to change:

```bash
{python} {skill_dir}/scripts/openai-gpt-image.py "Replace the object inside the red outline with a small potted basil plant. Keep everything else unchanged." -i kitchen.png --markup markup.png -o kitchen_basil.png
```

### Animated GIF

```bash
{python} {skill_dir}/scripts/openai-gpt-image.py "A small red ball bouncing once on a plain grey floor, simple flat animation, seamless loop." -f gif -s 1024x640 --frame-count 8 --frame-duration-ms 120 -o ball.gif
```

### SVG Icon

```bash
{python} {skill_dir}/scripts/openai-gpt-image.py "A simple flat icon of a red apple with one green leaf, minimal vector style, few shapes." -f svg -o apple.svg
```

For simple icons, `--svg-model gpt-5.4-mini --svg-reasoning low` makes the SVG authoring cheaper.

### Maximum Detail

Only after `high` has been tried and falls short; slower and uses more tokens:

```bash
{python} {skill_dir}/scripts/openai-gpt-image.py "A dense infographic titled 'How a Heat Pump Works' with five labeled stages, thin line icons, a two-column layout, and small but legible annotations. Flat vector style, white background, navy and orange palette." -m gpt-image-2.6-sunburst -s 2048x2048 -q xhigh -o heatpump_infographic.png
```

### Multi-Reference Composite with Roles

```bash
{python} {skill_dir}/scripts/openai-gpt-image.py "Image 1 is the subject; keep her face, hair, and body shape unchanged. Image 2 supplies the jacket: put it on the subject with matching folds and lighting. Image 3 is the background: place the subject in that setting at the same camera height. Do not add any other elements or text." -i person.jpg jacket.png cafe.jpg -s 1024x1536 -o composite.png
```

### 4K Landscape

```bash
{python} {skill_dir}/scripts/openai-gpt-image.py "A vast desert canyon at dusk, layered sandstone walls in ochre and violet, a thin river catching the last light at the canyon floor. Ultra-wide vista, high dynamic range, large-format landscape photography." -s 3840x2160 -q high -o canyon_4k.png
```

### Illustration with Transparent Background

The `-b transparent` parameter handles the background — note that the prompt says nothing about a backdrop. `--normalize-alpha` is added up front because the near-opaque defect has been observed on 2.6.

```bash
{python} {skill_dir}/scripts/openai-gpt-image.py "A cute cartoon robot mascot waving hello, simple flat design illustration, clean bold outlines, vibrant teal and orange palette, sticker die-cut style." -s 1024x1024 -b transparent -f png --normalize-alpha -o robot_sticker.png
```

On `gpt-image-2`, with the preview alpha defect worked around (ask the user before adding this flag):

```bash
{python} {skill_dir}/scripts/openai-gpt-image.py "A cute cartoon robot mascot waving hello, simple flat design illustration, clean bold outlines, vibrant teal and orange palette, sticker die-cut style." -m gpt-image-2 -s 1024x1024 -b transparent -f png --normalize-alpha -o robot_sticker.png
```

## Environment Variables

Requires the following to be set in `.env` file:

- `OPENAI_API_KEY` - Your OpenAI API key
- `OPENAI_API_BASE` (optional) - Custom API base URL

The openai SDK (3.x) verifies TLS against the operating system's trust store. Behind a corporate TLS-inspecting proxy, point `SSL_CERT_FILE` at the proxy's CA bundle if certificate errors appear.
