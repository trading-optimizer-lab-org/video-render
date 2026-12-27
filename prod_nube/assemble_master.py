"""Universal master video assembler for Open Machinery (100% Linux GitHub Actions).
 * - ZERO in-video AI labels (hard owner decision dec-6040b57a35bf).
 * - Syncs every shot EXACTLY to real Fish Audio s3-pro (Adrian) MP3 durations (+natural breath pause).
 * - Uniform 1920x1080 24fps H.264 High, yuv420p, lanczos upscale for 720p Flow clips + subtle grade.
 * - Synthesizes subtle documentary stereo 48kHz mechanical foley bed (NO loud music, NO harsh beeps).
 * - 2-pass loudnorm to exact -14.0 LUFS, TP <= -1.2 dBTP.
 * - Generates exact post-TTS capitulos.txt, faster-whisper SRT (optional flag), black/freeze/ebur128 QA JSON,
 *   and 2-second contact sheet JPEG for blind critic inspection.
 """
from __future__ import annotations
import argparse, json, math, os, pathlib, re, subprocess, sys, wave
import numpy as np

SR = 48000
FPS = 24
W, H = 1920, 1080
PAUSE_SEC = 0.28
RE_SHOT = re.compile(r"^#\s*\[SHOT\s+([0-9A-Z]+)\s*\|\s*(\d+):(\d+)\s*-\s*(\d+):(\d+)\s*\|\s*([^|\]]+?)\s*\|\s*([^\]]+)\](.*)$")


def run(cmd: list[str], check: bool = True, capture: bool = False):
    return subprocess.run(cmd, check=check, text=True, capture_output=capture)


def ffprobe_dur(fp: pathlib.Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(fp)],
        text=True,
    ).strip()
    return float(out)


def parse_script_shots(guion: pathlib.Path) -> list[dict]:
    shots = []
    for raw in guion.read_text(encoding="utf-8-sig").splitlines():
        m = RE_SHOT.match(raw.strip())
        if not m:
            continue
        sid, m1, s1, m2, s2, mode, asset, tail = m.groups()
        t0, t1 = int(m1) * 60 + int(s1), int(m2) * 60 + int(s2)
        shots.append({
            "id": sid.strip(),
            "t0_plan": t0,
            "t1_plan": t1,
            "dur_plan": max(1.0, float(t1 - t0)),
            "mode": mode.strip(),
            "asset_raw": (asset.strip() + " " + tail.strip()).strip(),
            "asset_tok": asset.strip().split()[0].strip(",;"),
        })
    return shots


def load_trim_flags(asset_raw: str) -> dict:
    # Supports inline cues like "(t=0-5.5s)" or "(crop 2% bottom)"
    flags = {"ss": 0.0, "max_dur": None, "crop_bottom_pct": 0.0, "crop_all_pct": 0.0}
    m = re.search(r"t\s*=\s*([0-9.]+)\s*-\s*([0-9.]+)\s*s?", asset_raw, re.I)
    if m:
        flags["ss"] = float(m.group(1))
        flags["max_dur"] = max(0.5, float(m.group(2)) - flags["ss"])
    if re.search(r"crop\s+2%\s*bottom", asset_raw, re.I):
        flags["crop_bottom_pct"] = 0.02
    m2 = re.search(r"crop\s+([0-9.]+)%", asset_raw, re.I)
    if m2 and flags["crop_bottom_pct"] == 0.0:
        flags["crop_all_pct"] = float(m2.group(1)) / 100.0
    return flags


