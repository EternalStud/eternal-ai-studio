"""Patch Smart ICT Lab Overview (Part 0) b01 & b02 with real moving student classroom footage.

Reuses b03.mp4..b16.mp4 and existing mastered master_audio_14lufs.wav verbatim (0 Colab units!).
Excludes person walking across lens (~6.8-9s), desk clutter (~9.5-14.2s), close-up faces,
and baked bottom text strip (`crop=1080:836:0:540`). Mutes raw clip audio completely (-an).
"""

from __future__ import annotations

import base64
import json
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build" / "veyon_ict_lab"
RAW_CLIP = BUILD / "raw" / "real_lab_clip.mp4"
CLEAN_BROLL = BUILD / "raw" / "clean_lab_broll.mp4"
ASSETS = BUILD / "assets"
SEGS = BUILD / "segs"
AUDIO_MASTER = BUILD / "audio" / "master_audio_14lufs.wav"
OUT_MP4 = ROOT / "output" / "smart_ict_lab_veyon_master_16x9.mp4"
BRAVE_PATH = "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"
FPS = 30


def _b64(p: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode("ascii")


def extract_thumbnail_still() -> None:
    """Save clean back-of-head classroom still at t=16.8s (c_06) for refreshed thumbnail."""
    out = ASSETS / "lab_students_active.png"
    subprocess.check_call([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-ss", "16.8", "-i", str(RAW_CLIP),
        "-vf", "crop=1080:760:0:540",
        "-frames:v", "1", str(out),
    ])
    print(f"Saved clean thumbnail still -> {out} ({out.stat().st_size // 1024} KB)", flush=True)


def build_clean_broll() -> float:
    """Concat muted Shot A (3.2->6.0s) + Shot B (14.8->21.2s), cropped free of baked text."""
    tmp_a = BUILD / "raw" / "_shot_a.mp4"
    tmp_b = BUILD / "raw" / "_shot_b.mp4"
    for out_p, st, dur in [(tmp_a, 3.2, 2.8), (tmp_b, 14.8, 6.4)]:
        subprocess.check_call([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-ss", f"{st:.2f}", "-t", f"{dur:.2f}", "-i", str(RAW_CLIP),
            "-an", "-vf", "crop=1080:836:0:540,fps=30,setsar=1",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
            str(out_p),
        ])
    cl = BUILD / "raw" / "_broll_concat.txt"
    cl.write_text(f"file '{tmp_a.resolve()}'\nfile '{tmp_b.resolve()}'\n", encoding="utf-8")
    subprocess.check_call([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(cl), "-c", "copy", str(CLEAN_BROLL),
    ])
    tmp_a.unlink(missing_ok=True); tmp_b.unlink(missing_ok=True); cl.unlink(missing_ok=True)
    dur_s = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(CLEAN_BROLL),
    ], text=True).strip())
    print(f"Built clean muted b-roll -> {CLEAN_BROLL} ({dur_s:.2f}s)", flush=True)
    return dur_s


