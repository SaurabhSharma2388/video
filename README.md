# 🎬 AI News Shorts Automation – End-to-End Generative AI Video Pipeline

> A fully automated pipeline that finds the day's most important AI news, writes a script with an LLM, generates visuals and voice-over, edits the video and publishes it to YouTube with no manual work.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Claude API](https://img.shields.io/badge/LLM-Claude%20API-D97757)
![FFmpeg](https://img.shields.io/badge/Video-FFmpeg-007808?logo=ffmpeg&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white)
![YouTube API](https://img.shields.io/badge/Publish-YouTube%20Data%20API-FF0000?logo=youtube&logoColor=white)

## 📌 Overview

Creating a short news video every day normally takes hours: reading the news, writing a script, finding images, recording narration, editing and uploading. This project automates the whole workflow with Generative AI. It runs once a day on a schedule and produces a vertical (9:16) YouTube Short of under 60 seconds about the latest AI news.

The only paid component is the LLM API call (a few cents per video). Image generation, text-to-speech, video editing and hosting all use free services.

## 🏗️ Architecture

```mermaid
flowchart LR
    A[⏰ GitHub Actions<br/>daily schedule] --> B[📰 news.py<br/>Fetch AI news<br/>from RSS feeds]
    B --> C[🧠 script_gen.py<br/>Claude LLM picks the<br/>top story and writes<br/>a scene-by-scene script]
    C --> D[🖼️ images.py<br/>One 1080×1920 image<br/>per scene]
    C --> E[🎙️ voice.py<br/>edge-tts narration<br/>per scene]
    D --> F[🎞️ assemble.py<br/>FFmpeg: Ken Burns motion,<br/>captions, music, sync]
    E --> F
    F --> G[📦 short.mp4<br/>+ metadata.json]
    G --> H[📤 upload.py<br/>YouTube Data API]
```

### How a run works

```mermaid
sequenceDiagram
    participant S as Scheduler
    participant N as News fetcher
    participant L as LLM (Claude)
    participant M as Media generators
    participant V as Video assembler
    participant Y as YouTube
    S->>N: Trigger daily run
    N->>N: Collect stories from the last 30 hours (up to 25 candidates)
    N->>L: Send candidate headlines
    L-->>N: Best story, script scenes, title, description, tags
    N->>M: Image prompt and narration text for each scene
    M-->>V: Scene images and audio clips
    V->>V: Sync clips, add motion and captions, stay under 58 s
    V->>Y: Upload video with metadata
    Y-->>S: Published Short
```

## ✨ Key features

- **LLM story selection and scriptwriting** – the model ranks candidate stories, picks the most relevant one and writes a short, engaging script split into scenes, plus the YouTube title, description and tags
- **AI-generated visuals** – one cinematic vertical image per scene, prompted from the script
- **Neural text-to-speech** – natural narration with configurable voice, speed and pitch
- **Automated video editing** – FFmpeg adds Ken Burns zoom/pan motion, burned-in captions and optional background music, with a hard 58-second limit
- **Hands-off publishing** – uploads straight to YouTube through the YouTube Data API
- **Fully configurable** – feeds, voice, resolution, model and privacy settings live in `config.py` or environment variables

## 🧰 Tech stack

| Layer | Tools |
|---|---|
| Language | Python 3.11 |
| LLM | Anthropic Claude API |
| News ingestion | RSS feeds (TechCrunch, VentureBeat, The Verge, AI News, Google AI Blog) |
| Images | Pollinations.ai text-to-image |
| Voice | Microsoft edge-tts |
| Video | FFmpeg |
| Publishing | YouTube Data API v3 (OAuth refresh token) |
| Scheduling | GitHub Actions (cron) |

## 📂 Project structure

| File | Purpose |
|---|---|
| `main.py` | Orchestrates the full pipeline |
| `config.py` | All settings and environment variables |
| `news.py` | Fetches and filters recent AI news from RSS |
| `script_gen.py` | LLM story selection, script, scenes and metadata |
| `images.py` | Generates one image per scene |
| `voice.py` | Generates narration per scene |
| `assemble.py` | Builds the final video with FFmpeg |
| `upload.py` | Uploads the video to YouTube |
| `get_youtube_token.py` | One-time helper to get a YouTube refresh token |
| `daily.yml` | GitHub Actions workflow for the daily schedule |

## ⚙️ Getting started

```bash
git clone https://github.com/SaurabhSharma2388/video.git
cd video
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
sudo apt-get install -y ffmpeg          # macOS: brew install ffmpeg

cp .env.example .env                    # add your API keys
python main.py                          # set UPLOAD=false to test without publishing
```

**Required environment variables:** `ANTHROPIC_API_KEY`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`

To run it every day, move `daily.yml` into `.github/workflows/` and add the same values as GitHub repository secrets.

## 💡 What this project demonstrates

- Designing a multi-step **Generative AI pipeline** that chains an LLM with image, speech and video tools
- **Prompt engineering** for structured LLM output (scenes, titles, tags)
- Production concerns: configuration, secrets management, time limits and scheduled automation with CI/CD

## 👤 Author

**Saurabh Sharma** – Senior Data Scientist & Generative AI Engineer
[LinkedIn](https://www.linkedin.com/in/saurabh-sharma-data-scientist/) · [GitHub](https://github.com/SaurabhSharma2388)
