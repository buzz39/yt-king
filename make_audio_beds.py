"""
Generates clean, copyright-free ambient music beds and SFX cues locally using FFmpeg
for @gurukulkahaniya long-form episodes (zero copyright risk).
"""

import subprocess
from pathlib import Path


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main() -> None:
    bgm_dir = Path("assets/bgm")
    sfx_dir = Path("assets/sfx")
    bgm_dir.mkdir(parents=True, exist_ok=True)
    sfx_dir.mkdir(parents=True, exist_ok=True)

    # 1. Warm meditative tanpura/drone pad (D2=73.42Hz + A2=110Hz + D3=146.83Hz + gentle shimmer)
    tanpura = bgm_dir / "gurukul_drone.wav"
    if not tanpura.exists():
        run([
            "ffmpeg", "-y",
            "-f", "lavfi", "-i",
            "aevalsrc=0.28*sin(2*PI*73.42*t)+0.22*sin(2*PI*110.0*t)+0.16*sin(2*PI*146.83*t)+0.06*sin(2*PI*220.0*t)*(0.5+0.5*sin(2*PI*0.18*t)):s=48000:d=120",
            "-af", "lowpass=f=520,volume=0.35,afade=t=in:st=0:d=3,afade=t=out:st=117:d=3",
            str(tanpura),
        ])
        print(f"Created {tanpura}")

    # 2. Deep cinematic drum hit for Re-Hooks
    drum = sfx_dir / "drum_hit.wav"
    if not drum.exists():
        run([
            "ffmpeg", "-y",
            "-f", "lavfi", "-i",
            "aevalsrc=exp(-4.5*t)*sin(2*PI*(95*exp(-3*t)+42)*t):s=48000:d=1.6",
            "-af", "lowpass=f=300,volume=0.8",
            str(drum),
        ])
        print(f"Created {drum}")

    # 3. Temple bell chime for Rule Cards / Enlightenment beats
    bell = sfx_dir / "temple_bell.wav"
    if not bell.exists():
        run([
            "ffmpeg", "-y",
            "-f", "lavfi", "-i",
            "aevalsrc=exp(-1.4*t)*(0.5*sin(2*PI*528*t)+0.3*sin(2*PI*1056*t)+0.2*sin(2*PI*1584*t)):s=48000:d=2.8",
            "-af", "volume=0.45",
            str(bell),
        ])
        print(f"Created {bell}")


if __name__ == "__main__":
    main()
