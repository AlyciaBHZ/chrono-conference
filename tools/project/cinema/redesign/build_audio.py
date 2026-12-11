#!/usr/bin/env python3
"""Deterministic 1.000x neural narration, dynamic score contour, Kinetic Foley SFX,
timeline.json, and bilingual SRT generator for the redesigned M03 chapter.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, sosfilt
import soundfile as sf

RATE = 48000
FPS = 30
FRAME_SAMPLES = RATE // FPS  # 1600 samples per frame at 30 fps


def resample_linear(x: np.ndarray, sr_in: int, sr_out: int) -> np.ndarray:
    if sr_in == sr_out:
        return x.astype(np.float32)
    n_out = int(round(len(x) * sr_out / sr_in))
    t_in = np.arange(len(x), dtype=np.float64) / sr_in
    t_out = np.arange(n_out, dtype=np.float64) / sr_out
    return np.interp(t_out, t_in, x).astype(np.float32)


def trim_voice(x: np.ndarray, thr: float = 0.004) -> np.ndarray:
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    a = max(0, int(idx[0]) - 240)
    b = min(len(x), int(idx[-1]) + 2400)
    return x[a:b]


def normalize_cue_gain(voice: np.ndarray) -> float:
    rms = max(1e-10, float(np.sqrt(np.mean(voice * voice))))
    return float(10 ** (np.clip(-19.0 - 20.0 * np.log10(rms), -4.0, 4.0) / 20.0))


def decode_audio_stereo(path: Path) -> np.ndarray:
    raw = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-i", str(path),
        "-map", "0:a:0", "-ar", str(RATE), "-ac", "2", "-f", "f32le", "-",
    ])
    return np.frombuffer(raw, dtype="<f4").reshape(-1, 2).copy()


def synth_foley(kind: str, seed: int = 42) -> np.ndarray:
    """Deterministic stereo Kinetic Foley synthesis (48 kHz float32, zero external deps)."""
    rng = np.random.default_rng(seed)
    if kind == "click_matte":
        n = int(0.065 * RATE)
        t = np.arange(n, dtype=np.float32) / RATE
        body = np.sin(2 * np.pi * 460 * t) * np.exp(-t * 95.0) * 0.45
        tick = np.sin(2 * np.pi * 2450 * t) * np.exp(-t * 280.0) * 0.55
        noise = rng.standard_normal(n).astype(np.float32) * np.exp(-t * 320.0) * 0.20
        mono = body + tick + noise
        return np.column_stack([mono, mono * 0.96]).astype(np.float32)

    if kind == "data_ping":
        n = int(0.32 * RATE)
        t = np.arange(n, dtype=np.float32) / RATE
        env1 = np.exp(-t * 16.0) * (1.0 - np.exp(-t * 260.0))
        s1 = (np.sin(2 * np.pi * 880 * t) * 0.55 + np.sin(2 * np.pi * 1318.5 * t) * 0.25) * env1
        t2 = np.maximum(0.0, t - 0.065)
        mask2 = (t >= 0.065).astype(np.float32)
        env2 = np.exp(-t2 * 14.0) * (1.0 - np.exp(-t2 * 240.0)) * mask2
        s2 = np.sin(2 * np.pi * 1174.66 * t2) * 0.40 * env2
        left = s1 * 0.85 + s2 * 0.65
        right = s1 * 0.65 + s2 * 0.90
        return np.column_stack([left, right]).astype(np.float32)

    if kind == "chime_warm":
        n = int(1.15 * RATE)
        t = np.arange(n, dtype=np.float32) / RATE
        # Warm D-major glass triad (D5, F#5, A5, subtle D6)
        freqs = [(587.33, 0.00, 0.42), (739.99, 0.05, 0.34), (880.00, 0.10, 0.28), (1174.66, 0.14, 0.14)]
        left = np.zeros(n, dtype=np.float32)
        right = np.zeros(n, dtype=np.float32)
        for idx, (f, dly, amp) in enumerate(freqs):
            td = np.maximum(0.0, t - dly)
            m = (t >= dly).astype(np.float32)
            env = (1.0 - np.exp(-td * 120.0)) * np.exp(-td * 3.8) * m
            sig = np.sin(2 * np.pi * f * td) * env * amp
            pan = 0.35 + 0.1 * idx
            left += sig * (1.0 - pan * 0.35)
            right += sig * (0.65 + pan * 0.35)
        return np.column_stack([left, right]).astype(np.float32)

    if kind == "whoosh_glass":
        n = int(0.42 * RATE)
        t = np.arange(n, dtype=np.float32) / RATE
        env = np.sin(np.pi * t / 0.42) ** 1.6
        raw = rng.standard_normal(n).astype(np.float32)
        sos = butter(3, [420, 2600], btype="bandpass", fs=RATE, output="sos")
        filt = sosfilt(sos, raw).astype(np.float32) * env * 0.38
        pan = np.linspace(0.3, 0.7, n, dtype=np.float32)
        return np.column_stack([filt * (1.0 - pan * 0.4), filt * (0.6 + pan * 0.4)]).astype(np.float32)

    if kind == "shimmer_cut":
        n = int(0.85 * RATE)
        t = np.arange(n, dtype=np.float32) / RATE
        # Sub-bass drop (64 Hz -> 36 Hz) + crystalline stereo shimmer
        freq = 36.0 + 28.0 * np.exp(-t * 7.0)
        phase = 2 * np.pi * np.cumsum(freq) / RATE
        sub = np.sin(phase) * (1.0 - np.exp(-t * 140.0)) * np.exp(-t * 4.5) * 0.62
        air = rng.standard_normal(n).astype(np.float32)
        sos = butter(3, [1800, 6500], btype="bandpass", fs=RATE, output="sos")
        shimmer = sosfilt(sos, air).astype(np.float32) * np.exp(-t * 6.5) * 0.16
        bell = np.sin(2 * np.pi * 1174.66 * t) * np.exp(-t * 7.0) * 0.14
        return np.column_stack([sub + shimmer + bell, sub + shimmer * 0.92 + bell * 1.05]).astype(np.float32)

    if kind == "lock_snap":
        n = int(0.38 * RATE)
        t = np.arange(n, dtype=np.float32) / RATE
        # Authoritative mechanical latch + low deadbolt thud
        thud = np.sin(2 * np.pi * 92 * t) * np.exp(-t * 28.0) * 0.65
        metal = (np.sin(2 * np.pi * 1680 * t) + 0.6 * np.sin(2 * np.pi * 2940 * t)) * np.exp(-t * 85.0) * 0.34
        latch_t = np.maximum(0.0, t - 0.045)
        latch = np.sin(2 * np.pi * 1120 * latch_t) * np.exp(-latch_t * 110.0) * (t >= 0.045) * 0.30
        mono = thud + metal + latch
        return np.column_stack([mono, mono]).astype(np.float32)

    raise ValueError(f"Unknown foley kind: {kind}")


def format_srt_time(seconds: float) -> str:
    ms = int(round(seconds * 1000.0))
    hh = ms // 3600000
    ms %= 3600000
    mm = ms // 60000
    ms %= 60000
    ss = ms // 1000
    ms %= 1000
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"


def write_srt(path: Path, cues: list[dict], field: str) -> None:
    lines = []
    for idx, c in enumerate(cues, start=1):
        lines.append(str(idx))
        lines.append(f"{format_srt_time(c['start_s'])} --> {format_srt_time(c['end_s'])}")
        lines.append(c[field])
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def measure_loudness(path: Path) -> dict:
    p = subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-i", str(path), "-af", "loudnorm=print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    txt = p.stderr
    start = txt.rfind("{")
    end = txt.rfind("}")
    return json.loads(txt[start:end + 1])


def master_audio(audio: np.ndarray, out_wav: Path, target_lufs: float = -14.2) -> dict:
    raw = out_wav.with_suffix(".premix.wav")
    pending = out_wav.with_suffix(".partial.wav")
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    try:
        sf.write(raw, audio, RATE, subtype="FLOAT")
        pre = measure_loudness(raw)
        gain_db = target_lufs - float(pre["input_i"])
        subprocess.run([
            "ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(raw),
            "-af", f"volume={gain_db:.4f}dB,aresample=192000,"
                   "alimiter=limit=0.800:level=0:attack=5:release=60:latency=1,aresample=48000",
            "-c:a", "pcm_f32le", str(pending),
        ], check=True)
        checked, sr = sf.read(pending, dtype="float32", always_2d=True)
        if sr != RATE or len(checked) != len(audio):
            raise RuntimeError(f"Mastered length mismatch: {len(checked)} vs {len(audio)}")
        pending.replace(out_wav)
        final_stats = measure_loudness(out_wav)
        return {
            "integrated_lufs": float(final_stats["input_i"]),
            "true_peak_dbtp": float(final_stats["input_tp"]),
            "samples": len(audio),
            "duration_s": round(len(audio) / RATE, 6),
        }
    finally:
        raw.unlink(missing_ok=True)
        pending.unlink(missing_ok=True)


def build_chapter(
    spec: dict,
    model_dir: Path,
    score_full: np.ndarray,
    out_dir: Path,
    voice_cache: Path,
) -> dict:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from sound import synthesize as synth_cues

    total_frames = int(spec["total_frames"])
    total_samples = total_frames * FRAME_SAMPLES
    out_dir.mkdir(parents=True, exist_ok=True)
    voice_cache.mkdir(parents=True, exist_ok=True)

    # 1. Synthesize any missing/changed cues via the shared film TTS helper at 1.000x
    pending_lines = {}
    pending_caps = {}
    for shot in spec["shots"]:
        cid = shot["cue_id"]
        wav_path = voice_cache / f"{cid}.wav"
        txt_path = voice_cache / f"{cid}.txt"
        tts_text = shot["tts_input"]
        if not wav_path.exists() or not txt_path.exists() or txt_path.read_text(encoding="utf-8") != tts_text:
            pending_lines[cid] = tts_text
            pending_caps[cid] = {"zh": shot["zh"], "en": shot["en"]}
    if pending_lines:
        synth_cues(model_dir, pending_lines, pending_caps, voice_cache)
        for cid, tts_text in pending_lines.items():
            (voice_cache / f"{cid}.txt").write_text(tts_text, encoding="utf-8")

    voice_bus = np.zeros(total_samples, dtype=np.float32)
    foley_bus = np.zeros((total_samples, 2), dtype=np.float32)
    timeline_segments = []
    timeline_cues = []

    score_contour = np.ones(total_samples, dtype=np.float32)

    for shot_idx, shot in enumerate(spec["shots"]):
        cid = shot["cue_id"]
        wav_path = voice_cache / f"{cid}.wav"
        tts_text = shot["tts_input"]

        take, sr = sf.read(wav_path, dtype="float32")
        if sr != RATE:
            raise ValueError(f"Expected 48 kHz in {wav_path}")

        sf_start = int(shot["start_frame"])
        sf_end = int(shot["end_frame"])
        shot_start_s = sf_start / FPS
        shot_end_s = sf_end / FPS
        shot_start_samp = sf_start * FRAME_SAMPLES
        shot_end_samp = sf_end * FRAME_SAMPLES

        lead_samp = int(round(float(shot.get("cue_lead_s", 0.45)) * RATE))
        cue_start_samp = shot_start_samp + lead_samp
        cue_end_samp = cue_start_samp + len(take)

        # Ensure cue finishes safely before shot end (leaving clean visual breath)
        max_cue_end = shot_end_samp - int(0.18 * RATE)
        if "vacuum" in shot:
            max_cue_end = min(max_cue_end, int(round(shot["vacuum"]["start_s"] * RATE)) - int(0.08 * RATE))
        if cue_end_samp > max_cue_end:
            # Shift start earlier within shot if possible while still >= 0.25s after shot start
            shift = cue_end_samp - max_cue_end
            earliest = shot_start_samp + int(0.22 * RATE)
            if cue_start_samp - shift >= earliest:
                cue_start_samp -= shift
                cue_end_samp -= shift
            else:
                over_s = (cue_end_samp - max_cue_end) / RATE
                raise RuntimeError(
                    f"{cid} natural 1.000x duration ({len(take)/RATE:.2f}s) overflows shot "
                    f"[{shot_start_s:.2f}s, {shot_end_s:.2f}s) by {over_s:.2f}s! Shorten copy or widen shot."
                )

        gain = normalize_cue_gain(take)
        voice_bus[cue_start_samp:cue_end_samp] += take * gain

        # Quiet breath beat contour (-5.2 dB airy pull-back across the shot)
        if shot.get("quiet_breath"):
            fade = int(0.65 * RATE)
            s0, s1 = shot_start_samp, shot_end_samp
            target = 10 ** (-5.2 / 20.0)
            score_contour[s0:s1] *= target
            if s0 + fade < s1:
                ramp_in = np.linspace(1.0, target, fade, dtype=np.float32)
                score_contour[s0:s0 + fade] = ramp_in
                ramp_out = np.linspace(target, 1.0, fade, dtype=np.float32)
                score_contour[s1 - fade:s1] = ramp_out

        # Silence vacuum before polarity reveal (-inf dB with crisp 35ms ramps)
        if "vacuum" in shot:
            v0 = int(round(shot["vacuum"]["start_s"] * RATE))
            v1 = int(round(shot["vacuum"]["end_s"] * RATE))
            ramp = int(0.035 * RATE)
            score_contour[v0:v1] = 0.0
            if v0 - ramp >= 0:
                score_contour[v0 - ramp:v0] *= np.linspace(1.0, 0.0, ramp, dtype=np.float32)
            if v1 + ramp <= total_samples:
                score_contour[v1:v1 + ramp] *= np.linspace(0.0, 1.0, ramp, dtype=np.float32)

        # Place deterministic Kinetic Foley SFX events
        for f_idx, ev in enumerate(shot.get("foley", [])):
            sfx = synth_foley(ev["kind"], seed=100 * shot_idx + f_idx + 7) * float(ev.get("gain", 0.30))
            pos = shot_start_samp + int(round(float(ev["offset_s"]) * RATE))
            if 0 <= pos < total_samples:
                end_pos = min(total_samples, pos + len(sfx))
                foley_bus[pos:end_pos] += sfx[:end_pos - pos]

        cue_start_frame = int(round(cue_start_samp / FRAME_SAMPLES))
        cue_end_frame = int(round(cue_end_samp / FRAME_SAMPLES))

        timeline_segments.append({
            "id": shot["id"],
            "cue_id": cid,
            "start_frame": sf_start,
            "end_frame": sf_end,
            "polarity": shot["polarity"],
            "quiet_breath": bool(shot.get("quiet_breath", False)),
        })
        timeline_cues.append({
            "id": cid,
            "shot_id": shot["id"],
            "start_frame": cue_start_frame,
            "end_frame": cue_end_frame,
            "start_s": round(cue_start_samp / RATE, 4),
            "end_s": round(cue_end_samp / RATE, 4),
            "duration_s": round(len(take) / RATE, 4),
            "speed": 1.0,
            "en": shot["en"],
            "zh": shot["zh"],
            "tts_input": tts_text,
        })

    # 2. Extract exact score slice & apply dynamic contour + sidechain ducking
    off = int(spec["score_offset_samples"])
    if off + total_samples > len(score_full):
        pad = off + total_samples - len(score_full)
        score_slice = np.pad(score_full[off:], ((0, pad), (0, 0)), mode="reflect")
    else:
        score_slice = score_full[off:off + total_samples].copy()

    score_shaped = score_slice * score_contour[:, None]

    # Smooth RMS sidechain ducking (same acoustic curve as audio_voice.py)
    hop = 480
    padded = np.pad(voice_bus, (0, -len(voice_bus) % hop))
    rms = np.sqrt(np.mean(padded.reshape(-1, hop) ** 2, axis=1))
    desired = maximum_filter1d(np.clip((20.0 * np.log10(np.maximum(1e-7, rms)) + 50.0) * 0.44, 0.0, 11.5), 11)
    env = np.empty_like(desired)
    lvl = 0.0
    for i, tgt in enumerate(desired):
        tau = 0.028 if tgt > lvl else 0.24
        lvl += (tgt - lvl) * (1.0 - np.exp(-0.01 / tau))
        env[i] = lvl
    duck_gain = np.interp(
        np.arange(total_samples),
        np.arange(len(desired)) * hop + hop // 2,
        10.0 ** ((-2.0 - env) / 20.0),
    ).astype(np.float32)

    mixed = score_shaped * duck_gain[:, None] + voice_bus[:, None] + foley_bus * 0.34
    audio_stats = master_audio(mixed, out_dir / "mix.wav", target_lufs=-14.2)

    timeline = {
        "title": spec["title"],
        "title_zh": spec["title_zh"],
        "chapter": spec["id"],
        "scene_id": spec["scene_id"],
        "fps": spec["fps"],
        "width": int(spec["width"]),
        "height": int(spec["height"]),
        "total_frames": total_frames,
        "duration_s": round(total_frames / FPS, 6),
        "audio_required": True,
        "voice": {"engine": "local-neural-tts", "voice": "built-in female narration", "speed": 1.0},
        "audio_stats": audio_stats,
        "segments": timeline_segments,
        "cues": timeline_cues,
    }
    (out_dir / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_srt(out_dir / "subtitles_en.srt", timeline_cues, "en")
    write_srt(out_dir / "subtitles_zh.srt", timeline_cues, "zh")

    print(f"[{spec['id']}] OK: {len(timeline_cues)} cues @ 1.000x | {total_frames} frames ({total_frames/FPS:.3f}s) | "
          f"{audio_stats['integrated_lufs']:.2f} LUFS | {audio_stats['true_peak_dbtp']:.2f} dBTP")
    for c in timeline_cues:
        seg = next(s for s in timeline_segments if s["cue_id"] == c["id"])
        gap_tail = seg["end_frame"] / FPS - c["end_s"]
        print(f"  {c['id']}  {c['start_s']:6.2f}s -> {c['end_s']:6.2f}s (dur {c['duration_s']:5.2f}s, tail {gap_tail:4.2f}s)")
    return timeline


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--spec", type=Path, required=True)
    ap.add_argument("--model-dir", type=Path, required=True)
    ap.add_argument("--score", type=Path, required=True)
    ap.add_argument("--out-root", type=Path, required=True)
    ap.add_argument("--chapters", nargs="+", default=["M03"], choices=["M03"])
    args = ap.parse_args()

    specs = json.loads(args.spec.read_text(encoding="utf-8"))
    score_full = decode_audio_stereo(args.score)

    for ch in args.chapters:
        ch_lower = ch.lower()
        build_chapter(
            specs[ch],
            args.model_dir,
            score_full,
            args.out_root / ch_lower,
            args.out_root / "scratch" / "voice_cache" / ch_lower,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
