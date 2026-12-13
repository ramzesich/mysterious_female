"""The honeymooners' scene, its beats over a real shot of the place (r10-board.png): the key poses at the game's offsets."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y  # noqa: E402
OUT, RAW = Path(__file__).resolve().parent, ROOT / "assets/source/people/honeymoon-raw"
S = "window.__ship"
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=gangway&did=photo", start=None)
    b.wait(0.6)
    b.teleport(6940, floor_y(9))
    b.wait(1.0)
    b.eval(f"{S}.player.setAlpha(0)")
    shot = walk.snap(b).convert("RGBA")
    vx, vy = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
finally:
    b.close()
FY = round(floor_y(9) - vy)
A = lambda n: Image.open(RAW / f"{n}.png").convert("RGBA")


def panel(label, parts, door=None):
    """parts: (picture, its canvas's column 48 in the world, px down, mirrored)."""
    im = shot.copy()
    if door:
        im.paste(A(door), (round(6972 - vx), FY - 74), A(door))
    for name, x, dy, flip in parts:
        p = A(name)
        if flip:
            p = p.transpose(Image.FLIP_LEFT_RIGHT)
        im.alpha_composite(p, (round(x - vx) - 48, FY + 1 - 77 + dy))
    cx = round(6955 - vx)
    im = im.crop((cx - 75, FY - 100, cx + 75, FY + 10)).resize((600, 440), Image.NEAREST).convert("RGB")
    ImageDraw.Draw(im).text((8, 4), label, fill="red", font_size=22)
    return im


H = 6915
ps = [panel("1  she offers the camera", [("in-her", H, 1, 0), ("in-groom", 6996, 1, 0), ("bride-offer-2", 6960, 1, 0)]),
      panel("2  the picture", [("her-eye", H, 1, 0), ("pose-hug", 6982, 1, 0)]),
      panel("3  thanks, and the book", [("in-her", H, 1, 0), ("in-bride", 6984, 1, 0), ("groom-book", 6958, 1, 0)]),
      panel("4  UU: he picks her up", [("in-her", H, 1, 0), ("carry-wrap", 6962, 1, 1)], "door-open-bg"),
      panel("5  UU: in through their door", [("in-her", H, 1, 0), ("carry-back", 6989, -1, 0)], "door-open-bg"),
      panel("UV: instead of 4 and 5", [("in-her", H, 1, 0), ("carry-front", 6986, 0, 0)], "door-open-bg")]
s = Image.new("RGB", (3 * 610, 2 * 450), "white")
for i, p in enumerate(ps):
    s.paste(p, (i % 3 * 610, i // 3 * 450))
s.save(OUT / "r10-board.png")
