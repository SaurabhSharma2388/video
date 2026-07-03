"""Central configuration. Everything tunable lives here or in environment variables."""
import os
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = Path(__file__).parent
BUILD_DIR = ROOT / "build"          # per-run working files (images, audio, clips)
ASSETS_DIR = ROOT / "assets"        # optional background music, fonts
OUTPUT_DIR = ROOT / "output"        # final .mp4 + metadata.json
MUSIC_FILE = ASSETS_DIR / "music.mp3"   # optional; skipped automatically if missing

# ---------------------------------------------------------------------------
# Anthropic / Claude
# ---------------------------------------------------------------------------
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
# Model string is configurable so you can point it at whatever you have access to.
# Check the current list at https://docs.claude.com/en/docs/about-claude/models
# Good defaults: a fast, cheap model is plenty for this task.
CLAUDE_MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-5")

# ---------------------------------------------------------------------------
# News sourcing
# ---------------------------------------------------------------------------
RSS_FEEDS = [
    "https://techcrunch.com/category/artificial-intelligence/feed/",
    "https://venturebeat.com/category/ai/feed/",
    "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml",
    "https://www.artificialintelligence-news.com/feed/",
    "https://blog.google/technology/ai/rss/",
]
# How far back to consider a story "recent" (hours).
NEWS_WINDOW_HOURS = int(os.environ.get("NEWS_WINDOW_HOURS", "30"))
# Max stories to hand to Claude for selection.
MAX_CANDIDATES = int(os.environ.get("MAX_CANDIDATES", "25"))

# ---------------------------------------------------------------------------
# Voice (edge-tts) — Hindi neural voice reading Roman-script Hinglish
# ---------------------------------------------------------------------------
# hi-IN-MadhurNeural (male), hi-IN-SwaraNeural (female)
TTS_VOICE = os.environ.get("TTS_VOICE", "hi-IN-MadhurNeural")
TTS_RATE = os.environ.get("TTS_RATE", "+8%")     # slightly brisk for Shorts pacing
TTS_PITCH = os.environ.get("TTS_PITCH", "+0Hz")

# ---------------------------------------------------------------------------
# Video
# ---------------------------------------------------------------------------
WIDTH = 1080
HEIGHT = 1920
FPS = 30
MAX_TOTAL_SECONDS = 58        # hard ceiling; pipeline aborts if narration exceeds this
MUSIC_VOLUME = float(os.environ.get("MUSIC_VOLUME", "0.10"))

# ---------------------------------------------------------------------------
# Pollinations image generation (free, no key)
# ---------------------------------------------------------------------------
POLLINATIONS_URL = "https://image.pollinations.ai/prompt/{prompt}"
IMAGE_STYLE_SUFFIX = (
    ", cinematic, highly detailed, dramatic lighting, vertical composition, "
    "9:16 aspect ratio, professional tech news illustration, no text, no watermark"
)

# ---------------------------------------------------------------------------
# YouTube upload
# ---------------------------------------------------------------------------
YT_CLIENT_ID = os.environ.get("YT_CLIENT_ID", "")
YT_CLIENT_SECRET = os.environ.get("YT_CLIENT_SECRET", "")
YT_REFRESH_TOKEN = os.environ.get("YT_REFRESH_TOKEN", "")
YT_CATEGORY_ID = os.environ.get("YT_CATEGORY_ID", "28")   # 28 = Science & Technology
YT_PRIVACY = os.environ.get("YT_PRIVACY", "public")        # public | unlisted | private
# Set UPLOAD=false to build the video but skip uploading (useful for testing).
DO_UPLOAD = os.environ.get("UPLOAD", "true").lower() != "false"
