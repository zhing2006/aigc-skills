# GENIX AIGC SKILLS

[English](README.md) | [中文](README_CN.md)

AIGC generation skills for Claude Code and similar AI tools.

## Features

| Category | Provider | Capability |
| -------- | -------- | ---------- |
| **Image** | Google Gemini | Text-to-Image, Image-to-Image, Native Transparent Background, Hard-Mask Edit, Layer Decomposition, Direct Upscale (up to 8K), Editable Layered SVG, Dense Perception (Depth / Normals / Segmentation), Image Search Grounding (Nano Banana 3) |
| **Image** | OpenAI GPT | Text-to-Image, Image Edit, Markup-Guided Edit, Native Transparent Background, Animated GIF and SVG Output (GPT Image 2.6 Flare / Sunburst, custom sizes up to 4K) |
| **Image** | Volcengine Seedream | Text-to-Image, Image-to-Image, Multi-Image Fusion, Group Generation (up to 4K) |
| **Image** | DashScope Qwen Image 3.0 | Text-to-Image, Image Edit, Multi-Image Fusion (invite-only) |
| **Video** | [Volcengine Seedance 2.6 / 2.5 / 2.0](genix/references/volcengine-seedance.md) | Text, frames, multimodal references, edits and extensions. Standard 2.6 (default) and 2.5 support up to 4K and 30 seconds. Use Flash for previews |
| **Video** | DashScope Wan 3.0 | Text-to-Video, First/Last Frame, Multi-modal Reference, Document-to-Video, Webpage-to-Video (all-in-one model, 30s at 30fps) |
| **Video** | MiniMax Hailuo | Text-to-Video, Image-to-Video (first/last frame), Multi-modal Reference with voice transfer (2K native audio) |
| **Video** | DashScope HappyHorse | Text-to-Video, Image-to-Video, Reference-to-Video, Video Edit (physically realistic) |
| **Video** | Google Veo | Text-to-Video, Image-to-Video |
| **Video** | OpenAI Sora | Text-to-Video, Image-to-Video |
| **Audio** | ElevenLabs | Text-to-Speech (Eleven v4 / v4 Turbo), Sound Effects, Speech-to-Text (Scribe v2) |
| **Voices** | ElevenLabs | [Voice Design v4](genix/references/elevenlabs-voice-design.md) from descriptions, [Instant Voice Cloning](genix/references/elevenlabs-voice-clone.md) from recordings, personal Voice ID lookup |
| **Audio & Video** | ElevenLabs | [Dubbing v2.5](genix/references/elevenlabs-dubbing.md) for translated soundtracks, [Voice Changer v2](genix/references/elevenlabs-voice-changer.md) for recorded speech and singing |
| **Audio** | DashScope Qwen-Audio-TTS 3.0 | WebSocket Text-to-Speech, Voice Design, Voice Clone |
| **Audio** | Volcengine | Text-to-Speech (streaming, voice instructions, dialects), Voice Design, Voice Clone, Voice Management |
| **Music** | ElevenLabs | Text-to-Music (instrumental/vocal) |
| **Music** | Google Lyria | Text-to-Music, Image-to-Music (full songs/clips) |
| **3D Model** | Tripo | Text-to-3D, Image-to-3D, Multiview-to-3D, Model Import, Rigging & Animation, Mesh Segmentation, Mesh Completion |

## Installation

### Step 1: Run Setup Script

Choose the appropriate script for your system:

| System | Command | Notes |
| ------ | ------- | ----- |
| Windows (PowerShell) | `.\setup.ps1` | Default |
| Windows (CMD) | `setup.bat` | Alternative |
| Linux / macOS | `./setup.sh` | Run `chmod +x setup.sh` first |

**What the setup script does:**

1. Installs `uv` package manager (if not present)
2. Creates `pyproject.toml` and virtual environment `.venv-genix` (Python 3.14)
3. Creates `.genix.env` file from template
4. Installs Python dependencies
5. Copies genix skill to the AI tool's skills directory

**Specify target tool (optional):**

```bash
# PowerShell
.\setup.ps1 -Tool cursor

# CMD / Shell
setup.bat cursor
./setup.sh cursor
```

Supported tools: `claude` (default), `cursor`, `codex`, `opencode`, `vscode`

### Step 2: Configure API Keys

Edit the `.genix.env` file and fill in your API keys:

#### Google API

| USE_VERTEX_AI | Required Variables |
| ------------- | ------------------ |
| `false` | `GOOGLE_CLOUD_API_KEY` |
| `true` | `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION` |

#### OpenAI API

| USE_AZURE_OPENAI | Required Variables |
| ---------------- | ------------------ |
| `false` | `OPENAI_API_KEY`, `OPENAI_API_BASE` (optional) |
| `true` | `OPENAI_API_KEY`, `OPENAI_API_BASE`, `AZURE_OPENAI_API_VERSION` |

#### Tripo API

| Required Variables |
| ------------------ |
| `TRIPO_API_KEY` |

#### DashScope API

| Variables |
| --------- |
| `DASHSCOPE_API_KEY` |
| `DASHSCOPE_IMAGE_BASE_URL` (optional, native image API host) |
| `DASHSCOPE_TTS_WS_URL` (optional, Qwen-Audio-TTS WebSocket endpoint) |
| `DASHSCOPE_WORKSPACE_ID` (optional, business-space ID for Wan 3.0 video) |
| `DASHSCOPE_VIDEO_BASE_URL` (optional, native async video API host) |

