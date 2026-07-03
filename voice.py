"""Generate Hinglish narration audio per scene with edge-tts (free).

A Hindi neural voice (e.g. hi-IN-MadhurNeural) reading Roman-script Hinglish gives a
natural desi delivery. Returns (audio_path, duration_seconds) per scene.
"""
from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path

import edge_tts

import config


def _duration_seconds(path: Path) -> float:
    """Probe an audio file's duration with ffprobe."""
    out = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


async def _synthesize(text: str, dest: Path) -> None:
    communicate = edge_tts.Communicate(
        text,
        voice=config.TTS_VOICE,
        rate=config.TTS_RATE,
        pitch=config.TTS_PITCH,
    )
    await communicate.save(str(dest))


def generate_voiceovers(scenes: list[dict], out_dir: Path) -> list[tuple[Path, float]]:
    out_dir.mkdir(parents=True, exist_ok=True)
    results: list[tuple[Path, float]] = []

    for i, scene in enumerate(scenes):
        dest = out_dir / f"scene_{i:02d}.mp3"
        asyncio.run(_synthesize(scene["narration"], dest))
        dur = _duration_seconds(dest)
        results.append((dest, dur))
        print(f"  scene {i}: audio {dur:.1f}s")

    total = sum(d for _, d in results)
    print(f"  total narration: {total:.1f}s")
    if total > config.MAX_TOTAL_SECONDS:
        raise RuntimeError(
            f"Narration is {total:.1f}s, over the {config.MAX_TOTAL_SECONDS}s Shorts "
            "ceiling. Ask Claude for a shorter script (fewer words)."
        )
    return results


if __name__ == "__main__":
    demo = [{"narration": "Namaste doston, aaj ki sabse badi AI news!"}]
    print(generate_voiceovers(demo, config.BUILD_DIR / "audio"))
