"""
Reliable Short assembler for @gurukulkahaniya.
Handles mixed silent/audio Flow clips safely by stripping clip audio, normalizing
video streams via ffmpeg concat filter, burning the @gurukulkahaniya watermark,
and laying the ElevenLabs voiceover cleanly with apad.

Usage:
  python build_short.py --clips c1.mp4 c2.mp4 c3.mp4 c4.mp4 --voiceover vo.mp3 --out final.mp4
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
    data = json.loads(out)
    return [s["codec_type"] for s in data.get("streams", [])]


def build_short(clips: list[Path], voiceover: Path, out_path: Path) -> None:
    if not clips:
        raise SystemExit("No input clips provided.")
    for c in clips:
        if not c.exists():
            raise SystemExit(f"Missing clip: {c}")
    if not voiceover.exists():
        raise SystemExit(f"Missing voiceover: {voiceover}")

    vo_dur = probe_duration(voiceover)
    clip_durs = [probe_duration(c) for c in clips]
    total_vid_dur = sum(clip_durs)
    print(f"Input clips: {len(clips)} ({total_vid_dur:.2f}s total), Voiceover: {vo_dur:.2f}s")

    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Normalize every clip to 720x1280 @ 24fps, strip clip audio, concat video, burn watermark
    cmd = ["ffmpeg", "-y"]
    filter_parts = []
    concat_inputs = []
    for i, c in enumerate(clips):
        cmd.extend(["-i", str(c)])
        filter_parts.append(
            f"[{i}:v]scale=720:1280:force_original_aspect_ratio=increase,"
            f"crop=720:1280,fps=24,setsar=1,format=yuv420p[v{i}]"
        )
        concat_inputs.append(f"[v{i}]")

    vo_idx = len(clips)
    cmd.extend(["-i", str(voiceover)])

    filter_parts.append(f"{''.join(concat_inputs)}concat=n={len(clips)}:v=1:a=0[vcat]")
    filter_parts.append(
        "[vcat]drawtext=text='@gurukulkahaniya':fontcolor=white@0.65:fontsize=28:"
        "x=(w-text_w)/2:y=h-120:shadowcolor=black@0.8:shadowx=2:shadowy=2[vout]"
    )
    filter_parts.append(f"[{vo_idx}:a]aresample=48000,apad[aout]")

    cmd.extend(
        [
            "-filter_complex",
            ";".join(filter_parts),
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
            "-shortest",
            str(out_path),
        ]
    )

    subprocess.run(cmd, check=True)

    streams = probe_streams(out_path)
    final_dur = probe_duration(out_path)
    if "video" not in streams or "audio" not in streams:
        raise SystemExit(f"Verification failed: streams={streams}")
    if final_dur + 0.5 < vo_dur:
        raise SystemExit(f"Verification failed: final_dur={final_dur:.2f}s < vo_dur={vo_dur:.2f}s")

    print(f"Verified! {out_path} -> {final_dur:.2f}s, streams={streams}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Short from Flow clips + voiceover")
    parser.add_argument("--clips", nargs="+", required=True, help="Ordered list of MP4 clips")
    parser.add_argument("--voiceover", required=True, help="Path to voiceover MP3")
    parser.add_argument("--out", required=True, help="Output MP4 path")
    args = parser.parse_args()

    build_short([Path(c) for c in args.clips], Path(args.voiceover), Path(args.out))


if __name__ == "__main__":
    main()