#### Volcengine API

| Required Variables |
| ------------------ |
| `VOLCENGINE_API_KEY` (video generation) |
| `VOLCENGINE_API_BASE` (optional, defaults to official endpoint) |
| `VOLCENGINE_TTS_API_KEY` (speech: TTS / voice clone / voice design) |
| `VOLCENGINE_TTS_BASE` (optional, defaults to official endpoint) |
| `VOLCENGINE_TTS_APPID` (voice management only) |
| `VOLCENGINE_ACCESS_KEY` / `VOLCENGINE_SECRET_KEY` (voice management only) |

#### MiniMax API

| Variables |
| --------- |
| `MINIMAX_API_KEY` (video generation) |
| `MINIMAX_API_BASE` (optional, defaults to official endpoint) |

#### Example `.genix.env` file

```env
# Google API (choose one mode)
USE_VERTEX_AI = "false"
GOOGLE_CLOUD_API_KEY = "your_google_api_key_here"      # When USE_VERTEX_AI = false
GOOGLE_CLOUD_PROJECT = "your_project_name"             # When USE_VERTEX_AI = true
GOOGLE_CLOUD_LOCATION = "us-central1"                  # When USE_VERTEX_AI = true

# ElevenLabs API
ELEVENLABS_API_KEY = "your_elevenlabs_api_key_here"

# OpenAI API (choose one mode)
USE_AZURE_OPENAI = "false"
OPENAI_API_KEY = "your_openai_api_key_here"
OPENAI_API_BASE = "https://api.openai.com/v1"          # Optional for OpenAI, required for Azure
AZURE_OPENAI_API_VERSION = "2025-04-01-preview"        # When USE_AZURE_OPENAI = true

# Tripo API
TRIPO_API_KEY = "your_tripo_api_key_here"

# DashScope API (Alibaba Cloud)
DASHSCOPE_API_KEY = "your_dashscope_api_key_here"
DASHSCOPE_IMAGE_BASE_URL = "https://dashscope.aliyuncs.com"  # Optional; workspace domain recommended for Qwen Image
DASHSCOPE_TTS_WS_URL = "wss://dashscope.aliyuncs.com/api-ws/v1/inference"  # Optional; Qwen-Audio-TTS
DASHSCOPE_WORKSPACE_ID = "your_dashscope_workspace_id_here"   # Optional; business space for Wan 3.0 video
DASHSCOPE_VIDEO_BASE_URL = "https://dashscope.aliyuncs.com"   # Optional; HappyHorse / Wan 3.0 video host

# Volcengine API (ByteDance)
VOLCENGINE_API_KEY = "your_volcengine_api_key_here"
VOLCENGINE_API_BASE = "https://ark.cn-beijing.volces.com/api/v3"  # Optional
VOLCENGINE_TTS_API_KEY = "your_volcengine_tts_api_key_here"       # Speech (TTS/clone/design)
VOLCENGINE_TTS_BASE = "https://openspeech.bytedance.com"      # Optional
VOLCENGINE_TTS_APPID = "your_volcengine_tts_appid_here"           # Voice management only
VOLCENGINE_ACCESS_KEY = "your_volcengine_access_key_here"         # Voice management only
VOLCENGINE_SECRET_KEY = "your_volcengine_secret_key_here"         # Voice management only

# MiniMax API (Hailuo video)
MINIMAX_API_KEY = "your_minimax_api_key_here"
MINIMAX_API_BASE = "https://api.minimaxi.com"                     # Optional
```

## Usage

1. Restart your AI tool (Claude Code, Cursor, etc.) to load the skills
2. Ask the AI to generate content, for example:

**Image Generation:**

- "Generate an image of a cute cat wearing a wizard hat"
- "Create a cyberpunk city landscape in 16:9 aspect ratio"

**Video Generation:**

- "Create a video of ocean waves at sunset, 8 seconds"
- "Generate a video from this image with camera zoom effect"

**Audio Generation:**

- "Generate sound effects of rain on a window"
- "Create a text-to-speech audio saying 'Hello World'"
- "Use ElevenLabs Voice Design v4 to preview a warm Mandarin narrator. Let me choose which voice to save"
- "Use ElevenLabs to clone my own voice from these two recordings and return the Voice ID"
- "Dub this video into English and Japanese, keeping the background music and saving separate audio tracks"
- "Use Voice Changer v2 to give this recording a deeper voice while keeping my delivery"

**Speech-to-Text:**

- "Transcribe this meeting recording with Scribe v2 and save speaker IDs and timestamps as JSON"
- "Convert the speech in this video to a plain text file"

**Music Generation:**

- "Create a calm piano melody, 30 seconds, instrumental"
- "Generate an epic orchestral theme for a trailer"
- "Create a 2-minute jazz fusion track with saxophone and piano"
- "Generate music inspired by this sunset photo, calm and nostalgic"

**3D Model Generation:**

- "Generate a 3D model of a cute cartoon cat"
- "Convert this image to a 3D model"
- "Create a wooden chair 3D model and export as FBX"
- "Use P1 model to generate a low-poly medieval sword with 3000 faces for game use"

The AI will automatically select the appropriate skill and optimize generation prompts following best practices. Transcription preserves the supplied audio/video and recognized wording instead of rewriting a prompt.

## License

Apache 2.0
