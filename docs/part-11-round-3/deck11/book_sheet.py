"""book8-play.png: before and now close up, then the game's full views (after book_play.py)."""
import io, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; R = HERE.parents[2]; f = ImageFont.truetype("arial.ttf", 22)
old = Image.open(io.BytesIO(subprocess.check_output(["git", "show", "76425c97:assets/ship/oldlady/lady.png"], cwd=R))).convert("RGBA")
new = Image.open(R / "assets/ship/oldlady/lady.png").convert("RGBA")
cov = Image.open(R / "assets/ship/covers/cover-8.png").convert("RGBA")
Z = 6; CW = 70 * Z; o = Image.new("RGBA", (1920, 2 * 46 * Z + 1080 + 12), (120, 170, 205, 255)); d = ImageDraw.Draw(o)
def tag(x, y, t): w = d.textlength(t, font=f); d.rectangle((x, y, x + w + 14, y + 28), fill=(0, 0, 0, 255)); d.text((x + 7, y + 2), t, fill=(255, 255, 255), font=f)
for r, (sh, t) in enumerate(((old, "before"), (new, "now"))):
    for n, (fr, name) in enumerate(((0, "reading"), (16, "the glare"), (40, "in her lap"), (78, "held out"))):
        x0, y0 = fr % 10 * 132, fr // 10 * 96; box = (x0 + 28, y0 + 38, x0 + 98, y0 + 84)
        x, y = n * (CW + 4), r * (46 * Z + 4)
        o.alpha_composite(sh.crop(box).resize((CW, 46 * Z), 0), (x, y)); tag(x, y, f"{t}: {name}")
c = cov.resize((180, 270), 0); o.alpha_composite(c, (1920 - 200, 4)); tag(1920 - 200, 280, "the cover")
for i, (n, t) in enumerate((("the-glare", "the glare"), ("lying-in-her-lap", "in her lap"), ("held-out", "held out"), ("left-after-the-horn", "left after the horn"))):
    x, y = i % 2 * 960, 2 * 46 * Z + 12 + i // 2 * 540
    o.paste(Image.open(HERE / f"cocktail/book8-{n}.png").resize((960, 540), 0), (x, y)); tag(x, y, t)
o.convert("RGB").save(HERE / "book8-play.png")
