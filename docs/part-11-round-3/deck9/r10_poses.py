"""The honeymooners' pose for her picture (the user, 2026-12-13, finding 1), three to choose from over a real shot of their
place, she where she would photograph them: UR the kiss, US his hug from behind, UT carried. r10-poses.png."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402
OUT, RAW = Path(__file__).resolve().parent, ROOT / "assets/source/people/honeymoon-raw"
S = "window.__ship"
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=gangway&did=photo", start=None)
    b.wait(0.6)
    b.teleport(6898, floor_y(9))
    b.tap("right", 0.03)
    b.wait(1.0)
    shot = walk.snap(b)
    v = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y, {S}.player.x]")
finally:
    b.close()
print(v)
shot.save(OUT / "r10-place.png")
fy = round(floor_y(9) - v[1])
ims = []
for label, name in (("UR", "kiss"), ("US", "hug"), ("UT", "carry")):
    im, p = shot.convert("RGBA"), Image.open(RAW / f"pose-{name}.png").convert("RGBA")
    bb = p.getchannel("A").point(lambda a: 255 * (a > 128)).getbbox()
    print(name, bb, "height", bb[3] - bb[1])
    c = p.crop(bb)
    im.alpha_composite(c, (round(6975 - v[0]) - c.width // 2, fy + 1 - c.height))
    cx = round(6945 - v[0])
    im = im.crop((cx - 85, fy - 100, cx + 85, fy + 12)).resize((680, 448), Image.NEAREST).convert("RGB")
    ImageDraw.Draw(im).text((8, 6), label, fill="red", font_size=30)
    ims.append(im)
s = Image.new("RGB", (680 * 3 + 20, 448), "white")
for i, im in enumerate(ims):
    s.paste(im, (i * 690, 0))
s.save(OUT / "r10-poses.png")
