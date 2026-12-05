"""The cleaned clips (assets/source/people/kid2/) at the game's size (shrunk 0.76 as the people's build will, on the
palette), one strip per clip, x4, with what the cleaning took out of each frame counted; and a GIF of each at x4.
-> strips.png, gif/<clip>.gif"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "tools"))
from build_people import shrunk  # noqa: E402
SRC = HERE.parents[1] / "kid2"
FPS = {"walk": 8, "idle": 4, "squirt": 11, "eat": 7, "raise": 10, "squirtup": 11}
RAW = {"walk": "walk1", "idle": "idle1", "squirt": "squirt1", "eat": "eat1", "raise": "raise1", "squirtup": "squirtup1"}
Z, CW = 4, 48
rows = []
(HERE / "gif").mkdir(exist_ok=True)
for clip in FPS:
    fs = sorted((SRC / clip).glob("*.png"), key=lambda f: int(f.stem))
    small = []
    for f in fs:
        im = Image.open(f).convert("RGBA")
        raw = im
        gone = sum(1 for x in range(64) for y in range(64) if raw.getpixel((x, y))[3] >= 128 and im.getpixel((x, y))[3] < 128)
        s = shrunk(im, 0.76, True).crop((8, 8, 56, 64))
        small.append((s, gone))
    rows.append((clip, small))
    g = []
    for s, _ in small:
        bg = Image.new("RGBA", s.size, (233, 223, 204, 255)); bg.alpha_composite(s)
        g.append(bg.convert("RGB").resize((s.width * Z, s.height * Z), Image.NEAREST))
    g[0].save(HERE / "gif" / f"{clip}.gif", save_all=True, append_images=g[1:], duration=round(1000 / FPS[clip]), loop=0)
W = max(len(r) for _, r in rows) * CW * Z
out = Image.new("RGB", (W, len(rows) * (56 * Z + 14)), (233, 223, 204))
d = ImageDraw.Draw(out)
for r, (clip, small) in enumerate(rows):
    for i, (s, gone) in enumerate(small):
        bg = Image.new("RGBA", s.size, (233, 223, 204, 255)); bg.alpha_composite(s)
        out.paste(bg.convert("RGB").resize((CW * Z, 56 * Z), Image.NEAREST), (i * CW * Z, r * (56 * Z + 14)))
        d.text((i * CW * Z + 3, r * (56 * Z + 14) + 56 * Z + 1), f"{clip} {i}", fill=(0, 0, 0))
out.save(HERE / "strips.png")
print(out.size)
