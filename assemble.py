"""Assemble images + per-scene voiceover + burned-in captions into one vertical MP4.

Pipeline:
  1. For each scene, build a clip: image -> Ken Burns (slow zoom) -> muxed with its
     voiceover, so the clip length == the voiceover length (perfect A/V sync).
  2. Concat all scene clips into one base video.
  3. Burn captions (ASS subtitles timed to each scene) and, if assets/music.mp3
     exists, mix a low-volume background track. Output final <60s MP4.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import config


def _run(cmd: list) -> None:
    subprocess.run([str(c) for c in cmd], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def _ass_time(t: float) -> str:
    cs = int(round(t * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _ass_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "(").replace("}", ")").replace("\n", " ")


def _build_scene_clip(image: Path, audio: Path, dur: float, idx: int,
                      out: Path) -> None:
    """One scene: Ken Burns zoom over the image, length locked to the voiceover."""
    frames = max(1, round(dur * config.FPS))
    # Alternate zoom-in / zoom-out for visual variety.
    if idx % 2 == 0:
        z = f"min(zoom+0.0012,1.20)"
    else:
        z = f"if(eq(on,0),1.20,max(zoom-0.0010,1.0))"

    vf = (
        f"scale={config.WIDTH}:{config.HEIGHT}:force_original_aspect_ratio=increase,"
        f"crop={config.WIDTH}:{config.HEIGHT},"
        f"scale={config.WIDTH*2}:{config.HEIGHT*2},"
        f"zoompan=z='{z}':d={frames}:"
        f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"s={config.WIDTH}x{config.HEIGHT}:fps={config.FPS},"
        f"setsar=1,format=yuv420p"
    )
    _run([
        "ffmpeg", "-y",
        "-loop", "1", "-i", image,
        "-i", audio,
        "-filter_complex", f"[0:v]{vf}[v]",
        "-map", "[v]", "-map", "1:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "128k", "-ar", "44100",
        "-r", config.FPS, "-t", f"{dur:.3f}",
        out,
    ])


def _write_ass(scenes: list[dict], durations: list[float], path: Path) -> None:
    """Bottom-centered, bold, outlined captions timed to each scene."""
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {config.WIDTH}
PlayResY: {config.HEIGHT}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: Cap,DejaVu Sans,64,&H00FFFFFF,&H00000000,&H90000000,1,1,4,2,2,80,80,220

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    t = 0.0
    for scene, dur in zip(scenes, durations):
        start, end = t, t + dur
        text = _ass_escape(scene["narration"])
        lines.append(f"Dialogue: 0,{_ass_time(start)},{_ass_time(end)},Cap,,0,0,0,,{text}")
        t = end
    path.write_text("\n".join(lines), encoding="utf-8")


def assemble_video(scenes: list[dict], images: list[Path],
                   audio: list[tuple[Path, float]], out_file: Path) -> Path:
    build = config.BUILD_DIR
    build.mkdir(parents=True, exist_ok=True)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    durations = [d for _, d in audio]

    # 1. per-scene clips ----------------------------------------------------
    clips: list[Path] = []
    for i, (scene, img, (aud, dur)) in enumerate(zip(scenes, images, audio)):
        clip = build / f"clip_{i:02d}.mp4"
        _build_scene_clip(img, aud, dur, i, clip)
        clips.append(clip)
        print(f"  clip {i}: {dur:.1f}s")

    # 2. concat -------------------------------------------------------------
    concat_list = build / "concat.txt"
    concat_list.write_text("".join(f"file '{c.resolve()}'\n" for c in clips))
    base = build / "base.mp4"
    _run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_list,
          "-c", "copy", base])

    # 3. captions (+ optional music) ---------------------------------------
    ass = build / "captions.ass"
    _write_ass(scenes, durations, ass)
    # ASS filter needs the path escaped for ffmpeg's filter parser.
    ass_arg = str(ass).replace("\\", "/").replace(":", "\\:")

    if config.MUSIC_FILE.exists():
        print("  mixing background music")
        _run([
            "ffmpeg", "-y",
            "-i", base,
            "-stream_loop", "-1", "-i", config.MUSIC_FILE,
            "-filter_complex",
            f"[0:v]ass='{ass_arg}'[v];"
            f"[1:a]volume={config.MUSIC_VOLUME}[m];"
            f"[0:a][m]amix=inputs=2:duration=first:dropout_transition=0[a]",
            "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-c:a", "aac", "-b:a", "160k", "-shortest",
            out_file,
        ])
    else:
        _run([
            "ffmpeg", "-y", "-i", base,
            "-vf", f"ass='{ass_arg}'",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-c:a", "copy",
            out_file,
        ])

    total = sum(durations)
    print(f"  final video: {out_file} ({total:.1f}s)")
    return out_file
