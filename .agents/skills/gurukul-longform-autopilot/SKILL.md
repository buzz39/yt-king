---
name: gurukul-longform-autopilot
description: End-to-end 8-minute (16:9) YouTube production workflow for @gurukulkahaniya using multi-voice ElevenLabs, Google Flow (Ingredients to Video), headless Edge Devanagari cards/thumbnails, and sync-safe FFmpeg assembly.
---

# Gurukul Kahaniya — 8-Minute Long-Form Autopilot

Use this skill whenever producing a flagship 7–8+ minute (`16:9`) episode for **@gurukulkahaniya**.

## 1. Packaging & 8-Minute Retention Script (`episode_XX.json`)
- **Packaging First:** Define 3 Title options (< 60 chars) and 3 complementary Thumbnail concepts (2–4 Hindi words max, never repeating the title).
- **Recurring Cast (`assets/characters/`):**
  - **Acharya Rudradev:** `guruji_master.png`
  - **Aarav:** `shishya_master.png`
  - **Vikram (Rival):** `rival_master.png`
- **Structure (~53–55 scenes, ~1,100 Hindi words):**
  1. `0:00–0:30` **Cold Open** (start mid-crisis + open loop)
  2. `0:30–2:15` **Act 1** (Aarav's modern-mirror flaw vs. Vikram)
  3. `2:15–4:15` **Act 2A** (Trial 1 + Dark-Gold Re-Hook card at ~4:00)
  4. `4:15–6:15` **Act 2B** (Trial 2 / Rock Bottom + Re-Hook card at ~6:00)
  5. `6:15–7:45` **Act 3** (Twist reveal + 3 Psychological Rules on Dark-Gold cards)
  6. `7:45–8:00` **Outro Bridge** (tease next episode; no "bye/subscribe" sign-off)

## 2. Multi-Voice ElevenLabs Audio (`vo_01.mp3 ...`)
- Check remaining character quota (`GET /v1/user/subscription`) before starting (~5,800 chars per 8-min episode).
- Use `eleven_multilingual_v2` across 4 distinct voices:
  - `narrator`: `JBFqnCBsd6RMkjVDRZzb` (George)
  - `acharya`: `pqHfZKP75CvOlQylNhV4` (Bill)
  - `aarav`: `TX3LPaxmHKxFdv7VOQHJ` (Liam)
  - `vikram`: `SOYHLrjzK2X1ezoPC6cr` (Harry)

## 3. Hybrid Visual Generation (Character-Consistent)
- **12–15 Hero Flow Video Clips (`16:9`, 720p, 8s):** Run in Google Flow **Ingredients to Video** mode in small batches of 4–6 clips, attaching the relevant master portraits. Append `"16:9 widescreen, no speech, ambient sound only"`.
- **35–40 Cinematic Stills (`16:9`):** Space Flow Image mode batches gently (6–8 max per batch) to avoid triggering anti-automation checks, or use `gemini-2.5-flash-image` with character portrait references if Flow rate-limits.
- **3 Thumbnail Base Images (`16:9`):** Generate in Flow Image mode with no text.

## 4. Studio Hindi Typography (Headless Edge — NEVER Pillow without raqm)
- Windows Pillow lacks `raqm`, which breaks Hindi matras/ligatures.
- Always render Rule/Re-Hook Cards (`1280x720`) and Thumbnails (`make_thumbnail.py`) via **headless Microsoft Edge** HTML→PNG using `assets/fonts/`:
  - `RozhaOne-Regular.ttf` (cinematic Gurukul titles & cards)
  - `Khand-Bold.ttf` (high-CTR bold thumbnail headlines)
  - `NotoSansDevanagari.ttf` (clean subtitles)
- On stroked thumbnail text, always set `paint-order: stroke fill;` so the outline sits behind the fill and never cuts into the Devanagari top bar (`shirorekha`).

## 5. Sync-Safe Assembly & Verification (`build_longform_v2.py`)
- **Critical Sync Rule:** In FFmpeg video filters, ALWAYS apply `setpts=...*PTS` **BEFORE** `fps=24`, and encode the final output with `-fps_mode cfr -r 24` so `drop=0` and cards stay 100% locked to voiceovers.
- Mix `assets/bgm/gurukul_drone.wav` (`volume=0.08`) + `assets/sfx/drum_hit.wav` (re-hooks) + `assets/sfx/temple_bell.wav` (rule cards) + `@gurukulkahaniya` watermark.
- Verify `final_longform.mp4` with `ffprobe` and `ffmpeg -af volumedetect`.

## 6. Local Review Gate (Never Auto-Upload)
- Save `final_longform.mp4` and the 3 thumbnail variants locally.
- Wait for explicit user approval of both video and chosen thumbnail, then upload via:
  ```powershell
  .\venv\Scripts\python.exe upload_youtube.py --video final_longform.mp4 --thumbnail thumbs/thumb_X.png --title "..." --description "..." --tags "..." --privacy public
  ```
