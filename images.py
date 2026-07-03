"""Generate one vertical AI image per scene using Pollinations.ai (free, no API key)."""
from __future__ import annotations

import time
import urllib.parse
from pathlib import Path

import requests

import config


def _build_url(prompt: str, seed: int) -> str:
    full = f"{prompt}{config.IMAGE_STYLE_SUFFIX}"
    encoded = urllib.parse.quote(full, safe="")
    base = config.POLLINATIONS_URL.format(prompt=encoded)
    params = {
        "width": config.WIDTH,
        "height": config.HEIGHT,
        "nologo": "true",
        "seed": seed,
        "model": "flux",
    }
    return f"{base}?{urllib.parse.urlencode(params)}"


def generate_images(scenes: list[dict], out_dir: Path) -> list[Path]:
    """Download one image per scene. Returns list of image paths (scene order)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []

    for i, scene in enumerate(scenes):
        dest = out_dir / f"scene_{i:02d}.jpg"
        url = _build_url(scene["image_prompt"], seed=1000 + i)

        ok = False
        for attempt in range(1, 4):
            try:
                # Pollinations renders on request; give it generous time.
                resp = requests.get(url, timeout=120)
                resp.raise_for_status()
                if not resp.content or len(resp.content) < 2000:
                    raise ValueError("empty/too-small image response")
                dest.write_bytes(resp.content)
                ok = True
                print(f"  scene {i}: image saved ({len(resp.content)//1024} KB)")
                break
            except Exception as e:
                print(f"  scene {i}: attempt {attempt} failed ({e}); retrying...")
                time.sleep(5 * attempt)

        if not ok:
            raise RuntimeError(f"Could not generate image for scene {i}")
        paths.append(dest)

    return paths


if __name__ == "__main__":
    demo = [{"image_prompt": "a glowing humanoid robot reading a newspaper at dawn"}]
    print(generate_images(demo, config.BUILD_DIR / "images"))
