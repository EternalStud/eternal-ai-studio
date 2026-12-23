"""Build the ~2-min 16:9 (1920x1080 @ 30fps) tutorial: UDISE+ PEN Number se DOB Kaise Nikale.

100% synthetic demo UI (zero real student/parent/Headmaster PII exposed) rendered via
Playwright (Brave Browser) in 2 parallel workers + 8 ChatterboxMultilingualTTS Hindi beats
synthesized on Colab T4, mastered to -14.0 LUFS / <= -1.3 dBFS true peak.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import struct
import subprocess
import wave
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build" / "udise_pen_dob"
AUDIO_DIR = BUILD / "audio"
SPOT_DIR = BUILD / "spot"
SEGS_DIR = BUILD / "segs"
HTML_PATH = ROOT / "scenes" / "udise_pen_dob_16x9.html"
OUT_MP4 = ROOT / "output" / "udise_pen_to_dob_trick_16x9.mp4"
BRAVE_PATH = "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"
FPS = 30

# (id, kicker, badge, caption_hi, chapter_label)
BEAT_META = [
    ("p01", "UDISE+ 2026–27 • QUICK TRICK", "NO MIS CALL",
     "Global Search में DOB **/**/2010 छिपी दिखती है — बिना इसके Import अटक जाता है!",
     "Problem: Masked DOB Blocks Student Import"),
    ("p02", "30-SECOND SOLUTION", "4 EASY STEPS",
     "सिर्फ़ 4 आसान स्टेप्स में Dropbox के किसी भी बच्चे की सही DOB खुद निकालें!",
     "30-Second F12 Browser Trick Overview"),
    ("p03", "STEP 01 • GLOBAL SEARCH", "PREV UDISE CODE",
     "Global Search में PEN डालें और पिछले स्कूल का 11-digit UDISE Code कॉपी करें",
     "Step 1: Copy Previous School UDISE Code"),
    ("p04", "STEP 02 • DEVTOOLS FIRST", "PRESS F12",
     "Dropbox Student List खोलें — Search से पहले F12 → Network → Fetch/XHR चुनें!",
     "Step 2: Open Dropbox List & F12 Fetch/XHR"),
    ("p05", "STEP 03 • PICK BIG REQUEST", "24.3 kB ✓",
     "दो Request दिखेंगी (1.3 kB vs 24.3 kB) — हमेशा बड़ी वाली Request पर Click करें!",
     "Step 3: Search & Click Larger API Request"),
    ("p06", "STEP 04 • EXACT DOB", "CTRL + F",
     "Response Tab → Ctrl+F → PEN डालें → ठीक नीचे पूरी सही DOB मिल जाएगी!",
     "Step 4: Response Ctrl+F Reveals Exact DOB"),
    ("p07", "INSTANT IMPORT ✓", "OFFICIAL USE ONLY",
     "सही DOB के साथ Import Student में Go दबाएँ — Official School Admission के लिए ही उपयोग करें",
     "Verify & Complete Import (Responsible Use)"),
    ("p08", "QUICK RECAP ✓", "ETERNAL STUDENT",
     "4 Steps में समय बचाएँ! बाकी Teachers के साथ शेयर करें और Subscribe ज़रूर करें!",
     "4-Step Quick Recap & Telegram Support"),
]


def _probe_ms(p: Path) -> int:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
        text=True,
    ).strip()
    return int(round(float(out) * 1000.0))


def build_manifest(use_dummy: bool = False) -> dict:
    cur_ms = 300
    beats = []
    tts_p = AUDIO_DIR / "tts_manifest.json"
    tts_m = json.loads(tts_p.read_text(encoding="utf-8")) if (not use_dummy and tts_p.exists()) else {}

    for bid, kicker, badge, cap, ch in BEAT_META:
        if use_dummy:
            dur_ms = 14000
            wav_str = ""
        else:
            wp = AUDIO_DIR / f"clean_{bid}.wav"
            assert wp.exists(), f"Missing {wp}"
            dur_ms = _probe_ms(wp)
            wav_str = str(wp)
        gap_ms = 300
        seg_ms = dur_ms + gap_ms
        beats.append({
            "id": bid,
            "kicker": kicker,
            "badge": badge,
            "cap": cap,
            "chapter": ch,
            "start_ms": cur_ms,
            "end_ms": cur_ms + dur_ms,
            "seg_start_ms": cur_ms - (300 if bid == "p01" else 0),
            "dur_ms": dur_ms,
            "seg_dur_ms": seg_ms + (300 if bid == "p01" else 0),
            "wav": wav_str,
            "text": tts_m.get(bid, {}).get("text", ""),
        })
        cur_ms += seg_ms

    manifest = {"total_ms": cur_ms + 350, "beats": beats}
    if not use_dummy:
        (BUILD / "timeline.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


def run_spot_only() -> None:
    SPOT_DIR.mkdir(parents=True, exist_ok=True)
    has_audio = (AUDIO_DIR / "tts_manifest.json").exists()
    manifest = build_manifest(use_dummy=not has_audio)
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=BRAVE_PATH, headless=True, args=["--no-sandbox", "--disable-gpu-sandbox"])
        try:
            pg = br.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
            pg.goto(HTML_PATH.resolve().as_uri(), wait_until="load")
            pg.evaluate("(m) => document.fonts.ready.then(() => window.initDoc(m))", manifest)
            for b in manifest["beats"]:
                t_ms = b["start_ms"] + int(b["dur_ms"] * 0.72)
                pg.evaluate("(t) => window.seekToMs(t)", t_ms)
                out_p = SPOT_DIR / f"spot_{b['id']}.png"
                pg.screenshot(path=str(out_p))
                print(f"  SPOT {b['id']} -> {out_p.name}")
        finally:
            br.close()
    print(f"ALL_8_SPOT_FRAMES_READY -> {SPOT_DIR}")


def _render_seg(task: tuple[dict, dict]) -> str:
    beat, manifest = task
    bid = beat["id"]
    out_seg = SEGS_DIR / f"{bid}.mp4"
    dur_s = beat["seg_dur_ms"] / 1000.0
    n_frames = max(1, int(round(dur_s * FPS)))
    t0_ms = beat["seg_start_ms"]

    proc = subprocess.Popen([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "image2pipe", "-vcodec", "png", "-framerate", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-r", str(FPS), "-movflags", "+faststart",
        str(out_seg),
    ], stdin=subprocess.PIPE)
    assert proc.stdin is not None
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=BRAVE_PATH, headless=True, args=["--no-sandbox", "--disable-gpu-sandbox"])
        try:
            pg = br.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
            pg.goto(HTML_PATH.resolve().as_uri(), wait_until="load")
            pg.evaluate("(m) => document.fonts.ready.then(() => window.initDoc(m))", manifest)
            for fi in range(n_frames):
                pg.evaluate("(t) => window.seekToMs(t)", t0_ms + (fi * 1000.0) / FPS)
                proc.stdin.write(pg.screenshot(type="png"))
        finally:
            br.close()
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg failed on {bid} (rc={rc})")
    print(f"  DONE {bid}: {n_frames} frames ({dur_s:.2f}s)", flush=True)
    return str(out_seg)


def _gen_bed(out_wav: Path, dur_s: float) -> None:
    sr = 48000
    n = int(dur_s * sr)
    chords = [(130.81, 196.00, 246.94), (110.00, 164.81, 220.00), (146.83, 220.00, 261.63)]
    buf = bytearray()
    for i in range(n):
        t = i / sr
        f1, f2, f3 = chords[int(t / 10.0) % len(chords)]
        env = 0.72 + 0.28 * math.sin(2 * math.pi * t / 10.0 - math.pi / 2)
        fade = min(1.0, t / 1.5, (dur_s - t) / 2.0)
        l = (math.sin(2 * math.pi * f1 * t) * 0.45 + math.sin(2 * math.pi * f2 * t) * 0.30 + math.sin(2 * math.pi * f3 * t * 1.001) * 0.20) * 0.042 * env * fade
        r = (math.sin(2 * math.pi * f1 * t * 1.0015) * 0.45 + math.sin(2 * math.pi * f2 * t) * 0.30 + math.sin(2 * math.pi * f3 * t) * 0.20) * 0.042 * env * fade
        buf.extend(struct.pack("<hh", int(max(-1, min(1, l)) * 32767), int(max(-1, min(1, r)) * 32767)))
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes(bytes(buf))


def build_audio(manifest: dict) -> Path:
    total_s = manifest["total_ms"] / 1000.0
    bed_p = AUDIO_DIR / "ambient_bed.wav"
    if not bed_p.exists():
        _gen_bed(bed_p, total_s + 2.0)

    inputs, delays, labels = [], [], []
    for i, b in enumerate(manifest["beats"]):
        inputs.extend(["-i", b["wav"]])
        delays.append(f"[{i}:a]adelay={b['start_ms']}|{b['start_ms']}[a{i}]")
        labels.append(f"[a{i}]")
    bi = len(manifest["beats"])
    inputs.extend(["-i", str(bed_p)])
    fc = (
        ";".join(delays)
        + f";{''.join(labels)}amix=inputs={bi}:normalize=0[vox];"
        + f"[{bi}:a]volume=0.22[bed];"
        + f"[vox][bed]amix=inputs=2:normalize=0,apad=pad_dur=2,atrim=0:{total_s:.3f},"
        + "loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=0.84:attack=3:release=40:level=disabled[outa]"
    )
    out_a = AUDIO_DIR / "master_audio_14lufs.wav"
    subprocess.check_call([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        *inputs, "-filter_complex", fc,
        "-map", "[outa]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out_a),
    ])
    return out_a


def run_full() -> None:
    SEGS_DIR.mkdir(parents=True, exist_ok=True)
    OUT_MP4.parent.mkdir(parents=True, exist_ok=True)
    manifest = build_manifest(use_dummy=False)
    print(f"Total timeline: {manifest['total_ms']/1000:.2f}s ({manifest['total_ms']/60000:.2f} min)", flush=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        list(ex.map(_render_seg, [(b, manifest) for b in manifest["beats"]]))

    master_wav = build_audio(manifest)
    concat_txt = BUILD / "concat_list.txt"
    concat_txt.write_text("\n".join(f"file '{(SEGS_DIR / (b['id'] + '.mp4')).resolve()}'" for b in manifest["beats"]) + "\n", encoding="utf-8")

    subprocess.check_call([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-i", str(master_wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest", "-movflags", "+faststart", str(OUT_MP4),
    ])
    print(f"FINAL_VIDEO_READY -> {OUT_MP4} ({OUT_MP4.stat().st_size / (1024*1024):.2f} MB)", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spot-only", action="store_true")
    args = ap.parse_args()
    if args.spot_only:
        run_spot_only()
    else:
        run_full()


if __name__ == "__main__":
    main()
