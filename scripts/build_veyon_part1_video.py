"""Build Part 1 (Complete Beginner Edition): Veyon Master + Student PC Setup (16:9, 1920x1080 @ 30fps)."""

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
BUILD = ROOT / "build" / "veyon_part1"
RAW_DRIVE = ROOT / "build" / "veyon_ict_lab" / "raw" / "veyon_master_drive.mp4"
AUDIO_DIR = BUILD / "audio"
SPOT_DIR = BUILD / "spot"
SEGS_DIR = BUILD / "segs"
HTML_PATH = ROOT / "scenes" / "veyon_part1_16x9.html"
OUT_MP4 = ROOT / "output" / "veyon_part1_complete_setup_16x9.mp4"
BRAVE_PATH = "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"
FPS = 30

# (id, kicker, badge, caption_hi, callout_optional, chapter_optional)
BEAT_META = [
    ("v01", "ICT LAB SERIES • PART 1", "BEGINNER GUIDE",
     "स्वागत है! बिल्कुल ज़ीरो से एक-एक क्लिक के साथ पूरा Veyon Master सेटअप सीखें", "",
     "Welcome: Complete Beginner Veyon Guide"),
    ("v02", "PRE-CHECK 1 • NETWORK", "PRIVATE NETWORK",
     "सभी PC एक ही Switch/LAN से जोड़ें और हर PC को Public से Private Network करें!", "",
     "Pre-Check 1: Same LAN & Private Network"),
    ("v03", "PRE-CHECK 2 • HOSTNAME", "PC_Lab_01..14",
     "This PC → Rename (PC_Lab_01..14) + Restart • cmd में hostname/ipconfig से चेक करें", "",
     "Pre-Check 2: Rename PCs & Check IP"),
    ("v04", "TEACHER PC • STEP 1", "VEYON.IO FREE",
     "veyon.io से Windows 64-bit Setup डाउनलोड करें और 1 USB Pen Drive में कॉपी रखें", "",
     "Teacher PC Step 1: Download veyon.io"),
    ("v05", "TEACHER PC • STEP 2", "REAL DEMO",
     "Setup चलाएँ → SmartScreen आए तो More info → Run anyway → Next, I Agree!",
     "REAL DEMO • SmartScreen → Run anyway → Next",
     "Teacher PC Step 2: Run Installer Wizard"),
    ("v06", "TEACHER PC • STEP 3", "KEEP MASTER ✓",
     "Teacher PC पर Veyon Service + Veyon Master दोनों TICK रखें → Install & Finish!", "",
     "Teacher PC Step 3: Choose Components"),
    ("v07", "TEACHER PC • STEP 4", "REAL DEMO",
     "Configurator → General Tab → Method: Key file authentication चुनें → Apply!",
     "REAL DEMO • General → Key file authentication",
     "Teacher PC Step 4: Key File Auth Mode"),
    ("v07b", "TEACHER & STUDENT • SERVICE TAB", "ULTRAVNC ✓",
     "Service Tab → VNC server Plugin खाली हो तो Builtin VNC server (UltraVNC) ज़रूर चुनें!",
     "REAL DEMO • Select Builtin VNC server (UltraVNC) → Apply!",
     "Step 4B: Select Builtin UltraVNC Plugin"),
    ("v08", "TEACHER PC • STEP 5", "REAL DEMO",
     "Access Control Tab → Grant access to every authenticated user (default) चेक करें",
     "REAL DEMO • Verify Access Control", ""),
    ("v09", "TEACHER PC • STEP 6", "CRITICAL STEP",
     "Create Key Pair → Private Key यहीं रखें, केवल PUBLIC Key USB में Export करें!",
     "REAL DEMO • Export ONLY public_key.pem (Pair ID blurred)",
     "Teacher PC Step 6: Create & Export Public Key"),
    ("v10", "TEACHER PC • STEP 7", "14 STUDENT PCs",
     "Locations & Computers में Lab जोड़ें + PC_Lab_01..14 डालें → Apply → Restart Yes!",
     "REAL DEMO • Add All 14 PCs & Restart Service",
     "Teacher PC Step 7: Add Lab & 14 PCs"),
    ("v11", "STUDENT PC • STEP 1", "UNCHECK MASTER!",
     "USB से Setup चलाएँ — Student PC पर Veyon Master का TICK हटाना बिल्कुल न भूलें!", "",
     "Student PC Step 1: Uncheck Veyon Master"),
    ("v12", "STUDENT PC • STEP 2", "IMPORT KEY",
     "General → Key file auth → Auth Keys → Import public_key.pem → Apply & Restart Yes!", "",
     "Student PC Step 2: Import Public Key"),
    ("v13", "STUDENT PC • STEP 3", "PORT 11100",
     "services.msc में Veyon Service Running + Firewall TCP Port 11100 Allow चेक करें!", "",
     "Student PC Step 3: Service & Firewall Check"),
    ("v14", "TEACHER PC • LIVE VIEW", "BLANK SCREEN FIX",
     "Veyon Master खोलें → नीचे बाएँ Locations & computers में Lab का Checkbox Tick करें!", "",
     "First Launch Fix: Show Live Student Screens"),
    ("v15", "CLASSROOM CONTROLS", "4 PRO BUTTONS",
     "रोज़ पढ़ाने के 4 बटन: Demo Broadcast, Lock All, Remote Control और Power Down!", "",
     "Daily Controls: Demo, Lock, Remote, Power"),
    ("v16", "TROUBLESHOOTING", "4 QUICK FIXES",
     "Red/Offline Icon? (1) Ping Check (2) Private Net (3) Port 11100 (4) Re-import Key", "",
     "Troubleshooting: Fix Offline / Red Icon PCs"),
    ("v17", "PART 1 COMPLETE ✓", "NEXT: PART 2",
     "बधाई हो! Next Part 2 में Free OpenDNS Filter सीखेंगे — Subscribe & Telegram जुड़ें!", "",
     "Wrap-Up & Part 2 OpenDNS Preview"),
]

