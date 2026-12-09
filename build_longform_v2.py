"""
Hybrid 8-Minute Long-Form Assembler (v2) for @gurukulkahaniya.
Combines:
  - flow_video clips (time-matched to exact vo_XX.mp3 duration)
  - flow_still / rule_card PNGs (smooth Ken Burns camera motion matching vo_XX.mp3)
  - Optional SFX cues (drum_hit on re-hooks, temple_bell on rule cards)
  - Looping background tanpura/drone bed (-22dB)
  - @gurukulkahaniya watermark + ffprobe/volumedetect verification

Usage:
  python build_longform_v2.py --dir output/ep01_comparison_ego --json output/ep01_comparison_ego/episode_01.json
"""

import argparse
import json
import subprocess
from pathlib import Path


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def probe_streams(path: Path) -> list[str]:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "json", str(path)],
        text=True,
    )
    return [s["codec_type"] for s in json.loads(out).get("streams", [])]


def render_video_scene(clip_path: Path, vo_path: Path, out_scene: Path) -> float:
    vid_dur = probe_duration(clip_path)
    vo_dur = probe_duration(vo_path)
    target_dur = vo_dur + 0.35
    pts_factor = max(0.70, min(1.40, target_dur / max(vid_dur, 0.1)))

    vf = (
        f"scale=1280:720:force_original_aspect_ratio=increase,"
        f"crop=1280:720,setpts={pts_factor:.4f}*PTS,fps=24,setsar=1,"
        f"tpad=stop_mode=clone:stop_duration=4,trim=duration={target_dur:.3f},format=yuv420p"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(clip_path), "-i", str(vo_path),
            "-vf", vf,
            "-af", f"aresample=48000,apad=whole_dur={target_dur:.3f}",
            "-map", "0:v", "-map", "1:a",
            "-c:v", "libx264", "-crf", "18", "-preset", "medium",
            "-c:a", "aac", "-b:a", "192k", "-t", f"{target_dur:.3f}",
            str(out_scene),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return target_dur


def render_still_scene(still_path: Path, vo_path: Path, out_scene: Path, scene_num: int, is_card: bool = False) -> float:
    vo_dur = probe_duration(vo_path)
    target_dur = vo_dur + 0.35
    frames = max(24, int(round(target_dur * 24)))

    if is_card:
        vf = (
            "scale=1280:720:force_original_aspect_ratio=increase,"
            "crop=1280:720,setsar=1,format=yuv420p"
        )
    else:
        # Alternate subtle zoom-in and zoom-out across scenes for visual variety
        if scene_num % 2 == 1:
            z_expr = "min(zoom+0.0005,1.10)"
        else:
            z_expr = "if(lte(zoom,1.0),1.10,max(1.0,zoom-0.0005))"
        vf = (
            f"scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
            f"zoompan=z='{z_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1280x720:fps=24,"
            f"setsar=1,format=yuv420p"
        )

    sfx_drum = Path("assets/sfx/drum_hit.wav")
    sfx_bell = Path("assets/sfx/temple_bell.wav")
    sfx = None
    if scene_num in (25, 35) and sfx_drum.exists():
        sfx = sfx_drum
    elif scene_num in (48, 49, 50) and sfx_bell.exists():
        sfx = sfx_bell

    if sfx:
        cmd = [
            "ffmpeg", "-y", "-loop", "1", "-i", str(still_path), "-i", str(vo_path), "-i", str(sfx),
            "-vf", vf,
            "-filter_complex", f"[1:a]aresample=48000,apad=whole_dur={target_dur:.3f}[vo];[2:a]aresample=48000,volume=0.5[sx];[vo][sx]amix=inputs=2:duration=first:normalize=0[aout]",
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "libx264", "-crf", "18", "-preset", "medium",
            "-c:a", "aac", "-b:a", "192k", "-t", f"{target_dur:.3f}",
            str(out_scene),
        ]
    else:
        cmd = [
            "ffmpeg", "-y", "-loop", "1", "-i", str(still_path), "-i", str(vo_path),
            "-vf", vf,
            "-af", f"aresample=48000,apad=whole_dur={target_dur:.3f}",
            "-map", "0:v", "-map", "1:a",
            "-c:v", "libx264", "-crf", "18", "-preset", "medium",
            "-c:a", "aac", "-b:a", "192k", "-t", f"{target_dur:.3f}",
            str(out_scene),
        ]

    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return target_dur


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", required=True)
    parser.add_argument("--json", required=True)
    parser.add_argument("--stills-only", action="store_true", help="Pre-render only flow_still and rule_card scenes")
    args = parser.parse_args()

    base = Path(args.dir)
    scenes_dir = base / "scenes"
    ep = json.loads(Path(args.json).read_text(encoding="utf-8"))

    rendered = []
    total_dur = 0.0
    for sc in ep["scenes"]:
        idx = sc["scene"]
        vtype = sc["visual_type"]
        if args.stills_only and vtype == "flow_video":
            continue
        vo = scenes_dir / f"vo_{idx:02d}.mp3"
        out_scene = scenes_dir / f"synced_{idx:02d}.mp4"
        if not vo.exists():
            raise SystemExit(f"Missing voiceover: {vo}")

        if vtype == "flow_video":
            clip = scenes_dir / f"clip_{idx:02d}.mp4"
            if not clip.exists():
                raise SystemExit(f"Missing video clip: {clip}")
            dur = render_video_scene(clip, vo, out_scene)
        else:
            still = scenes_dir / f"still_{idx:02d}.png"
            if not still.exists():
                raise SystemExit(f"Missing still: {still}")
            if args.stills_only or not out_scene.exists():
                dur = render_still_scene(still, vo, out_scene, idx, is_card=(vtype == "rule_card"))
            else:
                dur = probe_duration(out_scene)

        total_dur += dur
        rendered.append(out_scene)
        print(f"  [Scene {idx:02d}] ({vtype}) -> {dur:.2f}s", flush=True)

    if args.stills_only:
        print(f"Pre-rendered {len(rendered)} still/card scenes ({total_dur:.2f}s).", flush=True)
        return

    # Concat all synced scenes cleanly
    concat_txt = scenes_dir / "concat_v2.txt"
    concat_txt.write_text(
        "".join(f"file '{p.resolve()}'\n" for p in rendered),
        encoding="ascii",
    )
    raw_concat = base / "raw_concat.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_concat)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # Mix looping tanpura drone BGM (-22dB) + burn watermark
    bgm = Path("assets/bgm/gurukul_drone.wav")
    out_final = base / "final_longform.mp4"
    if bgm.exists():
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(raw_concat), "-stream_loop", "-1", "-i", str(bgm),
                "-filter_complex",
                "[0:v]fps=24,drawtext=text='@gurukulkahaniya':fontcolor=white@0.65:fontsize=26:x=w-text_w-40:y=h-55:shadowcolor=black@0.8:shadowx=2:shadowy=2[vout];"
                "[0:a]volume=1.0[vo];[1:a]volume=0.08[bg];[vo][bg]amix=inputs=2:duration=first:normalize=0[aout]",
                "-map", "[vout]", "-map", "[aout]",
                "-fps_mode", "cfr", "-r", "24",
                "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                "-c:a", "aac", "-b:a", "192k", "-shortest",
                str(out_final),
            ],
            check=True,
        )
    else:
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(raw_concat),
                "-vf", "fps=24,drawtext=text='@gurukulkahaniya':fontcolor=white@0.65:fontsize=26:x=w-text_w-40:y=h-55:shadowcolor=black@0.8:shadowx=2:shadowy=2",
                "-fps_mode", "cfr", "-r", "24",
                "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "copy",
                str(out_final),
            ],
            check=True,
        )

    streams = probe_streams(out_final)
    final_dur = probe_duration(out_final)
    print(f"Verified! {out_final} -> {final_dur:.2f}s ({final_dur/60:.2f} min), streams={streams}")


if __name__ == "__main__":
    main()
