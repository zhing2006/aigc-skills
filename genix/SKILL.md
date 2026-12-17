---
name: genix
description: Generate and edit images, videos, audio, music, and 3D assets. Use for media generation, image editing, multi-image fusion, text-to-speech, voice design (音色设计), voice cloning (声音克隆), personal Voice ID lookup, speech-to-text transcription (ElevenLabs Scribe v2), audio/video dubbing across languages (Dubbing v2.5, 译配), and voice conversion for recorded speech or singing (Voice Changer v2, 换声).
license: Apache 2.0. LICENSE.txt has complete terms
metadata:
  version: "0.6"
  author: zhing2006
---

# AIGC Skills

## Python Path

The `{python}` placeholder in commands refers to the Genix virtual environment Python:

| Platform | Path |
| -------- | ---- |
| Windows | `.venv-genix/Scripts/python.exe` |
| Linux/macOS | `.venv-genix/bin/python` |

## Workflow

1. **Select generation method**: Choose the appropriate method based on user request. If not specified, use the first method listed for that content type
2. **Read reference file**: Read the corresponding reference file for the selected method
3. **Prepare input**: For generation, optimize the prompt following the reference file's "Prompt Best Practices". For transcription, dubbing, voice cloning or voice conversion, pass the original recording unchanged. Preserve the wording for transcription and voice conversion. Translate only for dubbing.
4. **Run**: Run the script with the input and parameters as instructed in the reference file
5. **Report result**: Tell the user where the output file was saved. Do not read generated media; read transcript text only when the user asks to view or process it

## Image Generation Skills

- [Nano Banana Image](references/google-nano-banana.md)
- [OpenAI GPT Image](references/openai-gpt-image.md)
- [Volcengine Seedream Image](references/volcengine-seedream.md)
- [DashScope Qwen Image 3.0](references/dashscope-qwen-image.md)

## Audio Generation Skills

- [DashScope Text to Speech](references/dashscope-text-speech.md)
- [DashScope Voice Design](references/dashscope-voice-design.md)
- [DashScope Voice Clone](references/dashscope-voice-clone.md)
- [Volcengine Text to Speech](references/volcengine-text-speech.md)
- [Volcengine Voice Design](references/volcengine-voice-design.md)
- [Volcengine Voice Clone](references/volcengine-voice-clone.md)
- [ElevenLabs Sound Effects](references/elevenlabs-sound-effect.md)
- [ElevenLabs Text to Speech (v4 / v4 Turbo)](references/elevenlabs-text-speech.md)
- [ElevenLabs Voice Design v4](references/elevenlabs-voice-design.md) generates previews from a description. Save the selected candidate to get a reusable Voice ID.
- [ElevenLabs Instant Voice Cloning](references/elevenlabs-voice-clone.md) creates a reusable voice from authorized samples of one speaker. Check the verification flag before use.

For "只列我自己的音色" or other personal ElevenLabs Voice ID requests, use `list --all-owned` in either voice creation script. Listing does not generate audio.

## Existing Recordings

- [ElevenLabs Dubbing v2.5](references/elevenlabs-dubbing.md) translates audio or video into other languages, including sung vocals. Resume an existing job by project ID to avoid paying twice.
- [ElevenLabs Voice Changer v2](references/elevenlabs-voice-changer.md) changes the voice of speech or singing while keeping the original language. For a same-language cover (翻唱只换音色), use `--mode singing` and leave pitch unset to keep the key. Use text-to-speech for written scripts.

## Speech-to-Text Skills

- [ElevenLabs Text Scribe (Scribe v2)](references/elevenlabs-text-scribe.md)

## Video Generation Skills

- [Volcengine Seedance Video](references/volcengine-seedance.md)
- [DashScope Wan 3.0 Video](references/dashscope-wan-video.md)
- [MiniMax Hailuo Video](references/minimax-hailuo.md)
- [DashScope HappyHorse Video](references/dashscope-happyhorse.md)
- [Google Veo Video](references/google-veo.md)
- [OpenAI Sora Video](references/openai-sora.md)

## Music Generation Skills

- [ElevenLabs Music](references/elevenlabs-music.md)
- [Google Lyria Music](references/google-lyria-music.md)

## 3D Model Generation Skills

- [Tripo 3D Model](references/tripo-3d.md)
