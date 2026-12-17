# ElevenLabs Dubbing v2.5

Use `dubbing_v2.5` to translate an existing audio or video recording, including sung vocals. Supply the original mix. For a new voice in the same language use [Voice Changer](elevenlabs-voice-changer.md). For a transcript use speech-to-text.

## Start a project

Run from the directory containing `.genix.env` or set `ELEVENLABS_API_KEY`. The script uses the Dubbing Project REST API. Local files are uploaded to ElevenLabs. An HTTPS media URL is passed to ElevenLabs for retrieval. Use authorized recordings, including any music, and keep private URLs out of reports.

```bash
{python} {skill_dir}/scripts/elevenlabs-dubbing.py "interview.mp4" --source-language zh -t en-US -t ja --video --subtitles -o "output/interview"
{python} {skill_dir}/scripts/elevenlabs-dubbing.py "song.wav" -t es-MX --no-wait
{python} {skill_dir}/scripts/elevenlabs-dubbing.py "https://example.com/talk.mp3" -t yue --reference "Talk in Cantonese"
```

Each example starts a separate **paid project**. Replace the example URL with an accessible media URL. Creating a project prepays the first language. Additional languages are charged per source minute per target language. Submit only the requested languages, together in one project. Record the printed project ID immediately and include it with the output paths.

| Argument | Use |
| --- | --- |
| `source` | Non-empty local audio/video file up to 3 GiB, or publicly accessible HTTPS media URL without embedded credentials |
| `-t`, `--target-language` | Repeat for each requested target. Required for new projects. Use [supported language tags](https://elevenlabs.io/docs/overview/capabilities/dubbing#supported-languages) such as `zh`, `zh-TW`, `cmn`, `yue`, `en`, `en-GB`, `ja` or `es-MX` |
| `--source-language` | Optional source language hint for new projects. Omit for auto-detection |
| `--reference` | Optional project label, up to 500 characters |
| `--no-wait` | Print project and language IDs and return without downloading. Supply output options when resuming |
| `--timeout` | Seconds to wait for outputs after submission, default 3600. Timing out locally leaves the remote project running |
| `-o`, `--output-dir` | Default `dubbed_PROJECT_ID/`. Files use the target tag, e.g. `en.flac`. Choose a separate directory per project to avoid replacing existing outputs |
| `--subtitles` | Save translated WebVTT subtitles when available, e.g. `en.vtt` |
| `--video` | Also save one MP4 per language from a local video, e.g. `en.mp4` |
| `--original-video PATH` | Use this local original for video output on resume or with a URL. Implies `--video` and does not upload this separate file |

## Resume or add a language

```bash
{python} {skill_dir}/scripts/elevenlabs-dubbing.py --project-id PROJECT_ID --no-wait
{python} {skill_dir}/scripts/elevenlabs-dubbing.py --project-id PROJECT_ID -t ja --original-video "interview.mp4" --subtitles -o "output/interview"
{python} {skill_dir}/scripts/elevenlabs-dubbing.py --project-id PROJECT_ID --add-language fr -o "output/interview"
```

- Replace `PROJECT_ID` with the printed ID. Use `--project-id` **without the source argument** to fetch fresh download links for existing targets. Omit `-t` for all existing languages or select specific languages with `-t`. This path issues only GET requests.
- Only the last example requests a billable addition. `--add-language` queues a missing or failed target on the existing project and reuses an active or completed target. Repeat the flag for multiple additions. A stale target needs review in ElevenLabs.
- On timeout or partial failure, keep completed outputs and resume by ID. If a create request was interrupted before an ID arrived, check the ElevenLabs dashboard before submitting again. Never automatically repeat a paid request.

## Output and limits

The API provides a lossless FLAC mix and optional subtitles. Video output uses local FFmpeg to copy the first video stream and replace the soundtrack with AAC. The original file is preserved. This does not modify lip movements. If the source codec cannot be copied to MP4, keep the FLAC and use it with the original in an editor.

For MP4 output, install FFmpeg on PATH or run `uv pip install --python "{python}" imageio-ffmpeg` once. Audio and subtitle downloads work without FFmpeg. To recover from a mux failure, resume with the same project ID. Transcript editing and segment regeneration are outside this CLI.

[Project API](https://elevenlabs.io/docs/api-reference/dubbing/create-project) · [Language outputs](https://elevenlabs.io/docs/api-reference/dubbing/language-targets/get-language-target) · [Billing and retries](https://elevenlabs.io/docs/help-center/product/dubbing/how-much-does-dubbing-cost)
