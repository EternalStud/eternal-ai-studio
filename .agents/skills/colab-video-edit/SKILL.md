---
name: colab-video-edit
description: >-
  Remote Google Colab T4 GPU workflow for transcribing long raw screen recordings,
  generating ChatterboxMultilingualTTS narration, compositing FFmpeg/PIL edits with
  verified PII blurs, and enforcing idle cleanup. Use when editing long screen
  recordings or rendering heavy AI voiceovers using Google Colab CLI.
---

# Google Colab GPU Video & Audio Editing Workflow

Use `/Users/eternalstudent/Library/Python/3.13/bin/colab` to offload Whisper transcription, Chatterbox Hindi TTS synthesis, and FFmpeg compositing onto a remote Tesla T4 GPU without exhausting local Apple M2 RAM.

## 1. Provisioning & Input Acquisition
1. **Provision Standard T4 (Never Request `--gpu L4` or `--high-mem` First):**
   - `colab new -s <session> --gpu T4` avoids Colab `503 Service Unavailable` capacity rejections.
2. **Pull Large Raw Media Directly Inside Colab:**
   - Download Google Drive sources directly onto `/content/` (e.g., `gdown --fuzzy "<url>" -O /content/raw.mp4`) instead of routing 250+ MB files through local upload.
3. **Probe & Silence-Detect First (`ffprobe` + `silencedetect`):**
   - Map raw resolution, frame rate, duration, and silent intervals (`silencedetect=noise=-32dB:d=1.2`) before planning edits.

## 2. Reliable ASR on Long Screen Recordings
- **Do NOT use `faster-whisper` (`libcublas.so.12` / Python 3.13 PyAV mismatch) or `transformers` v5 `pipeline(..., chunk_length_s=30)` (stalls without output).**
- **Use Silence-Chunked `openai-whisper` `turbo`:**
  1. Extract `16 kHz` mono WAV and split along silences into chunks `<= 28s`.
  2. Transcribe sequentially with `whisper.load_model("turbo", device="cuda")` using `fp16=True, beam_size=1, temperature=0.0, word_timestamps=False, condition_on_previous_text=False`.
  3. Rebase each chunk's timestamps to global raw timeline and save a JSON transcript + word density index before designing beats.

## 3. Clean `ChatterboxMultilingualTTS` Hindi Voice Generation
- **Avoid `torchvision` Operator Conflicts:** Run `pip uninstall -y -q torchvision` inside the Colab setup step and execute Chatterbox synthesis inside a fresh Python subprocess (`subprocess.run`) after ASR/heavy installs.
- **Voice Profile Path (macOS local -> upload to `/content/`):**
  `/Users/eternalstudent/Library/Application Support/sh.voicebox.app/profiles/555e2132-b157-4a8c-bc9c-7ec0bf019171.wav`
- **Duration Control & Trim:** Split long explanations into focused `12-25s` beats, detect trailing breath/silence dynamically via RMS windows (preserve `+140 ms` tail + short fadeout), and record exact `voice_dur` per beat in a timeline JSON before video assembly.

## 4. Zoom, Blur & FFmpeg Filter Ordering
1. **Measure PII & Callout Coordinates on Raw `1920x1080` Frames:**
   - Extract PNG snapshots of every zoomed UI screen, login bar, DevTools `Headers`, and Excel sheet, inspect them directly, and record exact pixel rectangles for `avgblur` and highlight callouts.
2. **Zoom DevTools Cookie Views (`2.4x`) Instead of Tiny Unreadable Fullscreen:**
   - Crop tightly onto `Request headers -> Cookie` so mobile viewers read `JSESSIONID=...; XSRF-TOKEN=...; vpvdw=...`, while blurring only the school IDs and secret hex tokens after `=`.
3. **Fast Filter Ordering (`setpts` + `fps` FIRST):**
   - Apply `setpts=(PTS-STARTPTS)*<inv_speed>,fps=30` *before* `avgblur`, `crop`, `scale=1920:1080:flags=lanczos`, and `setsar=1`. Otherwise accelerated `4x-9x` screen-recording segments encode 5-10x slower!
   - Always append `setsar=1` after scaling and `,alimiter=limit=0.84:attack=3:release=40:level=disabled` after `loudnorm=I=-14:TP=-1.5:LRA=9` so true peak stays `<= -1.3 dBFS`.
   - Cache rendered per-beat `.mp4` segments inside `/content/segs/` so targeted callout/blur fixes only re-encode changed beats.
4. **PIL Graphics Gotcha:**
   - Do not paint low-alpha RGBA rectangles directly over opaque/transparent badges before `.convert("RGB")` (causes solid yellow/white fills on `DejaVuSans`); composite semi-transparent layers explicitly with `Image.alpha_composite` or use crisp dark-tinted opaque pills, and avoid emoji glyphs missing from `DejaVuSans-Bold`.

## 5. Verification & Mandatory Runtime Teardown
1. Download the rendered master locally, run `ffprobe` (`1920x1080`, `SAR 1:1`, `30 fps`), check `ebur128` (`-14.0 LUFS`, `TP <= -1.3 dBFS`), extract keyframe PNGs around every edited zoom/blur boundary, and inspect all of them via `read_file`.
2. **Always Release Colab Compute Units Immediately When Done:**
   ```bash
   colab stop -s <session>
   colab sessions   # confirm: No active sessions found on server.
   colab usage      # confirm: Usage rate: 0.00/hr, Active assignments: 0
   ```
