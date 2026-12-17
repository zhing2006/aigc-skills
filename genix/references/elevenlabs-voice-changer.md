# ElevenLabs Voice Changer v2

Use `eleven_voice_changer_v2` to perform an existing recording in a different voice while keeping its language. Choose [Dubbing](elevenlabs-dubbing.md) for translations or [Text to Speech](elevenlabs-text-speech.md) for a written script.

## Usage

Set `ELEVENLABS_API_KEY` in the environment or run from the directory containing `.genix.env`. The script uploads a local audio file to the Voice Changer REST API. Use authorized recordings and voices. Each conversion is billed by duration.

```bash
{python} {skill_dir}/scripts/elevenlabs-voice-changer.py "dialogue.wav" -s "deep male" --remove-background-noise -o "output/dialogue.mp3"
{python} {skill_dir}/scripts/elevenlabs-voice-changer.py "line.mp3" -v VOICE_ID --target-accent british --accent-strength 0.5 --melody-strength 0.2
{python} {skill_dir}/scripts/elevenlabs-voice-changer.py "vocals.wav" -v VOICE_ID --mode singing -f wav_48000 -o "output/vocals.wav"
```

Replace `VOICE_ID` with an accessible ElevenLabs voice ID. For repeatable casting, reuse the ID printed after a search. When a specific voice is required, use its ID directly. A failed search stops before conversion. For a new target voice use [Voice Design v4](elevenlabs-voice-design.md) or [Instant Voice Cloning](elevenlabs-voice-clone.md) and wait for a usable `voice_id`.

| Argument | Use |
| --- | --- |
| `source` | Non-empty local audio file, e.g. WAV or MP3. The API limits each clip to 5 minutes. Split longer recordings before conversion |
| `-v`, `--voice-id` or `-s`, `--voice-search` | Supply one. Search picks the first matching workspace voice and needs voice read access |
| `--mode` | `speech` by default. Use `singing` with clean, isolated sung vocals, preferably without effects or accompaniment |
| `--pitch-shift-semitones` | Singing only, −24 to 24 semitones. Omit to keep the original key |
| `--target-accent` | Speech only. One of `american`, `british`, `australian`, `canadian`, `indian`, `nigerian`, `scottish`, `south_african` |
| `--accent-strength` | Speech only, 0–1. Default 0 preserves the input accent. Selecting a named accent defaults to 1. With no named accent, a positive value uses the target voice’s accent |
| `--melody-strength` | Speech only, 0–1. Higher values move intonation toward the target voice |
| `--cadence-strength` | Speech only, 0–1. Higher values change pauses and rate. Leave unset to preserve timing |
| `--remove-background-noise` | Enable audio isolation |
| `--seed` | Integer from 0 to 4294967295 for best-effort reproducibility |
| `-f`, `--format` | Default `mp3_44100_128`. Use `wav_48000` or `opus_48000_128` for 48 kHz. See `--help` for all supported encodings. Some formats depend on the account tier |
| `-o`, `--output` | Defaults to `changed_voice` with the matching `.mp3`, `.wav` or `.opus` extension. Existing output files are replaced on success. Keep the input path separate |

For a cover that changes only the vocal timbre, use the last example. Keep the lyrics, language, melody and key. Use isolated vocals and mix the result with the original instrumental separately. This script does not split stems or mix tracks. Add `--pitch-shift-semitones -2` only if the user wants to transpose down two semitones. For a translated song with accompaniment, pass the full mix to Dubbing.

If a conversion is interrupted, check its status before spending credits on another take.

[Voice Changer API](https://elevenlabs.io/docs/api-reference/speech-to-speech/convert) · [Performance controls](https://elevenlabs.io/docs/overview/capabilities/voice-changer) · [Pricing](https://elevenlabs.io/pricing/api)
