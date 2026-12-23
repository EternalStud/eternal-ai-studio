"""Render a high-CTR 1280x720 (16:9) YouTube thumbnail for the UDISE+ PEN -> DOB trick video."""

from __future__ import annotations

from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT_PNG = ROOT / "output" / "udise_pen_dob_thumbnail.png"
BRAVE_PATH = "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"

HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 1280px; height: 720px; overflow: hidden;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Helvetica Neue", Arial, sans-serif;
    background: #050B18; color: #FFFFFF;
  }
  .canvas {
    position: relative; width: 1280px; height: 720px;
    background:
      radial-gradient(circle at 80% 42%, rgba(34, 197, 94, 0.28) 0%, transparent 48%),
      radial-gradient(circle at 22% 26%, rgba(250, 204, 21, 0.18) 0%, transparent 42%),
      linear-gradient(135deg, #050B18 0%, #0A1E36 60%, #061729 100%);
  }
  .grid {
    position: absolute; inset: 0;
    background-image:
      linear-gradient(rgba(148, 163, 184, 0.06) 1px, transparent 1px),
      linear-gradient(90deg, rgba(148, 163, 184, 0.06) 1px, transparent 1px);
    background-size: 40px 40px;
  }
  .left {
    position: absolute; left: 48px; top: 44px; width: 690px; height: 632px;
    display: flex; flex-direction: column; justify-content: space-between; z-index: 2;
  }
  .kicker {
    display: inline-flex; align-items: center; gap: 10px; width: fit-content;
    padding: 9px 20px; border-radius: 999px;
    background: rgba(250, 204, 21, 0.16); border: 2.5px solid #FACC15;
    color: #FDE047; font-size: 22px; font-weight: 900; letter-spacing: 1.3px;
  }
  .k-dot { width: 10px; height: 10px; border-radius: 50%; background: #FACC15; box-shadow: 0 0 10px #FACC15; }
  .h-stack { display: flex; flex-direction: column; gap: 12px; }
  .h1 {
    font-size: 112px; font-weight: 900; line-height: 0.92; letter-spacing: -3px;
    color: #FFFFFF; text-shadow: 0 10px 28px rgba(0,0,0,0.85); white-space: nowrap;
  }
  .h1 .plus { color: #FACC15; text-shadow: 0 0 28px rgba(250,204,21,0.5), 0 10px 28px rgba(0,0,0,0.8); }
  .h2 {
    font-size: 86px; font-weight: 900; line-height: 1.02; letter-spacing: -2px;
    color: #22C55E; text-shadow: 0 0 34px rgba(34,197,94,0.48), 0 8px 24px rgba(0,0,0,0.8);
    white-space: nowrap;
  }
  .h3-row { display: flex; align-items: center; gap: 18px; margin-top: 6px; }
  .no-mis {
    background: #FACC15; color: #090D16; font-size: 48px; font-weight: 900;
    padding: 8px 24px; border-radius: 14px; letter-spacing: -0.8px;
    box-shadow: 0 10px 28px rgba(250,204,21,0.38); white-space: nowrap;
  }
  .f12-txt { font-size: 42px; font-weight: 900; color: #E2E8F0; white-space: nowrap; }
  .trust-bar {
    display: inline-flex; align-items: center; width: fit-content;
    padding: 13px 22px; border-radius: 16px;
    background: rgba(15, 23, 42, 0.90); border: 1.8px solid rgba(148,163,184,0.34);
    font-size: 21px; font-weight: 900; letter-spacing: 0.7px; color: #E2E8F0; white-space: nowrap;
  }

  /* Right Proof Card: x 760..1234, y 42..595 (bottom-right y>605 open for duration badge) */
  .card {
    position: absolute; left: 760px; top: 42px; width: 474px; height: 550px;
    transform: rotate(-1.5deg);
    background: #141820; border: 3px solid #22C55E; border-radius: 22px;
    padding: 20px; box-shadow: 0 26px 60px rgba(0,0,0,0.72), 0 0 42px rgba(34,197,94,0.28);
    display: flex; flex-direction: column; justify-content: space-between; z-index: 3;
    font-family: "SF Mono", Menlo, monospace;
  }
  .c-head {
    display: flex; align-items: center; justify-content: space-between;
    padding-bottom: 12px; border-bottom: 1.5px solid #2D3340;
    font-family: -apple-system, sans-serif;
  }
  .c-title { font-size: 16px; font-weight: 900; letter-spacing: 1px; color: #94A3B8; }
  .c-live { padding: 5px 12px; border-radius: 999px; background: rgba(34,197,94,0.18); border: 1.5px solid #22C55E; color: #4ADE80; font-size: 13px; font-weight: 900; }

  .before {
    background: rgba(127, 29, 29, 0.36); border: 2px solid #EF4444; border-radius: 16px;
    padding: 18px 20px; text-align: center;
  }
  .b-lbl { font-family: -apple-system, sans-serif; font-size: 15px; font-weight: 900; color: #FCA5A5; letter-spacing: 1px; margin-bottom: 8px; }
  .b-val { font-size: 32px; font-weight: 900; color: #FEE2E2; }

  .conn {
    display: flex; align-items: center; justify-content: center; gap: 10px;
    font-family: -apple-system, sans-serif;
  }
  .arr {
    width: 38px; height: 38px; border-radius: 50%; background: #22C55E; color: #052E16;
    display: flex; align-items: center; justify-content: center; font-size: 22px; font-weight: 900;
    box-shadow: 0 0 18px rgba(34,197,94,0.7);
  }
  .conn-pill {
    padding: 8px 16px; border-radius: 999px;
    background: rgba(250,204,21,0.16); border: 1.5px solid #A3E635;
    color: #D9F99D; font-size: 15px; font-weight: 900; letter-spacing: 0.4px;
  }

  .json-card {
    background: #0B1220; border: 2.5px solid #22C55E; border-radius: 18px;
    padding: 20px; display: flex; flex-direction: column; gap: 12px;
    box-shadow: inset 0 0 28px rgba(34,197,94,0.14);
  }
  .j-line { font-size: 20px; color: #94A3B8; white-space: nowrap; }
  .j-k { color: #7DD3FC; } .j-v { color: #FDE047; font-weight: 800; }
  .dob-hit {
    background: rgba(34,197,94,0.28); border: 2.5px solid #4ADE80; border-radius: 12px;
    padding: 12px 14px; font-size: 25px; font-weight: 900; color: #FFFFFF;
    text-align: center; box-shadow: 0 0 24px rgba(34,197,94,0.45); white-space: nowrap;
  }
  .demo-note {
    text-align: center; font-family: -apple-system, sans-serif;
    font-size: 14px; font-weight: 800; color: #64748B; letter-spacing: 0.6px;
  }
</style>
</head>
<body>
  <div class="canvas">
    <div class="grid"></div>
    <div class="left">
      <div class="kicker"><span class="k-dot"></span><span>UDISE+ 2026–27 • 30 SEC TRICK</span></div>
      <div class="h-stack">
        <div class="h1">UDISE<span class="plus">+</span></div>
        <div class="h2">PEN → DOB</div>
        <div class="h3-row">
          <div class="no-mis">NO MIS CALL!</div>
          <div class="f12-txt">F12 TRICK</div>
        </div>
      </div>
      <div class="trust-bar">DROPBOX IMPORT • 100% WORKING • FREE</div>
    </div>

    <div class="card">
      <div class="c-head">
        <span class="c-title">DEVTOOLS • RESPONSE</span>
        <span class="c-live">Ctrl+F ✓</span>
      </div>
      <div class="before">
        <div class="b-lbl">GLOBAL SEARCH (MASKED)</div>
        <div class="b-val">**/**/2010  ✕</div>
      </div>
      <div class="conn">
        <div class="arr">↓</div>
        <div class="conn-pill">F12 → NETWORK → RESPONSE</div>
      </div>
      <div class="json-card">
        <div class="j-line"><span class="j-k">"studentCodeNat"</span>: <span class="j-v">"2100XXXX"</span></div>
        <div class="j-line"><span class="j-k">"studentName"</span>: <span style="color:#E2E8F0;">"DEMO NAME"</span></div>
        <div class="dob-hit">"dob": "14/05/2010" ✓</div>
      </div>
      <div class="demo-note">ILLUSTRATIVE DEMO EXAMPLE • ZERO REAL PII</div>
    </div>
  </div>
</body>
</html>
"""


def main() -> None:
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=BRAVE_PATH, headless=True, args=["--no-sandbox", "--disable-gpu-sandbox"])
        pg = br.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        pg.set_content(HTML, wait_until="load")
        pg.screenshot(path=str(OUT_PNG), type="png")
        br.close()
    print(f"Rendered thumbnail -> {OUT_PNG} ({OUT_PNG.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
