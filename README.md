# AI News Shorts Automation (Free)

Fully hands-off daily YouTube Shorts about the latest AI news, in Hinglish, for
**Sharma ji ka Gyan & Tricks**. Everything runs free on GitHub Actions.

Pipeline (once per day):

```
RSS feeds ──▶ Claude picks best story + writes Hinglish script & scenes
          ──▶ Pollinations.ai generates one vertical image per scene
          ──▶ edge-tts generates Hindi-voice narration per scene
          ──▶ ffmpeg = Ken Burns + burned captions + optional music ──▶ short.mp4
          ──▶ YouTube Data API uploads as a public Short
```

Only paid piece is the Claude API (cents per video). Everything else is free.

## Repo layout

| Path | Role |
|---|---|
| `config.py` | All settings + env vars (feeds, voice, video, secrets) |
| `src/news.py` | Fetch + filter recent AI news from RSS |
| `src/script_gen.py` | Claude: pick story, write Hinglish script/scenes, metadata |
| `src/images.py` | Pollinations.ai image per scene (1080×1920) |
| `src/voice.py` | edge-tts Hindi narration per scene |
| `src/assemble.py` | ffmpeg: Ken Burns, sync, captions, music → mp4 |
| `src/upload.py` | Upload to YouTube |
| `main.py` | Orchestrates the whole run |
| `tools/get_youtube_token.py` | One-time helper for the YouTube refresh token |
| `.github/workflows/daily.yml` | Daily cron on GitHub Actions |

## Setup

### 1. Local test run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
sudo apt-get install -y ffmpeg fonts-dejavu-core   # macOS: brew install ffmpeg

cp .env.example .env      # fill in ANTHROPIC_API_KEY
export ANTHROPIC_API_KEY=sk-ant-...
export UPLOAD=false        # build only, don't upload

python main.py
# → output/short_YYYY-MM-DD.mp4 + .json
```

### 2. YouTube credentials (one time)
1. [Google Cloud Console](https://console.cloud.google.com/) → new project → enable
   **YouTube Data API v3**.
2. Create an **OAuth client ID** of type **Desktop app**. Note client id/secret.
3. Get a refresh token:
   ```bash
   pip install google-auth-oauthlib
   YT_CLIENT_ID=... YT_CLIENT_SECRET=... python tools/get_youtube_token.py
   ```
   Log in with the **channel's** Google account, approve, and copy the printed
   `YT_REFRESH_TOKEN`.

### 3. GitHub Actions (the automation)
Push this repo to GitHub, then under **Settings → Secrets and variables → Actions**
add repository secrets:

| Secret | Value |
|---|---|
| `ANTHROPIC_API_KEY` | your Claude API key |
| `YT_CLIENT_ID` | from step 2 |
| `YT_CLIENT_SECRET` | from step 2 |
| `YT_REFRESH_TOKEN` | from step 2 |
| `CLAUDE_MODEL` | *(optional)* e.g. `claude-sonnet-4-5` |
| `YT_PRIVACY` | *(optional)* `public` / `unlisted` / `private` |

The workflow runs daily at **03:30 UTC (09:00 IST)**. Change the `cron:` line in
`.github/workflows/daily.yml` to adjust. Use the **Actions → Run workflow** button
to trigger a manual test run.

## Notes & knobs

- **Model string** — `CLAUDE_MODEL` defaults to `claude-sonnet-4-5`; set it to any
  model you have access to. Current list: https://docs.claude.com/en/docs/about-claude/models
- **Voice** — `TTS_VOICE=hi-IN-MadhurNeural` (male) or `hi-IN-SwaraNeural` (female).
  A Hindi neural voice reading Roman-script Hinglish sounds natural and desi.
- **Background music** — drop a royalty-free `assets/music.mp3` and it's auto-mixed
  at low volume; omit it and the step is skipped.
- **Length guard** — if narration exceeds ~58s the run aborts and asks for a shorter
  script, so you never publish an over-length Short.
- **Free-tier fit** — a run takes only a few minutes of Actions time; well within
  the free monthly allowance for a private repo.

## Common pitfalls

- *Pollinations timeout*: images are rendered on request; `images.py` retries 3×.
  Occasional feed/image hiccups just fail that run — the next day's run is unaffected.
- *YouTube quota*: uploads cost ~1600 quota units; the default 10,000/day quota is
  plenty for one video daily.
- *Captions font*: the workflow installs `fonts-dejavu-core`. To use another font,
  change the `Fontname` in `src/assemble.py` and install it in the workflow.
- *Fair use*: scripts are AI-summaries of headlines; the description credits the
  source. Keep it to facts, as the prompt instructs.
