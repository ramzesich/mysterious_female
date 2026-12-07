"""The Arcade's girl boxing in a VR headset (deck 7's play-test, 7; the user's HK and HP, 2026-12-07; src/world/vrgirl.js), from
assets/source/people/vrgirl-raw/ (its README has the jobs): her clips for the people's sheet, at 0.68 as the other kids, in her own colours,
loose specks out, into assets/source/people/vrgirl/: `walk` (fists up), `swing` (two punches forward, one behind her),
`puff` (bent over, panting), `win`, `bite`.

    python tools/build_vrgirl.py       then tools/build_people.py, tools/build_heads.py"""
import shutil
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC, OUT = ROOT / "assets/source/people/vrgirl-raw", ROOT / "assets/source/people/vrgirl"
SIZE = (76, 65)                 # (the 112 x 96 canvas at 0.68)
SHIFT = 5                       # (her middle on the canvas's)
CLIPS = {"walk": ("walk-a", range(12)), "swing": ("swing-a", range(17)), "puff": ("puff-a", range(13)),
         "win": ("win-a", range(17)), "bite": ("bite-a", range(8))}


def whole(im):
    """Her largest piece and whatever is 12 px or more: the panting's loose dots out."""
    px, w, h = im.load(), *im.size
    seen = set()
    for y in range(h):
        for x in range(w):
            if px[x, y][3] < 128 or (x, y) in seen:
                continue
            part, todo = [], [(x, y)]
            seen.add((x, y))
            while todo:
                a, b = todo.pop()
                part.append((a, b))
                for q in ((a + i, b + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                    if 0 <= q[0] < w and 0 <= q[1] < h and q not in seen and px[q][3] >= 128:
                        seen.add(q)
                        todo.append(q)
            if len(part) < 12:
                for q in part:
                    px[q] = (0, 0, 0, 0)
    return im


def small(path):
    im = whole(Image.open(path).convert("RGBA"))
    o = Image.new("RGBA", im.size)
    o.paste(im, (SHIFT, 0))
    o = o.resize(SIZE, Image.BOX)
    px = o.load()
    for y in range(o.height):
        for x in range(o.width):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 255) if a >= 128 else (0, 0, 0, 0)
    return o


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    small(SRC / "inputs/guard.png").save(OUT / "stand.png")
    small(SRC / "clips/swing-a/15.png").save(OUT / "front.png")
    for name, (src, ids) in CLIPS.items():
        (OUT / name).mkdir()
        for k, i in enumerate(ids):
            small(SRC / "clips" / src / f"{i}.png").save(OUT / name / f"{k}.png")
        print(name, len(ids))


if __name__ == "__main__":
    main()
