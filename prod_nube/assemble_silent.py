#!/usr/bin/env python3
"""Generic silent 1920x1080 24fps H.264 master assembler for Open Machinery.
Zero audio (ready to voice later in 1 step using timeline_estimated.json).
Zero AI-generated labels burned on screen (dec-6040b57a35bf).
"""
import argparse
import concurrent.futures
import json
import pathlib
import re
import subprocess
import sys


def fmt_srt_time(t: float) -> str:
    ms = max(0, int(round(t * 1000)))
    h = ms // 3600000
    m = (ms % 3600000) // 60000
    s = (ms % 60000) // 1000
    rem = ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"


def load_timeline(path: pathlib.Path):
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        return raw
    for k in ("shots", "scenes", "timeline", "items"):
        if isinstance(raw.get(k), list):
            return raw[k]
    raise ValueError(f"Unsupported timeline format in {path}")


def find_clip(shot: dict, media_dir: pathlib.Path):
    sid = str(shot.get("id", "")).strip()
    asset = str(shot.get("asset", "") or "").strip()
    candidates = []
    if asset:
        base = pathlib.Path(asset).name
        stem = pathlib.Path(asset).stem
        candidates += [
            media_dir / "flow" / base,
            media_dir / "stock" / base,
            media_dir / "rendered_3d" / base,
            media_dir / "rendered_2d" / base,
            media_dir / "rendered_2d" / f"{stem}.mp4",
            media_dir / "rendered_3d" / f"{stem}.mp4",
        ]
    if sid:
        candidates += [
            media_dir / "rendered_2d" / f"{sid}.mp4",
            media_dir / "rendered_2d" / f"scene_{sid}.mp4",
            media_dir / "rendered_3d" / f"{sid}.mp4",
            media_dir / "rendered_3d" / f"scene_{sid}.mp4",
        ]
    for c in candidates:
        if c.exists() and c.stat().st_size > 2048:
            return c
    return None


def probe_duration(mp4: pathlib.Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(mp4),
    ], text=True).strip()
    return float(out)


def encode_shot(idx: int, shot: dict, media_dir: pathlib.Path, out_shots: pathlib.Path):
    sid = str(shot.get("id", f"S{idx+1:02d}")).strip()
    dur = float(shot.get("est_duration_s") or shot.get("duration") or 5.0)
    dur = max(1.5, min(60.0, dur))
    trim_start = float(shot.get("trim_start") or 0.0)
    trim_end = shot.get("trim_end")
    src = find_clip(shot, media_dir)
    dst = out_shots / f"{idx:03d}_{sid}.mp4"
    status = "ok"
    used_asset = str(src.name) if src else "MISSING_SLATE"

    if src is None:
        status = "missing_fallback"
        # Clean dark slate fallback (no AI text, marks missing asset clearly in QA JSON)
        vf = (
            "scale=1920:1080,format=yuv420p"
        )
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error",
            "-f", "lavfi", "-i", f"color=c=#0D1117:s=1920x1080:r=24:d={dur:.3f}",
            "-an", "-vf", vf,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-profile:v", "high", "-level", "4.1",
            "-color_range", "tv", "-colorspace", "bt709",
            "-color_primaries", "bt709", "-color_trc", "bt709",
            "-video_track_timescale", "12288", "-pix_fmt", "yuv420p",
            str(dst),
        ])
        return {"idx": idx, "id": sid, "file": str(dst), "dur": dur, "status": status, "asset": used_asset}

    src_dur = probe_duration(src)
    max_avail = max(0.5, src_dur - trim_start)
    if trim_end is not None:
        max_avail = max(0.5, min(max_avail, float(trim_end) - trim_start))

    cmd = ["ffmpeg", "-y", "-v", "error"]
    if trim_start > 0:
        cmd += ["-ss", f"{trim_start:.3f}"]
    # If clip is shorter than target shot duration, loop smoothly via slow-motion up to 0.72x or tpad/loop
    in_args = ["-i", str(src)]
    vf_parts = [
        "scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos",
        "crop=1920:1080",
        "fps=24",
    ]
    if max_avail + 0.05 < dur:
        if shot.get("source_type") in ("flow", "stock", "3d_slate"):
            # Safe ping-pong/loop via stream_loop inside trimmed window
            t_in = ["-stream_loop", "-1"]
            if trim_start > 0:
                t_in += ["-ss", f"{trim_start:.3f}"]
            t_in += ["-t", f"{dur:.3f}", "-i", str(src)]
            if trim_end is not None:
                # Re-cut only allowed segment first to never leak forbidden tail (e.g. P15 > 2.0s)
                seg = out_shots / f"_seg_{idx:03d}_{sid}.mp4"
                subprocess.check_call([
                    "ffmpeg", "-y", "-v", "error",
                    "-ss", f"{trim_start:.3f}", "-to", f"{float(trim_end):.3f}",
                    "-i", str(src), "-an", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "16",
                    str(seg),
                ])
                in_args = ["-stream_loop", "-1", "-i", str(seg)]
                status = "looped_trimmed"
            else:
                in_args = ["-stream_loop", "-1"] + (["-ss", f"{trim_start:.3f}"] if trim_start > 0 else []) + ["-i", str(src)]
                status = "looped"
        else:
            # 2D clip slightly short: gentle hold last frame (max 1.5s) else slow slightly
            ratio = dur / max_avail
            if ratio <= 1.25:
                vf_parts.insert(0, f"setpts={ratio:.4f}*PTS")
                status = "slowed_fit"
            else:
                vf_parts.append(f"tpad=stop_mode=clone:stop_duration={dur - max_avail:.3f}")
                status = "padded_end"
    cmd = ["ffmpeg", "-y", "-v", "error"] + in_args
    vf_parts += ["scale=out_color_matrix=bt709:out_range=tv", "setsar=1", "format=yuv420p"]
    cmd += [
        "-t", f"{dur:.3f}", "-an",
        "-vf", ",".join(vf_parts),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
        "-profile:v", "high", "-level", "4.1",
        "-color_range", "tv", "-colorspace", "bt709",
        "-color_primaries", "bt709", "-color_trc", "bt709",
        "-video_track_timescale", "12288", "-bf", "2", "-g", "48", "-sc_threshold", "0",
        "-pix_fmt", "yuv420p", str(dst),
    ]
    subprocess.check_call(cmd)
    return {"idx": idx, "id": sid, "file": str(dst), "dur": dur, "status": status, "asset": used_asset}


