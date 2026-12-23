"""Render a high-CTR 1280x720 (16:9) YouTube thumbnail for Veyon Master Part 1 (Complete Setup)."""

from __future__ import annotations

import base64
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
VEYON_IMG = ROOT / "build" / "veyon_ict_lab" / "assets" / "lab_top_veyon.png"
OUT_PNG = ROOT / "output" / "veyon_part1_thumbnail.png"
BRAVE_PATH = "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"


def _data_uri(p: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode("ascii")


def main() -> None:
    uri = _data_uri(VEYON_IMG)
    html = f"""<!doctype html>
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
      radial-gradient(circle at 80% 42%, rgba(34, 197, 94, 0.28) 0%, transparent 48%),
      radial-gradient(circle at 22% 28%, rgba(250, 204, 21, 0.18) 0%, transparent 44%),
      linear-gradient(135deg, #050B18 0%, #0A1E36 58%, #061729 100%);
  }}
  .grid {{
    position: absolute; inset: 0;
    background-image:
      linear-gradient(rgba(148, 163, 184, 0.06) 1px, transparent 1px),
      linear-gradient(90deg, rgba(148, 163, 184, 0.06) 1px, transparent 1px);
    background-size: 40px 40px;
  }}
  .left {{
    position: absolute; left: 46px; top: 44px; width: 690px; height: 632px;
    display: flex; flex-direction: column; justify-content: space-between; z-index: 2;
  }}
  .kicker {{
    display: inline-flex; align-items: center; gap: 10px; width: fit-content;
    padding: 9px 20px; border-radius: 999px;
    background: rgba(250, 204, 21, 0.16); border: 2.5px solid #FACC15;
    color: #FDE047; font-size: 22px; font-weight: 900; letter-spacing: 1.4px;
  }}
  .k-dot {{ width: 10px; height: 10px; border-radius: 50%; background: #FACC15; box-shadow: 0 0 10px #FACC15; }}
  .h-stack {{ display: flex; flex-direction: column; gap: 10px; }}
  .h1 {{
    font-size: 92px; font-weight: 900; line-height: 0.94; letter-spacing: -2.4px;
    color: #FFFFFF; text-shadow: 0 10px 28px rgba(0,0,0,0.85); white-space: nowrap;
  }}
  .h2 {{
    font-size: 80px; font-weight: 900; line-height: 1.02; letter-spacing: -1.8px;
    color: #22C55E; text-shadow: 0 0 34px rgba(34,197,94,0.48), 0 8px 24px rgba(0,0,0,0.8);
    white-space: nowrap;
  }}
  .h3-row {{ display: flex; align-items: center; gap: 18px; margin-top: 8px; }}
  .pill-y {{
    background: #FACC15; color: #090D16; font-size: 48px; font-weight: 900;
    padding: 8px 24px; border-radius: 14px; letter-spacing: -0.8px;
    box-shadow: 0 10px 28px rgba(250,204,21,0.38); white-space: nowrap;
  }}
  .part-txt {{ font-size: 42px; font-weight: 900; color: #E2E8F0; white-space: nowrap; }}
  .trust-bar {{
    display: inline-flex; align-items: center; width: fit-content;
    padding: 13px 22px; border-radius: 16px;
    background: rgba(15, 23, 42, 0.90); border: 1.8px solid rgba(148,163,184,0.34);
    font-size: 20px; font-weight: 900; letter-spacing: 0.6px; color: #E2E8F0; white-space: nowrap;
  }}

  /* Right Card: x 760..1234, y 42..594 (bottom-right open for duration pill) */
  .card {{
    position: absolute; left: 760px; top: 42px; width: 474px; height: 550px;
    transform: rotate(-1.5deg);
    background: rgba(8, 19, 36, 0.96); border: 3px solid #22C55E; border-radius: 22px;
    padding: 16px; box-shadow: 0 26px 60px rgba(0,0,0,0.72), 0 0 42px rgba(34,197,94,0.28);
    display: flex; flex-direction: column; justify-content: space-between; z-index: 3;
  }}
  .img-wrap {{
    position: relative; height: 220px; border-radius: 14px; overflow: hidden;
    border: 2px solid #38BDF8;
  }}
  .img-wrap img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .img-tag {{
    position: absolute; top: 10px; left: 10px; padding: 5px 12px; border-radius: 999px;
    background: rgba(5,46,22,0.92); border: 1.5px solid #4ADE80; color: #86EFAC;
    font-size: 13px; font-weight: 900;
  }}
  .step-box {{
    padding: 14px 16px; border-radius: 14px; display: flex; justify-content: space-between; align-items: center;
    font-size: 19px; font-weight: 900;
  }}
  .sb-t {{ background: rgba(6,78,59,0.52); border: 2px solid #22C55E; color: #86EFAC; }}
  .sb-k {{ background: rgba(42,31,8,0.85); border: 2px solid #FACC15; color: #FDE047; }}
  .sb-s {{ background: rgba(8,47,73,0.85); border: 2px solid #38BDF8; color: #7DD3FC; }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="grid"></div>
    <div class="left">
      <div class="kicker"><span class="k-dot"></span><span>ICT LAB SERIES • PART 1</span></div>
      <div class="h-stack">
        <div class="h1">VEYON MASTER</div>
        <div class="h2">STEP-BY-STEP</div>
        <div class="h3-row">
          <div class="pill-y">FULL SETUP!</div>
          <div class="part-txt">IN HINDI</div>
        </div>
      </div>
      <div class="trust-bar">TEACHER PC + STUDENT PC • KEYS • PORT 11100</div>
    </div>
    <div class="card">
      <div class="img-wrap">
        <img src="{uri}" />
        <div class="img-tag">● 14 PCs LIVE</div>
      </div>
      <div class="step-box sb-t"><span>1. TEACHER MASTER PC</span><span>CHECK ✓</span></div>
      <div class="step-box sb-k"><span>2. EXPORT PUBLIC KEY</span><span>USB .PEM</span></div>
      <div class="step-box sb-s"><span>3. STUDENT PC (UNCHECK)</span><span>PORT 11100</span></div>
    </div>
  </div>
</body>
</html>"""
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=BRAVE_PATH, headless=True, args=["--no-sandbox", "--disable-gpu-sandbox"])
        pg = br.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        pg.set_content(html, wait_until="load")
        pg.screenshot(path=str(OUT_PNG), type="png")
        br.close()
    print(f"Rendered thumbnail -> {OUT_PNG} ({OUT_PNG.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