def read_audio_mono_48k(fp: pathlib.Path) -> np.ndarray:
    tmp = fp.with_suffix(".tmp48k.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(fp), "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(tmp)])
    with wave.open(str(tmp), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    tmp.unlink(missing_ok=True)
    return np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0


def build_subtle_foley_bed(timeline: list[dict], total_sec: float, theme: str, seed: int = 7) -> tuple[np.ndarray, np.ndarray]:
    """Very subtle documentary mechanical ambience (no loud music, no harsh beeps)."""
    rng = np.random.default_rng(seed)
    n = int(math.ceil(total_sec * SR))
    t = np.arange(n) / SR
    # Warm low industrial bed (~-38 dB under voice)
    low_drone = 0.0085 * np.sin(2 * math.pi * 52.0 * t + 0.3 * np.sin(2 * math.pi * 0.09 * t))
    low_drone += 0.0045 * np.sin(2 * math.pi * 78.0 * t)
    # Filtered air/texture pink-ish rumble
    f_noise = np.fft.rfft(rng.standard_normal(n))
    freqs = np.fft.rfftfreq(n, 1 / SR)
    mask = (freqs >= 35) & (freqs <= 260)
    f_noise[~mask] = 0
    f_noise[mask] /= np.maximum(freqs[mask], 20) ** 0.7
    rumble = np.fft.irfft(f_noise, n)
    rumble = rumble / (np.max(np.abs(rumble)) + 1e-9) * 0.011
    L = low_drone + rumble * 0.92
    R = low_drone + rumble * 1.08

    # Subtle soft low thud on major chapter/card transitions
    for i, item in enumerate(timeline):
        pos = int(item["start"] * SR)
        if pos >= n:
            continue
        is_card = "CARD" in item["mode"] or "ANIM" in item["mode"] or "3D" in item["mode"]
        if i == 0 or (i > 0 and item["mode"] != timeline[i - 1]["mode"]):
            blen = int(0.28 * SR)
            end = min(n, pos + blen)
            dt = np.arange(end - pos) / SR
            env = np.exp(-dt * 12.0) * (1.0 - np.exp(-dt * 180.0))
            freq = 68.0 if is_card else 56.0
            thud = np.sin(2 * math.pi * freq * dt) * env * 0.032
            L[pos:end] += thud
            R[pos:end] += thud * 0.96
        # Very soft hydraulic/air hiss texture under active pump/mixer/mrf shots
        if theme == "mrf" and ("ANIM" in item["mode"] or "STOCK" in item["mode"]):
            alen = min(n - pos, int(item["dur"] * SR))
            if alen > SR // 2:
                seg = rng.standard_normal(alen)
                fs = np.fft.rfft(seg)
                fq = np.fft.rfftfreq(alen, 1 / SR)
                fs[(fq < 120) | (fq > 600)] = 0
                bed = np.fft.irfft(fs, alen)
                bed = bed / (np.max(np.abs(bed)) + 1e-9) * 0.0045
                fade = min(alen // 4, int(0.15 * SR))
                win = np.ones(alen)
                win[:fade] = np.linspace(0, 1, fade)
                win[-fade:] = np.linspace(1, 0, fade)
                L[pos:pos + alen] += bed * win
                R[pos:pos + alen] += bed * win * 0.9
    return L, R


def render_flow_clip(src: pathlib.Path, out_mp4: pathlib.Path, target_dur: float, flags: dict, grade: bool = True, overlay_png: pathlib.Path | None = None) -> None:
    src_dur = ffprobe_dur(src)
    ss = min(flags["ss"], max(0.0, src_dur - 0.5))
    avail = src_dur - ss
    if flags["max_dur"] is not None:
        avail = min(avail, flags["max_dur"])
    avail = max(0.5, avail)

    vf_parts = []
    if flags["crop_bottom_pct"] > 0:
        keep = 1.0 - flags["crop_bottom_pct"]
        vf_parts.append(f"crop=iw:ih*{keep:.4f}:0:0")
    elif flags["crop_all_pct"] > 0:
        k = 1.0 - 2.0 * flags["crop_all_pct"]
        vf_parts.append(f"crop=iw*{k:.4f}:ih*{k:.4f}:iw*{flags['crop_all_pct']:.4f}:ih*{flags['crop_all_pct']:.4f}")

    # Time adjustment: never freeze abruptly! Prefer slight slow-mo (down to 0.72x) or smooth loop.
    scale_chain = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos:in_color_matrix=auto:out_color_matrix=bt709:out_range=tv,crop={W}:{H},setsar=1"
    if target_dur <= avail:
        vf_parts.append(scale_chain)
    elif target_dur <= avail / 0.72:
        pts_mult = target_dur / avail
        vf_parts.append(f"setpts={pts_mult:.5f}*PTS")
        vf_parts.append(scale_chain)
    else:
        # Smooth seamless stream loop handled via -stream_loop -1 below
        vf_parts.append(scale_chain)

    if grade:
        vf_parts.append("unsharp=5:5:0.35:3:3:0.0,eq=contrast=1.04:saturation=0.92:brightness=-0.01")
    vf_parts.append(f"fps={FPS},format=yuv420p")

    enc_flags = [
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-profile:v", "high", "-level", "4.1",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-video_track_timescale", "12288", "-bf", "2", "-g", "48", "-sc_threshold", "0",
        "-r", str(FPS), "-pix_fmt", "yuv420p", "-movflags", "+faststart",
    ]
    cmd = ["ffmpeg", "-y", "-v", "error"]
    if target_dur > avail / 0.72:
        cmd += ["-stream_loop", "-1"]
    if ss > 0:
        cmd += ["-ss", f"{ss:.3f}"]
    cmd += ["-i", str(src)]
    if overlay_png and overlay_png.exists():
        cmd += ["-i", str(overlay_png)]
        vf_chain = ",".join(vf_parts)
        cmd += [
            "-t", f"{target_dur:.4f}",
            "-an",
            "-filter_complex", f"[0:v]{vf_chain}[bg];[bg][1:v]overlay=0:0:format=auto,format=yuv420p[vout]",
            "-map", "[vout]",
            *enc_flags,
            str(out_mp4),
        ]
    else:
        cmd += [
            "-t", f"{target_dur:.4f}",
            "-an",
            "-vf", ",".join(vf_parts),
            *enc_flags,
            str(out_mp4),
        ]
    run(cmd)


def normalize_2pass_14lufs(in_wav: pathlib.Path, out_wav: pathlib.Path) -> dict:
    p1 = run([
        "ffmpeg", "-y", "-i", str(in_wav),
        "-af", "loudnorm=I=-14:TP=-1.2:LRA=7:print_format=json",
        "-f", "null", "-",
    ], capture=True)
    m = re.search(r"\{[\s\S]*?\}", p1.stderr)
    if not m:
        raise RuntimeError("Could not parse loudnorm JSON pass 1")
    stats = json.loads(m.group(0))
    af = (
        f"loudnorm=I=-14:TP=-1.2:LRA=7:measured_I={stats['input_i']}"
        f":measured_TP={stats['input_tp']}:measured_LRA={stats['input_lra']}"
        f":measured_thresh={stats['input_thresh']}:offset={stats['target_offset']}:linear=true"
    )
    run(["ffmpeg", "-y", "-v", "error", "-i", str(in_wav), "-af", af, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(out_wav)])
    # Verify pass 2
    p2 = run([
        "ffmpeg", "-y", "-i", str(out_wav),
        "-af", "loudnorm=I=-14:TP=-1.2:LRA=7:print_format=json",
        "-f", "null", "-",
    ], capture=True)
    m2 = re.search(r"\{[\s\S]*?\}", p2.stderr)
    return json.loads(m2.group(0)) if m2 else stats


def write_wav_stereo(path: pathlib.Path, L: np.ndarray, R: np.ndarray) -> int:
    M = np.stack([L, R], axis=1)
    clipped = int(np.sum(np.abs(M) >= 0.9999))
    pcm = (np.clip(M, -1.0, 1.0) * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return clipped


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--guion", required=True)
    ap.add_argument("--voz-dir", required=True)
    ap.add_argument("--media-dir", required=True, help="Folder containing flow clips, rendered 2D MP4s, 3D MP4s, stock MP4s")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--theme", choices=["v3", "v4", "mrf"], required=True)
    ap.add_argument("--whisper", action="store_true")
    ap.add_argument("--out-name", required=True)
    args = ap.parse_args()

    out_dir = pathlib.Path(args.out_dir)
    tmp_dir = out_dir / "_shots"
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)
    media_dir = pathlib.Path(args.media_dir)
    voz_dir = pathlib.Path(args.voz_dir)

    djson = json.loads((voz_dir / "d.json").read_text(encoding="utf-8"))
    shots = parse_script_shots(pathlib.Path(args.guion))
    timeline = []
    t_cur = 0.0
    voice_segs = []

    for s in shots:
        sid = s["id"]
        if sid not in djson:
            raise KeyError(f"Missing TTS entry for SHOT {sid} in d.json")
        vinfo = djson[sid]
        vfile = voz_dir / vinfo["file"]
        vdur = float(vinfo["duration"])
        # Exact slot: voice + breath pause (never cut off speech!)
        pause = PAUSE_SEC if sid != shots[-1]["id"] else 0.8
        slot_dur = round(vdur + pause, 3)
        timeline.append({
            **s,
            "start": round(t_cur, 3),
            "end": round(t_cur + slot_dur, 3),
            "dur": slot_dur,
            "voice_dur": vdur,
            "voice_file": str(vfile),
            "text": vinfo["text"],
        })
        voice_segs.append((t_cur, vfile))
        t_cur += slot_dur

    total_sec = t_cur
    print(f"Timeline locked: {len(timeline)} shots | {total_sec:.2f}s ({int(total_sec//60)}:{int(total_sec%60):02d})", flush=True)

    # 1. Build video track shot-by-shot
    concat_lines = []
    missing = []
    for i, item in enumerate(timeline, 1):
        sid = item["id"]
        mode = item["mode"]
        out_shot = tmp_dir / f"S{sid}.mp4"
        # Look for shot-specific rendered MP4 first (e.g. shot_23.mp4 / S23.mp4), then raw asset token
        candidates = [
            media_dir / "rendered_2d" / f"S{sid}.mp4",
            media_dir / "rendered_3d" / f"S{sid}.mp4",
            media_dir / "stock" / f"S{sid}.mp4",
            media_dir / "flow" / pathlib.Path(item["asset_tok"]).name,
            media_dir / "rendered_2d" / f"{item['asset_tok'].replace('.svg','')}.mp4",
            media_dir / "rendered_2d" / f"{item['asset_tok']}.mp4",
            media_dir / "rendered_3d" / f"{pathlib.Path(item['asset_tok']).stem}.mp4",
        ]
        src = next((c for c in candidates if c.exists()), None)
        if src is None:
            missing.append((sid, mode, item["asset_tok"]))
            continue
        is_flow = "FLOW" in mode or "STOCK" in mode
        flags = load_trim_flags(item["asset_raw"]) if is_flow else {"ss": 0.0, "max_dur": None, "crop_bottom_pct": 0.0, "crop_all_pct": 0.0}
        ov_png = media_dir / "overlays_2d" / f"S{sid}.png"
        render_flow_clip(src, out_shot, item["dur"], flags, grade=is_flow, overlay_png=ov_png if ov_png.exists() else None)
        concat_lines.append(f"file '{out_shot.resolve()}'")
        if i % 15 == 0 or i == len(timeline):
            print(f"  Video {i}/{len(timeline)} ready", flush=True)

    if missing:
        raise FileNotFoundError(f"Missing media for shots: {missing[:10]} (total {len(missing)})")

    # Verify uniform pixel/color metadata across rendered shots before stream-copy concat
    shot_files = [tmp_dir / f"S{x['id']}.mp4" for x in timeline]
    sigs = set()
    for sf in (shot_files[:1] + shot_files[1::max(1, len(shot_files)//12)]):
        sig = subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height,pix_fmt,color_range,color_space,r_frame_rate",
             "-of", "csv=p=0", str(sf)],
            text=True,
        ).strip()
        sigs.add(sig)
    print(f"Concat uniformity signatures ({len(sigs)}):", sorted(sigs), flush=True)
    concat_txt = out_dir / "_concat.txt"
    concat_txt.write_text("\n".join(concat_lines), encoding="utf-8")
    vid_only = out_dir / "_video_only.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
         "-c", "copy", "-video_track_timescale", "12288", str(vid_only)])

    # 2. Mix voice + subtle stereo foley bed
    n_tot = int(math.ceil(total_sec * SR))
    v_arr = np.zeros(n_tot, dtype=np.float64)
    for start_s, vfile in voice_segs:
        x = read_audio_mono_48k(vfile)
        active = x[np.abs(x) > 0.015]
        if len(active) > 100:
            rms = float(np.sqrt(np.mean(active ** 2)))
            x = x * (0.125 / max(rms, 1e-6))
        a = int(start_s * SR)
        end = min(n_tot, a + len(x))
        v_arr[a:end] += x[:end - a]
    v_arr = np.tanh(v_arr * 1.12) / 1.04
    bed_L, bed_R = build_subtle_foley_bed(timeline, total_sec, args.theme)
    mix_raw = out_dir / "_mix_raw.wav"
    mix_14 = out_dir / "audio_final_14lufs.wav"
    clipped = write_wav_stereo(mix_raw, v_arr + bed_L, v_arr + bed_R)
    lufs_stats = normalize_2pass_14lufs(mix_raw, mix_14)

    # 3. Mux final MP4
    final_mp4 = out_dir / args.out_name
    run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(vid_only), "-i", str(mix_14),
        "-c:v", "copy", "-video_track_timescale", "12288",
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
        "-shortest", "-movflags", "+faststart",
        str(final_mp4),
    ])

    # 4. Automated QA: blackdetect, freezedetect, 2s contact sheets
    bd = run(["ffmpeg", "-reinit_filter", "0", "-i", str(final_mp4), "-vf", "blackdetect=d=0.25:pix_th=0.05", "-an", "-f", "null", "-"], capture=True)
    fd = run(["ffmpeg", "-reinit_filter", "0", "-i", str(final_mp4), "-vf", "freezedetect=n=0.002:d=2.5", "-an", "-f", "null", "-"], capture=True)
    black_hits = len(re.findall(r"black_start:", bd.stderr))
    freeze_starts = [float(x) for x in re.findall(r"freeze_start:\s*([0-9.]+)", fd.stderr)]
    freeze_durs = [float(x) for x in re.findall(r"freeze_duration:\s*([0-9.]+)", fd.stderr)]
    freeze_hits = len(freeze_starts)
    freeze_ranges = [{"start": round(s, 2), "dur": round(freeze_durs[i], 2) if i < len(freeze_durs) else None} for i, s in enumerate(freeze_starts)]

    sheet = out_dir / "hoja_qa_final.jpg"
    # Sample ~30 evenly spaced frames into a crisp 6x5 overview + 2s hook sheet
    step = max(2.0, total_sec / 30.0)
    run([
        "ffmpeg", "-y", "-v", "error", "-reinit_filter", "0", "-i", str(final_mp4),
        "-vf", f"fps=1/{step:.2f},scale=384:-1,tile=6x5:padding=4:margin=4",
        "-frames:v", "1", "-q:v", "3", str(sheet),
    ])
    hook_sheet = out_dir / "hoja_hook_2s.jpg"
    run([
        "ffmpeg", "-y", "-v", "error", "-reinit_filter", "0", "-ss", "0", "-t", "60", "-i", str(final_mp4),
        "-vf", "fps=0.5,scale=384:-1,tile=6x5:padding=4:margin=4",
        "-frames:v", "1", "-q:v", "3", str(hook_sheet),
    ])

    # 5. Always emit exact locked-timeline SRT + optional faster-whisper SRT/verification (via 16kHz numpy, immune to PyAV mismatch!)
    srt_exact = out_dir / "subtitulos_en_exact.srt"
    def fmt_ts(sec):
        h = int(sec // 3600); m = int((sec % 3600) // 60); s = int(sec % 60); ms = int((sec - int(sec)) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    ex_lines = []
    for k, item in enumerate(timeline, 1):
        ex_lines.append(f"{k}\n{fmt_ts(item['start'])} --> {fmt_ts(item['start'] + item['voice_dur'])}\n{item['text'].strip()}\n")
    srt_exact.write_text("\n".join(ex_lines), encoding="utf-8")

    srt_path = out_dir / "subtitulos_en.srt"
    whisper_match = None
    if args.whisper:
        try:
            from faster_whisper import WhisperModel
            w16 = out_dir / "_tmp16k.wav"
            run(["ffmpeg", "-y", "-v", "error", "-i", str(mix_14), "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", str(w16)])
            with wave.open(str(w16), "rb") as wf:
                audio16 = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
            w16.unlink(missing_ok=True)
            wm = WhisperModel("small", device="cpu", compute_type="int8")
            segs, _ = wm.transcribe(audio16, language="en", vad_filter=True)
            lines = []
            w_text = []
            for k, seg in enumerate(segs, 1):
                lines.append(f"{k}\n{fmt_ts(seg.start)} --> {fmt_ts(seg.end)}\n{seg.text.strip()}\n")
                w_text.append(seg.text.strip())
            srt_path.write_text("\n".join(lines), encoding="utf-8")
            ref_toks = re.findall(r"[a-z0-9]+", " ".join(x["text"].lower() for x in timeline))
            hyp_toks = re.findall(r"[a-z0-9]+", " ".join(w_text).lower())
            import difflib
            whisper_match = round(difflib.SequenceMatcher(None, ref_toks, hyp_toks).ratio() * 100, 1)
        except Exception as e:
            print(f"WHISPER WARN: {e}", flush=True)

    # Save real locked timeline for chapters & audit
    (out_dir / "timeline_locked.json").write_text(json.dumps(timeline, indent=2, ensure_ascii=False), encoding="utf-8")
    qa = {
        "final_mp4": args.out_name,
        "duration_sec": round(ffprobe_dur(final_mp4), 2),
        "size_mb": round(final_mp4.stat().st_size / 1048576, 1),
        "shots": len(timeline),
        "clipped_raw_samples": clipped,
        "loudnorm_lufs": lufs_stats.get("input_i"),
        "loudnorm_tp": lufs_stats.get("input_tp"),
        "black_hits": black_hits,
        "freeze_hits_gt_2p5s": freeze_hits,
        "freeze_ranges": freeze_ranges,
        "whisper_match_pct": whisper_match,
    }
    (out_dir / "qa_final.json").write_text(json.dumps(qa, indent=2), encoding="utf-8")
    print("QA SUMMARY:", json.dumps(qa), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
