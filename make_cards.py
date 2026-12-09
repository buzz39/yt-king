"""
Renders studio-grade 1280x720 dark-gold Re-Hook and Psychological Rule cards
for @gurukulkahaniya using HTML/CSS + headless Edge + Rozha One & Noto Sans Devanagari.
(Browser rendering guarantees 100% flawless Devanagari matra/conjunct shaping.)
"""

import argparse
import subprocess
from pathlib import Path

EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
FONTS_DIR = Path("assets/fonts").resolve()


def render_html_card(badge: str, title: str, subtitle: str, out_path: Path) -> None:
    """Render a 1280x720 dark-gold Devanagari card PNG via headless Microsoft Edge."""
    rozha = (FONTS_DIR / "RozhaOne-Regular.ttf").as_uri()
    noto = (FONTS_DIR / "NotoSansDevanagari.ttf").as_uri()
    khand = (FONTS_DIR / "Khand-Bold.ttf").as_uri()

    html = f"""<!DOCTYPE html>
<html lang="hi">
<head>
<meta charset="UTF-8" />
<style>
  @font-face {{ font-family: 'Rozha One'; src: url('{rozha}') format('truetype'); }}
  @font-face {{ font-family: 'Khand'; src: url('{khand}') format('truetype'); font-weight: 700; }}
  @font-face {{ font-family: 'Noto Sans Devanagari'; src: url('{noto}') format('truetype'); }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1280px; height: 720px; overflow: hidden;
    background: radial-gradient(circle at 50% 45%, #26160a 0%, #100905 62%, #050302 100%);
    display: flex; align-items: center; justify-content: center;
    font-family: 'Noto Sans Devanagari', sans-serif;
  }}
  .frame {{
    width: 1140px; height: 580px;
    border-radius: 28px;
    background: linear-gradient(160deg, rgba(30, 19, 11, 0.94), rgba(12, 8, 5, 0.98));
    border: 2px solid rgba(235, 180, 68, 0.65);
    box-shadow: 0 0 80px rgba(255, 168, 40, 0.14), inset 0 0 40px rgba(235, 180, 68, 0.08);
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    padding: 54px 72px; position: relative; text-align: center;
  }}
  .frame::after {{
    content: ''; position: absolute; inset: 12px;
    border-radius: 20px; border: 1px solid rgba(235, 180, 68, 0.22); pointer-events: none;
  }}
  .badge {{
    font-family: 'Khand', sans-serif;
    font-size: 32px; letter-spacing: 3px; font-weight: 700;
    color: #ffb732; margin-bottom: 18px;
  }}
  .divider {{
    width: 240px; height: 3px;
    background: linear-gradient(90deg, transparent, #e8b044, transparent);
    margin-bottom: 34px;
  }}
  .title {{
    font-family: 'Rozha One', serif;
    font-size: 68px; line-height: 1.25;
    background: linear-gradient(180deg, #fff6df 0%, #ffd57a 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    filter: drop-shadow(0 6px 24px rgba(0, 0, 0, 0.85));
    margin-bottom: 24px;
  }}
  .sub {{
    font-family: 'Noto Sans Devanagari', sans-serif;
    font-size: 34px; line-height: 1.45; font-weight: 500;
    color: #e4d4bc; max-width: 920px;
  }}
  .brand {{
    position: absolute; bottom: 28px; right: 42px;
    font-family: 'Khand', sans-serif; font-size: 24px; letter-spacing: 2px;
    color: rgba(235, 180, 68, 0.72);
  }}
</style>
</head>
<body>
  <div class="frame">
    <div class="badge">{badge}</div>
    <div class="divider"></div>
    <div class="title">{title}</div>
    <div class="sub">{subtitle}</div>
    <div class="brand">@gurukulkahaniya</div>
  </div>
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
    parser = argparse.ArgumentParser(description="Render a dark-gold Devanagari rule/re-hook card")
    parser.add_argument("--badge", required=True, help="Top badge label (e.g. 'गुरुकुल नियम 01')")
    parser.add_argument("--title", required=True, help="Card headline in Hindi")
    parser.add_argument("--subtitle", required=True, help="Card subtitle in Hindi")
    parser.add_argument("--out", required=True, help="Output PNG path")
    args = parser.parse_args()

    render_html_card(args.badge, args.title, args.subtitle, Path(args.out))


if __name__ == "__main__":
    main()
