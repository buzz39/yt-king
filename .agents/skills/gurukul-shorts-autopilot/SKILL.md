---
name: gurukul-shorts-autopilot
description: End-to-end daily YouTube Shorts workflow for @gurukulkahaniya using Google Flow (Ingredients to Video), ElevenLabs Hindi voiceover, FFmpeg stitching, and optional HyperFrames captions.
---

# Gurukul Kahaniya — Daily Shorts Autopilot

Use this skill whenever the user asks to create a new Short for **@gurukulkahaniya** (e.g., "make today's Short", "generate next video from ideas.csv").

## 1. Pick the Topic
- Read `ideas.csv` in the workspace root and pick the next row with `status=pending` (unless the user provides a custom topic).
- Angle: **Modern Problem + Gurukul Hack** (relatable modern pain point solved by an ancient Gurukul story).

## 2. Write the Looping Script (35–48s)
Write a tight Hindi voiceover script (4–5 beats, ~80–110 words) following the viral looping formula:
1. **0–2s (Shocking / Pain-Point Hook):** No intro. Start mid-action or call out the viewer's exact problem.
2. **2–16s (Setup & Conflict):** Introduce Guruji and Shishya in a high-stakes Gurukul moment.
3. **16–24s (Curiosity Gap):** *"पर गुरुजी ने जो अगली बात कही, उसने हर किसी की आंखें खोल दीं!"*
4. **24–38s (Payoff):** Deliver the 1-sentence Gurukul hack.
5. **38–40s (Seamless Loop):** End mid-thought (*"...और यही कारण है कि..."*) so it loops back to 0s.

## 3. Generate Video Clips in Google Flow (Browser Subagent)
- Navigate to `https://flow.google.com/u/0/` (or `/u/1/`).
- Switch to **Ingredients to Video** mode, `9:16` Portrait, `720p`, `8s`, `1 output`.
- Attach the locked master character portraits for consistency:
  - `assets/characters/guruji_master.png`
  - `assets/characters/shishya_master.png`
- Append `"9:16 vertical, no speech, no dialogue, ambient sound only"` to every prompt.
- Download all 4–5 MP4 clips.

## 4. Generate Hindi Voiceover (ElevenLabs)
- Use `ELEVENLABS_API_KEY` from `.env` with `eleven_multilingual_v2` (voice ID `pNInz6obpgDQGcFmaJgB`).
- Save to `output/<date>_<slug>/voiceover.mp3`.

## 5. Stitch, Watermark & Verify (`build_short.py`)
- NEVER use `ffmpeg -f concat -c copy` on Flow clips (some Flow clips are silent/video-only while others have audio, which breaks `concat` and truncates audio).
- Always use `build_short.py`, which normalizes video streams, strips clip audio, burns `@gurukulkahaniya`, lays `voiceover.mp3` cleanly with `apad`, and verifies both streams + duration via `ffprobe`:
  ```powershell
  .\venv\Scripts\python.exe build_short.py --clips clip1.mp4 clip2.mp4 clip3.mp4 clip4.mp4 --voiceover voiceover.mp3 --out final_short.mp4
  ```
- Optional: Run through **HyperFrames** (`output/hf_short_sample`) to add a 3-second Hindi hook banner and synced highlighted captions.

## 6. Review Before Upload
- Save `final_short.mp4` locally and verify both video and audio streams (`ffprobe` + `volumedetect`).
- **NEVER upload to YouTube automatically**—present the local `final_short.mp4` path to the user and only run `upload_youtube.py` when the user explicitly confirms.