SCREEN_CLIPS = {
    "v05":  {"raw_s": 8.0,   "raw_e": 35.0,  "mode": "smart_center", "blur_pair_id": False, "spot_t": 23.7},
    "v07":  {"raw_s": 42.0,  "raw_e": 47.0,  "mode": "dialog_card",  "blur_pair_id": False, "spot_t": 45.0},
    "v07b": {"raw_s": 47.0,  "raw_e": 57.5,  "mode": "dialog_card",  "blur_pair_id": False, "spot_t": 53.0},
    "v08":  {"raw_s": 68.0,  "raw_e": 80.0,  "mode": "dialog_card",  "blur_pair_id": False, "spot_t": 75.0},
    "v09":  {"raw_s": 92.0,  "raw_e": 122.0, "mode": "dialog_card",  "blur_pair_id": True,  "spot_t": 118.5},
    "v10":  {"raw_s": 142.0, "raw_e": 359.0, "mode": "fullscreen",   "blur_pair_id": False, "spot_t": 353.0},
}


def _probe_ms(p: Path) -> int:
    return int(round(float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
        text=True,
    ).strip()) * 1000.0))


def build_manifest(use_dummy: bool = False) -> dict:
    cur_ms = 320
    beats = []
    tts_p = AUDIO_DIR / "tts_manifest.json"
    tts_m = json.loads(tts_p.read_text(encoding="utf-8")) if (not use_dummy and tts_p.exists()) else {}

    for bid, kicker, badge, cap, callout, ch in BEAT_META:
        if use_dummy:
            dur_ms = 14000; wp_s = ""
        else:
            wp = AUDIO_DIR / f"clean_{bid}.wav"
            assert wp.exists(), f"Missing {wp}"
            dur_ms = _probe_ms(wp); wp_s = str(wp)
        gap_ms = 320
        seg_ms = dur_ms + gap_ms
        beats.append({
            "id": bid, "kicker": kicker, "badge": badge, "cap": cap, "callout": callout, "chapter": ch,
            "start_ms": cur_ms, "end_ms": cur_ms + dur_ms,
            "seg_start_ms": cur_ms - (320 if bid == "v01" else 0),
            "dur_ms": dur_ms, "seg_dur_ms": seg_ms + (320 if bid == "v01" else 0),
            "wav": wp_s, "is_screen": bid in SCREEN_CLIPS,
            "text": tts_m.get(bid, {}).get("text", ""),
        })
        cur_ms += seg_ms
    manifest = {"total_ms": cur_ms + 400, "beats": beats}
    if not use_dummy:
        (BUILD / "timeline.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


def _screen_fc(cfg: dict, hud_idx: int, speed_ratio: float | None, is_still: bool) -> str:
    pre = "setpts=PTS-STARTPTS," if is_still else f"setpts=(PTS-STARTPTS)*{1.0 / max(0.05, speed_ratio):.6f},fps={FPS},"
    if cfg["blur_pair_id"]:
        chain = (
            f"[0:v]{pre}split[raw0][raw1];"
            "[raw1]crop=124:68:1002:472,avgblur=sizeX=18:sizeY=18[bl];"
            "[raw0][bl]overlay=1002:472[red];"
        )
        src = "[red]"
    else:
        chain = f"[0:v]{pre}null[red];"
        src = "[red]"

    if cfg["mode"] == "dialog_card":
        chain += f"{src}crop=660:672:630:164,scale=-2:790:flags=lanczos,pad=1920:1080:(ow-iw)/2:102:color=0x060D1B,setsar=1[vid];"
    elif cfg["mode"] == "smart_center":
        chain += f"{src}crop=1248:702:336:170,scale=1640:922:flags=lanczos,pad=1920:1080:(ow-iw)/2:70:color=0x060D1B,setsar=1[vid];"
    else:
        chain += f"{src}crop=1920:1016:0:0,scale=1860:984:flags=lanczos,pad=1920:1080:(ow-iw)/2:38:color=0x060D1B,setsar=1[vid];"
    chain += f"[vid][{hud_idx}:v]overlay=0:0:format=auto,format=yuv420p[outv]"
    return chain


def run_spot_only() -> None:
    SPOT_DIR.mkdir(parents=True, exist_ok=True)
    hud_dir = BUILD / "hud_spot"; hud_dir.mkdir(parents=True, exist_ok=True)
    has_audio = (AUDIO_DIR / "tts_manifest.json").exists()
    manifest = build_manifest(use_dummy=not has_audio)
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=BRAVE_PATH, headless=True, args=["--no-sandbox", "--disable-gpu-sandbox"])
        try:
            pg = br.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
            pg.goto(HTML_PATH.resolve().as_uri(), wait_until="load")
            pg.evaluate("(m) => document.fonts.ready.then(() => window.initDoc(m))", manifest)
            for b in manifest["beats"]:
                if b["is_screen"]: continue
                pg.evaluate("(t) => window.seekToMs(t)", b["start_ms"] + int(b["dur_ms"] * 0.65))
                pg.screenshot(path=str(SPOT_DIR / f"spot_{b['id']}.png"))
                print(f"  SPOT {b['id']}")

            pg_h = br.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
            pg_h.goto(HTML_PATH.resolve().as_uri() + "?hud=1", wait_until="load")
            pg_h.evaluate("(m) => document.fonts.ready.then(() => window.initDoc(m))", manifest)
            for b in manifest["beats"]:
                if not b["is_screen"]: continue
                pg_h.evaluate("(t) => window.seekToMs(t)", b["start_ms"] + int(b["dur_ms"] * 0.5))
                hp = hud_dir / f"hud_{b['id']}.png"
                pg_h.screenshot(path=str(hp), omit_background=True)
                cfg = SCREEN_CLIPS[b["id"]]
                subprocess.check_call([
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-ss", str(cfg["spot_t"]), "-i", str(RAW_DRIVE), "-i", str(hp),
                    "-filter_complex", _screen_fc(cfg, 1, None, True),
                    "-map", "[outv]", "-frames:v", "1", str(SPOT_DIR / f"spot_{b['id']}.png"),
                ])
                print(f"  SPOT SCREEN {b['id']}")
        finally:
            br.close()
    print(f"ALL_17_SPOT_FRAMES_READY -> {SPOT_DIR}")


