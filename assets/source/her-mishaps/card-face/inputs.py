"""The card on her face (row 50, 2026-12-07): the clip's two pinned pictures, her built standing frame and her dazed sit, each
with the card a flat magenta panel over her face (the game draws its own card where the panel is); 96 x 96, her feet on
row 90."""
import json
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SPR = HERE.parents[3] / "assets/sprites"
M, I = json.loads((SPR / "her.json").read_text(encoding="utf8")), Image.open(SPR / "her.png").convert("RGBA")
H = json.loads((SPR / "heads.json").read_text(encoding="utf8"))["her"]
for name, clip, k in (("start", "stand", 0), ("end", "dazed-sit-plain", 1)):
    i = M["anims"][clip][k]
    f = I.crop((i % 48 * 84, i // 48 * 84, i % 48 * 84 + 84, i // 48 * 84 + 84))
    hx, hy = (round(v) for v in H[clip][k][:2])
    d = ImageDraw.Draw(f)
    print(name, hx, hy, f.getbbox())
    d.rectangle([hx - 1, hy - 4, hx + 5, hy + 4], fill=(255, 0, 255, 255), outline=(255, 0, 255, 255))
    c = Image.new("RGBA", (96, 96))
    c.paste(f, (6, 7))
    c.save(HERE / f"{name}.png")
