# ElevenLabs Text Scribe (Speech-to-Text)

Transcribe audio or video with ElevenLabs **Scribe v2** (`scribe_v2`). This is speech recognition, not the Eleven v4 text-to-speech model. Only batch transcription is supported; realtime and medical Scribe models are not exposed.

## Contents

- [Usage](#usage)
- [Options](#options)
- [Supported Model](#supported-model)
- [Input and Output](#input-and-output)
- [Transcription Best Practices](#transcription-best-practices)
- [Examples](#examples)
- [Environment Variables](#environment-variables)
- [Official References](#official-references)

## Usage

```bash
{python} {skill_dir}/scripts/elevenlabs-text-scribe.py "source" [options]
```

| Argument | Required | Description |
| -------- | -------- | ----------- |
| `source` | Yes | Local audio/video file path or HTTPS media URL |

## Options

| Option | Default | Description |
| ------ | ------- | ----------- |
| `-m`, `--model` | `scribe_v2` | Only supported model |
| `--language-code` | Auto-detect | ISO-639-1 or ISO-639-3 language hint, e.g. `zh`, `en`, `jpn` |
| `--diarize` / `--no-diarize` | Enabled | Annotate speakers in the JSON result |
| `--num-speakers` | Model default | Maximum expected number of speakers, 1-32; requires diarization |
| `--tag-audio-events` / `--no-tag-audio-events` | Enabled | Include audio events such as laughter or footsteps |
| `--timestamps-granularity` | `word` | `word` or `character`; character timing is nested under words in JSON |
| `--keyterm` | None | Word or short phrase to recognize more accurately; repeat for multiple terms; extra API charge |
| `-f`, `--format` | `json` | `json` for structured metadata, or `txt` for recognized text only |
| `-o`, `--output` | `transcript.<format>` | UTF-8 output file path; missing parent directories are created |

## Supported Model

| Model | Description |
| ----- | ----------- |
| `scribe_v2` | Batch speech recognition in 90+ languages, speaker diarization, word/character timing, audio-event tagging and keyterm prompting |

The script calls `POST /v1/speech-to-text` through the asynchronous ElevenLabs Python SDK and waits for the completed transcript. It explicitly disables webhooks and multichannel response mode. An async Python function does not mean realtime microphone transcription.

Requires `elevenlabs>=2.54.0` (installed by the setup/install scripts). No additional API key is needed if ElevenLabs is already configured.

## Input and Output

- **Local input**: Major audio/video formats supported by ElevenLabs, such as MP3, WAV, M4A, FLAC and MP4. The file must be non-empty and smaller than 5 GB. The API requires at least 100 ms of audio; codec and duration validation are performed by the service. Local media is uploaded to ElevenLabs.
- **URL input**: An HTTPS media URL that ElevenLabs can access. Sent as `source_url`, without downloading the media locally. Signed URLs are allowed; URLs with embedded username/password credentials are rejected. Do not supply a private page requiring a browser login. Availability, media support and remote size limits are validated by the service.
- **JSON output**: Preserves the structured SDK result, including `text`, `language_code`, `language_probability` and `words`. Word entries include timing, type (`word`, `spacing` or `audio_event`) and speaker IDs when available. Additional response metadata is retained when present.
- **TXT output**: Only the recognized `text`, not speaker IDs or timestamp metadata. Use JSON when you need speaker attribution or timing.
- The output format is selected by `--format`, not inferred from the filename. Existing output files are overwritten, but the input media cannot be used as the output path.
- SRT/VTT export, realtime input, webhook delivery, multichannel splitting, translation and summarization are not implemented by this script.

## Transcription Best Practices

Unlike generation, transcription does **not** require prompt rewriting. Preserve the source recording and recognized wording; do not invent dialogue, translate, clean up, or summarize unless the user separately requests it.

1. Use the clearest available recording. Noise, overlapping speech and music can reduce accuracy.
2. Set `--language-code` when the spoken language is known; otherwise let Scribe detect it. This is a recognition hint, not a target language for translation.
3. Keep diarization enabled for interviews and meetings. Speaker IDs distinguish turns; they do not identify real people. Set `--num-speakers` only when you know a useful upper bound.
4. Supply exact names, brands or specialist terms with repeated `--keyterm` flags only when helpful. Up to 1,000 terms are accepted; each must be 1-50 characters and at most 5 words. `<`, `>`, `{`, `}`, `[`, `]` and backslashes are not supported. The service performs final normalization and validation.
5. Keyterms incur a **20% surcharge** on base transcription cost. More than 100 keyterms also impose a minimum billable duration of 20 seconds per request. Check current official pricing before large jobs.
6. Use JSON for downstream editing, alignment or speaker analysis. Report the saved path; read the transcript only when the user asks to view or process it.
7. For integration maintenance and testing, use offline mocks. Do not upload private recordings, spend API credits or retry billable jobs without user authorization. A request to implement the skill is not permission to transcribe test media.

## Examples

### Transcribe a Local Recording

```bash
{python} {skill_dir}/scripts/elevenlabs-text-scribe.py "meeting.m4a" -o "output/meeting.json"
```

### Chinese Interview with Two Speakers

```bash
{python} {skill_dir}/scripts/elevenlabs-text-scribe.py "interview.wav" --language-code zh --num-speakers 2 -o "interview.json"
```

### Plain Text without Audio-Event Tags

```bash
{python} {skill_dir}/scripts/elevenlabs-text-scribe.py "narration.mp3" --no-diarize --no-tag-audio-events -f txt -o "narration.txt"
```

### Video with Character-Level Timing

```bash
{python} {skill_dir}/scripts/elevenlabs-text-scribe.py "scene.mp4" --timestamps-granularity character -o "scene.json"
```

### HTTPS Media with Specialist Terms

```bash
{python} {skill_dir}/scripts/elevenlabs-text-scribe.py "https://example.com/talk.mp3" --keyterm "ElevenLabs" --keyterm "Scribe" -o "talk.json"
```

Replace the example URL with accessible media. This example enables paid keyterm prompting.

## Environment Variables

| Variable | Required | Description |
| -------- | -------- | ----------- |
| `ELEVENLABS_API_KEY` | Yes | ElevenLabs API key with permission for speech-to-text |

Like the other ElevenLabs scripts, the CLI loads `.genix.env` from the current working directory with `override=True`. Run it from the project root containing that file, or provide the environment variable directly.

## Official References

- [Speech-to-Text API](https://elevenlabs.io/docs/api-reference/speech-to-text/convert)
- [Speech-to-Text Capabilities](https://elevenlabs.io/docs/overview/capabilities/speech-to-text)
- [Scribe v2 Model](https://elevenlabs.io/docs/overview/models#scribe-v2)