def run_detectors(mp4: pathlib.Path):
    proc = subprocess.run([
        "ffmpeg", "-v", "info", "-i", str(mp4),
        "-vf", "blackdetect=d=0.12:pix_th=0.06,freezedetect=n=0.0025:d=2.4",
        "-f", "null", "-",
    ], capture_output=True, text=True)
    log = proc.stderr
    blacks = re.findall(r"black_start:([0-9.]+)\s+black_end:([0-9.]+)\s+black_duration:([0-9.]+)", log)
    freezes = re.findall(r"freeze_start:\s*([0-9.]+).*?freeze_end:\s*([0-9.]+)\s+freeze_duration:\s*([0-9.]+)", log, re.S)
    return {
        "blacks": [{"start": float(a), "end": float(b), "dur": float(c)} for a, b, c in blacks],
        "freezes": [{"start": float(a), "end": float(b), "dur": float(c)} for a, b, c in freezes],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--timeline", required=True)
    ap.add_argument("--media-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--out-name", required=True)
    args = ap.parse_args()

    tl_path = pathlib.Path(args.timeline)
    media_dir = pathlib.Path(args.media_dir)
    out_dir = pathlib.Path(args.out_dir)
    out_shots = out_dir / "_shots"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_shots.mkdir(parents=True, exist_ok=True)

    shots = load_timeline(tl_path)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(encode_shot, i, s, media_dir, out_shots) for i, s in enumerate(shots)]
        results = sorted([f.result() for f in futs], key=lambda x: x["idx"])

    concat_txt = out_dir / "_concat.txt"
    concat_txt.write_text("\n".join(f"file '{pathlib.Path(r['file']).resolve()}'" for r in results), encoding="utf-8")

    master = out_dir / args.out_name
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", "-movflags", "+faststart", str(master),
    ])

    # Estimated SRT aligned with silent timeline
    t_cur = 0.0
    srt_lines = []
    for i, (s, r) in enumerate(zip(shots, results), 1):
        txt = str(s.get("text", "")).strip()
        if txt:
            srt_lines += [str(i), f"{fmt_srt_time(t_cur)} --> {fmt_srt_time(t_cur + r['dur'] - 0.05)}", txt, ""]
        t_cur += r["dur"]
    (out_dir / "subtitulos_en_estimated.srt").write_text("\n".join(srt_lines), encoding="utf-8")

    real_dur = probe_duration(master)
    size_mb = round(master.stat().st_size / (1024 * 1024), 2)
    det = run_detectors(master)

    # Contact sheet across entire video (max ~60 tiles, 10x6)
    step = max(2.0, real_dur / 58.0)
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-i", str(master),
        "-vf", f"fps=1/{step:.3f},scale=320:180:flags=lanczos,tile=10x6:padding=4:margin=4:color=0x0D1117",
        "-frames:v", "1", "-q:v", "3", str(out_dir / "hoja_qa_final.jpg"),
    ])
    # Hook contact sheet (0..30s every 1.25s = 24 tiles, 6x4)
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-t", "30", "-i", str(master),
        "-vf", "fps=1/1.25,scale=320:180:flags=lanczos,tile=6x4:padding=4:margin=4:color=0x0D1117",
        "-frames:v", "1", "-q:v", "3", str(out_dir / "hoja_hook_2s.jpg"),
    ])

    missing = [r["id"] for r in results if r["status"] == "missing_fallback"]
    qa = {
        "out_name": args.out_name,
        "silent_master": True,
        "duration_s": round(real_dur, 2),
        "size_mb": size_mb,
        "shots_total": len(results),
        "missing_shots": missing,
        "black_count": len(det["blacks"]),
        "freeze_count": len(det["freezes"]),
        "blacks": det["blacks"],
        "freezes": det["freezes"],
        "resolution": "1920x1080",
        "fps": 24,
        "qa_sheet_step_s": round(step, 2),
        "ai_label_burned": False,
        "shots": [{k: r[k] for k in ("id", "dur", "status", "asset")} for r in results],
    }
    (out_dir / "qa_final.json").write_text(json.dumps(qa, indent=2), encoding="utf-8")
    print(f"SILENT MASTER OK: {master} ({real_dur:.2f}s, {size_mb} MB, missing={len(missing)}, blacks={len(det['blacks'])}, freezes={len(det['freezes'])})")


if __name__ == "__main__":
    main()
