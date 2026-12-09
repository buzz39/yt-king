"""
Generates crisp 1280x720 YouTube A/B Thumbnails using HTML/CSS + headless Edge
+ Rozha One / Khand Bold Google Fonts (perfect Devanagari shaping + high-CTR pop).
"""

import subprocess
from pathlib import Path

EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
FONTS_DIR = Path("assets/fonts").resolve()


def render_thumb(base_path: Path, text_hi: str, out_path: Path, pos: str = "top", font_choice: str = "khand") -> None:
    rozha = (FONTS_DIR / "RozhaOne-Regular.ttf").as_uri()
    khand = (FONTS_DIR / "Khand-Bold.ttf").as_uri()
    bg_uri = base_path.resolve().as_uri()

    font_family = "'Khand', sans-serif" if font_choice == "khand" else "'Rozha One', serif"
    grad = (
        "linear-gradient(to bottom, rgba(0,0,0,0.82) 0%, rgba(0,0,0,0.1) 42%, rgba(0,0,0,0) 100%)"
        if pos == "top"
        else "linear-gradient(to top, rgba(0,0,0,0.88) 0%, rgba(0,0,0,0.18) 44%, rgba(0,0,0,0) 100%)"
    )
    pos_css = "top: 26px;" if pos == "top" else "bottom: 26px;"

    html = f"""<!DOCTYPE html>
<html lang="hi">
<head>
<meta charset="UTF-8" />
<style>
  @font-face {{ font-family: 'Rozha One'; src: url('{rozha}') format('truetype'); }}
  @font-face {{ font-family: 'Khand'; src: url('{khand}') format('truetype'); font-weight: 700; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1280px; height: 720px; overflow: hidden; position: relative;
    background: #000;
  }}
  .bg {{
    position: absolute; inset: 0; width: 1280px; height: 720px;
    object-fit: cover;
  }}
  .shade {{
    position: absolute; inset: 0;
    background: {grad};
  }}
  .headline {{
    position: absolute; left: 0; width: 1280px; text-align: center;
    {pos_css}
    font-family: {font_family};
    font-size: 132px; line-height: 1.08; font-weight: 700;
    color: #ffd43b;
    -webkit-text-stroke: 12px #0b0704;
    paint-order: stroke fill;
    text-shadow: 0 10px 28px rgba(0, 0, 0, 0.95), 0 0 36px rgba(255, 175, 30, 0.35);
    padding: 0 40px;
  }}
</style>
</head>
<body>
  <img class="bg" src="{bg_uri}" />
  <div class="shade"></div>
  <div class="headline">{text_hi}</div>
</body>
</html>"""

    tmp_html = out_path.with_suffix(".html")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_html.write_text(html, encoding="utf-8")

    subprocess.run(
        [
            EDGE_EXE,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--window-size=1280,720",
            f"--screenshot={out_path.resolve()}",
            tmp_html.resolve().as_uri(),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    tmp_html.unlink(missing_ok=True)
    print(f"Saved {out_path}")


def main() -> None:
    tdir = Path("output/ep01_comparison_ego/thumbs")
    render_thumb(tdir / "base_A.png", "सब खत्म?", tdir / "thumb_A.png", pos="top", font_choice="khand")
    render_thumb(tdir / "base_B.png", "तुलना का ज़हर!", tdir / "thumb_B.png", pos="bottom", font_choice="khand")
    render_thumb(tdir / "base_C.png", "ये गलती मत करना", tdir / "thumb_C.png", pos="bottom", font_choice="rozha")


if __name__ == "__main__":
    main()
