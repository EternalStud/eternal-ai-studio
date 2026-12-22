"""Build the 16:9 (1920x1080 @ 30fps) flagship guide: Zero to Smart ICT Lab (Veyon Master).

Combines:
- 12 bespoke continuously animated HTML5/Canvas/SVG scenes (Playwright + Brave Browser)
- 4 authentic zoomed/blurred Veyon 4.10.2.0 screen-recording beats overlaid with RGBA HUD
- 16 ChatterboxMultilingualTTS Hindi narration beats (synthesized on Google Colab T4)
- Stereo ambient tech bed + chimes mastered to -14.0 LUFS / <= -1.3 dBFS true peak

Supports `--spot-only` to visually inspect all 16 beats before full multi-minute rendering.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import struct
import subprocess
import sys
import wave
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build" / "veyon_ict_lab"
RAW_DRIVE = BUILD / "raw" / "veyon_master_drive.mp4"
AUDIO_DIR = BUILD / "audio"
SPOT_DIR = BUILD / "spot"
SEGS_DIR = BUILD / "segs"
HTML_PATH = ROOT / "scenes" / "veyon_ict_lab_16x9.html"
OUT_MP4 = ROOT / "output" / "smart_ict_lab_veyon_master_16x9.mp4"
BRAVE_PATH = "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"
FPS = 30

# Beat metadata: (id, kicker, badge, caption_hi, callout_optional, chapter_label_optional)
BEAT_META = [
    ("b01", "REAL SCHOOL ICT LAB • HOOK", "15 PCs • 1 TEACHER",
     "15 कंप्यूटर, 1 टीचर — बिना महँगे प्रोजेक्टर के पूरी क्लास पर 100% कंट्रोल कैसे करें?", "",
     "Hook: 15 PCs, 1 Teacher, ₹0 Software"),
    ("b02", "LIVE PROOF • REAL SETUP", "₹0 SOFTWARE COST",
     "मेरे ICT Lab का असली सेटअप: 14 स्टूडेंट स्क्रीन लाइव + 1-Click ब्रॉडकास्ट + ₹0 खर्च!", "", ""),
    ("b03", "COMPLETE BLUEPRINT", "7 PILLARS",
     "किसी भी साधारण स्कूल रूम को Smart, Safe & Structured ICT Lab बनाने के 7 Steps", "",
     "Complete 7-Pillar Smart ICT Lab Blueprint"),
    ("b04", "PILLAR 01 • NETWORKING", "GIGABIT LAN",
     "Wi-Fi नहीं — 16-Port Gigabit Switch + Private Network + PC_Lab_01..14 नाम रखें", "",
     "Pillar 1: Stable Wired LAN & Hostnames"),
    ("b05", "PILLAR 02 • SECURITY", "2 ACCOUNTS",
     "हर PC पर 2 अलग Accounts: पासवर्ड-लॉक्ड Admin (Teacher) + Standard Student Account", "",
     "Pillar 2: Admin vs Student Account Separation"),
    ("b06", "PILLAR 03 • LOCKDOWN", "GPEDIT + NTFS",
     "Win+R → gpedit.msc से Control Panel लॉक करें + Sensitive Folders पर NTFS Deny लगाएँ", "",
     "Pillar 3: Student Account Restrictions (gpedit.msc)"),
    ("b07", "PILLAR 04 • SAFE INTERNET", "OPENDNS FREE",
     "Router DNS में OpenDNS FamilyShield डालें: 208.67.222.123 & 208.67.220.123", "",
     "Pillar 4: Free Internet Filtering via OpenDNS"),
    ("b08", "PILLAR 05 • VEYON MASTER", "TEACHER PC DEMO",
     "veyon.io से 64-bit Setup चलाएँ — Teacher PC पर Veyon Master टिक रहना ज़रूरी है!",
     "REAL DEMO • Download: veyon.io (Free & Open-Source)",
     "Pillar 5: Veyon Master Install on Teacher PC"),
    ("b09", "PILLAR 05 • CONFIGURATOR", "KEY FILE AUTH",
     "General Tab में Authentication Method = Key file authentication चुनें + Access verify करें",
     "REAL DEMO • General → Key file authentication", ""),
    ("b10", "PILLAR 05 • AUTH KEYS", "CRITICAL STEP",
     "Create Key Pair → Private Key सिर्फ़ Teacher PC पर, केवल Public Key USB में Export करें!",
     "REAL DEMO • Export ONLY public_key.pem (Pair ID blurred)",
     "Veyon Key Pair Setup (Private vs Public Key)"),
    ("b11", "PILLAR 05 • LAB DIRECTORY", "14 STUDENT PCs",
     "Locations & Computers में Lab जोड़ें + PC_Lab_01..14 नाम डालें → Apply दबाएँ!",
     "REAL DEMO • Builtin Directory → 14 PCs Added",
     "Adding 14 Student PCs (PC_Lab_01–14) & Restart"),
    ("b12", "STUDENT PC • 3 STEPS", "2 MINS / PC",
     "Student PC: (1) Veyon Master UNCHECK  (2) Public Key Import  (3) Port 11100 Allow", "",
     "3-Step Setup on Every Student PC (Port 11100)"),
    ("b13", "LIVE CONTROL DECK", "1-CLICK MAGIC",
     "Demo Broadcast, Lock Screen, Remote Control & 1-Click Shutdown — बिना प्रोजेक्टर के!", "",
     "Live Veyon Master Classroom Controls Demo"),
    ("b14", "PILLAR 06 • FILE SHARING", "NO PEN DRIVES",
     "Teacher PC LabShare → Z:\\ Drive: Notes (Read-Only) + Submissions (Read/Write)", "",
     "Pillar 6: Central Shared Folder (Z: Drive)"),
    ("b15", "PILLAR 07 • SOFTWARE", "ADMIN INSTALL",
     "Lock करने से पहले Admin Account से Office, Typing, Python, VS Code & Scratch डालें", "",
     "Pillar 7: Essential Free Lab Software Stack"),
    ("b16", "COMPLETE BLUEPRINT ✓", "ETERNAL STUDENT",
     "7 Steps Complete! Video Share करें, Telegram से जुड़ें — आपके लैब में कितने PC हैं?", "",
     "Summary, Support Telegram & Next Steps"),
]

# Real screen-recording slice config for b08-b11
# Mode:
#   "smart_center": crop center area of installer/SmartScreen (excludes left explorer & taskbar)
#   "dialog_card":  crop exact Veyon Configurator dialog (x=624,y=158,w=672,h=684), blur Pair ID if b10, pad onto 1920x1080 #060D1B canvas
#   "fullscreen":   crop above taskbar (1920x1024), scale crisp onto 1920x1080
SCREEN_CLIPS = {
    "b08": {"raw_s": 8.0,   "raw_e": 35.0,  "mode": "smart_center", "blur_pair_id": False, "spot_t": 23.7},
    "b09": {"raw_s": 42.0,  "raw_e": 80.0,  "mode": "dialog_card",  "blur_pair_id": False, "spot_t": 45.0},
    "b10": {"raw_s": 92.0,  "raw_e": 122.0, "mode": "dialog_card",  "blur_pair_id": True,  "spot_t": 118.5},
    "b11": {"raw_s": 142.0, "raw_e": 359.0, "mode": "fullscreen",   "blur_pair_id": False, "spot_t": 353.0},
}


def _probe_dur_ms(p: Path) -> int:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
        text=True,
    ).strip()
    return int(round(float(out) * 1000.0))


def build_manifest(use_dummy: bool = False) -> dict:
    cur_ms = 350
    beats = []
    tts_m_path = AUDIO_DIR / "tts_manifest.json"
    tts_m = json.loads(tts_m_path.read_text(encoding="utf-8")) if (not use_dummy and tts_m_path.exists()) else {}

    for bid, kicker, badge, cap, callout, ch in BEAT_META:
        if use_dummy:
            dur_ms = 12000
            wav_str = ""
        else:
            wav_p = AUDIO_DIR / f"clean_{bid}.wav"
            assert wav_p.exists(), f"Missing synthesized audio: {wav_p}"
            dur_ms = _probe_dur_ms(wav_p)
            wav_str = str(wav_p)
        gap_ms = 320
        seg_ms = dur_ms + gap_ms
        beats.append({
            "id": bid,
            "kicker": kicker,
            "badge": badge,
            "cap": cap,
            "callout": callout,
            "chapter": ch,
            "start_ms": cur_ms,
            "end_ms": cur_ms + dur_ms,
            "seg_start_ms": cur_ms - (350 if bid == "b01" else 0),
            "dur_ms": dur_ms,
            "seg_dur_ms": seg_ms + (350 if bid == "b01" else 0),
            "wav": wav_str,
            "is_screen": bid in SCREEN_CLIPS,
            "text": tts_m.get(bid, {}).get("text", ""),
        })
        cur_ms += seg_ms

    total_ms = cur_ms + 400
    manifest = {"total_ms": total_ms, "beats": beats}
    if not use_dummy:
        (BUILD / "timeline.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


def _screen_vf(cfg: dict, speed_ratio: float | None = None, is_still: bool = False) -> str:
    """Build fast, SAR-clean FFmpeg filtergraph (setpts + fps FIRST before spatial filters)."""
    parts = []
    if not is_still and speed_ratio is not None:
        inv_sr = 1.0 / max(0.05, speed_ratio)
        parts.append(f"setpts=(PTS-STARTPTS)*{inv_sr:.6f},fps={FPS}")
    if cfg["blur_pair_id"]:
        # Native 1920x1080 blur strictly over Pair ID column (`e482bf491b2f6916`) on both rows
        parts.append(
            "split[base][bsrc];"
            "[bsrc]crop=124:68:1002:472,avgblur=sizeX=16:sizeY=16[bblur];"
            "[base][bblur]overlay=1002:472"
        )
        # Note: split/overlay uses filter_complex syntax, handled directly by caller
    return ",".join(parts)


def _build_screen_filter_complex(cfg: dict, hud_idx: int, speed_ratio: float | None, is_still: bool) -> str:
    pre = "setpts=PTS-STARTPTS," if is_still else f"setpts=(PTS-STARTPTS)*{1.0 / max(0.05, speed_ratio):.6f},fps={FPS},"
    mode = cfg["mode"]

    if cfg["blur_pair_id"]:
        # Apply native-resolution blur over Pair ID before cropping dialog
        chain = (
            f"[0:v]{pre}split[raw0][raw1];"
            "[raw1]crop=124:68:1002:472,avgblur=sizeX=18:sizeY=18[bl];"
            "[raw0][bl]overlay=1002:472[red];"
        )
        src = "[red]"
    else:
        chain = f"[0:v]{pre}null[red];"
        src = "[red]"

    if mode == "dialog_card":
        # Crop crisp Veyon Configurator dialog (excludes Explorer/OneDrive/private_key.pem behind it!)
        # Pad centered directly onto 1920x1080 dark navy canvas (no async `color` source PTS mismatch!)
        chain += (
            f"{src}crop=660:672:630:164,scale=-2:790:flags=lanczos,"
            "pad=1920:1080:(ow-iw)/2:102:color=0x060D1B,setsar=1[vid];"
        )
    elif mode == "smart_center":
        # Crop centered dialog zone (excludes left Explorer folders & bottom taskbar)
        chain += (
            f"{src}crop=1248:702:336:170,scale=1640:922:flags=lanczos,"
            "pad=1920:1080:(ow-iw)/2:70:color=0x060D1B,setsar=1[vid];"
        )
    else:
        # Fullscreen Veyon Configurator above Windows taskbar (y=0..1016)
        chain += (
            f"{src}crop=1920:1016:0:0,scale=1860:984:flags=lanczos,"
            "pad=1920:1080:(ow-iw)/2:38:color=0x060D1B,setsar=1[vid];"
        )

    chain += f"[vid][{hud_idx}:v]overlay=0:0:format=auto,format=yuv420p[outv]"
    return chain


def run_spot_only() -> None:
    SPOT_DIR.mkdir(parents=True, exist_ok=True)
    has_audio = (AUDIO_DIR / "tts_manifest.json").exists()
    manifest = build_manifest(use_dummy=not has_audio)
    hud_dir = BUILD / "hud_spot"
    hud_dir.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=BRAVE_PATH, headless=True, args=["--no-sandbox", "--disable-gpu-sandbox"])
        try:
            # 1. Animated scene spot frames
            pg = br.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
            pg.goto(HTML_PATH.resolve().as_uri(), wait_until="load")
            pg.evaluate("(m) => document.fonts.ready.then(() => window.initDoc(m))", manifest)
            for b in manifest["beats"]:
                if b["is_screen"]:
                    continue
                t_ms = b["start_ms"] + int(b["dur_ms"] * 0.65)
                pg.evaluate("(t) => window.seekToMs(t)", t_ms)
                out_p = SPOT_DIR / f"spot_{b['id']}.png"
                pg.screenshot(path=str(out_p))
                print(f"  SPOT {b['id']} -> {out_p.name}")

            # 2. Transparent RGBA HUD overlays for screen-demo beats
            pg_hud = br.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
            pg_hud.goto(HTML_PATH.resolve().as_uri() + "?hud=1", wait_until="load")
            pg_hud.evaluate("(m) => document.fonts.ready.then(() => window.initDoc(m))", manifest)
            for b in manifest["beats"]:
                if not b["is_screen"]:
                    continue
                t_ms = b["start_ms"] + int(b["dur_ms"] * 0.5)
                pg_hud.evaluate("(t) => window.seekToMs(t)", t_ms)
                hud_p = hud_dir / f"hud_{b['id']}.png"
                pg_hud.screenshot(path=str(hud_p), omit_background=True)

                cfg = SCREEN_CLIPS[b["id"]]
                fc = _build_screen_filter_complex(cfg, 1, None, True)
                out_p = SPOT_DIR / f"spot_{b['id']}.png"
                subprocess.check_call([
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-ss", str(cfg["spot_t"]), "-i", str(RAW_DRIVE),
                    "-i", str(hud_p),
                    "-filter_complex", fc,
                    "-map", "[outv]", "-frames:v", "1", str(out_p),
                ])
                print(f"  SPOT SCREEN {b['id']} -> {out_p.name}")
        finally:
            br.close()
    print(f"ALL_16_SPOT_FRAMES_READY -> {SPOT_DIR}")


def _render_anim_segment(task: tuple[dict, dict]) -> str:
    beat, manifest = task
    bid = beat["id"]
    out_seg = SEGS_DIR / f"{bid}.mp4"
    dur_s = beat["seg_dur_ms"] / 1000.0
    n_frames = max(1, int(round(dur_s * FPS)))
    t0_ms = beat["seg_start_ms"]

    ff_cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "image2pipe", "-vcodec", "png", "-framerate", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-r", str(FPS), "-movflags", "+faststart",
        str(out_seg),
    ]
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=BRAVE_PATH, headless=True, args=["--no-sandbox", "--disable-gpu-sandbox"])
        try:
            pg = br.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
            pg.goto(HTML_PATH.resolve().as_uri(), wait_until="load")
            pg.evaluate("(m) => document.fonts.ready.then(() => window.initDoc(m))", manifest)
            for fi in range(n_frames):
                t_ms = t0_ms + (fi * 1000.0) / FPS
                pg.evaluate("(t) => window.seekToMs(t)", t_ms)
                png = pg.screenshot(type="png")
                proc.stdin.write(png)
        finally:
            br.close()
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg failed for animated segment {bid} (rc={rc})")
    print(f"  DONE ANIM {bid}: {n_frames} frames ({dur_s:.2f}s) -> {out_seg.name}", flush=True)
    return str(out_seg)


def _render_screen_segments(manifest: dict) -> None:
    hud_dir = BUILD / "hud_full"
    hud_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=BRAVE_PATH, headless=True, args=["--no-sandbox", "--disable-gpu-sandbox"])
        try:
            pg_hud = br.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
            pg_hud.goto(HTML_PATH.resolve().as_uri() + "?hud=1", wait_until="load")
            pg_hud.evaluate("(m) => document.fonts.ready.then(() => window.initDoc(m))", manifest)
            for b in manifest["beats"]:
                if not b["is_screen"]:
                    continue
                bid = b["id"]
                cfg = SCREEN_CLIPS[bid]
                out_seg = SEGS_DIR / f"{bid}.mp4"
                seg_s = b["seg_dur_ms"] / 1000.0
                raw_len = cfg["raw_e"] - cfg["raw_s"]
                speed_ratio = raw_len / seg_s

                # Render transparent HUD overlay once per beat (mid progress shows steady bar)
                hud_p = hud_dir / f"hud_{bid}.png"
                pg_hud.evaluate("(t) => window.seekToMs(t)", b["start_ms"] + b["dur_ms"] * 0.5)
                pg_hud.screenshot(path=str(hud_p), omit_background=True)

                fc = _build_screen_filter_complex(cfg, 1, speed_ratio, False)
                subprocess.check_call([
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-ss", f"{cfg['raw_s']:.3f}", "-t", f"{raw_len:.3f}", "-i", str(RAW_DRIVE),
                    "-loop", "1", "-t", f"{seg_s:.3f}", "-i", str(hud_p),
                    "-filter_complex", fc,
                    "-map", "[outv]", "-t", f"{seg_s:.3f}",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-r", str(FPS),
                    str(out_seg),
                ])
                print(f"  DONE SCREEN {bid}: raw {raw_len:.1f}s -> {seg_s:.2f}s (speed {speed_ratio:.2f}x)", flush=True)
        finally:
            br.close()


def _generate_ambient_bed(out_wav: Path, dur_s: float) -> None:
    """Gentle warm ambient stereo synth bed + soft chapter chimes in pure Python."""
    sr = 48000
    n = int(dur_s * sr)
    chords = [(130.81, 196.00, 246.94), (110.00, 164.81, 220.00), (98.00, 146.83, 196.00), (146.83, 220.00, 261.63)]
    buf = bytearray()
    for i in range(n):
        t = i / sr
        c_idx = int(t / 12.0) % len(chords)
        f1, f2, f3 = chords[c_idx]
        env = 0.72 + 0.28 * math.sin(2 * math.pi * t / 12.0 - math.pi / 2)
        fade = min(1.0, t / 2.0, (dur_s - t) / 2.5)
        l = (math.sin(2 * math.pi * f1 * t) * 0.45 + math.sin(2 * math.pi * f2 * t) * 0.30 + math.sin(2 * math.pi * f3 * t * 1.001) * 0.20) * 0.045 * env * fade
        r = (math.sin(2 * math.pi * f1 * t * 1.0015) * 0.45 + math.sin(2 * math.pi * f2 * t) * 0.30 + math.sin(2 * math.pi * f3 * t) * 0.20) * 0.045 * env * fade
        li = max(-32767, min(32767, int(l * 32767)))
        ri = max(-32767, min(32767, int(r * 32767)))
        buf.extend(struct.pack("<hh", li, ri))
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(buf))


def build_master_audio(manifest: dict) -> Path:
    total_s = manifest["total_ms"] / 1000.0
    bed_wav = AUDIO_DIR / "ambient_bed.wav"
    if not bed_wav.exists():
        print("Generating subtle stereo ambient bed...", flush=True)
        _generate_ambient_bed(bed_wav, total_s + 2.0)

    inputs = []
    delays = []
    labels = []
    for i, b in enumerate(manifest["beats"]):
        inputs.extend(["-i", b["wav"]])
        st = b["start_ms"]
        delays.append(f"[{i}:a]adelay={st}|{st}[a{i}]")
        labels.append(f"[a{i}]")

    bed_idx = len(manifest["beats"])
    inputs.extend(["-i", str(bed_wav)])
    fc = (
        ";".join(delays)
        + f";{''.join(labels)}amix=inputs={bed_idx}:normalize=0[vox];"
        + f"[{bed_idx}:a]volume=0.22[bed];"
        + f"[vox][bed]amix=inputs=2:normalize=0,apad=pad_dur=2,atrim=0:{total_s:.3f},"
        + "loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=0.84:attack=3:release=40:level=disabled[outa]"
    )
    out_a = AUDIO_DIR / "master_audio_14lufs.wav"
    subprocess.check_call([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        *inputs, "-filter_complex", fc,
        "-map", "[outa]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out_a),
    ])
    print(f"MASTER_AUDIO_READY -> {out_a} ({total_s:.2f}s)", flush=True)
    return out_a


def run_full_render() -> None:
    SEGS_DIR.mkdir(parents=True, exist_ok=True)
    OUT_MP4.parent.mkdir(parents=True, exist_ok=True)
    manifest = build_manifest(use_dummy=False)
    print(f"Total timeline: {manifest['total_ms']/1000:.2f}s ({manifest['total_ms']/60000:.2f} min)", flush=True)

    # 1. Render 4 real screen-recording beats
    print("[1/4] Rendering 4 real Veyon Master screen-recording segments...", flush=True)
    _render_screen_segments(manifest)

    # 2. Render 12 bespoke animated HTML/Canvas segments (2 parallel workers safe on 8 GB M2)
    print("[2/4] Rendering 12 animated Canvas/SVG segments (2 workers)...", flush=True)
    anim_tasks = [(b, manifest) for b in manifest["beats"] if not b["is_screen"]]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        list(ex.map(_render_anim_segment, anim_tasks))

    # 3. Mix & master audio (-14 LUFS, TP <= -1.3 dBFS)
    print("[3/4] Mastering 16 Hindi beats + stereo ambient bed (-14 LUFS)...", flush=True)
    master_wav = build_master_audio(manifest)

    # 4. Concat video segments + mux mastered AAC audio
    print("[4/4] Concatenating & muxing final 1920x1080 MP4...", flush=True)
    concat_txt = BUILD / "concat_list.txt"
    lines = [f"file '{(SEGS_DIR / (b['id'] + '.mp4')).resolve()}'" for b in manifest["beats"]]
    concat_txt.write_text("\n".join(lines) + "\n", encoding="utf-8")

    subprocess.check_call([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-i", str(master_wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest", "-movflags", "+faststart",
        str(OUT_MP4),
    ])
    print(f"FINAL_VIDEO_READY -> {OUT_MP4} ({OUT_MP4.stat().st_size / (1024*1024):.2f} MB)", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spot-only", action="store_true")
    args = ap.parse_args()
    if args.spot_only:
        run_spot_only()
    else:
        run_full_render()


if __name__ == "__main__":
    main()
