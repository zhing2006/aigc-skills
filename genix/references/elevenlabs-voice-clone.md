# ElevenLabs Instant Voice Cloning

Create one reusable Voice ID from one or more authorized recordings of a single speaker. Choose [Voice Design](elevenlabs-voice-design.md) for a text description or [Voice Changer](elevenlabs-voice-changer.md) to apply an existing voice to a performance.

## Create a clone

```bash
{python} {skill_dir}/scripts/elevenlabs-voice-clone.py create "take1.wav" "take2.mp3" -n "My narrator" --label language=zh --label gender=female
```

This uploads the recordings to ElevenLabs and adds one Instant Voice Clone to the account. Only use samples the user has permission and consent to clone. A previous transcription, voice conversion or mixing request does not authorize cloning the speaker. Use the original recordings without prompt rewriting.

| Argument | Behavior |
| --- | --- |
| `samples` | One or more non-empty local MP3, WAV, M4A, AAC, FLAC, Ogg, Opus or WebM audio files. The service validates audio content and duration |
| `-n`, `--name` | Required voice name |
| `-d`, `--description` | Optional description of this voice |
| `--label KEY=VALUE` | Repeat for language, accent, gender or age metadata. Labels do not translate audio |
| `--remove-background-noise` | Optional speech isolation. Leave off for clean speech |

Aim for 1–2 minutes total of clear, consistent speech without music, room echo or other speakers. Several clips of the same person are sent together in a single request. This workflow uses Instant Voice Cloning, which is separate from Professional Voice Cloning training.

## Verification and reuse

The JSON result includes `voice_id`, `name` and `requires_verification`. If verification is required, give the ID to the user and direct them to ElevenLabs for verification before use. A protected Voice Library match also requires review. Do not automatically substitute a library voice or resubmit the recordings.

Once the voice is ready, use the returned ID with `-v` in [Text to Speech](elevenlabs-text-speech.md) or [Voice Changer](elevenlabs-voice-changer.md). Generate an audio sample only when requested.

```bash
{python} {skill_dir}/scripts/elevenlabs-voice-clone.py list
{python} {skill_dir}/scripts/elevenlabs-voice-clone.py list --all-owned
```

`list` returns the user's own instant clones as JSON. `--all-owned` includes other owned categories, such as designed voices. Library copies and voices belonging to others are excluded. If creation is interrupted, check the list before trying again. The list includes `requires_verification` and `is_verified` when supplied by ElevenLabs. Missing or null flags leave verification status unknown. Check the voice in ElevenLabs if its status is unclear.

Run with `ELEVENLABS_API_KEY` in the environment or from the directory containing `.genix.env`. Creation needs permission to add voices and an available voice slot. Listing needs voice read access.

[Instant Voice Cloning API](https://elevenlabs.io/docs/api-reference/voices/ivc/create) · [Recording guidance](https://elevenlabs.io/docs/eleven-creative/voices/voice-cloning/instant-voice-cloning)
