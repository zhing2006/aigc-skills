# ElevenLabs Voice Design v4

Use `eleven_ttv_v4` to design a new voice from a description. For a voice based on a recording, use [Instant Voice Cloning](elevenlabs-voice-clone.md). To find a voice that already exists, use `list` without generating previews.

Run with `ELEVENLABS_API_KEY` in the environment or from the directory containing `.genix.env`. Voice listing needs read access. Previewing and creating voices need the corresponding Voice Design and voice write permissions.

## Preview and select

```bash
{python} {skill_dir}/scripts/elevenlabs-voice-design.py preview "标准普通话女声，三十岁左右，中低音区温暖清晰，语速舒缓，句末自然收住，适合讲述旅行故事。" -o "output/travel"
```

This billable request generates candidates, typically three. Share the numbered MP3 paths and `previews.json`. The manifest records the description, spoken text, candidate IDs, file names and durations. No voice is added to the account at this step. Keep the manifest with the audio files. Use a fresh output directory for each batch.

| Preview option | Behavior |
| --- | --- |
| `prompt` | Required description of 20–1,000 characters. Include language, accent, register, timbre, pacing and the intended situation. Describe volume in words |
| `-t`, `--preview-text` | Exact script of 100–1,000 characters. Omit for an automatically generated script. For comparable auditions use the same script across runs |
| `--guidance-scale` | 2.5–7.5, service default 5. Higher values follow the description more closely |
| `--quality` | −1 to 1. Higher values favor quality over variety |
| `--seed` | Integer from 0 to 2147483647 |
| `--enhance` | Let ElevenLabs expand the description. Leave off for precise voice direction |
| `-o`, `--output-dir` | Default `voice_design_<unique suffix>` in the current directory |

For Mandarin, name the variety of Chinese in the description and use natural Chinese dialogue for the preview. Preserve any user-supplied script. If it is too short, ask for a longer script or permission to use automatic text.

## Save a selected candidate

After the user selects a candidate and requests saving it, use the existing manifest and one-based index. This creates a voice in their account and uses a voice slot. Never pick the first candidate or regenerate a paid batch just to save one.

```bash
{python} {skill_dir}/scripts/elevenlabs-voice-design.py create --manifest "output/travel/previews.json" --index 2 -n "Travel narrator" --label language=zh
```

`-n` / `--name` is required. Repeat `--label KEY=VALUE` for metadata. The description comes from the manifest unless overridden with `-d` / `--description`. If only a preview ID is available, use `--generated-voice-id PREVIEW_ID` with `--description` (20–1,000 characters) instead of `--manifest` and `--index`.

The JSON result contains the saved `voice_id` for [Text to Speech](elevenlabs-text-speech.md) and [Voice Changer](elevenlabs-voice-changer.md). A `generated_voice_id` identifies a preview only. The script records the saved ID in the manifest and reuses it if the same candidate is selected again. If a request is interrupted, check the account before resubmitting.

## List saved voices

```bash
{python} {skill_dir}/scripts/elevenlabs-voice-design.py list
{python} {skill_dir}/scripts/elevenlabs-voice-design.py list --all-owned
```

The first command returns the user's own designed voices. The second includes all owned categories. Both return JSON and exclude library copies and other users' voices.

[Design API](https://elevenlabs.io/docs/api-reference/text-to-voice/design) · [Save API](https://elevenlabs.io/docs/api-reference/text-to-voice/create) · [Voice list](https://elevenlabs.io/docs/api-reference/voices/search)
