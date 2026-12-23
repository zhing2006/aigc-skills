# Genix Skills 用户手册

[English](MANUAL.md) | [中文](MANUAL_CN.md)

本手册提供 Genix AIGC Skills 安装包的详细安装和使用说明。

## 目录

- [安装](#安装)
  - [系统要求](#系统要求)
  - [下载安装包](#下载安装包)
  - [运行安装脚本](#运行安装脚本)
  - [配置 API 密钥](#配置-api-密钥)
- [从 v0.1 升级](#从-v01-升级)
- [技能概览](#技能概览)
- [图像生成](#图像生成)
  - [Google Gemini (Nano Banana Pro)](#google-gemini-nano-banana-pro)
  - [OpenAI GPT Image](#openai-gpt-image)
  - [Volcengine Seedream](#volcengine-seedream)
  - [DashScope 千问图像 3.0](#dashscope-千问图像-30)
- [视频生成](#视频生成)
  - [Volcengine Seedance](#volcengine-seedance)
  - [DashScope 万相 3.0](#dashscope-万相-30)
  - [MiniMax 海螺](#minimax-海螺)
  - [DashScope HappyHorse](#dashscope-happyhorse)
  - [Google Veo](#google-veo)
  - [OpenAI Sora](#openai-sora)
- [音频生成](#音频生成)
  - [ElevenLabs 音效](#elevenlabs-音效)
  - [ElevenLabs 文字转语音](#elevenlabs-文字转语音)
  - [ElevenLabs Voice Design v4 音色设计](#elevenlabs-voice-design-v4-音色设计)
  - [ElevenLabs Instant Voice Cloning 即时声音克隆](#elevenlabs-instant-voice-cloning-即时声音克隆)
  - [ElevenLabs Dubbing v2.5 跨语言译配](#elevenlabs-dubbing-v25-跨语言译配)
  - [ElevenLabs Voice Changer v2 换声](#elevenlabs-voice-changer-v2-换声)
  - [DashScope 文字转语音](#dashscope-文字转语音)
  - [DashScope 音色设计](#dashscope-音色设计)
  - [DashScope 音色克隆](#dashscope-音色克隆)
  - [Volcengine 文字转语音](#volcengine-文字转语音)
  - [Volcengine 音色设计](#volcengine-音色设计)
  - [Volcengine 音色克隆](#volcengine-音色克隆)
- [语音转文字](#语音转文字)
  - [ElevenLabs Text Scribe](#elevenlabs-text-scribe)
- [音乐生成](#音乐生成)
  - [ElevenLabs Music](#elevenlabs-music)
  - [Google Lyria Music](#google-lyria-music)
- [3D 模型生成](#3d-模型生成)
  - [Tripo 3D](#tripo-3d)
- [高级工作流](#高级工作流)
  - [文生图到图生视频流水线](#文生图到图生视频流水线)
  - [图像编辑到视频流水线](#图像编辑到视频流水线)
  - [多资产制作](#多资产制作)

---

## 安装

### 系统要求

- **操作系统**：Windows 10+、macOS 10.15+ 或 Linux
- **网络连接**：下载依赖和调用 API 时需要
- **API 密钥**：至少需要一个支持的服务商（Google、OpenAI、ElevenLabs、DashScope、Volcengine、MiniMax 或 Tripo）的 API 密钥

### 下载安装包

1. 从发布页面下载 `genix-skills.zip`
2. 将 zip 文件解压到你的**项目根目录**（你想使用这些技能的地方）

解压后的目录结构：

```txt
your-project/
├── genix/                  # 技能文件夹（安装时会被移动）
├── .env.template           # API 密钥模板
├── install.ps1             # Windows PowerShell 安装脚本
├── install.bat             # Windows CMD 安装脚本
└── install.sh              # Linux/macOS 安装脚本
```

### 运行安装脚本

根据你的系统选择合适的脚本：

#### Windows (PowerShell) - 推荐

```powershell
.\install.ps1
```

为特定 AI 工具安装：

```powershell
.\install.ps1 -Tool cursor    # Cursor 编辑器
.\install.ps1 -Tool claude    # Claude Code（默认）
.\install.ps1 -Tool codex     # Codex CLI
.\install.ps1 -Tool opencode  # OpenCode
.\install.ps1 -Tool vscode    # VS Code + Claude 扩展
```

#### Windows (命令提示符)

```cmd
install.bat
install.bat cursor    # 指定工具
```

#### Linux / macOS

```bash
chmod +x install.sh   # 仅首次需要
./install.sh
./install.sh cursor   # 指定工具
```

#### 安装脚本做了什么

1. **检查/安装 uv**：Astral 的 `uv` 包管理器，用于快速 Python 依赖管理
2. **创建虚拟环境**：在 `.venv-genix/` 中创建隔离的 Python 环境（与项目现有的 `.venv` 分开）
3. **创建 .env 文件**：从 `.env.template` 复制到 `.env` 用于 API 密钥配置
4. **安装依赖**：将所有必需的 Python 包安装到 `.venv-genix/`
5. **移动 Genix 技能**：将 `genix/` 文件夹移动到 AI 工具的技能目录

安装后：

- 技能位置：`.claude/skills/genix/`、`.cursor/skills/genix/` 或 `.codex/skills/genix/`
- Python 环境：`.venv-genix/`（不会与现有的 `.venv` 冲突）
- 环境配置文件：`.genix.env`（API 密钥配置）

### 配置 API 密钥

编辑项目根目录下的 `.genix.env` 文件：

```env
# Google API（用于 Gemini 图像和 Veo 视频）
USE_VERTEX_AI = "false"
GOOGLE_CLOUD_API_KEY = "your_google_api_key_here"

# ElevenLabs API（用于音频、语音、音乐）
ELEVENLABS_API_KEY = "your_elevenlabs_api_key_here"

# OpenAI API（用于 GPT 图像和 Sora 视频）
USE_AZURE_OPENAI = "false"
OPENAI_API_KEY = "your_openai_api_key_here"
OPENAI_API_BASE = "https://api.openai.com/v1"

# Tripo API（用于 3D 模型生成）
TRIPO_API_KEY = "your_tripo_api_key_here"

# DashScope API（用于千问图像、千问音频 TTS、音色设计、音色克隆、万相 3.0 / HappyHorse 视频）
DASHSCOPE_API_KEY = "your_dashscope_api_key_here"
DASHSCOPE_IMAGE_BASE_URL = "https://dashscope.aliyuncs.com"  # 可选，建议使用业务空间专属域名
DASHSCOPE_TTS_WS_URL = "wss://dashscope.aliyuncs.com/api-ws/v1/inference"  # 可选，千问音频 TTS WebSocket
DASHSCOPE_WORKSPACE_ID = "your_dashscope_workspace_id_here"   # 可选，万相 3.0 视频的业务空间 ID
DASHSCOPE_VIDEO_BASE_URL = "https://dashscope.aliyuncs.com"   # 可选，异步视频 API 地址

# Volcengine API（用于 Seedance 视频和豆包语音）
VOLCENGINE_API_KEY = "your_volcengine_api_key_here"               # 视频生成
VOLCENGINE_TTS_API_KEY = "your_volcengine_tts_api_key_here"       # 语音（合成/克隆/设计）
VOLCENGINE_TTS_APPID = "your_volcengine_tts_appid_here"           # 仅音色管理需要
VOLCENGINE_ACCESS_KEY = "your_volcengine_access_key_here"         # 仅音色管理需要
VOLCENGINE_SECRET_KEY = "your_volcengine_secret_key_here"         # 仅音色管理需要

# MiniMax API（用于海螺视频）
MINIMAX_API_KEY = "your_minimax_api_key_here"
MINIMAX_API_BASE = "https://api.minimaxi.com"                     # 可选
```

**注意**：你只需要配置你计划使用的服务商的 API 密钥。

---

## 从 v0.1 升级

如果你从 Genix Skills v0.1 升级，请注意以下**破坏性变更**：

### 环境文件重命名

环境文件已从 `.env` 重命名为 `.genix.env`，以避免与项目自身的 `.env` 文件冲突。

**迁移步骤：**

1. 将现有的 `.env` 文件重命名为 `.genix.env`：

   ```bash
   # Windows PowerShell
   Rename-Item .env .genix.env

   # Linux/macOS
   mv .env .genix.env
   ```

2. 添加新的 Tripo API 密钥（如果你想使用 3D 生成）：

   ```env
   TRIPO_API_KEY = "your_tripo_api_key_here"
   ```

3. 重新运行安装脚本以更新技能文件：

   ```powershell
   .\install.ps1
   ```

### v0.2 新功能

- **3D 模型生成**：使用 Tripo API 支持文生 3D、图生 3D 和多视图生 3D
- **隔离环境**：使用 `.venv-genix` 避免与项目的 `.venv` 冲突

### v0.4.2 新功能

- **火山引擎语音**：流式语音合成（豆包 Seed-TTS 2.0，支持语音指令与方言）、音色设计、音色克隆及音色实例管理
- **新增环境变量**：`VOLCENGINE_TTS_API_KEY`，音色管理另需 `VOLCENGINE_TTS_APPID` / `VOLCENGINE_ACCESS_KEY` / `VOLCENGINE_SECRET_KEY`

### v0.4.3 新功能

- **火山引擎 Seedream 生图**：豆包 Seedream 5.0 pro / 5.0 lite / 4.5 / 4.0 图片生成——文生图、图生图、多图融合、组图生成、联网搜索（复用 `VOLCENGINE_API_KEY`）

### v0.5.3 新功能

- **MiniMax 海螺视频**：使用 `MiniMax-H3` 生成 2K 视频，自带同步音频——文生视频、图生视频（首帧、尾帧或首尾帧）、多模态参考并支持从参考音频迁移音色。时长为 4 到 15 秒之间的任意整数
- **新增环境变量**：`MINIMAX_API_KEY`，以及可选的 `MINIMAX_API_BASE`
- **文档补齐**：此前已发布的 DashScope HappyHorse 视频技能现已写入本手册
- **火山引擎 Seedance 2.5**：`doubao-seedance-2-5-260628` 在 v0.5.3 中成为默认视频模型——30 秒连贯直出、最多 30 张参考图 / 10 个参考视频 / 10 段参考音频，并支持仅音频输入（无需参考图或视频）
- **`mov` 输出**：Seedance 2.5 可输出高色彩精度的 `mov`（yuv444p + PCM），适用于调色、抠像、合成；视频编辑/延长链路建议输入输出都用 mov
- **排队与超时控制**：Seedance 技能新增 `--priority`（0-9，插队到低优先级排队任务之前）与 `--expires-after`（3600-259200 秒后未完成的任务标记为 `expired`）
- **复用 `VOLCENGINE_API_KEY`**——无需新增环境变量

### v0.5.5 新功能

- **Seedance 2.5 支持 1080p**：`doubao-seedance-2-5-260628` 现已支持 `-r 1080p`，输出采用 10bit 位深 + H.265/HEVC 编码（满足 HDR 需求）——若播放器不兼容，请使用 VLC、MPV 或 QuickTime Player

### v0.5.6 新功能

- **DashScope 万相 3.0 视频**：使用 `wan3.0-video`（以及高速版 `wan3.0-video-prime`）的全能参考视频生成——文生视频、首帧/首尾帧、多模态参考，以及本技能集中独有的 **文档生视频**（pptx/pdf/docx/xlsx/md，≤50 页）与 **网页生视频**。最长 30 秒、帧率固定 30fps，支持 `adaptive` 自适应构图与 `-d -1` 智能时长
- **新增环境变量**：可选的 `DASHSCOPE_WORKSPACE_ID`（业务空间 ID）。公共域名 `https://dashscope.aliyuncs.com` 即可调用万相 3.0，因此该变量仅在需要走业务空间专属域名时设置；`DASHSCOPE_VIDEO_BASE_URL` 同时支持 `{WorkspaceId}` 占位符以指向非北京地域。复用 `DASHSCOPE_API_KEY`

### v0.5.10 新功能

- **GPT Image 2.5**：`gpt-image-2.5-flare` 成为 OpenAI 图像的新默认模型——质量高于 `gpt-image-2`，延迟约为其一半；`gpt-image-2.5-sunburst` 则面向精确编辑与主体保持。两者沿用最高 4K 的自定义尺寸，并正式支持透明背景
- **`xhigh` 与 `max` 质量档**：在 `high` 之上新增两档，用于小字与高密度版面，仅 2.5 模型可用。更慢、每张消耗更多 token；脚本现在会打印每次调用的 token 用量

### v0.5.14 新功能

- **ElevenLabs Text Scribe**：仅使用 `scribe_v2` 批量转写音频/视频；支持本地文件或 HTTPS 媒体地址，输出含时间戳与说话人 ID 的 JSON，或 UTF-8 纯文本
- **识别控制**：自动语言检测或语言提示、说话人区分、音频事件标记、词级/字符级时间戳，以及可选的付费关键词提示
- **安装**：复用 `ELEVENLABS_API_KEY`；安装脚本要求 `elevenlabs>=2.54.0`。更新源代码后需重新安装技能，才能同步已安装的副本

### v0.5.15 新功能

- **GPT Image 2.6**：`gpt-image-2.6-flare` 成为 OpenAI 图像的新默认模型——官方称生成速度比 2.5 快约 50%，价格不变；`gpt-image-2.6-sunburst` 在连续多轮编辑中细节更稳定。2.5 模型继续可用
- **Complexity**：`--complexity low|medium|high`（仅 2.6）控制模型渲染前的规划量，与质量档位相互独立。low 适合局部小改，high（服务端默认）适合密集文字和复杂版面
- **动图 GIF 与 SVG**：`-f gif` 配合 `--frame-count` / `--frame-duration-ms` 生成动图，`-f svg` 生成静态矢量图标与插画（仅 2.6 文生图）。SVG 由独立的作者模型绘制，默认 `gpt-6.1-sol`（`--svg-model`），按该模型的 token 价格另计
- **标注引导编辑**：`--markup` 接收一张透明 PNG 标注层，标出第一张输入图中要修改的位置，2.5 与 2.6 模型均可用
- **安装**：安装脚本现要求 `openai>=3.46.0`。更新源代码后需重新安装技能，才能同步已安装的副本

### v0.5.16 新功能

- **网关上的其他图像模型**：`OPENAI_API_BASE` 指向 LiteLLM 这类网关时，GPT Image 脚本还接受 `google/gemini-nano-banana-2.1`、`bytedance-seed/seedream-5-5`、`microsoft/mai-image-2.7` 和 `microsoft/mai-image-2.7-flash`，网关上的图像模型都可以走这一个脚本。这几个模型只接受提示词、尺寸、数量和输出格式；模型返回的格式和请求的不一样时，脚本会按请求的格式重新编码再保存

### v0.5.17 新功能

- **Google Nano Banana 3（`gemini-nano-banana-3`）**：设为默认 Nano Banana 模型，升级要求 `google-genai>=3.8.0`；在 `USE_VERTEX_AI=true` 时自动走 `location="global"`
- **原生透明背景**：新增 `--background auto|opaque|transparent`，输出真 32 位 RGBA 透明 PNG
- **专用图像任务**：新增 `--task upscale`（直接无损构图上采样至 `2K`/`4K`/`8K`）与 `--task svg_layering`（同时保存可编辑 `image/svg+xml` 与扁平 PNG 预览图）
- **二值硬遮罩编辑**：新增 `--mask`，通过 `ImageMetadata`（`BASE_IMAGE` / `MASK`）精确限定编辑区域
- **自定义像素尺寸与思考深度**：新增 `512` / `8K` 档位、自定义 `WIDTHxHEIGHT` 像素尺寸（如 `1536x768`）、`--thinking-level minimal|medium|high`、`--person-generation`、Vertex AI 格式/压缩质量选项，以及多图层输出自动编号保存（适配图层分解与深度/法线/分割等提示词驱动视觉感知）

### v0.6.0 新功能

- [ElevenLabs Voice Design v4](#elevenlabs-voice-design-v4-音色设计) 根据描述生成试听，选定后保存为可复用的 Voice ID。
- [即时声音克隆](#elevenlabs-instant-voice-cloning-即时声音克隆) 支持同一人的多段录音。使用 `list --all-owned` 可查询自己创建的 Voice ID 和平台提供的验证状态。
- [Dubbing v2.5](#elevenlabs-dubbing-v25-跨语言译配) 支持多语言译配、按项目 ID 恢复和 FLAC 音轨下载，可选 WebVTT 字幕和 MP4 成片。
- [Voice Changer v2](#elevenlabs-voice-changer-v2-换声) 支持在保留原语言的情况下替换说话或歌唱的音色。

更新后请重新安装技能以同步本地副本。四个脚本复用 `ELEVENLABS_API_KEY` 和现有 Python 依赖。只有合成 MP4 需要本地 FFmpeg 或 `imageio-ffmpeg`。

### v0.6.1 新功能

- [Seedance](#volcengine-seedance) 默认使用 2.6，保留 720p、5 秒的默认设置。需要复用之前的模型时请指定 `-m doubao-seedance-2-5-260628`。
- 新增 2.6 Flash、2.5 Flash 和 2.5 标准版 4K 输出。使用 `--task-type` 区分参考生成、编辑和延长。
- 重新运行安装脚本可同步技能并升级至 `volcengine-python-sdk>=5.0.64`。沿用 `VOLCENGINE_API_KEY`，请在火山方舟开通所选模型。若模型不可用，脚本不会自动切换到其他模型。

---

## 技能概览

| 技能 | 服务商 | 输入 | 输出 | 使用场景 |
| ---- | ------ | ---- | ---- | -------- |
| Nano Banana | Google | 文字、图片、二值遮罩 | 图像、多图层 PNG、SVG | 高质量图像生成、透明抠图、硬遮罩编辑、图层分解、8K 上采样、可编辑分层 SVG、深度/法线/分割图、图片搜索 Grounding（Nano Banana 3） |
| GPT Image | OpenAI | 文字、图片 | 图像、GIF、SVG | 图像生成、编辑、标注引导编辑、透明背景、动图 GIF 与 SVG（GPT Image 2.6 Flare / Sunburst） |
| Seedream | Volcengine | 文字、图片 | 图像 | 中英文文字渲染、多图融合、组图生成 |
| 千问图像 3.0 | DashScope | 文字、1-3 张图片 | 图像 | 文字渲染、精准编辑、多图融合（邀测） |
| Seedance | Volcengine | 文字、图片、视频、音频 | 视频 | 默认 2.6，支持同步音频和多模态参考。2.6 和 2.5 标准版支持 4K，Flash 用于快速预览 |
| 万相 3.0 | DashScope | 文字、图片、视频、音频、文档、网页 | 视频 | 全能参考视频生成；本技能集中唯一支持把文档或网页变成视频的选项。最长 30 秒 / 30fps |
| 海螺 | MiniMax | 文字、图片、视频、音频 | 视频 | 2K 视频，原生音频，可从参考音频迁移音色 |
| HappyHorse | DashScope | 文字、图片、视频 | 视频 | 物理真实的运动、参考生视频、视频编辑 |
| Veo | Google | 文字、图片 | 视频 | 带音频的视频生成 |
| Sora | OpenAI | 文字、图片 | 视频 | 电影级视频生成 |
| Sound Effects | ElevenLabs | 文字 | 音频 | 音效、环境音 |
| Text-to-Speech | ElevenLabs | 文字 | 音频 | 语音旁白、对话 |
| Voice Design v4 | ElevenLabs | 音色描述、可选试听稿 | MP3 试听、JSON、选定后的 Voice ID | 设计并保存新角色音色 |
| Instant Voice Cloning | ElevenLabs | 一段或多段已授权录音 | Voice ID、验证状态 | 复用说话人的音色 |
| Dubbing v2.5 | ElevenLabs | 音频、视频、HTTPS 媒体地址 | FLAC，可选 WebVTT 和 MP4 | 对白和歌曲的跨语言译配 |
| Voice Changer v2 | ElevenLabs | 说话录音或歌唱干声 | MP3、WAV、Opus | 保留表演，更换音色 |
| Text Scribe | ElevenLabs | 音频、视频、HTTPS 媒体地址 | JSON、文字 | Scribe v2 转写、时间戳、说话人区分 |
| 文字转语音 | DashScope | 文字 | 音频 | 中文/多语言语音、自定义音色 |
| 音色设计 | DashScope | 文字 | 音色 | AI 设计自定义音色 |
| 音色克隆 | DashScope | 音频 | 音色 | 从音频样本克隆音色 |
| 文字转语音 | Volcengine | 文字 | 音频 | 流式合成，支持语音指令、方言、克隆音色 |
| 音色设计 | Volcengine | 文字、图片 | 音色 | 通过文字描述或图片设计音色 |
| 音色克隆 | Volcengine | 音频 | 音色 | 克隆音色，管理/续费音色实例 |
| Music | ElevenLabs | 文字 | 音频 | 背景音乐、歌曲 |
| Lyria Music | Google | 文字、图片 | 音频 | 完整歌曲、短片段、自定义歌词 |
| Tripo 3D | Tripo | 文字、图片、3D 模型 | 3D 模型 | 3D 模型生成、模型导入、骨骼绑定与动画、部件分割、部件补全（GLB、FBX、OBJ） |

---

## 工作原理

当你发起生成请求时，AI 助手会：

1. **选择合适的技能**：根据你的请求选择图像、视频、音频或音乐生成技能
2. **优化你的提示词**：按照该 API 的最佳实践优化提示词（添加镜头术语、光线描述、风格修饰词等）
3. **生成内容**：使用优化后的参数调用对应技能生成内容
4. **报告结果**：告诉你输出文件的位置

你只需要用自然语言描述需求，AI 会自动优化生成任务的提示词以获得最佳效果。语音转文字会保留原始录音及识别内容，除非另有要求，否则不进行提示词改写、翻译或总结。

---

## 图像生成

### Google Gemini (Nano Banana)

最适合：高分辨率图像、原生透明抠图、硬遮罩编辑、图层分解、直接 8K 上采样、可编辑分层 SVG、深度/法线/分割感知图、角色一致性、图片搜索 Grounding

#### 基础文生图

向 AI 助手说：
> "生成一张猫咪戴着巫师帽在魔法图书馆里的写实风格图片"

#### 指定参数

> "创建一张赛博朋克城市夜景的 16:9 横版图片，4K 分辨率"

#### 原生透明抠图与图层分解（Nano Banana 3）

> "生成一个透明背景的二次元魔法药水瓶"
> "把这张角色立绘拆分为透明 RGBA 图层，并自动补全遮挡区域"

#### 硬遮罩编辑、直接上采样与分层 SVG（Nano Banana 3）

> "只在遮罩标注区域内替换成一小盆新鲜罗勒"
> "在不改变构图的前提下把这张插画直接上采样到 4K"
> "生成一个可编辑的分层 SVG 徽标，下方带文字 'ALPINE'"

#### 视觉感知图：深度 / 法线 / 分割（Nano Banana 3）

> "为这张场景图生成 1:1 像素对齐的相机空间 3D 表面法线图和深度图"

#### 图生图（风格迁移）

> "把这张照片转换成吉卜力动画风格，保持构图不变"
> （附上你的图片）

#### 角色一致性

> "使用这些参考图片，创建同一个角色现在坐在咖啡店里的场景"
> （附上 3-5 张参考图片）

#### 图片搜索 Grounding（Nano Banana 3 / 2）

> "生成悉尼歌剧院在黄金时段的写实风格图片，使用图片搜索确保建筑细节准确"

**支持的选项**：

- 模型：`gemini-nano-banana-3`（默认，Nano Banana 3）、`gemini-nano-banana-2.1`、`gemini-3.1-flash-image` / `gemini-3.1-flash-image-preview`（Nano Banana 2）、`gemini-3-pro-image` / `gemini-3-pro-image-preview`（Pro）
- 宽高比：`1:1`、`2:3`、`3:2`、`3:4`、`4:3`、`4:5`、`5:4`、`9:16`、`16:9`、`21:9`，以及 `4:1`、`1:4`、`8:1`、`1:8`（Nano Banana 3 / 2.1 / 2）
- 分辨率：`512`（NB3）、`1K`、`2K`、`4K`、`8K`（NB3），或自定义 `WIDTHxHEIGHT`（仅 NB3，如 `1536x768`）
- 背景模式（`-b`）：`auto`、`opaque`、`transparent`（仅 Nano Banana 3）
- 专用任务（`-t`）：`upscale`（2K/4K/8K）、`svg_layering`（仅 Nano Banana 3）
- 硬遮罩编辑（`--mask`）：传入二值 PNG 遮罩配合 `-i` 底图（仅 Nano Banana 3）
- 思考深度（`--thinking-level`）：`minimal`、`medium`、`high`（仅 Nano Banana 3；拆层与深度/法线/分割推荐 `high`）
- 图片搜索 Grounding（`-s`）：使用 Google 图片搜索的真实照片作为参考（Nano Banana 3 / 2.1 / 2）

---

### OpenAI GPT Image

最适合：快速日常生成（Flare）、精确编辑（Sunburst）、透明背景、图片中的文字、动图 GIF 与 SVG 图标

#### 基础文生图

> "生成一个音乐流媒体服务的现代应用图标，使用渐变色"

#### 透明背景

> "创建一个卡通机器人吉祥物，透明背景，用作贴纸"

alpha 通道是原生生成的，而非事后抠图，所以玻璃、烟雾、细发丝这些难处理的边缘表现更好。默认的 `gpt-image-2.6-flare` 实测出现过实心区域 alpha 为 254 的情况，因此 Claude 会直接启用客户端 alpha 修正；它不会改动本身干净或有意半透明的结果。在 `gpt-image-2.5` 上透明背景是正式功能；Claude 会检查生成文件的 alpha 通道，若本应不透明的区域出现轻微半透明（alpha 250-254），会直接修正已有文件而不是重新生成；烟雾、玻璃这类本就半透明的素材不会被处理。`gpt-image-2` 上的透明背景仍是 preview 功能——Claude 会先提示两个已知瑕疵（不透明区域的 alpha 是 253 而非 255、边缘有一圈淡灰色 halo），并询问是否启用修正。

#### 图像编辑

> "编辑这张照片，把天空换成戏剧性的日落"
> （附上你的图片）

#### 标注引导编辑

> "在我用红圈标出的位置放一盆罗勒"
> （附上照片，以及一张与照片同尺寸、画有标记的透明 PNG）

也可以描述区域，让 Claude 帮你生成标注层。

#### 动图 GIF 与 SVG

> "生成一个红球在灰色地面上弹跳的循环小动图"

> "创建一个带一片绿叶的红苹果 SVG 图标"

两者都仅限 `gpt-image-2.6` 文生图。GIF 的消耗随帧数增加，且可能需要开通预览权限。SVG 由独立的作者模型（默认 `gpt-6.1-sol`）根据参考图绘制，按该模型的价格另计。

#### 多个变体

> "生成 4 种不同的热带鸡尾酒设计，俯视图"

**支持的选项**：

- 模型：`gpt-image-2.6-flare`（默认；最快）、`gpt-image-2.6-sunburst`（最强，多轮编辑更稳定）、`gpt-image-2.5-flare` / `gpt-image-2.5-sunburst`（上一代）、`gpt-image-2`，以及已弃用的 `gpt-image-1.5` / `gpt-image-1` / `gpt-image-1-mini`（OpenAI 下线日期 2026-12-01 / 2026-10-23 / 2026-12-01）。通过兼容网关还可以用：带 `openai/` 前缀的 2.5 / 2.6 模型名、`google/gemini-nano-banana-2.1`、`bytedance-seed/seedream-5-5`、`microsoft/mai-image-2.7` 和 `microsoft/mai-image-2.7-flash`
- 尺寸：
  - `gpt-image-2` / `2.5` / `2.6`：任意 `宽x高`，两边均需为 16 的倍数、长短边比例在 1:3~3:1 之间、长边不超过 `3840`、总像素 655,360~8,294,400（因此 4K `3840x2160` 可用；超过 2560x1440 为实验性）
  - `gpt-image-1.x`：`1024x1024`、`1536x1024`（横版）、`1024x1536`（竖版）
- 质量：`auto`、`high`、`medium`、`low`，另有仅 `gpt-image-2.5` / `2.6` 支持的 `xhigh` 与 `max`（更慢、每张消耗更多 token）
- Complexity：`low`、`medium`、`high`（服务端默认），仅 `gpt-image-2.6`
- 格式：`png`、`jpeg`、`webp`，另有仅 `gpt-image-2.6` 文生图支持的 `gif` 与 `svg`
- 标注：`gpt-image-2.5` / `2.6` 编辑时可传透明 PNG 标注层
- 背景：`auto`、`transparent`、`opaque`——`transparent` 需要 PNG 或 WebP 输出；在 `gpt-image-2.5` / `2.6` 上正式支持，在 `gpt-image-2` 上仍是 preview 功能

---

### Volcengine Seedream

最适合：图片中的中英文文字渲染、多图融合、组图（序列）生成、精准编辑

#### 基础文生图

> "用 Seedream 生成一张春季新茶促销海报，标题用优雅的书法字体写着'春日限定'"

#### 图像编辑

> "把这张照片的天空换成粉紫色晚霞，其他区域保持不变"
> （附上你的图片）

#### 多图融合

> "把图 1 中的人物放到图 2 的雪山场景中，穿上图 3 的红色羽绒服"
> （附上 3 张图片）

#### 组图生成（5.0 lite / 4.5 / 4.0）

> "生成一组 4 张连贯的四格漫画：一只柴犬学习烘焙蛋糕，日系简笔画风格"

#### 联网搜索（5.0 lite）

> "生成最新款旗舰手机的产品渲染图，使用联网搜索确保外观准确"

**支持的选项**：

- 模型：`doubao-seedream-5-0-pro-260628`（默认）、`doubao-seedream-5-0-lite-260128`、`doubao-seedream-4-5-251128`、`doubao-seedream-4-0-250828`
- 尺寸：分辨率档位（`1K`/`2K`/`3K`/`4K`，因模型而异）或指定 `<宽>x<高>` 像素值
- 组图生成：单次请求最多 15 张（仅 5.0 lite / 4.5 / 4.0）
- 联网搜索：实时互联网信息参考（仅 5.0 lite）

---

### DashScope 千问图像 3.0

最适合：中英文文字渲染、精准图像编辑，以及最多三张参考图的多图融合

> 千问图像 3.0 目前处于邀测阶段，使用前需在阿里云百炼模型广场申请开通 `qwen-image-3.0-pro`。

#### 基础文生图

> "用千问图像 3.0 生成一张春季咖啡海报，标题准确写着'SPRING SPECIAL'，暖色自然光，现代杂志排版"

#### 图像编辑

> "把人物服装换成深灰色商务西装，保持面部、发型、姿势和背景不变"
> （附上图片）

#### 多图融合

> "把图 1 中的人物放到图 2 的咖啡店中，穿上图 3 的衬衫，保持人物面部特征不变"
> （附上 3 张图片）

**支持的选项**：

- 模型：`qwen-image-3.0-pro`
- 参考图：1-3 张 JPG/JPEG、PNG、BMP、TIFF、WEBP 或 GIF，每张不超过 10MB
- 尺寸：默认由模型推荐，或指定 `<宽>x<高>`，总像素范围为 `512x512` 至 `2048x2048`
- 输出数量：每次 1-6 张 PNG 图片
- 控制项：提示词智能改写（默认开启）、反向提示词、随机种子和水印
- 配置：`DASHSCOPE_API_KEY`；可通过 `DASHSCOPE_IMAGE_BASE_URL` 指定北京或新加坡业务空间的原生 API 域名

北京与新加坡地域的 API Key 和请求地址相互独立，不能混用。生成链接有效期为 24 小时，技能会立即下载结果。

---

## 视频生成

### Volcengine Seedance

最适合：多模态视频生成、视频编辑/延长、同步音频、产品广告

#### 基础文生视频

> "创建一段猫咪在金色夕阳下沙滩漫步的视频，电影质感"

#### 图生视频（首帧）

> "把这张图片做成动画，猫咪慢慢转头看向镜头"
> （附上你的图片）

#### 首尾帧视频

> "生成一段从冬季场景到夏季场景的平滑过渡视频"
> （附上两张图片）

#### 多模态参考

> "使用图片 1 作为角色，按照视频 1 的运镜方式，使用音频 1 作为背景音乐"
> （附上参考图片、视频、音频）

#### 带对话

> "一位女性手持产品说：'这款面霜质地轻盈，一抹就吸收，太好用了！'"

#### 无声视频

> "创建一段微距镜头露珠从花瓣滑落的无声慢动作视频"

#### 30 秒长镜头（Seedance 2.6 / 2.5）

> "做一段 30 秒一镜到底的视频：清晨的旧书店，店主推开木门，尘埃在晨光中浮动，一位年轻女子走进来，店主指向角落的旧书说'你要找的，一直在那里。'"

#### 音频驱动视频（Seedance 2.6 / 2.5）

> "用这段鼓点生成视频：霓虹灯下的雨夜街道，光斑随节拍明暗起伏"
> （只附上一个音频文件）

#### 模型与参考素材上限

| 模型 | `-m` 模型 ID | 分辨率 | 图片 / 视频 / 音频 |
| --- | --- | --- | --- |
| 2.6（默认） | `doubao-seedance-2-6-261215` | 720p、1080p、4k | 30 / 10 / 10 |
| 2.6 Flash | `doubao-seedance-2-6-flash-261215` | 480p、720p、1080p | 10 / 5 / 5 |
| 2.5 | `doubao-seedance-2-5-260628` | 480p、720p、1080p、4k | 30 / 10 / 10 |
| 2.5 Flash | `doubao-seedance-2-5-flash-261115` | 480p、720p | 10 / 5 / 5 |
| 2.0 | `doubao-seedance-2-0-260128` | 480p、720p、1080p、4k | 9 / 3 / 3 |
| 2.0 Fast / Mini | `doubao-seedance-2-0-fast-260128` / `doubao-seedance-2-0-mini-260615` | 480p、720p | 9 / 3 / 3 |

- 默认 720p、5 秒，生成同步音频。2.6 和 2.5 系列时长 4–30 秒，2.0 系列 4–15 秒。`-d -1` 自动决定时长。参考视频和参考音频分开计算总时长，2.6 和 2.5 系列各限 30 秒，2.0 系列各限 15 秒。
- 支持 `16:9`、`4:3`、`1:1`、`3:4`、`9:16`、`21:9` 和 `adaptive`（默认）。2.6 和 2.5 系列的首帧、首尾帧、编辑和延长任务必须使用 `adaptive`。
- 2.6 和 2.5 系列（含 Flash）都支持仅音频输入和 `--output-format mov`，默认输出 MP4。
- `--priority` 为 0–9。`--expires-after` 为 3600–259200 秒，默认 48 小时。

#### 参考生成、编辑和延长

2.6 和 2.5 系列可通过 `--task-type` 指定意图。`auto` 默认根据提示词和素材判断，`reference` 用至少一份参考素材创作新视频。`edit` 和 `extend` 都需要 `--ref-video`（公网 HTTP(S) 地址或 `asset://` 素材 ID）。编辑时原视频须为 4–30 秒，脚本自动设 `-d -1`，延长时可自行指定时长。提示词请写明对应动作。2.0 系列保持默认 `auto`。

```bash
{python} {skill_dir}/scripts/volcengine-seedance.py "海面日出，镜头缓慢推进" -r 4k -o sunrise.mp4
{python} {skill_dir}/scripts/volcengine-seedance.py "预览海面日出" -m doubao-seedance-2-6-flash-261215 -r 480p -o preview.mp4
{python} {skill_dir}/scripts/volcengine-seedance.py "把@视频1的天空改成晚霞" --task-type edit --ref-video https://example.com/coast.mp4 -o edit.mp4
{python} {skill_dir}/scripts/volcengine-seedance.py "向后延长@视频1，帆船逐渐驶远" --task-type extend --ref-video https://example.com/coast.mp4 -d 8 -o longer.mp4
```

示例中的视频地址请换成可访问的素材。更多用法见 [Seedance 参数参考](../genix/references/volcengine-seedance.md)。

---

### DashScope 万相 3.0

最适合：把文档或网页变成视频、全能参考输入、自适应构图、30 秒时长

#### 基础文生视频

> "做一段 10 秒的视频：清晨的老书店，店主推开木门，尘埃在斜射的光束中浮动，暖色调电影质感"

#### 首帧生视频

> "让这张图动起来，猫先压低前腿蓄力，然后沿草地向画面右侧奔跑"
> （附上你的图片）

#### 首尾帧生视频

> "从这张冬季庭院过渡到这张夏日庭院，积雪消融、枝头抽芽开花"
> （附上两张图片）

#### 多模态参考

> "图1中的女性走进图2的巷道，镜头运动参考视频1的跟拍节奏，脚步与音频1的鼓点同步"
> （附上参考图片、视频、音频）

#### 文档生视频（PPT / PDF）

> "把这份产品 PPT 做成一支 10 秒的极简未来感广告，黑色/银灰/冰蓝主色调，微距展现材质细节，结尾落在 logo 上"
> （提供 pptx 或 pdf 的公网 URL）

#### 网页生视频

> "把这篇文章做成竖屏社交科普短片：开场一句钩子，中段三个要点各配画面，结尾一句总结"
> （提供公开网页的 URL）

#### 智能时长

> "做一段露珠从花瓣滑落的慢动作视频，时长你来定"

**支持的选项**：

- 模型：`wan3.0-video`（默认，标准版）与 `wan3.0-video-prime`（高速版，能力对齐标准版）
- 宽高比：`adaptive`（默认，按输入媒体与意图自动推荐）、`16:9`、`4:3`、`1:1`、`3:4`、`9:16`
- 时长：`2` 到 `30` 秒（默认 `5`），或 `-1` 为智能时长。输出帧率固定 **30fps**
- 分辨率：`480P`、`720P`、`1080P`（默认）
- 音频：默认开启（关闭声音价格相同）
- Prompt 智能改写：默认开启——对短 prompt 提升明显，但会增加耗时，且返回结果只包含原始 prompt
- 多模态输入：最多 10 张参考图、5 个参考视频、5 段参考音频（单个 1-15 秒，每类总时长 ≤15 秒），或 1 个文档（≤50 页），或 1 个网页
- 水印：默认不添加

**注意**：首帧/尾帧输入与参考类输入（参考图/视频/音频、文档、网页）不能在同一请求中混用，文档与网页也不能同时输入。只有图片可以传本地文件——视频、音频、文档必须是公网 URL。prompt 中用中文序号（`图1`、`视频1`、`音频1`）指代参考素材，而不是 HappyHorse 的 `[Image 1]`。公共域名 `dashscope.aliyuncs.com` 即可调用万相 3.0，通常无需额外配置；仅当请求报模型不存在或无权限时才需设置 `DASHSCOPE_WORKSPACE_ID`。即使只生成 2 秒，也需要数分钟。

---

### MiniMax 海螺

最适合：2K 输出、原生同步音频、从参考音频迁移音色

#### 基础文生视频

> "创建一段 10 秒的电影级预告：最后一支舰队跃迁离去，女舰长独自被留在观景窗前"

#### 图生视频（首帧）

> "把这张图片做成动画，镜头缓慢推近背景中的人物，让碗上的蒸汽更浓一些"
> （附上你的图片）

#### 仅尾帧

> "让角色一步步走过走廊，最终精确停在这个画面上"
> （附上一张图片作为尾帧）

#### 首尾帧视频

> "生成一段从冬季场景到夏季场景的平滑过渡视频"
> （附上两张图片）

#### 多模态参考 + 音色迁移

> "角色说'随风而行，自在生活'，音色参考音频 1，人物外观参考图 1，运镜节奏参考视频 1"
> （附上参考图片、视频、音频）

#### 素材映射式产品广告

> "整体氛围与胶片质感参考图 1，人物参考图 2，产品参考图 3，品牌 logo 定版参考图 4，做一条三镜头竖版广告"

**支持的选项**：

- 模型：`MiniMax-H3`（该接口目前唯一的模型）
- 宽高比：`21:9`、`16:9`、`4:3`、`1:1`、`3:4`、`9:16`、`adaptive`——文生视频必须指定具体比例，图生视频恒定跟随输入图片
- 时长：`4` 到 `15` 秒之间的任意整数（默认 `5`）
- 分辨率：仅 `2K`
- 音频：原生同步音频；参考音频可迁移音色
- 多模态输入：最多 9 张参考图片、3 个参考视频、3 段参考音频（合计不超过 12 个素材）

**注意**：每种模式都必须提供文字提示词，图生视频也不例外。首尾帧模式与多模态参考模式不能在同一次请求中混用。

---

### DashScope HappyHorse

最适合：物理真实的运动、参考生视频、编辑已有视频

#### 基础文生视频

> "创建一段体操运动员在平衡木上后空翻的视频，物理真实，动作流畅"

#### 图生视频

> "把这张图片做成动画，人物抬手挥动"
> （附上你的图片）

#### 参考生视频

> "以 [Image 1] 作为角色、[Image 2] 作为服装，让人物走过雨后的街道"
> （附上 1-9 张参考图片）

#### 视频编辑

> "编辑这段视频：把桌上的香水瓶替换为面霜罐，保持运镜和灯光不变"
> （提供视频的公网 URL）

**支持的选项**：

- 模型：根据模式与版本自动推导——`happyhorse-1.1-t2v` / `-i2v` / `-r2v`（默认版本 `1.1`）、`happyhorse-1.0-video-edit`
- 宽高比：`16:9`（默认）、`9:16`、`1:1`、`4:3`、`3:4`、`4:5`、`5:4`、`9:21`、`21:9`——仅文生视频与参考生视频可用
- 时长：`3` 到 `15` 秒（默认 `5`）；视频编辑跟随源视频
- 分辨率：`720P`、`1080P`（默认）
- 水印：默认烧入"Happy Horse"水印，可关闭

**注意**：视频编辑的源视频必须是公网 http(s) URL。图生视频的提示词可选。

---

### Google Veo

最适合：带原生音频的视频、对话、音效

#### 基础文生视频

> "创建一段日落时海浪拍打岩石的视频，8 秒"

#### 带对话和音效

> "生成一段侦探在黑色电影风格办公室里说'在这个城市的所有办公室里，你偏偏走进了我的'的视频，加上窗户上的雨声"

#### 图生视频

> "把这张猫的图片做成动画，让它慢慢转头看向镜头"
> （附上你的图片）

#### 竖版视频 (9:16)

> "创建一段女性微笑的竖版视频，柔和光线，用于社交媒体"

**支持的选项**：

- 模型：`veo-3.1-generate-001`（完整质量）、`veo-3.1-fast-generate-001`（更快）
- 宽高比：`16:9`（横版）、`9:16`（竖版）
- 时长：`4`、`6`、`8` 秒
- 分辨率：`720p`、`1080p`（1080p 仅支持 8 秒 + 16:9）

---

### OpenAI Sora

最适合：电影级画质、流畅动态、艺术风格

#### 基础文生视频

> "创建一段 4 秒的蝴蝶慢动作落在花上的视频"

#### 横版电影风格

> "生成一段 8 秒的航拍镜头，飞越日出时分的雾气山脉"

#### 图生视频

> "使用这张图片，给场景添加轻柔的镜头移动动画"
> （附上你的图片）

#### 高质量 Pro 模型

> "创建一段专业级品质的颜料滴入水中的视频，使用 pro 模型"

**支持的选项**：

- 模型：`sora-2`（快速，默认）、`sora-2-pro`（更高质量）
- 尺寸：`720x1280`（竖版）、`1280x720`（横版）、`1024x1792`、`1792x1024`
- 时长：`4`、`8`、`12` 秒

---

## 音频生成

### ElevenLabs 音效

最适合：环境音、动作音效、氛围音频、游戏音效

#### 单个音效

> "生成雷雨声音效"

#### 循环环境音

> "创建 10 秒的森林氛围音，有鸟叫声，做成无缝循环"

#### 高精度动作音效

> "生成科幻激光枪发射的音效，高提示词影响力以获得准确结果"

#### 电影级音效

> "创建电影级冲击音效，深沉的低音和混响尾音"

**支持的选项**：

- 模型：`eleven_text_to_sound_v2`（默认）
- 时长：0.5 到 30 秒（未指定时自动判断）
- 提示词影响力：0-1（默认 0.3，越高越精确）
- 循环：无缝循环
- 格式：
  - MP3：`mp3_22050_32`、`mp3_44100_64`、`mp3_44100_128`、`mp3_44100_192`
  - PCM：`pcm_16000`、`pcm_22050`、`pcm_44100`、`pcm_48000`
  - Opus：`opus_48000_64`、`opus_48000_128`

---

### ElevenLabs 文字转语音

最适合：旁白、对话、配音、角色声音

#### 基础语音

> "把这段文字转成语音：'欢迎来到 AI 生成内容的未来'"

#### 声音搜索

> "用英式男性旁白声音生成说'你好'的语音"

#### 情感表达（默认 V4 模型）

> "生成带情感标签的语音：'[excited] 天哪，我简直不敢相信我们赢了！'"

参见[提示词最佳实践](../genix/references/elevenlabs-text-speech.md#prompt-best-practices)，了解原稿保留、实验性标签、发音和文本规范化。当前脚本每次只使用一个音色，添加说话人标签不会切换音色。文档或代码维护不代表授权生成付费试听样本。

**支持的选项**：

- 模型：
  - `eleven_v4`：最高音质，90+ 语言，支持音频标签，单次 10,000 字符（默认）
  - `eleven_v4_turbo`：富有表现力的低延迟语音，90+ 语言，单次 10,000 字符
  - `eleven_v3`：上一代表现力模型，70+ 语言，支持音频标签，单次 5,000 字符
  - `eleven_multilingual_v2`：自然语音，29 语言，单次 10,000 字符
  - `eleven_flash_v2_5`：超低延迟 ~75ms
- 声音选择：通过 ID 或搜索查询（如 "British female calm"）
- 声音设置：稳定性（0-1）、相似度（0-1）；语速（0.7-1.2）仅适用于 v3/v2 模型
- 风格：`--style`（0-1）控制原始音色的风格夸张程度；数值风格控制可选择 `-m eleven_multilingual_v2`
- 上下文：`--previous-text` 提供前一段文本以改善衔接，不会重复朗读该文本
- 语言：`--language-code` 指定语言，例如 `en` 或 `zh`；省略时自动检测。`eleven_multilingual_v2` 不支持此参数
- V4 迁移：两个 v4 模型均不接受 `--speed` 和 `--style`，请使用音频标签和标点引导表现方式；需要数值语速或风格控制时显式指定 `-m eleven_multilingual_v2`。V4 不支持 SSML。
- 音频标签（V4 / V4 Turbo / V3）：`[excited]`、`[whispers]`、`[sad]`、`[British accent]` 等
- 格式：
  - MP3：`mp3_22050_32`、`mp3_44100_64`、`mp3_44100_128`、`mp3_44100_192`
  - PCM：`pcm_16000`、`pcm_22050`、`pcm_44100`、`pcm_48000`
  - Opus：`opus_48000_64`、`opus_48000_128`

---

### ElevenLabs Voice Design v4 音色设计

> “用 ElevenLabs 设计一个温暖的普通话女旁白，先给我试听，暂时别保存到账号。”

```bash
{python} {skill_dir}/scripts/elevenlabs-voice-design.py preview "标准普通话女声，三十岁左右，中低音区温暖清晰，语速舒缓，句末自然收住，适合讲述旅行故事。" -o "output/narrator"
```

生成试听会消耗额度。输出目录里有编号的 MP3 和 `previews.json`。可用 `-t` 提供 100–1,000 个字符的试听稿，省略时由服务自动生成。试听阶段不占用账号的音色名额。

例如，选中第 2 个音色后，运行以下命令将它保存为“小沐”。

```bash
{python} {skill_dir}/scripts/elevenlabs-voice-design.py create --manifest "output/narrator/previews.json" --index 2 -n "小沐" --label language=zh
```

保存会使用一个音色名额。将返回的正式 `voice_id` 传给 ElevenLabs 文字转语音或换声脚本的 `-v` 参数。试听阶段的 `generated_voice_id` 仅用于选择候选音色。详见[音色设计参考文档](../genix/references/elevenlabs-voice-design.md)。

### ElevenLabs Instant Voice Cloning 即时声音克隆

> “用 ElevenLabs 根据这两段我自己的录音克隆声音，告诉我是否还需要验证。”

```bash
{python} {skill_dir}/scripts/elevenlabs-voice-clone.py create "take1.wav" "take2.mp3" -n "我的旁白" --label language=zh
```

这条命令会上传录音，在账号里创建一个音色。请使用同一人已授权的清晰录音，建议总长 1–2 分钟，尽量保持音量和语气一致。若 `requires_verification` 为 `true`，须先在 ElevenLabs 完成验证。状态未知时请先在账号里核对。

两个脚本都复用 `.genix.env` 的 `ELEVENLABS_API_KEY`。各自的 `list` 命令分别列出自己的设计音色和即时克隆音色。只查自己创建的全部 Voice ID、排除公共音色和收藏项时，运行以下命令。

```bash
{python} {skill_dir}/scripts/elevenlabs-voice-clone.py list --all-owned
```

录音格式、降噪和验证说明详见[即时声音克隆参考文档](../genix/references/elevenlabs-voice-clone.md)。

---

### ElevenLabs Dubbing v2.5 跨语言译配

> “把 interview.mp4 译配成美式英语和日语，保持原画质，另存两条独立音轨。”

```bash
{python} {skill_dir}/scripts/elevenlabs-dubbing.py "interview.mp4" --source-language zh -t en-US -t ja --video --subtitles -o "output/interview"
```

脚本会把原始音视频或 HTTPS 媒体地址发给 ElevenLabs，每种语言保存一条 FLAC 音轨。`--subtitles` 会在有字幕时保存 WebVTT 文件。`--video` 会复制原视频画面，配上对应的 AAC 音轨，按语言输出 MP4，不修改口型。输出 MP4 需要系统 PATH 中的 FFmpeg，也可以运行 `uv pip install --python "{python}" imageio-ffmpeg` 在 Genix 环境中安装。

**请保留项目 ID。** 创建项目时会预收第一种语言的费用，后续每种语言单独计费。只提交任务时用 `--no-wait`。恢复时将下方 `PROJECT_ID` 替换为实际 ID，省略原始输入参数。这里的本地视频仅用于合成 MP4。

```bash
{python} {skill_dir}/scripts/elevenlabs-dubbing.py --project-id PROJECT_ID -t ja --original-video "interview.mp4" -o "output/interview"
```

恢复时，`-t` 只选取已有的语言。确认需要新增语言或重试失败的语言并接受相应费用时，再使用 `--add-language`。网址输入、语言代码和任务恢复详见[译配参考文档](../genix/references/elevenlabs-dubbing.md)。

### ElevenLabs Voice Changer v2 换声

> “把录音换成低沉的男声，保留原话、语气和停顿。”

```bash
{python} {skill_dir}/scripts/elevenlabs-voice-changer.py "dialogue.wav" -s "deep male" -o "output/line.mp3"
{python} {skill_dir}/scripts/elevenlabs-voice-changer.py "vocals.wav" -v VOICE_ID --mode singing -f wav_48000 -o "output/vocals.wav"
```

翻唱只换音色时使用第二条命令，保留原语言、歌词和原调。输入人声干轨，输出换声后的人声，再与原伴奏另行混音。脚本不自动分离人声或混音。

`-s` 使用工作区内第一个匹配的音色。指定音色时，将 `VOICE_ID` 换成实际 ID。每次转换都会上传录音并按时长计费，单段最长 5 分钟，语言保持不变。歌唱模式建议使用无伴奏干声，说话模式可调整口音、语调和节奏。两个工具都复用 `.genix.env` 中的 `ELEVENLABS_API_KEY`。详见[换声参考文档](../genix/references/elevenlabs-voice-changer.md)。

---

### DashScope 文字转语音

最适合：中文/多语言语音合成、自定义角色音色、游戏对话

#### 基础中文语音

> "用温暖的女声生成中文语音：'各位观众朋友大家好，欢迎收看晚间新闻'"

#### 英文专业配音

> "用 Jennifer 声音生成英文旁白：'Welcome to our product demonstration'"

#### 新闻播报风格

> "用播音员风格朗读这篇文章"

#### 使用自定义音色

> "用我之前设计的游戏角色音色合成这段台词"

**支持的选项**：

- 模型：
  - `qwen-audio-3.0-tts-flash`：当前低延迟千问音频模型（默认音色 `longanhuan_v3.6`）
  - `qwen-audio-3.0-tts-plus`：更高品质千问音频模型（默认音色 `longanlingxin`）
  - `qwen3-tts-flash-realtime`：旧版实时模型（默认音色 `Cherry`）
  - `qwen3-tts-vd-realtime-2025-12-16`：用于音色设计的自定义音色
  - `qwen3-tts-vc-realtime-2026-01-15`：用于音色克隆的自定义音色
- 千问音频音色：`longanhuan_v3.6`、`longjielidou_v3.6`、`loongeva_v3.6`、`loongjohn`、`longanlingxin`、`longanlufeng`
- 音色参数：音量（0-100）、语速（0.5-2.0）、音调（0.5-2.0）
- 格式：PCM、WAV、MP3、Opus
- 采样率：8000、16000、22050、24000、44100、48000 Hz
- 新模型控制项：自然语言 `--instruction`、`--language-hint`、`--seed`、`--ssml`；可在文本中加入 `[excited]`、`[laughing]` 等情感标签

脚本使用千问音频 TTS WebSocket 端点（`/api-ws/v1/inference`）。默认北京公共端点无需业务空间 ID；如需使用业务空间专属域名，设置 `DASHSCOPE_TTS_WS_URL`。请使用北京地域的 DashScope API Key。

---

### DashScope 音色设计

最适合：创建独特的 AI 角色音色、品牌声音、专属旁白

#### 创建专业播音员

> "设计音色：沉稳的中年男性播音员，音色低沉浑厚，富有磁性，语速平稳，吐字清晰，适合用于新闻播报或纪录片解说"

#### 创建甜美女声

> "设计音色：温柔甜美的年轻女性声音，语速适中，适合情感类内容"

#### 创建动漫角色音色

> "设计音色：活泼可爱的儿童声音，大约 8 岁女孩，说话略带稚气，适合动画角色配音"

**音色设计技巧**：

- 具体明确：使用"低沉"、"清脆"、"语速适中"等具体描述词
- 多维度描述：结合性别、年龄、情感、特征
- 避免模糊词：不要用"好听"、"nice"，要描述实际的声音特质
- 说明用途：指定预期用途（新闻、有声书、游戏等）

**支持的选项**：

- 语言：中文、英文、德语、意大利语、葡萄牙语、西班牙语、日语、韩语、法语、俄语
- 输出：音色 ID + 预览音频
- 采样率：8000、16000、24000、48000 Hz
- 格式：MP3、WAV、PCM、Opus

---

### DashScope 音色克隆

最适合：克隆真实人声、保持声音一致性、定制旁白

#### 从音频文件克隆

> "从这段录音克隆一个音色，用作旁白"
> （附上音频文件）

#### 指定语言克隆

> "克隆这段英文录音，用于播客旁白"
> （附上音频文件）

**音频要求**：

- 时长：推荐 10-20 秒（最长 60 秒）
- 格式：WAV（16 位）、MP3 或 M4A
- 文件大小：10 MB 以内
- 质量：清晰人声，无背景音乐/噪音，单声道
- 采样率：推荐 24 kHz 或更高

**支持的选项**：

- 语言：中文、英文、德语、意大利语、葡萄牙语、西班牙语、日语、韩语、法语、俄语
- 目标模型：`qwen-audio-3.0-tts-plus`、`qwen-audio-3.0-tts-flash`、`qwen3-tts-vc-realtime-2026-01-15`（最新）、`qwen3-tts-vc-realtime-2025-11-27`
- 操作：创建、列表、删除

---

### Volcengine 文字转语音

最适合：富有表现力的中文语音、情感旁白、方言、使用克隆/设计音色合成

#### 基础中文合成

> "用火山引擎生成中文语音：'夜色渐浓，城市的灯火次第亮起'"

#### 用语音指令控制情感

> "用怒目圆睁、大声怒吼的语气读这句话：'放肆！我是龙族的女王！'"

> "用颤抖沙哑、带着崩溃与绝望的哭腔读这句话：'我逆转时空九十九次救你……'"

#### 用方言朗读

> "用 Vivi 音色以四川话读这句话：'巴适得板，走嘛一起去吃火锅'"

#### 使用克隆音色合成

> "用我的克隆音色 S_abc12345 朗读这段文稿"

**支持的选项**：

- 音色：豆包 Seed-TTS 2.0 官方音色（`*_uranus_bigtts`）和克隆/设计音色（`S_xxx`，自动路由）
- 语音指令：控制整段的情绪/语气/语速/音量，可引用上文承接语境（官方 2.0 音色与复刻表现力增强版音色，不计费，每次请求仅一条生效）
- 语音标签（CoT）：文本内嵌 `<cot text=急促难耐>…</cot>` 按句控制（仅复刻音色 + `seed-tts-2.0-expressive`）
- 方言：四川话、陕西话、东北话（需支持方言的音色，如 Vivi 2.0）
- 格式：MP3、WAV、PCM、OGG_OPUS；采样率：8000-48000 Hz
- 其他：语速/音量（-50 到 100）、音调（-12 到 12）、`section_id` 跨请求上下文、`<phoneme>` SSML、字级时间戳字幕、末尾静音、Latex 朗读、AIGC 水印

---

### Volcengine 音色设计

最适合：通过文字描述或角色图片创建音色

#### 通过文字描述设计

> "设计一个火山引擎音色：女性，语速中等偏快，语调低沉有力"

#### 通过角色图片设计

> "设计一个匹配这张角色立绘的音色"
> （附上图片）

**音色设计技巧**：

- 描述要具体：覆盖性别、年龄感、音高、语速、音质、风格/角色
- 同时给出图片和文字时，图片优先生效
- 每个 speaker ID 的设计次数有限

**支持的选项**：

- 提示词：文字描述（最多 200 字）或图片（本地文件/URL，最大 10MB）
- 语言：中文、英文
- 输出：试听音频（立即下载；URL 1 小时有效）

---

### Volcengine 音色克隆

最适合：克隆真实人声（声音复刻 2.0）、管理已购音色实例

#### 从音频样本克隆

> "把这段录音克隆到火山引擎音色 S_abc12345"
> （附上音频文件）

#### 查询状态并试听

> "查询 S_abc12345 的训练状态并下载试听音频"

#### 管理音色实例

> "列出我所有的火山引擎音色及到期时间"

**音频要求**：

- 时长：推荐 10-15 秒（过长会被截断）
- 格式：WAV、MP3、OGG、M4A、AAC 或 PCM（24kHz 单声道）；10 MB 以内
- 质量：单人、低噪声、情绪平稳

**支持的选项**：

- 操作：训练、状态查询、升级（V1→V3）、列表、下单、续费
- 语言：中文、英文、日语、西班牙语等 17 种语言
- 其他：降噪、音量归一化控制、试听文本

**计费提示**：`下单` 和 `续费` 会购买/延长付费音色实例，直接从火山引擎账户扣费。后付费自定义音色首次调用合成即视为"转正"并收取音色槽位费。

---

## 语音转文字

### ElevenLabs Text Scribe

最适合：会议录音、访谈、视频台词、多语言音频转写

#### 转写录音

> "使用 Scribe v2 转写这段会议录音，保留说话人 ID 和词级时间戳，保存为 JSON"
> （附上音频或视频文件）

#### 保存纯文本

> "把这段视频中的语音转换成 UTF-8 文本文件，不要标记声音事件"

**支持的选项**：

- 模型：仅 `scribe_v2`（批量转写，不包含实时版或医疗版）
- 输入：非空且小于 5 GB 的本地音频/视频，或可访问的 HTTPS 媒体地址
- 语言：默认自动检测，或通过 `--language-code zh` / `en` 等 ISO-639 代码提示语言
- 说话人：默认开启区分；`--num-speakers 1-32` 设置预计人数上限，`--no-diarize` 关闭说话人标记
- 音频事件：默认标记，可用 `--no-tag-audio-events` 关闭
- 时间戳：`--timestamps-granularity word`（默认）或 `character`
- 关键词：重复使用 `--keyterm "术语"` 提高专有词识别率（最多 1,000 个，每个 1-50 字符、最多 5 个词；API 加收 20%，超过 100 个关键词时最低按 20 秒计费）
- 输出：`-f json`（默认，含时间戳/说话人的结构化结果）或 `-f txt`（仅识别文本）；`-o` 指定路径，默认 `transcript.<format>`
- 认证：复用项目 `.genix.env` 中的 `ELEVENLABS_API_KEY`

```bash
{python} {skill_dir}/scripts/elevenlabs-text-scribe.py "interview.wav" --language-code zh --num-speakers 2 -o "output/interview.json"
{python} {skill_dir}/scripts/elevenlabs-text-scribe.py "scene.mp4" --no-tag-audio-events -f txt -o "scene.txt"
```

该操作会将录音上传至 ElevenLabs（或发送媒体 URL）。转写不需要改写提示词，也不会自动翻译、总结或润色原话；不包含 SRT/VTT 导出或实时麦克风输入。完整限制和示例见[技能参考文档](../genix/references/elevenlabs-text-scribe.md)。

---

## 音乐生成

### ElevenLabs Music

最适合：背景音乐、主题曲、氛围音乐、短音乐

#### 纯乐器音乐

> "创作一段 30 秒的平静钢琴旋律，环境音风格，放松舒缓，纯乐器"

#### 带人声

> "生成一段 60 秒关于夏日恋情的欢快流行歌曲，女声演唱"

#### 指定风格和结构

> "创作电影预告片用的史诗管弦乐，45 秒，开头柔和然后逐渐推向高潮"

#### Lo-fi 背景音乐

> "生成 lo-fi 嘻哈节拍，放松舒缓，黑胶质感，柔和钢琴，适合学习，2 分钟"

**支持的选项**：

- 模型：`music_v2`（默认，人声与编曲更强）、`music_v1`
- 时长：10 到 300 秒（最长 5 分钟）
- 纯乐器：强制仅输出乐器演奏（无 AI 人声）
- 格式：
  - MP3：`mp3_22050_32`、`mp3_44100_64`、`mp3_44100_128`、`mp3_44100_192`
  - PCM：`pcm_16000`、`pcm_22050`、`pcm_44100`、`pcm_48000`
  - Opus：`opus_48000_64`、`opus_48000_128`、`opus_48000_192`

### Google Lyria Music

最适合：完整歌曲、自定义歌词、图片启发音乐、高保真片段

#### 纯乐器音乐

> "创作一段 2 分钟平静的环境音钢琴曲，温柔放松，纯乐器"

#### 带自定义歌词的歌曲

> "写一首流行歌，歌词如下：[Verse 1] 清晨走在空旷的街道上... [Chorus] 我们终会找到回家的路"

#### 图生音乐

> "根据这张日落海滩照片生成音乐，怀旧温暖"

#### 30 秒快速片段

> "创作一段 30 秒高能电子循环，用于游戏菜单，使用 Clip 模型"

**支持的选项**：

- 模型：`lyria-3-pro-preview`（默认，完整歌曲最长 ~3-4 分钟）、`lyria-3-clip-preview`（30 秒片段）
- 纯乐器：强制无人声
- 图片输入：最多 10 张参考图片
- 自定义歌词：使用 `[Verse]`、`[Chorus]`、`[Bridge]` 段落标签
- 时间戳：通过 `[0:00-0:30] 前奏：...` 控制歌曲结构（仅 Pro）
- 输出：MP3（两种模型）、WAV（仅 Pro）
- 歌词：自动返回，可选保存为 `.lyrics.txt` 文件

---

## 3D 模型生成

### Tripo 3D

最适合：游戏素材、产品可视化、角色模型、3D 打印

#### 文生 3D

> "生成一个可爱的卡通猫 3D 模型，大眼睛，坐姿"

#### 高质量文生 3D

> "创建一个精细的中世纪宝箱 3D 模型，有铁条装饰和木纹，详细几何体"

#### 图生 3D

> "把这张产品照片转换成 3D 模型"
> （附上你的图片）

#### 多视图生 3D

> "用我这个角色设计的 4 个角度生成 3D 模型"
> （附上正面、左侧、背面、右侧图片）

#### P2 四边面模型

> "用 P2 模型生成一把低多边形木椅，输出四边面网格"
> （P2-20260801 原生输出四边面拓扑，格式为 FBX，便于绑骨和细分）

#### 导出不同格式

> "创建一个简单椅子的 3D 模型，导出为 FBX 格式用于 Unity"

#### 骨骼绑定与动画

> "给这个猫咪模型绑定骨骼，让它走路和跑步"
> （自动绑骨后，将行走/跑步动画剪辑一起导出为一个 GLB）

#### 给自己的模型绑骨

> "导入我的 character.glb，让它走起来"
> （上传你的模型文件后绑骨并加动画——支持 GLB/OBJ/FBX/STL）

#### 模型部件分割

> "把这个角色模型分割成独立的命名部件"

#### 部件几何补全

> "把分割后部件被遮挡的几何补全，让每个部件都是封闭网格"

**支持的选项**：

- 模型：`v3.1-20260211`（最新，默认）、`v3.0-20250812`、`v2.5-20250123`、`P2-20260801`（低多边形，支持四边面）、`P1-20260311`（低多边形）
- 质量：纹理 `standard`/`detailed`/`extreme`（8K），几何体 `standard`/`detailed`
- 四边面：v3.0+、v3.1 和 P2 支持原生四边面拓扑（输出为 FBX）
- 输出格式：`GLB`（默认）、`GLTF`、`FBX`、`OBJ`、`STL`、`USDZ`、`3MF`
- 面数限制：控制多边形数量以获得游戏可用的模型
- 骨骼绑定：8 种骨架类型（双足/四足/六足/八足/鸟类/蛇形/水生/其他）、Tripo/Mixamo/ActorCore/Unity/Unreal/VRM 规范、16 个预设动画（待机/行走/跑步/跳跃/挥砍/射击等）；绑骨模型按骨架类型自动选择
- 部件分割：粒度 `simple`/`balanced`/`detailed`，可选参考图引导

**最佳实践**：

- 保持提示词简洁："主体 + 1-3 个形容词 + 风格"
- 关注材质（光泽、哑光、金属）而非光线
- 一次只生成一个物体以获得最佳质量
- 使用负向提示词排除不需要的特征
- 对于图片：使用干净的背景，最好预先提取前景

---

## 高级工作流

### 文生图到图生视频流水线

这个工作流演示如何从零开始创建完整场景：

#### 第一步：生成基础图像

> "生成一张雄狮坐在非洲大草原岩石上的写实风格图片，黄金时段光线。16:9 宽高比，高细节。"

AI 会创建图像（如 `lion_savanna.png`）。

#### 第二步：优化图像（可选）

> "编辑图片，添加更戏剧性的光线，远处天空加几只飞鸟"
> （引用生成的图片）

创建优化版本（如 `lion_savanna_v2.png`）。

#### 第三步：制作视频动画

> "使用这张狮子图片，创建 8 秒的视频，狮子慢慢转头，鬃毛随风飘动。添加大草原的环境音。"
> （引用优化后的图片）

最终输出：包含自定义生成内容的完整视频。

---

### 图像编辑到视频流水线

从现有照片开始进行转换：

#### 第一步：风格迁移

> "把这张猫的照片转换成雄伟的油画风格，保持姿势完全一致"
> （附上你的照片）

创建照片的艺术版本。

#### 第二步：动画化艺术品

> "给这幅猫的油画添加动画。细微的动作如呼吸、轻微耳朵抖动，电影级光线。6 秒。"
> （引用风格化的图片）

结果：你的照片变成了一幅活的艺术品。

---

### 多资产制作

为项目创建完整的媒体素材包：

#### 第一步：主视觉图

> "为奇幻 RPG 游戏创建主视觉：一个战士站在火山地形中面对巨龙。史诗级构图，16:9"

#### 第二步：角色肖像

> "使用相同的战士设计，创建只显示上半身的肖像。3:4 宽高比，用于角色选择界面"

#### 第三步：背景音乐

> "创作 60 秒的奇幻游戏 Boss 战斗用史诗管弦乐"

#### 第四步：音效

> "生成龙吼声音效，低沉而恐怖"

#### 第五步：电影预告片

> "使用主视觉图，创建 8 秒的电影级视频。镜头缓缓推向战士，背景中巨龙喷火。不要生成音频"

结果：在一次创作会话中获得完整的游戏素材集，后续可以在后期软件中再精修。

---

### 链式工作流技巧

1. **保持一致性**：创建相关素材时引用之前的输出
   - "使用上一张图片中相同的角色..."
   - "匹配主视觉图的配色..."

2. **渐进式构建**：从基础素材开始，逐步优化
   - 先生成粗略概念
   - 编辑和优化细节
   - 制作动画前最终润色

3. **使用合适的工具**：
   - Google Gemini：最适合初始概念和风格迁移
   - OpenAI GPT：最适合精确编辑和透明素材
   - Volcengine Seedance 默认用 2.6。4K 成片选择标准版，快速预览选择 2.6 Flash。编辑或延长视频请指定 `--task-type edit` 或 `--task-type extend`。
   - DashScope 万相 3.0：把文档或网页变成视频的唯一选项；也适合在单一模型内做全能参考输入与自适应构图
   - MiniMax 海螺：需要 2K 输出或从参考音频迁移音色时使用
   - DashScope HappyHorse：追求物理真实的运动时使用
   - Google Veo：需要视频带音频时使用
   - OpenAI Sora：追求电影级画质时使用

4. **保存中间结果**：每一步都保留版本以保持灵活性
   - `concept_v1.png` → `concept_v2.png` → `final.png` → `animated.mp4`

5. **匹配宽高比**：确保图片宽高比与目标视频匹配
   - 16:9 图片 → 16:9 或 1280x720 视频
   - 9:16 图片 → 9:16 或 720x1280 视频

---

## 故障排除

### API 密钥问题

**错误**："API key not found" 或 "Authentication failed"

- 检查项目根目录是否存在 `.genix.env` 文件
- 确认 API 密钥正确复制（没有多余空格）
- 确保设置了正确的环境变量
- 如果从 v0.1 升级，请将 `.env` 重命名为 `.genix.env`

### 生成失败

**错误**："Content policy violation"

- 避免生成真人面孔
- 检查提示词中是否有版权内容
- 查看平台内容政策

**错误**："Rate limit exceeded"

- 等待几分钟后重试
- 考虑升级 API 套餐以获得更高限额

### 安装问题

**错误**：安装后找不到 "uv"

- 重启终端/IDE
- 检查 `~/.local/bin` 是否在 PATH 中

**错误**："Python 3.14 not found"

- 手动运行 `uv python install 3.14`
- 或修改安装脚本使用可用的 Python 版本

---

## 获取帮助

- **GitHub Issues**：报告 bug 或请求功能
