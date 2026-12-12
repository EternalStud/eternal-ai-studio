"""Render a high-CTR 1280x720 (16:9) YouTube thumbnail for the UDISE+ GP/EP/FP video."""

from __future__ import annotations

from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT_PNG = ROOT / "output" / "udise_gp_ep_fp_thumbnail.png"
BRAVE_PATH = "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"

HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 1280px;
    height: 720px;
    overflow: hidden;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Helvetica Neue", Arial, sans-serif;
    background: #050B18;
    color: #FFFFFF;
  }

  .canvas {
    position: relative;
    width: 1280px;
    height: 720px;
    background:
      radial-gradient(circle at 82% 40%, rgba(34, 197, 94, 0.28) 0%, rgba(34, 197, 94, 0.0) 48%),
      radial-gradient(circle at 24% 25%, rgba(250, 204, 21, 0.18) 0%, rgba(250, 204, 21, 0.0) 42%),
      radial-gradient(circle at 30% 62%, rgba(34, 197, 94, 0.14) 0%, rgba(34, 197, 94, 0.0) 46%),
      linear-gradient(135deg, #050B18 0%, #0A1E36 60%, #061729 100%);
  }

  .grid {
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(rgba(148, 163, 184, 0.06) 1px, transparent 1px),
      linear-gradient(90deg, rgba(148, 163, 184, 0.06) 1px, transparent 1px);
    background-size: 40px 40px;
  }

  /* Left Hero Column: x 48..765, y 44..672 */
  .left-col {
    position: absolute;
    left: 48px;
    top: 44px;
    width: 717px;
    height: 628px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    z-index: 2;
  }

  /* Row 1: Massive UDISE+ Header + 2026-27 / ALL STATES */
  .brand-row {
    display: flex;
    align-items: center;
    gap: 22px;
  }

  .udise-word {
    font-size: 116px;
    font-weight: 900;
    line-height: 0.92;
    letter-spacing: -3px;
    color: #FFFFFF;
    text-shadow: 0 10px 30px rgba(0, 0, 0, 0.8);
    white-space: nowrap;
  }

  .udise-plus {
    color: #FACC15;
    text-shadow: 0 0 28px rgba(250, 204, 21, 0.5), 0 10px 28px rgba(0, 0, 0, 0.8);
  }

  .meta-stack {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
    padding-top: 6px;
  }

  .year-pill {
    padding: 7px 18px;
    border-radius: 999px;
    background: rgba(250, 204, 21, 0.16);
    border: 2.5px solid #FACC15;
    color: #FDE047;
    font-size: 24px;
    font-weight: 900;
    letter-spacing: 1px;
    text-transform: uppercase;
    box-shadow: 0 6px 20px rgba(250, 204, 21, 0.18);
    white-space: nowrap;
  }

  .all-states {
    font-size: 17px;
    font-weight: 800;
    letter-spacing: 1.8px;
    color: #94A3B8;
    padding-left: 6px;
    text-transform: uppercase;
    white-space: nowrap;
  }

  /* Row 2: Giant GP • EP • FP Hero Tiles */
  .hero-tiles {
    display: flex;
    align-items: center;
    gap: 18px;
  }

  .hero-tile {
    flex: 1;
    height: 142px;
    border-radius: 22px;
    background: linear-gradient(180deg, #22C55E 0%, #15803D 100%);
    border: 3px solid #86EFAC;
    box-shadow:
      0 10px 30px rgba(34, 197, 94, 0.45),
      inset 0 2px 6px rgba(255, 255, 255, 0.25);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 62px;
    font-weight: 900;
    letter-spacing: -1px;
    color: #FFFFFF;
    text-shadow: 0 4px 12px rgba(0, 0, 0, 0.45);
    white-space: nowrap;
  }

  /* Row 3: 100% GREEN + 30 MINS! */
  .payoff-row {
    display: flex;
    align-items: center;
    gap: 18px;
  }

  .green-text {
    font-size: 64px;
    font-weight: 900;
    line-height: 1;
    letter-spacing: -1.5px;
    color: #4ADE80;
    text-shadow:
      0 0 28px rgba(34, 197, 94, 0.45),
      0 8px 24px rgba(0, 0, 0, 0.78);
    white-space: nowrap;
  }

  .mins-pill {
    background: #FACC15;
    color: #090D16;
    font-size: 52px;
    font-weight: 900;
    line-height: 1.05;
    padding: 6px 20px;
    border-radius: 14px;
    letter-spacing: -1px;
    box-shadow: 0 10px 28px rgba(250, 204, 21, 0.36);
    white-space: nowrap;
  }

  /* Row 4: Bottom Trust Bar */
  .trust-bar {
    display: inline-flex;
    align-items: center;
    gap: 12px;
    padding: 12px 18px;
    border-radius: 16px;
    background: rgba(15, 23, 42, 0.88);
    border: 1.5px solid rgba(148, 163, 184, 0.3);
    width: fit-content;
    box-shadow: 0 10px 26px rgba(0, 0, 0, 0.5);
  }

  .plus-sep {
    font-size: 24px;
    font-weight: 900;
    color: #64748B;
  }

  .trust-text {
    font-size: 21px;
    font-weight: 800;
    color: #E2E8F0;
    letter-spacing: 0.3px;
    white-space: nowrap;
  }

  /* Right Proof Column: x 792..1234, y 44..598 (bottom-right y>605 open for YouTube badge) */
  .proof-card {
    position: absolute;
    left: 792px;
    top: 44px;
    width: 440px;
    height: 550px;
    transform: rotate(-1.5deg);
    background: rgba(10, 22, 40, 0.94);
    border: 2.5px solid rgba(34, 197, 94, 0.65);
    border-radius: 22px;
    padding: 18px 20px 20px;
    box-shadow:
      0 24px 60px rgba(0, 0, 0, 0.7),
      0 0 42px rgba(34, 197, 94, 0.24);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    z-index: 3;
  }

  .card-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 12px;
    border-bottom: 1px solid rgba(148, 163, 184, 0.2);
  }

  .head-title {
    font-size: 16px;
    font-weight: 900;
    letter-spacing: 1px;
    color: #CBD5E1;
  }

  .live-pill {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 5px 12px;
    border-radius: 999px;
    background: rgba(34, 197, 94, 0.18);
    border: 1.5px solid #22C55E;
    color: #4ADE80;
    font-size: 13px;
    font-weight: 900;
    letter-spacing: 1px;
  }

  .live-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: #4ADE80;
    box-shadow: 0 0 10px #4ADE80;
  }

  /* BEFORE Box */
  .before-box {
    background: rgba(127, 29, 29, 0.34);
    border: 2px solid rgba(239, 68, 68, 0.6);
    border-radius: 16px;
    padding: 14px 16px;
    display: flex;
    flex-direction: column;
    gap: 11px;
  }

  .before-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .before-tag {
    font-size: 18px;
    font-weight: 900;
    color: #FCA5A5;
    letter-spacing: 0.8px;
  }

  .weeks-strike {
    font-size: 18px;
    font-weight: 900;
    color: #F87171;
    text-decoration: line-through;
    text-decoration-thickness: 2.5px;
  }

  .before-pills {
    display: flex;
    gap: 10px;
  }

  .pill-red {
    flex: 1;
    text-align: center;
    background: rgba(239, 68, 68, 0.24);
    border: 2px solid #EF4444;
    color: #FEE2E2;
    font-size: 22px;
    font-weight: 900;
    padding: 7px 0;
    border-radius: 10px;
    white-space: nowrap;
  }

  .pending-sub {
    text-align: center;
    font-size: 20px;
    font-weight: 900;
    color: #FCA5A5;
    letter-spacing: 1px;
  }

  /* Connector */
  .connector {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
  }

  .arrow-circle {
    width: 38px;
    height: 38px;
    border-radius: 50%;
    background: #22C55E;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 0 20px rgba(34, 197, 94, 0.7);
  }

  .click-pill {
    padding: 7px 16px;
    border-radius: 999px;
    background: rgba(250, 204, 21, 0.16);
    border: 1.5px solid #A3E635;
    color: #D9F99D;
    font-size: 16px;
    font-weight: 900;
    letter-spacing: 0.6px;
    white-space: nowrap;
  }

  /* AFTER Box */
  .after-box {
    background: rgba(6, 78, 59, 0.42);
    border: 2.5px solid #22C55E;
    border-radius: 18px;
    padding: 15px 16px;
    display: flex;
    flex-direction: column;
    gap: 13px;
    box-shadow: inset 0 0 26px rgba(34, 197, 94, 0.16);
  }

  .after-hero {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
  }

  .count-big {
    font-size: 48px;
    font-weight: 900;
    line-height: 1;
    color: #FFFFFF;
    letter-spacing: -1px;
  }

  .done-tag {
    font-size: 24px;
    font-weight: 900;
    color: #4ADE80;
    text-shadow: 0 0 14px rgba(34, 197, 94, 0.6);
  }

  .after-pills {
    display: flex;
    gap: 10px;
  }

  .pill-green {
    flex: 1;
    text-align: center;
    background: linear-gradient(180deg, #22C55E 0%, #15803D 100%);
    border: 2px solid #86EFAC;
    color: #FFFFFF;
    font-size: 24px;
    font-weight: 900;
    padding: 8px 0;
    border-radius: 11px;
    box-shadow: 0 4px 14px rgba(34, 197, 94, 0.4);
    white-space: nowrap;
  }

  .progress-wrap {
    display: flex;
    flex-direction: column;
    gap: 7px;
  }

  .progress-track {
    width: 100%;
    height: 14px;
    border-radius: 999px;
    background: rgba(15, 23, 42, 0.9);
    border: 1px solid rgba(34, 197, 94, 0.45);
    overflow: hidden;
  }

  .progress-fill {
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, #16A34A 0%, #22C55E 65%, #86EFAC 100%);
    box-shadow: 0 0 18px rgba(34, 197, 94, 0.8);
  }

  .progress-label {
    text-align: center;
    font-size: 15px;
    font-weight: 900;
    letter-spacing: 0.8px;
    color: #BBF7D0;
  }
</style>
</head>
<body>
  <div class="canvas">
    <div class="grid"></div>

    <div class="left-col">
      <div class="brand-row">
        <div class="udise-word">UDISE<span class="udise-plus">+</span></div>
        <div class="meta-stack">
          <div class="year-pill">2026–27</div>
          <div class="all-states">ALL STATES</div>
        </div>
      </div>

      <div class="hero-tiles">
        <div class="hero-tile">GP ✓</div>
        <div class="hero-tile">EP ✓</div>
        <div class="hero-tile">FP ✓</div>
      </div>

      <div class="payoff-row">
        <div class="green-text">100% GREEN</div>
        <div class="mins-pill">30 MINS!</div>
      </div>

      <div class="trust-bar">
        <!-- Excel Green Sheet SVG -->
        <svg width="32" height="32" viewBox="0 0 36 36" fill="none">
          <rect x="6" y="4" width="26" height="28" rx="4" fill="#185C37"/>
          <rect x="18" y="4" width="14" height="14" rx="2" fill="#21A366"/>
          <rect x="18" y="18" width="14" height="14" rx="2" fill="#107C41"/>
          <rect x="2" y="9" width="18" height="18" rx="3.5" fill="#1D6F42" stroke="#4ADE80" stroke-width="1.2"/>
          <path d="M7.5 14L14.5 22M14.5 14L7.5 22" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round"/>
        </svg>

        <span class="plus-sep">+</span>

        <!-- Google Colab Twin-Loop Amber/Orange SVG -->
        <svg width="40" height="30" viewBox="0 0 46 32" fill="none">
          <path d="M16 6C10.477 6 6 10.477 6 16C6 21.523 10.477 26 16 26C19.2 26 22.05 24.5 23.88 22.15" stroke="#F9AB00" stroke-width="5.2" stroke-linecap="round"/>
          <path d="M30 26C35.523 26 40 21.523 40 16C40 10.477 35.523 6 30 6C26.8 6 23.95 7.5 22.12 9.85" stroke="#E8710A" stroke-width="5.2" stroke-linecap="round"/>
          <circle cx="16" cy="16" r="3.4" fill="#FDE047"/>
          <circle cx="30" cy="16" r="3.4" fill="#FB923C"/>
        </svg>

        <span class="trust-text">501 STUDENTS • EXCEL + COLAB • NO CODING</span>
      </div>
    </div>

    <div class="proof-card">
      <div class="card-head">
        <div class="head-title">AUTO BULK UPDATE</div>
        <div class="live-pill">
          <span class="live-dot"></span>
          <span>LIVE</span>
        </div>
      </div>

      <div class="before-box">
        <div class="before-top">
          <span class="before-tag">BEFORE</span>
          <span class="weeks-strike">WEEKS OF WORK</span>
        </div>
        <div class="before-pills">
          <span class="pill-red">GP ✕</span>
          <span class="pill-red">EP ✕</span>
          <span class="pill-red">FP ✕</span>
        </div>
        <div class="pending-sub">501 PENDING</div>
      </div>

      <div class="connector">
        <div class="arrow-circle">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none">
            <path d="M12 4V20M12 20L6 14M12 20L18 14" stroke="#052E16" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div class="click-pill">1-CLICK EXCEL → COLAB</div>
      </div>

      <div class="after-box">
        <div class="after-hero">
          <span class="count-big">501 / 501</span>
          <span class="done-tag">DONE ✓</span>
        </div>
        <div class="after-pills">
          <span class="pill-green">GP ✓</span>
          <span class="pill-green">EP ✓</span>
          <span class="pill-green">FP ✓</span>
        </div>
        <div class="progress-wrap">
          <div class="progress-track">
            <div class="progress-fill"></div>
          </div>
          <div class="progress-label">ALL 3 PROFILES GREEN • 0 ERRORS</div>
        </div>
      </div>
    </div>
  </div>
</body>
</html>
"""


def render_thumbnail() -> None:
    """Render the 1280x720 thumbnail PNG via headless Brave Browser."""
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch(
            executable_path=BRAVE_PATH,
            headless=True,
            args=["--no-sandbox", "--disable-gpu-sandbox"],
        )
        page = br.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        page.set_content(HTML, wait_until="load")
        page.screenshot(path=str(OUT_PNG), type="png")
        br.close()


if __name__ == "__main__":
    render_thumbnail()
    size_kb = OUT_PNG.stat().st_size / 1024
    print(f"Rendered thumbnail -> {OUT_PNG} ({size_kb:.1f} KB)")