def render_hud_overlays(total_ms: int, b01_ms: int, b02_ms: int) -> tuple[Path, Path]:
    """Render transparent RGBA HUD PNGs leaving exact transparent windows for live video."""
    veyon_uri = _b64(ASSETS / "lab_top_veyon.png")
    p1_pct = (b01_ms * 0.5 / total_ms) * 100.0
    p2_pct = ((b01_ms + b02_ms * 0.5) / total_ms) * 100.0

    html_b01 = f"""<!doctype html><html lang="hi"><head><meta charset="utf-8"/>
<style>
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  html, body {{ width:1920px; height:1080px; overflow:hidden; background:transparent !important;
    font-family:-apple-system,BlinkMacSystemFont,"SF Pro Display","Kohinoor Devanagari",sans-serif; color:#FFF; }}
  .top {{ position:absolute; top:26px; left:48px; right:48px; display:flex; justify-content:space-between; }}
  .pill-l {{ display:inline-flex; align-items:center; gap:12px; padding:10px 22px; border-radius:999px;
    background:rgba(7,17,34,0.92); border:2px solid #22C55E; color:#86EFAC; font-size:20px; font-weight:900; letter-spacing:1px; }}
  .dot {{ width:10px; height:10px; border-radius:50%; background:#22C55E; box-shadow:0 0 12px #22C55E; }}
  .pill-r {{ padding:10px 22px; border-radius:999px; background:rgba(7,17,34,0.92); border:2px solid #FACC15;
    color:#FDE047; font-size:20px; font-weight:900; }}
  .hero {{ position:absolute; left:64px; top:168px; width:848px; display:flex; flex-direction:column; gap:22px; }}
  .kicker {{ display:inline-block; width:fit-content; padding:8px 20px; border-radius:999px;
    background:rgba(250,204,21,0.18); border:2px solid #FACC15; color:#FDE047; font-size:21px; font-weight:900; letter-spacing:1.2px; }}
  .h1 {{ font-size:76px; font-weight:900; line-height:1.02; letter-spacing:-2px; text-shadow:0 8px 28px rgba(0,0,0,0.85); }}
  .green {{ color:#4ADE80; }}
  .sub {{ font-size:30px; font-weight:800; color:#FDE047; line-height:1.3; text-shadow:0 4px 16px rgba(0,0,0,0.8); }}
  .stats {{ display:flex; gap:18px; margin-top:16px; }}
  .st {{ flex:1; padding:20px 18px; border-radius:18px; background:rgba(6,15,30,0.92); border:2px solid #22C55E; text-align:center;
    box-shadow:0 16px 36px rgba(0,0,0,0.6); }}
  .num {{ font-size:48px; font-weight:900; line-height:1; }}
  .lbl {{ font-size:17px; font-weight:800; color:#94A3B8; letter-spacing:1px; margin-top:8px; }}
  /* Transparent cutout border at x:960 y:128 w:888 h:688 */
  .win-frame {{ position:absolute; left:960px; top:128px; width:888px; height:688px; border-radius:22px;
    border:4px solid #22C55E; box-shadow:0 0 42px rgba(34,197,94,0.45), 0 24px 60px rgba(0,0,0,0.7); background:transparent; }}
  .live-chip {{ position:absolute; left:18px; top:18px; display:inline-flex; align-items:center; gap:9px;
    padding:8px 18px; border-radius:999px; background:rgba(5,46,22,0.92); border:2px solid #4ADE80;
    color:#86EFAC; font-size:19px; font-weight:900; letter-spacing:0.8px; }}
  .cap-wrap {{ position:absolute; left:86px; right:86px; bottom:28px; display:flex; flex-direction:column; align-items:center; gap:10px; }}
  .cap {{ padding:14px 30px; border-radius:16px; background:rgba(5,11,22,0.92); border:1.5px solid rgba(148,163,184,0.38);
    font-family:"Kohinoor Devanagari",sans-serif; font-size:32px; font-weight:700; text-align:center; }}
  .rail {{ width:100%; height:5px; border-radius:999px; background:rgba(148,163,184,0.22); overflow:hidden; }}
  .bar {{ height:100%; width:{p1_pct:.2f}%; background:linear-gradient(90deg,#22C55E,#FACC15); }}
</style></head><body>
  <div class="top">
    <div class="pill-l"><span class="dot"></span><span>REAL SCHOOL ICT LAB • LIVE</span></div>
    <div class="pill-r">15 PCs • 1 TEACHER</div>
  </div>
  <div class="hero">
    <div class="kicker">REAL GOVT SCHOOL CLASSROOM</div>
    <div class="h1">ZERO TO<br><span class="green">SMART ICT LAB</span></div>
    <div class="sub">बिना महँगे प्रोजेक्टर के — पूरी क्लास पर 100% कंट्रोल</div>
    <div class="stats">
      <div class="st"><div class="num green">15</div><div class="lbl">CONNECTED PCs</div></div>
      <div class="st" style="border-color:#FACC15;"><div class="num" style="color:#FACC15;">1</div><div class="lbl">TEACHER PC</div></div>
      <div class="st" style="border-color:#38BDF8;"><div class="num" style="color:#38BDF8;">₹0</div><div class="lbl">SOFTWARE COST</div></div>
    </div>
  </div>
  <div class="win-frame"><div class="live-chip"><span class="dot"></span><span>LIVE REAL CLASSROOM</span></div></div>
  <div class="cap-wrap">
    <div class="cap">15 कंप्यूटर, 1 टीचर — बिना महँगे प्रोजेक्टर के पूरी क्लास पर 100% कंट्रोल कैसे करें?</div>
    <div class="rail"><div class="bar"></div></div>
  </div>
</body></html>"""

    html_b02 = f"""<!doctype html><html lang="hi"><head><meta charset="utf-8"/>
<style>
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  html, body {{ width:1920px; height:1080px; overflow:hidden; background:transparent !important;
    font-family:-apple-system,BlinkMacSystemFont,"SF Pro Display","Kohinoor Devanagari",sans-serif; color:#FFF; }}
  .top {{ position:absolute; top:26px; left:48px; right:48px; display:flex; justify-content:space-between; }}
  .pill-l {{ display:inline-flex; align-items:center; gap:12px; padding:10px 22px; border-radius:999px;
    background:rgba(7,17,34,0.92); border:2px solid #22C55E; color:#86EFAC; font-size:20px; font-weight:900; letter-spacing:1px; }}
  .dot {{ width:10px; height:10px; border-radius:50%; background:#22C55E; box-shadow:0 0 12px #22C55E; }}
  .pill-r {{ padding:10px 22px; border-radius:999px; background:rgba(7,17,34,0.92); border:2px solid #FACC15;
    color:#FDE047; font-size:20px; font-weight:900; }}
  .left-img {{ position:absolute; left:68px; top:112px; width:1054px; height:812px; border-radius:20px;
    overflow:hidden; border:3px solid #22C55E; box-shadow:0 0 36px rgba(34,197,94,0.28), 0 22px 50px rgba(0,0,0,0.65); background:#050B16; }}
  .left-img img {{ width:100%; height:100%; object-fit:cover; display:block; }}
  .chip {{ position:absolute; left:16px; top:16px; display:inline-flex; align-items:center; gap:9px;
    padding:7px 16px; border-radius:999px; background:rgba(5,46,22,0.92); border:2px solid #4ADE80;
    color:#86EFAC; font-size:18px; font-weight:900; }}
  /* Transparent video cutout at x:1156 y:112 w:696 h:438 */
  .right-vid-frame {{ position:absolute; left:1156px; top:112px; width:696px; height:438px; border-radius:20px;
    border:3px solid #38BDF8; box-shadow:0 0 32px rgba(56,189,248,0.32), 0 20px 46px rgba(0,0,0,0.65); background:transparent; }}
  .kpis {{ position:absolute; left:1156px; top:574px; width:696px; display:flex; flex-direction:column; gap:18px; }}
  .kpi {{ padding:22px 26px; border-radius:16px; background:rgba(10,22,42,0.94);
    border:2px solid rgba(56,189,248,0.38); display:flex; justify-content:space-between; align-items:center; }}
  .kl {{ font-size:23px; font-weight:700; color:#CBD5E1; }}
  .kv {{ font-size:28px; font-weight:900; }}
  .cap-wrap {{ position:absolute; left:86px; right:86px; bottom:28px; display:flex; flex-direction:column; align-items:center; gap:10px; }}
  .cap {{ padding:14px 30px; border-radius:16px; background:rgba(5,11,22,0.92); border:1.5px solid rgba(148,163,184,0.38);
    font-family:"Kohinoor Devanagari",sans-serif; font-size:32px; font-weight:700; text-align:center; }}
  .rail {{ width:100%; height:5px; border-radius:999px; background:rgba(148,163,184,0.22); overflow:hidden; }}
  .bar {{ height:100%; width:{p2_pct:.2f}%; background:linear-gradient(90deg,#22C55E,#FACC15); }}
</style></head><body>
  <div class="top">
    <div class="pill-l"><span class="dot"></span><span>LIVE PROOF • REAL SETUP</span></div>
    <div class="pill-r">₹0 SOFTWARE COST</div>
  </div>
  <div class="left-img">
    <img src="{veyon_uri}" />
    <div class="chip"><span class="dot"></span><span>REAL LAB • 14 LIVE SCREENS</span></div>
  </div>
  <div class="right-vid-frame">
    <div class="chip" style="border-color:#38BDF8;color:#7DD3FC;background:rgba(8,47,73,0.92);"><span class="dot" style="background:#38BDF8;"></span><span>LIVE STUDENTS</span></div>
  </div>
  <div class="kpis">
    <div class="kpi"><span class="kl">Software License</span><span class="kv" style="color:#4ADE80;">₹0 FREE</span></div>
    <div class="kpi"><span class="kl">Projector Required?</span><span class="kv" style="color:#FACC15;">NO • DEMO MODE</span></div>
    <div class="kpi"><span class="kl">Teacher Control</span><span class="kv" style="color:#38BDF8;">1-CLICK ALL 14</span></div>
  </div>
  <div class="cap-wrap">
    <div class="cap">मेरे ICT Lab का असली सेटअप: 14 स्टूडेंट स्क्रीन लाइव + 1-Click ब्रॉडकास्ट + ₹0 खर्च!</div>
    <div class="rail"><div class="bar"></div></div>
  </div>
</body></html>"""

    hud1 = BUILD / "hud_b01_v2.png"
    hud2 = BUILD / "hud_b02_v2.png"
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=BRAVE_PATH, headless=True, args=["--no-sandbox", "--disable-gpu-sandbox"])
        pg = br.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        pg.set_content(html_b01, wait_until="load")
        pg.screenshot(path=str(hud1), omit_background=True)
        pg.set_content(html_b02, wait_until="load")
        pg.screenshot(path=str(hud2), omit_background=True)
        br.close()
    print(f"Rendered transparent overlays: {hud1.name}, {hud2.name}", flush=True)
    return hud1, hud2


