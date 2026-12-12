---
description: Workspace guardrails for Eternal AI Studio video production, thumbnails, tutorials, and multi-channel YouTube automation.
---

# Eternal AI Studio — Workspace Rules

All studio production work in this repository must also follow [docs/QUALITY_STANDARDS.md](./docs/QUALITY_STANDARDS.md).

## 1. Two-Channel Separation & Safe Publishing
- **`eternal_student` (`@Etrnll0v` / `UCU7tyDOES8n9XqIDJ86gSrQ`):** Co-managed Indian Teacher / School / UDISE+ / Excel automation tutorials only.
- **`decode_systems` (`UCqhU754GdfiB-1IVQFmem6g`):** Autonomous tech/AI/systems explainers (`16:9` deep dives + `9:16` hooks). Never cross-post niche topics between channels.
- **YouTube Upload Defaults:** Always upload via `automation/youtube_bridge.py` as **`private`** (never pass `--publish` unless explicitly instructed by the user), verify `mine=True` channel ID matches the target alias, and store tokens per-channel (`credentials/token_<alias>.json`).
- **YouTube Metadata Invariant:** Never include literal `<` or `>` characters (including ASCII arrows like `->`) in video descriptions or the Data API will reject with `400 invalidDescription`; always use Unicode `→`.

## 2. Voice Pipeline & Mastering Standard
- **Primary Male Host:** `ChatterboxMultilingualTTS` cloned from the approved `Notebook LLM hindi` voice profile (`d51014bc-e085-4a8c-bc9c-7ec0bf019171.wav`), or the user's cleaned mic audio when requested. Never fall back to synthetic `edge-tts` voices.
- **Female Co-Host Interrupts:** `maya-research/Veena` (`kavya`) when a second voice adds clarity.
- **Mastering Spec:** RMS-based trailing silence trim (`+140 ms` breath pad, no hard tail slicing), stereo mix loudnorm to `-14.0 LUFS` with `alimiter` keeping true peak `<= -1.3 dBFS`, `SAR 1:1`, `yuv420p`, `+faststart`.

## 3. Raw Tutorial Editing & Privacy Discipline
- **Omit Weak Voice Cleanly When Asked:** If instructed to omit raw creator narration, replace 100% with AI narration and verify final audio contains zero raw mic track.
- **Preserve Teaching Soul & Setup Mechanics:** Never cut away *why* the tool was built, *why* the chosen platform (e.g., Google Colab free `12 GB RAM`) matters, or step-by-step zoomed browser setup (exact URL copy, `F12 -> Network -> Fetch/XHR -> Request headers -> Cookie` structure, token paste).
- **Mandatory Visual & PII Verification:** Measure blur boxes (`avgblur`) on native `1920x1080` reference frames and inspect extracted spot/post-render frames via `read_file` to guarantee zero leaked names, school IDs, student IDs, addresses, phone numbers, or session cookie secrets.

## 4. YouTube Thumbnail Design Gate
- **Domain Keywords Are the Hero:** Put the viewer's exact search/platform terms (e.g., `UDISE+`, `GP`, `EP`, `FP`) in the largest, highest-contrast foreground blocks so they remain legible at mobile feed size—never bury them inside small corner pills.
- **Safe Zone & Inspection:** Keep the bottom-right corner (`y > 605, x > 1080` on `1280x720`) clear of critical text for YouTube's duration badge, enforce `<= 2 MB`, and visually inspect the rendered PNG via `read_file` before calling `thumbnails().set`.
