#!/usr/bin/env python3
"""Reproducible renderer for the redesigned M03 (NyxID) chapter.

Runs audio synthesis/mastering, browser CDP frame rendering, and sample-locked
H.264/AAC muxing. Preview mode generates a contact sheet of selected frames.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CINEMA = HERE.parent
if str(CINEMA) not in sys.path:
    sys.path.insert(0, str(CINEMA))
from common import REPO, WORK, chrome_path, voice_python
from redesign.prepare_m03_assets import CROP_SPECS, OFFICIAL_SVGS, VERBATIM_STILLS

FRAME_SAMPLES = 1600
FONTS = ("NotoSansSC-Regular.otf", "NotoSansSC-Bold.otf", "JetBrainsMono-Regular.ttf", "JetBrainsMono-Bold.ttf")


def prepare_render_inputs(out_root: Path) -> None:
    assets = out_root / "assets"
    names = {
        "brand": OFFICIAL_SVGS[:2],
        "stills_clean": CROP_SPECS,
        "stills": VERBATIM_STILLS,
    }
    missing = [f"{folder}/{name}" for folder, files in names.items() for name in files
               if not (assets / folder / name).is_file()]
    if missing:
        raise ValueError("Run prepare_m03_assets.py with --assets-root "
                         f"{assets} and --stills-dirs. Missing: " + ", ".join(missing))
    fonts = assets / "fonts"
    sources = {name: REPO / ".cache/fonts" / name for name in FONTS if not (fonts / name).is_file()}
    if any(not path.is_file() for path in sources.values()):
        raise ValueError("Run tools/fetch-fonts.sh to prepare the M03 scene fonts")
    fonts.mkdir(parents=True, exist_ok=True)
    for name, path in sources.items():
        shutil.copyfile(path, fonts / name)


def sync_timeline_js(out_dir: Path) -> dict:
    tl_path = out_dir / "timeline.json"
    raw = tl_path.read_text(encoding="utf-8")
    (out_dir / "timeline_data.js").write_text(f"window.__TIMELINE__ = {raw};\n", encoding="utf-8")
    return json.loads(raw)


def render_chapter(
    chapter: str,
    out_root: Path,
    cdp_script: Path = HERE / "render_cdp.mjs",
    gpu: bool = True,
    preview_frames: str | None = None,
) -> Path:
    ch = chapter.lower()
    out_dir = out_root / ch
    out_dir.mkdir(parents=True, exist_ok=True)
    scene_src = HERE / f"{ch}_scene.html"
    scene_dst = out_dir / "scene.html"
    shutil.copyfile(scene_src, scene_dst)
    shutil.copyfile(HERE / "motion-kit.mjs", out_dir / "motion-kit.mjs")
    tl = sync_timeline_js(out_dir)
    env = os.environ.copy()
    if browser := chrome_path():
        env["CHROME_BIN"] = str(browser)

    cmd = [
        "node", str(cdp_script),
        "--html", str(scene_dst),
        "--timeline", str(out_dir / "timeline.json"),
        "--settle-rafs", "1",
    ]
    if gpu:
        cmd.append("--gpu")

    if preview_frames:
        sheet = out_dir / "preview_sample.png"
        cmd.extend(["--frames", preview_frames, "--contact-sheet", str(sheet), "--contact-cols", "3"])
        subprocess.run(cmd, env=env, check=True)
        return sheet

    picture = out_dir / "picture.mp4"
    final_mp4 = out_dir / "final.mp4"
    samples = int(tl["total_frames"]) * FRAME_SAMPLES
    cmd.extend([
        "--video", str(picture),
        "--format", "jpeg", "--jpeg-quality", "96",
        "--codec", "libx264", "--crf", "17", "--preset", "medium",
    ])
    subprocess.run(cmd, env=env, check=True)
    subprocess.run([
        "ffmpeg", "-y", "-nostdin", "-v", "error",
        "-i", str(picture),
        "-i", str(out_dir / "mix.wav"),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy",
        "-af", f"apad=whole_len={samples},atrim=end_sample={samples}",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-movie_timescale", "48000", "-video_track_timescale", "48000",
        "-movflags", "+faststart",
        "-metadata", f"title={tl['title']}",
        str(final_mp4),
    ], check=True)
    picture.unlink(missing_ok=True)
    return final_mp4


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", type=Path, default=WORK / "redesign")
    ap.add_argument("--model-dir", type=Path, default=REPO / ".cache/film/models")
    ap.add_argument("--score", type=Path, default=REPO / "books/launch-keynote/films/virtual-launch-2026/music/score.mp3")
    ap.add_argument("--cdp-script", type=Path, default=HERE / "render_cdp.mjs")
    ap.add_argument("--chapters", nargs="+", default=["M03"], choices=["M03"])
    ap.add_argument("--skip-audio", action="store_true")
    ap.add_argument("--preview-frames", help="Comma-separated frame indices for quick style sample")
    ap.add_argument("--no-gpu", action="store_true")
    args = ap.parse_args(argv)
    try:
        prepare_render_inputs(args.out_root)
    except ValueError as error:
        ap.error(str(error))

    if not args.skip_audio:
        subprocess.run([
            voice_python(), str(HERE / "build_audio.py"),
            "--spec", str(HERE / "cues_spec.json"),
            "--model-dir", str(args.model_dir),
            "--score", str(args.score),
            "--out-root", str(args.out_root),
            "--chapters", *args.chapters,
        ], check=True)

    for ch in args.chapters:
        result = render_chapter(ch, args.out_root, args.cdp_script, gpu=not args.no_gpu, preview_frames=args.preview_frames)
        print(f"[{ch}] wrote {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
