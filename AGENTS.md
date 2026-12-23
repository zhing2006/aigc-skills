# AGENTS.md

This file provides guidance for AI agents working with code in this repository.

## Project Overview

This is an AIGC (AI-Generated Content) skills framework for Claude Code and similar AI tools. It provides skills for generating images, audio, video, and music using various AI APIs.

## Development Commands

```powershell
# Initial setup (Windows PowerShell)
.\setup.ps1 -Tool claude    # Install for Claude Code (default)
.\setup.ps1 -Tool cursor    # Install for Cursor editor

# Activate virtual environment
.\.venv-genix\Scripts\activate    # Windows
source .venv-genix/bin/activate   # Linux/Mac

# Add dependencies
uv add <package_name>

# Sync dependencies
uv sync

# Build distribution package
.\build.ps1                         # Creates genix-skills.zip (default)
.\build.ps1 -OutputName "custom"    # Creates custom.zip
```

## Distribution

To distribute the skills package:

1. Run `.\build.ps1` to create `genix-skills.zip`
2. The zip contains: `genix/`, `.env.template`, and install scripts
3. Users follow `docs/MANUAL.md` for installation and usage instructions

## Architecture

### Skills System

Skills are self-contained modules installed to tool-specific directories:

- Source skill definitions live in `/genix`
- Installed to `.claude/skills/genix`, `.cursor/skills/genix`, etc.
- Each skill has a `SKILL.md` metadata file, `references/` for documentation, and `scripts/` for helper code

### API Providers

The project integrates with multiple AIGC APIs (configured via `.env`):

- **Google Generative AI** (`google-genai`) - Image, Video, and Music generation
- **OpenAI** (`openai`) - Image and Video generation
- **Volcengine** (`volcengine-python-sdk>=5.0.64` + raw HTTP OpenSpeech v3) - Image generation (Seedream), Video generation (Seedance 2.6 / 2.5 including Flash, and 2.0), Speech synthesis / Voice Clone / Voice Design (Doubao Seed-TTS 2.0)
- **Alibaba Bailian / DashScope** (`dashscope` + native HTTP) - Image generation/editing (Qwen Image 3.0), Text-to-Speech, and Video generation (Wan 3.0 all-in-one reference, HappyHorse)
- **MiniMax** (raw HTTP video generation V2) - Video generation (Hailuo-03 / `MiniMax-H3`, 2K with native audio)
- **ElevenLabs** (`elevenlabs` and `aiohttp`) - Audio, speech, music, Scribe v2 transcription, Voice Design v4, Instant Voice Cloning, Dubbing v2.5 and Voice Changer v2
- **Tripo** (`tripo3d`) - 3D model generation, rigging, segmentation, and completion

### Current Skill Capabilities (genix)

- **Image**: Text-to-Image, Image-to-Image, Multi-Image Fusion, Native Transparent Background, Hard-Mask / Markup Edits, Layer Decomposition, Direct Upscale (up to 8K), Animated GIF and Editable SVG output (Google Gemini Nano Banana 3, OpenAI GPT, Volcengine Seedream, DashScope Qwen Image 3.0)
- **Video**: Text-to-Video, Image-to-Video, Audio-to-Video, Multi-modal Reference, Document/Webpage-to-Video (Volcengine Seedance, DashScope Wan 3.0, MiniMax Hailuo, DashScope HappyHorse, Google Veo, OpenAI Sora)
- **Audio**: Sound Effects, Text-to-Speech, Voice Design, Voice Clone (ElevenLabs, DashScope, Volcengine)
- **ElevenLabs voices**: Design previews and save a selected voice, create an instant clone from one or more recordings, and list personal Voice IDs with `list --all-owned`
- **Recorded media**: Cross-language audio/video dubbing with FLAC, optional WebVTT and local FFmpeg video muxing (ElevenLabs Dubbing v2.5), same-language speech and singing conversion (ElevenLabs Voice Changer v2)
- **Transcription**: Audio/Video-to-Text (ElevenLabs Scribe v2), JSON/TXT output, timestamps, speaker diarization, keyterm prompting
- **Music**: Text-to-Music with vocals or instrumental (ElevenLabs, Google Lyria)
- **3D Model**: Text-to-3D, Image-to-3D, Multiview-to-3D, Rigging & Animation, Segmentation, Completion (Tripo)

## Environment Setup

Copy `.env.template` to `.env` and configure API keys:

- `GOOGLE_CLOUD_API_KEY`
- `ELEVENLABS_API_KEY`
- `OPENAI_API_KEY`
- `OPENAI_API_BASE` (optional, defaults to OpenAI)
- `DASHSCOPE_API_KEY`
- `DASHSCOPE_IMAGE_BASE_URL` (optional, native Qwen Image API host)
- `DASHSCOPE_TTS_WS_URL` (optional, Qwen-Audio-TTS WebSocket endpoint)
- `DASHSCOPE_WORKSPACE_ID` (optional, business-space ID for Wan 3.0 video)
- `DASHSCOPE_VIDEO_BASE_URL` (optional, native async video API host for Wan 3.0 / HappyHorse)
- `VOLCENGINE_API_KEY`
- `VOLCENGINE_API_BASE` (optional, defaults to Volcengine official endpoint)
- `VOLCENGINE_TTS_API_KEY` (speech: TTS / voice clone / voice design)
- `VOLCENGINE_TTS_BASE` (optional, defaults to OpenSpeech official endpoint)
- `VOLCENGINE_TTS_APPID` / `VOLCENGINE_ACCESS_KEY` / `VOLCENGINE_SECRET_KEY` (voice management only)
- `MINIMAX_API_KEY` (video generation)
- `MINIMAX_API_BASE` (optional, defaults to MiniMax official endpoint)
- `TRIPO_API_KEY`
- `TRIPO_API_BASE_URL` (optional, defaults to Tripo official endpoint)

## Technical Stack

- Python 3.14+
- Package manager: `uv` (Astral)
- Async/await pattern for API calls

## Documentation

- `README.md` / `README_CN.md` - Quick start guide
- `docs/MANUAL.md` / `docs/MANUAL_CN.md` - Detailed user manual with advanced workflows

## Versioning

- **Patch releases** (e.g., v0.1.0 → v0.1.1): Do NOT update `genix/SKILL.md` version
- **Minor releases** (e.g., v0.1.x → v0.2.0): Update `genix/SKILL.md` version to match
