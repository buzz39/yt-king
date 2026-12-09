# @gurukulkahaniya — Master YouTube Strategy & Production Bible

## 1. Channel Positioning & Cadence
- **Niche:** Modern Psychology + Ancient Gurukul Stories (Hindi)
- **Core Promise:** Diagnosing painful modern struggles (overthinking, comparison, broken focus, anger, ego) through gripping, cinematic Gurukul dramas—ending with 3 actionable psychological rules.
- **Upload Cadence:** **2 Long-Form Videos/Week** (7–8+ minutes each — Tuesday & Saturday, 7–8 PM IST).
  - **Pillar 1 (Tue):** *The Mind & Mastery* (Focus, Overthinking, Anger, Fear, Procrastination)
  - **Pillar 2 (Sat):** *Dark Psychology & Status* (Comparison, Ego, Betrayal, Fake Friends, Self-Respect)

## 2. Recurring Cast (Locked Character Consistency)
All visuals use **Ingredients to Video / Image Mode** in Google Flow with locked master portraits in `assets/characters/`:
1. **आचार्य रुद्रदेव (Acharya Rudradev)** — `assets/characters/guruji_master.png`  
   *Role:* Wise, calm, piercing mentor who uses unconventional physical tests instead of boring lectures.
2. **आरव (Aarav)** — `assets/characters/shishya_master.png`  
   *Role:* Brilliant, ambitious, emotionally relatable disciple struggling with modern-mirror flaws.
3. **विक्रम (Vikram)** — `assets/characters/rival_master.png` *(to be generated)*  
   *Role:* Arrogant, effortlessly talented rival who triggers Aarav's ego and comparison spiral.

## 3. 8-Minute Retention Blueprint (~1,100 Hindi Words | ~55 Scenes)
- **0:00 – 0:30 | Cold Open:** Start mid-crisis + open loop teasing the climax. Zero channel intros.
- **0:30 – 2:15 | Act 1 (The Flaw):** Aarav's flaw causes a public failure against Vikram.
- **2:15 – 4:15 | Act 2A (Trial 1 + Re-Hook at 4:00):** Acharya gives an unusual test → Aarav fails → *Re-Hook*.
- **4:15 – 6:15 | Act 2B (Trial 2 + Re-Hook at 6:00):** Stakes escalate → Aarav hits rock bottom → *Re-Hook*.
- **6:15 – 7:45 | Act 3 (The Twist + 3 Rules):** Reveal why Acharya designed the trials + 3 crisp psychological rules (on dark-gold callout cards).
- **7:45 – 8:00 | Next-Episode Bridge:** Open a curiosity loop into the next video (no "thanks for watching").

## 4. Hybrid Cinematic Visual Mix (Fits ~1,000 Flow Credits/Month)
- **12–15 Hero Flow Video Clips (~2 min):** High-impact confrontations, entrances, physical tests, climax (~120–150 credits/video).
- **35–40 Cinematic Flow Stills (~4.5 min):** `16:9` Flow Image mode stills animated with slow push-ins, pans, and atmospheric dust/ember overlays.
- **Dark-Gold Callout Cards (~1.5 min):** Rendered locally for Re-Hooks & the 3 Psychological Rules.

## 5. Audio Architecture
- **Multi-Voice Cast (ElevenLabs):** Narrator + Acharya Rudradev (deep/calm) + Aarav (young/urgent) + Vikram (sharp/arrogant).
- **3-Mood BGM (`-22dB` ducked):** Tense drone → Soft bansuri/tanpura → Inspiring strings.
- **SFX Cues:** Deep drum hits on re-hooks, temple bell, whoosh transitions, fire/rain ambience.

## 6. Packaging & Review Gate
- **Thumbnails (`make_thumbnail.py`):** Split Confrontation + Mystery Object, crisp Devanagari text (2–4 words max), **2–3 A/B variants** for YouTube Test & Compare.
- **Titles:** < 60 chars, complementary to thumbnail (never duplicate text).
- **Local Review Gate:** Never auto-upload. Always verify locally first (`ffprobe` + `volumedetect` + manual watch) before running `upload_youtube.py`.
