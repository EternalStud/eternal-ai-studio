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
    background: #060E1D;
    color: #FFFFFF;
  }

  .canvas {
    position: relative;
    width: 1280px;
    height: 720px;
    background:
      radial-gradient(circle at 80% 42%, rgba(34, 197, 94, 0.24) 0%, rgba(34, 197, 94, 0.0) 48%),
      radial-gradient(circle at 22% 52%, rgba(250, 204, 21, 0.14) 0%, rgba(250, 204, 21, 0.0) 46%),
      linear-gradient(135deg, #060E1D 0%, #091A2E 58%, #071526 100%);
  }

  .grid {
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(rgba(148, 163, 184, 0.065) 1px, transparent 1px),
      linear-gradient(90deg, rgba(148, 163, 184, 0.065) 1px, transparent 1px);
    background-size: 40px 40px;
  }

  /* Left Column: x 54..705 */
  .left-col {
    position: absolute;
    left: 54px;
    top: 56px;
    width: 650px;
    height: 608px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    z-index: 2;
  }

  .kicker-row {
    display: flex;
    align-items: center;
  }

  .kicker-pill {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    padding: 10px 20px;
    border-radius: 999px;
    background: rgba(250, 204, 21, 0.16);
    border: 2px solid #FACC15;
    color: #FDE047;
    font-weight: 800;
    font-size: 23px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    box-shadow: 0 8px 24px rgba(250, 204, 21, 0.14);
  }

  .kicker-dot {
    width: 11px;
    height: 11px;
    border-radius: 50%;
    background: #FACC15;
    box-shadow: 0 0 10px #FACC15;
  }

  .headline-stack {
    display: flex;
    flex-direction: column;
    gap: 12px;
    margin-top: -8px;
  }

  .h-line-1 {
    font-size: 84px;
    font-weight: 900;
    line-height: 0.98;
    letter-spacing: -2px;
    color: #FFFFFF;
    text-shadow: 0 8px 26px rgba(0, 0, 0, 0.72);
    white-space: nowrap;
  }

  .h-line-2 {
    font-size: 96px;
    font-weight: 900;
    line-height: 0.96;
    letter-spacing: -2.2px;
    color: #22C55E;
    text-shadow:
      0 0 32px rgba(34, 197, 94, 0.45),
      0 8px 26px rgba(0, 0, 0, 0.75);
    white-space: nowrap;
  }

  .h-line-3 {
    display: flex;
    align-items: center;
    gap: 20px;
    margin-top: 6px;
  }

  .time-pill {
    background: #FACC15;
    color: #090D16;
    font-size: 56px;
    font-weight: 900;
    line-height: 1.05;
    padding: 8px 24px;
    border-radius: 14px;
    letter-spacing: -1px;
    box-shadow: 0 10px 28px rgba(250, 204, 21, 0.35);
    white-space: nowrap;
  }

  .no-coding {
    font-size: 40px;
    font-weight: 800;
    color: #E2E8F0;
    letter-spacing: -0.5px;
    text-shadow: 0 6px 18px rgba(0, 0, 0, 0.7);
    white-space: nowrap;
  }

  .trust-bar {
    display: inline-flex;
    align-items: center;
    gap: 14px;
    padding: 12px 20px;
    border-radius: 16px;
    background: rgba(15, 23, 42, 0.86);
    border: 1.5px solid rgba(148, 163, 184, 0.28);
    width: fit-content;
    box-shadow: 0 10px 26px rgba(0, 0, 0, 0.45);
  }

  .plus-sep {
    font-size: 26px;
    font-weight: 900;
    color: #64748B;
  }

  .trust-text {
    font-size: 24px;
    font-weight: 800;
    color: #CBD5E1;
    letter-spacing: 0.4px;
    white-space: nowrap;
  }

  /* Right Column: x 725..1232, y 52..610 (bottom-right y>620 kept free for 6:32 badge) */
  .portal-card {
    position: absolute;
    left: 725px;
    top: 48px;
    width: 506px;
    height: 556px;
    transform: rotate(-2deg);
    background: rgba(10, 22, 40, 0.94);
    border: 2px solid rgba(34, 197, 94, 0.58);
    border-radius: 22px;
    padding: 18px 20px 20px;
    box-shadow:
      0 24px 60px rgba(0, 0, 0, 0.65),
      0 0 42px rgba(34, 197, 94, 0.22);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    z-index: 3;
  }

  .card-topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 12px;
    border-bottom: 1px solid rgba(148, 163, 184, 0.18);
  }

  .dots {
    display: flex;
    gap: 7px;
  }

  .dot {
    width: 11px;
    height: 11px;
    border-radius: 50%;
  }
  .d-red { background: #EF4444; }
  .d-amber { background: #F59E0B; }
  .d-green { background: #22C55E; }

  .card-title {
    font-size: 16px;
    font-weight: 800;
    letter-spacing: 1px;
    color: #94A3B8;
  }

  .auto-pill {
    padding: 4px 12px;
    border-radius: 999px;
    background: rgba(34, 197, 94, 0.18);
    border: 1.5px solid #22C55E;
    color: #4ADE80;
    font-size: 13px;
    font-weight: 900;
    letter-spacing: 1px;
  }

  /* BEFORE Block */
  .before-box {
    background: rgba(127, 29, 29, 0.28);
    border: 1.5px solid rgba(239, 68, 68, 0.55);
    border-radius: 14px;
    padding: 13px 15px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }

  .before-label {
    font-size: 15px;
    font-weight: 900;
    color: #FCA5A5;
    letter-spacing: 0.8px;
  }

  .badge-group {
    display: flex;
    gap: 7px;
  }

  .pill-red {
    background: rgba(239, 68, 68, 0.22);
    border: 1.5px solid #EF4444;
    color: #FCA5A5;
    font-size: 14px;
    font-weight: 900;
    padding: 4px 10px;
    border-radius: 8px;
    white-space: nowrap;
  }

  .pending-text {
    font-size: 15px;
    font-weight: 900;
    color: #F87171;
    text-decoration: line-through;
    text-decoration-thickness: 2px;
    white-space: nowrap;
  }

  /* Center Connector */
  .connector {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    margin: 2px 0;
  }

  .arrow-circle {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    background: #22C55E;
    color: #052E16;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 0 18px rgba(34, 197, 94, 0.65);
  }

  .bulk-pill {
    padding: 6px 16px;
    border-radius: 999px;
    background: rgba(34, 197, 94, 0.18);
    border: 1.5px solid #4ADE80;
    color: #86EFAC;
    font-size: 14px;
    font-weight: 900;
    letter-spacing: 0.9px;
  }

  /* AFTER Block */
  .after-box {
    background: rgba(6, 78, 59, 0.34);
    border: 2px solid #22C55E;
    border-radius: 16px;
    padding: 14px 16px;
    display: flex;
    flex-direction: column;
    gap: 11px;
    box-shadow: inset 0 0 24px rgba(34, 197, 94, 0.12);
  }

  .after-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .after-label {
    font-size: 16px;
    font-weight: 900;
    color: #86EFAC;
    letter-spacing: 0.7px;
  }

  .after-count {
    font-size: 20px;
    font-weight: 900;
    color: #4ADE80;
    text-shadow: 0 0 14px rgba(34, 197, 94, 0.55);
  }

  .student-rows {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .s-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: rgba(15, 23, 42, 0.78);
    border: 1px solid rgba(34, 197, 94, 0.28);
    border-radius: 10px;
    padding: 8px 12px;
  }

  .s-id {
    font-size: 16px;
    font-weight: 800;
    color: #E2E8F0;
    font-variant-numeric: tabular-nums;
  }

  .pill-green {
    background: #16A34A;
    border: 1px solid #4ADE80;
    color: #FFFFFF;
    font-size: 14px;
    font-weight: 900;
    padding: 4px 11px;
    border-radius: 7px;
    box-shadow: 0 2px 8px rgba(34, 197, 94, 0.35);
    white-space: nowrap;
  }

  .progress-wrap {
    margin-top: 4px;
    display: flex;
    flex-direction: column;
    gap: 7px;
  }

  .progress-track {
    width: 100%;
    height: 12px;
    border-radius: 999px;
    background: rgba(15, 23, 42, 0.9);
    border: 1px solid rgba(34, 197, 94, 0.35);
    overflow: hidden;
  }

  .progress-fill {
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, #16A34A 0%, #22C55E 65%, #86EFAC 100%);
    box-shadow: 0 0 16px rgba(34, 197, 94, 0.7);
  }

  .progress-label {
    text-align: center;
    font-size: 14px;
    font-weight: 900;
    letter-spacing: 0.9px;
    color: #86EFAC;
  }
</style>
</head>
<body>
  <div class="canvas">
    <div class="grid"></div>

    <div class="left-col">
      <div class="kicker-row">
        <div class="kicker-pill">
          <span class="kicker-dot"></span>
          <span>UDISE+ 2026–27 • ALL STATES</span>
        </div>
      </div>

      <div class="headline-stack">
        <div class="h-line-1">501 STUDENTS</div>
        <div class="h-line-2">100% GREEN</div>
        <div class="h-line-3">
          <div class="time-pill">IN 30 MINS!</div>
          <div class="no-coding">NO CODING</div>
        </div>
      </div>

      <div class="trust-bar">
        <!-- Excel Green Sheet SVG -->
        <svg width="34" height="34" viewBox="0 0 36 36" fill="none">
          <rect x="6" y="4" width="26" height="28" rx="4" fill="#185C37"/>
          <rect x="18" y="4" width="14" height="14" rx="2" fill="#21A366"/>
          <rect x="18" y="18" width="14" height="14" rx="2" fill="#107C41"/>
          <rect x="2" y="9" width="18" height="18" rx="3.5" fill="#1D6F42" stroke="#4ADE80" stroke-width="1.2"/>
          <path d="M7.5 14L14.5 22M14.5 14L7.5 22" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round"/>
        </svg>

        <span class="plus-sep">+</span>

        <!-- Google Colab Twin-Loop Amber/Orange SVG -->
        <svg width="42" height="32" viewBox="0 0 46 32" fill="none">
          <path d="M16 6C10.477 6 6 10.477 6 16C6 21.523 10.477 26 16 26C19.2 26 22.05 24.5 23.88 22.15" stroke="#F9AB00" stroke-width="5.2" stroke-linecap="round"/>
          <path d="M30 26C35.523 26 40 21.523 40 16C40 10.477 35.523 6 30 6C26.8 6 23.95 7.5 22.12 9.85" stroke="#E8710A" stroke-width="5.2" stroke-linecap="round"/>
          <circle cx="16" cy="16" r="3.4" fill="#FDE047"/>
          <circle cx="30" cy="16" r="3.4" fill="#FB923C"/>
        </svg>

        <span class="trust-text">FREE EXCEL + COLAB TOOL</span>
      </div>
    </div>

    <div class="portal-card">
      <div class="card-topbar">
        <div class="dots">
          <span class="dot d-red"></span>
          <span class="dot d-amber"></span>
          <span class="dot d-green"></span>
        </div>
        <div class="card-title">UDISE+ SDMS STATUS</div>
        <div class="auto-pill">AUTO</div>
      </div>

      <div class="before-box">
        <span class="before-label">BEFORE</span>
        <div class="badge-group">
          <span class="pill-red">GP ✕</span>
          <span class="pill-red">EP ✕</span>
          <span class="pill-red">FP ✕</span>
        </div>
        <span class="pending-text">501 PENDING</span>
      </div>

      <div class="connector">
        <div class="arrow-circle">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
            <path d="M12 4V20M12 20L6 14M12 20L18 14" stroke="#052E16" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div class="bulk-pill">1-CLICK BULK UPDATE</div>
      </div>

      <div class="after-box">
        <div class="after-head">
          <span class="after-label">AFTER (COLAB)</span>
          <span class="after-count">501 / 501 ✓</span>
        </div>

        <div class="student-rows">
          <div class="s-row">
            <span class="s-id">Student #001</span>
            <div class="badge-group">
              <span class="pill-green">GP ✓</span>
              <span class="pill-green">EP ✓</span>
              <span class="pill-green">FP ✓</span>
            </div>
          </div>
          <div class="s-row">
            <span class="s-id">Student #002</span>
            <div class="badge-group">
              <span class="pill-green">GP ✓</span>
              <span class="pill-green">EP ✓</span>
              <span class="pill-green">FP ✓</span>
            </div>
          </div>
          <div class="s-row">
            <span class="s-id">… Student #501</span>
            <div class="badge-group">
              <span class="pill-green">GP ✓</span>
              <span class="pill-green">EP ✓</span>
              <span class="pill-green">FP ✓</span>
            </div>
          </div>
        </div>

        <div class="progress-wrap">
          <div class="progress-track">
            <div class="progress-fill"></div>
          </div>
          <div class="progress-label">100% COMPLETED • 0 ERRORS</div>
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