def main() -> None:
    tl = json.loads((BUILD / "timeline.json").read_text(encoding="utf-8"))
    by_id = {b["id"]: b for b in tl["beats"]}
    b01_s = by_id["b01"]["seg_dur_ms"] / 1000.0
    b02_s = by_id["b02"]["seg_dur_ms"] / 1000.0

    extract_thumbnail_still()
    broll_s = build_clean_broll()
    hud1, hud2 = render_hud_overlays(tl["total_ms"], by_id["b01"]["seg_dur_ms"], by_id["b02"]["seg_dur_ms"])

    # Patched b01.mp4: blurred full-bleed ambient b-roll + crisp live classroom card on right + hud1
    f1 = b01_s / broll_s
    fc1 = (
        f"[0:v]setpts=(PTS-STARTPTS)*{f1:.6f},fps={FPS},split[a][b];"
        "[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,gblur=sigma=24,eq=brightness=-0.34:saturation=0.85[bg];"
        "[b]scale=880:680:force_original_aspect_ratio=increase,crop=880:680,setsar=1[fg];"
        "[bg][fg]overlay=964:132[vid];"
        "[vid][1:v]overlay=0:0:format=auto,format=yuv420p[outv]"
    )
    subprocess.check_call([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(CLEAN_BROLL), "-loop", "1", "-t", f"{b01_s:.3f}", "-i", str(hud1),
        "-filter_complex", fc1, "-map", "[outv]", "-t", f"{b01_s:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
        str(SEGS / "b01.mp4"),
    ])
    print(f"Patched b01.mp4 ({b01_s:.2f}s)", flush=True)

    # Patched b02.mp4: live classroom video card inside right-top window + hud2 (which includes 14-PC Veyon photo + KPIs)
    f2 = b02_s / broll_s
    fc2 = (
        f"[0:v]setpts=(PTS-STARTPTS)*{f2:.6f},fps={FPS},"
        "scale=690:432:force_original_aspect_ratio=increase,crop=690:432,"
        "pad=1920:1080:1159:115:color=0x060D1B,setsar=1[vid];"
        "[vid][1:v]overlay=0:0:format=auto,format=yuv420p[outv]"
    )
    subprocess.check_call([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(CLEAN_BROLL), "-loop", "1", "-t", f"{b02_s:.3f}", "-i", str(hud2),
        "-filter_complex", fc2, "-map", "[outv]", "-t", f"{b02_s:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
        str(SEGS / "b02.mp4"),
    ])
    print(f"Patched b02.mp4 ({b02_s:.2f}s)", flush=True)

    # Re-concat all 16 segments + existing mastered audio (-14.0 LUFS)
    concat_txt = BUILD / "concat_list_v2.txt"
    concat_txt.write_text("\n".join(f"file '{(SEGS / (b['id'] + '.mp4')).resolve()}'" for b in tl["beats"]) + "\n", encoding="utf-8")
    subprocess.check_call([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-i", str(AUDIO_MASTER),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest", "-movflags", "+faststart", str(OUT_MP4),
    ])
    print(f"PATCHED_OVERVIEW_READY -> {OUT_MP4} ({OUT_MP4.stat().st_size / (1024*1024):.2f} MB)", flush=True)


if __name__ == "__main__":
    main()