def _render_anim(task: tuple[dict, dict]) -> str:
    beat, manifest = task
    bid = beat["id"]
    out_seg = SEGS_DIR / f"{bid}.mp4"
    if out_seg.exists() and out_seg.stat().st_size > 50_000:
        print(f"  CACHED ANIM {bid}", flush=True)
        return str(out_seg)
    dur_s = beat["seg_dur_ms"] / 1000.0
    n_frames = max(1, int(round(dur_s * FPS)))
    t0_ms = beat["seg_start_ms"]

    proc = subprocess.Popen([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "image2pipe", "-vcodec", "png", "-framerate", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-r", str(FPS), "-movflags", "+faststart", str(out_seg),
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
    if proc.wait() != 0:
        raise RuntimeError(f"FFmpeg failed on {bid}")
    print(f"  DONE ANIM {bid}: {n_frames}f ({dur_s:.2f}s)", flush=True)
    return str(out_seg)


def _render_screens(manifest: dict) -> None:
    hud_dir = BUILD / "hud_full"; hud_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=BRAVE_PATH, headless=True, args=["--no-sandbox", "--disable-gpu-sandbox"])
        try:
            pg_h = br.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
            pg_h.goto(HTML_PATH.resolve().as_uri() + "?hud=1", wait_until="load")
            pg_h.evaluate("(m) => document.fonts.ready.then(() => window.initDoc(m))", manifest)
            for b in manifest["beats"]:
                if not b["is_screen"]: continue
                bid = b["id"]; cfg = SCREEN_CLIPS[bid]
                out_seg = SEGS_DIR / f"{bid}.mp4"
                if out_seg.exists() and out_seg.stat().st_size > 50_000:
                    print(f"  CACHED SCREEN {bid}", flush=True)
                    continue
                seg_s = b["seg_dur_ms"] / 1000.0
                raw_len = cfg["raw_e"] - cfg["raw_s"]
                hp = hud_dir / f"hud_{bid}.png"
                pg_h.evaluate("(t) => window.seekToMs(t)", b["start_ms"] + b["dur_ms"] * 0.5)
                pg_h.screenshot(path=str(hp), omit_background=True)
                subprocess.check_call([
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-ss", f"{cfg['raw_s']:.3f}", "-t", f"{raw_len:.3f}", "-i", str(RAW_DRIVE),
                    "-loop", "1", "-t", f"{seg_s:.3f}", "-i", str(hp),
                    "-filter_complex", _screen_fc(cfg, 1, raw_len / seg_s, False),
                    "-map", "[outv]", "-t", f"{seg_s:.3f}",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-r", str(FPS), str(out_seg),
                ])
                print(f"  DONE SCREEN {bid}: {raw_len:.1f}s -> {seg_s:.2f}s", flush=True)
        finally:
            br.close()


def _gen_bed(out_wav: Path, dur_s: float) -> None:
    sr = 48000; n = int(dur_s * sr)
    chords = [(130.81, 196.00, 246.94), (110.00, 164.81, 220.00), (98.00, 146.83, 196.00), (146.83, 220.00, 261.63)]
    buf = bytearray()
    for i in range(n):
        t = i / sr
        f1, f2, f3 = chords[int(t / 12.0) % len(chords)]
        env = 0.72 + 0.28 * math.sin(2 * math.pi * t / 12.0 - math.pi / 2)
        fade = min(1.0, t / 2.0, (dur_s - t) / 2.5)
        l = (math.sin(2 * math.pi * f1 * t) * 0.45 + math.sin(2 * math.pi * f2 * t) * 0.30 + math.sin(2 * math.pi * f3 * t * 1.001) * 0.20) * 0.042 * env * fade
        r = (math.sin(2 * math.pi * f1 * t * 1.0015) * 0.45 + math.sin(2 * math.pi * f2 * t) * 0.30 + math.sin(2 * math.pi * f3 * t) * 0.20) * 0.042 * env * fade
        buf.extend(struct.pack("<hh", int(max(-1, min(1, l)) * 32767), int(max(-1, min(1, r)) * 32767)))
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes(bytes(buf))


def build_audio(manifest: dict) -> Path:
    total_s = manifest["total_ms"] / 1000.0
    bed_p = AUDIO_DIR / "ambient_bed.wav"
    if not bed_p.exists(): _gen_bed(bed_p, total_s + 2.0)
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
    _render_screens(manifest)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        list(ex.map(_render_anim, [(b, manifest) for b in manifest["beats"] if not b["is_screen"]]))
    master_wav = build_audio(manifest)
    concat_txt = BUILD / "concat_list.txt"
    concat_txt.write_text("\n".join(f"file '{(SEGS_DIR / (b['id'] + '.mp4')).resolve()}'" for b in manifest["beats"]) + "\n", encoding="utf-8")
    subprocess.check_call([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-i", str(master_wav),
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
    run_spot_only() if args.spot_only else run_full()


if __name__ == "__main__":
    main()
