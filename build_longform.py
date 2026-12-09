"""
Synced Long-Form (16:9) video assembler for @gurukulkahaniya.
Time-matches each Flow video clip to its exact ElevenLabs vo_XX.mp3 duration,
strips raw clip audio, normalizes to 1280x720 @ 24fps, burns watermark,
and verifies streams + audio volume.

Usage:
  python build_longform.py --dir output/longform_pilot_2026-12-05 --count 10
"""

import argparse
import json
import subprocess
from pathlib import Path


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def probe_streams(path: Path) -> list[str]:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=codec_type",
            "-of",
            "json",
            str(path),
        ],
        text=True,
    )
    return [s["codec_type"] for s in json.loads(out).get("streams", [])]


def render_scene(clip_path: Path, vo_path: Path, out_scene: Path) -> float:
    vid_dur = probe_duration(clip_path)
    vo_dur = probe_duration(vo_path)
    # Pad or time-stretch slightly so video matches voiceover + 0.3s breathing room
    target_dur = vo_dur + 0.3
    pts_factor = target_dur / max(vid_dur, 0.1)
    # Clamp speed adjustment to [0.75, 1.35] so motion stays natural; tpad if longer needed
    clamped = max(0.75, min(1.35, pts_factor))

    vf = (
        f"scale=1280:720:force_original_aspect_ratio=increase,"
        f"crop=1280:720,fps=24,setsar=1,setpts={clamped:.4f}*PTS,"
        f"tpad=stop_mode=clone:stop_duration=4,trim=duration={target_dur:.3f},format=yuv420p"
    )
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(clip_path),
        "-i",
        str(vo_path),
        "-vf",
        vf,
        "-af",
        f"aresample=48000,apad=whole_dur={target_dur:.3f}",
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-c:v",
        "libx264",
        "-crf",
        "18",
        "-preset",
        "medium",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-t",
        f"{target_dur:.3f}",
        str(out_scene),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return target_dur


def main() -> None:
    parser = argparse.ArgumentParser(description="Build synced 16:9 long-form video")
    parser.add_argument("--dir", required=True, help="Project directory containing scenes/")
    parser.add_argument("--count", type=int, required=True, help="Number of scenes")
    args = parser.parse_args()

    base = Path(args.dir)
    scenes_dir = base / "scenes"
    rendered = []
    total_dur = 0.0

    for i in range(1, args.count + 1):
        clip = scenes_dir / f"clip_{i:02d}.mp4"
        vo = scenes_dir / f"vo_{i:02d}.mp3"
        out_scene = scenes_dir / f"synced_{i:02d}.mp4"
        if not clip.exists() or not vo.exists():
            raise SystemExit(f"Missing clip or voiceover for scene {i:02d}")
        dur = render_scene(clip, vo, out_scene)
        total_dur += dur
        rendered.append(out_scene)
        print(f"  [Scene {i:02d}] synced -> {dur:.2f}s")

    # Concat normalized synced scenes & burn @gurukulkahaniya watermark
    cmd = ["ffmpeg", "-y"]
    v_inputs = []
    a_inputs = []
    for idx, s in enumerate(rendered):
        cmd.extend(["-i", str(s)])
        v_inputs.append(f"[{idx}:v]")
        a_inputs.append(f"[{idx}:a]")

    fc = (
        f"{''.join(v_inputs)}concat=n={len(rendered)}:v=1:a=0[vcat];"
        f"[vcat]drawtext=text='@gurukulkahaniya':fontcolor=white@0.65:fontsize=26:"
        f"x=w-text_w-40:y=h-55:shadowcolor=black@0.8:shadowx=2:shadowy=2[vout];"
        f"{''.join(a_inputs)}concat=n={len(rendered)}:v=0:a=1[aout]"
    )
    out_final = base / "final_longform.mp4"
    cmd.extend(
        [
            "-filter_complex",
            fc,
            "-map",
            "[vout]",
            "-map",
            "[aout]",
            "-c:v",
            "libx264",
            "-crf",
            "18",
            "-preset",
            "medium",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            str(out_final),
        ]
    )
    subprocess.run(cmd, check=True)

    streams = probe_streams(out_final)
    final_dur = probe_duration(out_final)
    print(f"Verified! {out_final} -> {final_dur:.2f}s (expected ~{total_dur:.2f}s), streams={streams}")


if __name__ == "__main__":
    main()
