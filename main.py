"""End-to-end daily pipeline: news -> Claude script -> images -> voice -> video -> upload."""
from __future__ import annotations

import json
import shutil
import sys
from datetime import datetime

import config
from src.news import fetch_recent_news
from src.script_gen import generate_script
from src.images import generate_images
from src.voice import generate_voiceovers
from src.assemble import assemble_video


def _reset_build() -> None:
    if config.BUILD_DIR.exists():
        shutil.rmtree(config.BUILD_DIR)
    config.BUILD_DIR.mkdir(parents=True, exist_ok=True)


def main() -> int:
    stamp = datetime.now().strftime("%Y-%m-%d")
    print(f"=== AI News Shorts run {stamp} ===")
    _reset_build()
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/6] Fetching news...")
    news = fetch_recent_news()
    if not news:
        print("No recent news found. Exiting without error.")
        return 0

    print("[2/6] Writing script with Claude...")
    script = generate_script(news)

    print("[3/6] Generating images...")
    images = generate_images(script["scenes"], config.BUILD_DIR / "images")

    print("[4/6] Generating voiceover...")
    audio = generate_voiceovers(script["scenes"], config.BUILD_DIR / "audio")

    print("[5/6] Assembling video...")
    video_path = config.OUTPUT_DIR / f"short_{stamp}.mp4"
    assemble_video(script["scenes"], images, audio, video_path)

    # Save metadata alongside the video.
    meta_path = config.OUTPUT_DIR / f"short_{stamp}.json"
    meta_path.write_text(json.dumps(script, indent=2, ensure_ascii=False))

    print("[6/6] Uploading...")
    if config.DO_UPLOAD:
        from src.upload import upload_video
        url = upload_video(video_path, script)
        print(f"Done. {url}")
    else:
        print(f"UPLOAD=false — skipped. Video at {video_path}")

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print(f"FATAL: {e}", file=sys.stderr)
        sys.exit(1)
