"""Render a high-CTR 1280x720 (16:9) YouTube thumbnail for the Smart ICT Lab / Veyon Master video."""

from __future__ import annotations

import base64
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "build" / "veyon_ict_lab" / "assets"
OUT_PNG = ROOT / "output" / "smart_ict_lab_veyon_thumbnail.png"
BRAVE_PATH = "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"


def _data_uri(p: Path) -> str:
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def build_html() -> str:
    lab_room_uri = _data_uri(ASSETS / "lab_students_active.png")
    lab_veyon_uri = _data_uri(ASSETS / "lab_top_veyon.png")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1280px; height: 720px; overflow: hidden;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Helvetica Neue", Arial, sans-serif;
    background: #050B18; color: #FFFFFF;
  }}
  .canvas {{
    position: relative; width: 1280px; height: 720px;
    background:
      radial-gradient(circle at 80% 38%, rgba(34, 197, 94, 0.28) 0%, transparent 48%),
      radial-gradient(circle at 22% 28%, rgba(250, 204, 21, 0.16) 0%, transparent 44%),
      linear-gradient(135deg, #050B18 0%, #0A1E36 58%, #061729 100%);
  }}
  .grid {{
    position: absolute; inset: 0;
    background-image:
      linear-gradient(rgba(148, 163, 184, 0.06) 1px, transparent 1px),
      linear-gradient(90deg, rgba(148, 163, 184, 0.06) 1px, transparent 1px);
    background-size: 40px 40px;
  }}

  /* Left Hero Column: x 46..740 */
  .left {{
    position: absolute; left: 46px; top: 44px; width: 694px; height: 632px;
    display: flex; flex-direction: column; justify-content: space-between; z-index: 2;
  }}
  .kicker {{
    display: inline-flex; align-items: center; gap: 10px; width: fit-content;
    padding: 9px 20px; border-radius: 999px;
    background: rgba(250, 204, 21, 0.16); border: 2.5px solid #FACC15;
    color: #FDE047; font-size: 22px; font-weight: 900; letter-spacing: 1.4px;
    text-transform: uppercase;
  }}
  .k-dot {{ width: 10px; height: 10px; border-radius: 50%; background: #FACC15; box-shadow: 0 0 10px #FACC15; }}
  .hero-stack {{ display: flex; flex-direction: column; gap: 10px; }}
  .h1 {{
    font-size: 92px; font-weight: 900; line-height: 0.94; letter-spacing: -2.4px;
    color: #FFFFFF; text-shadow: 0 10px 28px rgba(0,0,0,0.85); white-space: nowrap;
  }}
  .h2 {{
    font-size: 72px; font-weight: 900; line-height: 1.02; letter-spacing: -1.6px;
    color: #22C55E; text-shadow: 0 0 32px rgba(34,197,94,0.45), 0 8px 24px rgba(0,0,0,0.8);
    white-space: nowrap;
  }}
  .h3-row {{ display: flex; align-items: center; gap: 18px; margin-top: 8px; }}
  .free-pill {{
    background: #FACC15; color: #090D16; font-size: 50px; font-weight: 900;
    padding: 8px 24px; border-radius: 14px; letter-spacing: -1px;
    box-shadow: 0 10px 28px rgba(250,204,21,0.38); white-space: nowrap;
  }}
  .steps-txt {{
    font-size: 46px; font-weight: 900; color: #E2E8F0;
    text-shadow: 0 6px 20px rgba(0,0,0,0.75); white-space: nowrap;
  }}
  .trust-bar {{
    display: inline-flex; align-items: center; gap: 12px; width: fit-content;
    padding: 13px 22px; border-radius: 16px;
    background: rgba(15, 23, 42, 0.90); border: 1.8px solid rgba(148,163,184,0.34);
    font-size: 21px; font-weight: 900; letter-spacing: 0.7px; color: #E2E8F0;
    white-space: nowrap;
  }}

  /* Right Visual Proof Card: x 764..1238, y 40..595 (bottom-right y>605 open for YouTube badge) */
  .proof-frame {{
    position: absolute; left: 764px; top: 40px; width: 474px; height: 552px;
    transform: rotate(-1.5deg);
    background: rgba(8, 19, 36, 0.96);
    border: 3px solid #22C55E;
    border-radius: 22px;
    padding: 14px;
    box-shadow: 0 26px 60px rgba(0,0,0,0.72), 0 0 42px rgba(34,197,94,0.28);
    display: flex; flex-direction: column; gap: 12px; z-index: 3;
  }}
  .img-box {{
    position: relative; border-radius: 14px; overflow: hidden;
    border: 2px solid rgba(148,163,184,0.35); background: #040812;
  }}
  .img-box img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .tag-live {{
    position: absolute; top: 10px; left: 10px;
    padding: 5px 12px; border-radius: 999px;
    background: rgba(5,46,22,0.92); border: 1.5px solid #4ADE80;
    color: #86EFAC; font-size: 13px; font-weight: 900; letter-spacing: 0.8px;
  }}
  .chips-row {{ display: flex; gap: 9px; }}
  .chip {{
    flex: 1; text-align: center; padding: 9px 6px; border-radius: 10px;
    background: linear-gradient(180deg, #22C55E 0%, #15803D 100%);
    border: 2px solid #86EFAC; color: #FFFFFF;
    font-size: 17px; font-weight: 900; letter-spacing: 0.4px;
    box-shadow: 0 4px 12px rgba(34,197,94,0.4); white-space: nowrap;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="grid"></div>
    <div class="left">
      <div class="kicker"><span class="k-dot"></span><span>ZERO TO SMART ICT LAB</span></div>
      <div class="hero-stack">
        <div class="h1">VEYON MASTER</div>
        <div class="h2">15 PCs • 1 TEACHER</div>
        <div class="h3-row">
          <div class="free-pill">₹0 FREE SETUP!</div>
          <div class="steps-txt">7 STEPS</div>
        </div>
      </div>
      <div class="trust-bar">LAN • VEYON • OPENDNS • FULL CONTROL</div>
    </div>

    <div class="proof-frame">
      <div class="img-box" style="height: 256px;">
        <img src="{lab_room_uri}" />
        <div class="tag-live">● REAL SCHOOL LAB</div>
      </div>
      <div class="img-box" style="height: 196px; border-color: #38BDF8;">
        <img src="{lab_veyon_uri}" />
        <div class="tag-live" style="border-color:#38BDF8;color:#7DD3FC;background:rgba(8,47,73,0.92);">14 SCREENS LIVE</div>
      </div>
      <div class="chips-row">
        <div class="chip">DEMO ✓</div>
        <div class="chip">LOCK ✓</div>
        <div class="chip">CONTROL ✓</div>
      </div>
    </div>
  </div>
</body>
</html>
"""


def main() -> None:
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=BRAVE_PATH, headless=True, args=["--no-sandbox", "--disable-gpu-sandbox"])
        page = br.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        page.set_content(build_html(), wait_until="load")
        page.screenshot(path=str(OUT_PNG), type="png")
        br.close()
    print(f"Rendered thumbnail -> {OUT_PNG} ({OUT_PNG.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
