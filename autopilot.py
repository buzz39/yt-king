"""
Autopilot pipeline for @gurukulkahaniya (Cinematic Mythological / Ancient Wisdom).
Usage:
  python autopilot.py                  # Picks next 'pending' topic from ideas.csv
  python autopilot.py --topic "..."    # Runs on a custom topic
"""

import argparse
import csv
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

CINEMATIC_STYLE_BIBLE = (
    "Ultra-realistic 8K cinematic film still, ancient Indian Gurukul / Takshashila setting, "
    "dramatic chiaroscuro torchlight and flickering oil lamps, volumetric smoke, "
    "moody deep shadows with warm gold highlights, authentic ancient Indian attire, "
    "epic historical thriller atmosphere, 16:9 widescreen, no text or watermarks"
)


def slugify(text: str) -> str:
    slug = re.sub(r"[^\w\s-]", "", text.lower()).strip()
    slug = re.sub(r"[-\s]+", "_", slug)
    return slug[:40] or "story"


def get_next_idea(csv_path: Path) -> tuple[str, str] | None:
    if not csv_path.exists():
        return None
    with csv_path.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        if row.get("status", "").strip().lower() == "pending":
            return row["topic"], row.get("moral", "")
    return None


def mark_idea_done(csv_path: Path, topic: str) -> None:
    if not csv_path.exists():
        return
    with csv_path.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    fieldnames = ["topic", "moral", "status"]
    for row in rows:
        if row["topic"] == topic:
            row["status"] = "done"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def generate_story_package(client: genai.Client, topic: str, moral: str = "") -> dict:
    prompt = f"""
You are the lead writer & director for the Hindi YouTube channel "@gurukulkahaniya".
Style: Cinematic Mythological & Ancient Wisdom (intense, dramatic, thriller-like pacing).

Topic: {topic}
Core Moral/Theme: {moral or "Ancient Gurukul wisdom applied to modern life"}

Rules:
1. NO intro ("Welcome to our channel" etc.). Scene 1 MUST be a gripping 3-second hook mid-action or a provocative question in Hindi.
2. Create 6 scenes total: Hook -> Escalation -> Conflict -> Turning Point -> Climax -> Powerful Payoff.
3. Keep Hindi narration natural, emotive, and punchy (2-3 sentences per scene).
4. Every visual_prompt MUST be in English and incorporate this exact aesthetic:
   "{CINEMATIC_STYLE_BIBLE}"

Return ONLY valid JSON matching this schema:
{{
  "title": "Catchy Hindi/Hinglish YouTube title",
  "thumbnail_hook_text": "3-4 bold Hindi words for thumbnail",
  "description": "YouTube description in Hindi + English with hashtags",
  "tags": ["tag1", "tag2", "tag3", "tag4", "tag5"],
  "scenes": [
    {{
      "scene_number": 1,
      "narration_hi": "Hindi voiceover text...",
      "visual_prompt": "Detailed English image prompt...",
      "sfx_cue": "e.g., deep_drum_hit / night_crickets / flute_riser"
    }}
  ]
}}
"""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    return json.loads(response.text)


def generate_scene_image(client: genai.Client, prompt: str, out_path: Path) -> bool:
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash-image",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE"],
            ),
        )
        for part in response.candidates[0].content.parts:
            if part.inline_data and part.inline_data.data:
                out_path.write_bytes(part.inline_data.data)
                return True
    except Exception as e:
        print(f"  [!] Image generation skipped ({out_path.name}): {e}")
    return False


def generate_hindi_tts(text: str, out_path: Path) -> bool:
    """Uses edge-tts CLI if installed for natural Hindi voiceover."""
    try:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "edge_tts",
                "--voice",
                "hi-IN-MadhurNeural",
                "--text",
                text,
                "--write-media",
                str(out_path),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return True
    except Exception as e:
        print(f"  [!] TTS skipped ({out_path.name}): {e}")
        return False


def assemble_video(scenes_dir: Path, scene_count: int, out_video: Path) -> bool:
    """Assembles scene images + audio with subtle zoom using FFmpeg."""
    concat_file = scenes_dir / "concat.txt"
    clips = []
    for i in range(1, scene_count + 1):
        img = scenes_dir / f"scene_{i:02d}.png"
        aud = scenes_dir / f"scene_{i:02d}.mp3"
        clip = scenes_dir / f"clip_{i:02d}.mp4"
        if not (img.exists() and aud.exists()):
            continue
        cmd = [
            "ffmpeg", "-y",
            "-loop", "1", "-i", str(img),
            "-i", str(aud),
            "-vf", "scale=1920:1080,zoompan=z='min(zoom+0.0008,1.15)':d=1:s=1920x1080:fps=25",
            "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac", "-b:a", "192k",
            "-shortest", "-pix_fmt", "yuv420p", str(clip),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        clips.append(f"file '{clip.resolve()}'\n")

    if not clips:
        return False

    concat_file.write_text("".join(clips), encoding="utf-8")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file), "-c", "copy", str(out_video)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return out_video.exists()


def main() -> None:
    parser = argparse.ArgumentParser(description="Gurukul Kahaniya Autopilot")
    parser.add_argument("--topic", type=str, help="Custom story topic")
    args = parser.parse_args()

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("Missing GEMINI_API_KEY in .env or environment.")

    ideas_csv = Path("ideas.csv")
    moral = ""
    topic = args.topic
    if not topic:
        next_item = get_next_idea(ideas_csv)
        if not next_item:
            raise SystemExit("No pending topics in ideas.csv. Pass --topic '...' or add rows.")
        topic, moral = next_item

    print(f"[1/4] Generating story package for: {topic}")
    client = genai.Client(api_key=api_key)
    package = generate_story_package(client, topic, moral)

    folder_name = f"{datetime.now().strftime('%Y-%m-%d')}_{slugify(topic)}"
    out_dir = Path("output") / folder_name
    scenes_dir = out_dir / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)

    (out_dir / "metadata.json").write_text(
        json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[2/4] Saved metadata & script to {out_dir / 'metadata.json'}")

    print("[3/4] Generating scene visuals & Hindi voiceovers...")
    images_generated = 0
    for scene in package.get("scenes", []):
        idx = scene["scene_number"]
        if generate_scene_image(client, scene["visual_prompt"], scenes_dir / f"scene_{idx:02d}.png"):
            images_generated += 1
        generate_hindi_tts(scene["narration_hi"], scenes_dir / f"scene_{idx:02d}.mp3")

    estimated_cost_usd = round(images_generated * 0.03 + 0.001, 4)
    print(f"[Cost] Estimated video cost: ${estimated_cost_usd:.4f} ({images_generated} images @ $0.03 + Gemini text)")

    print("[4/4] Assembling final_video.mp4 with FFmpeg...")
    out_video = out_dir / "final_video.mp4"
    if assemble_video(scenes_dir, len(package.get("scenes", [])), out_video):
        print(f"Done! Video ready at: {out_video}")
    else:
        print(f"Assets saved in {out_dir} (FFmpeg assembly skipped—check if ffmpeg & edge-tts are installed).")

    if not args.topic:
        mark_idea_done(ideas_csv, topic)


if __name__ == "__main__":
    main()
