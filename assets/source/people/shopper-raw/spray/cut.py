"""The perfume tester's clips (row 23, 2026-12-06; the user approved jet A, wrist A, tap B and the idle) into her
people folder, `assets/source/people/shopper/`, which `tools/build_people.py` builds:

- `stand.png`: her approved profile with the bottle (`../bottle/side.png`, the user's Paint edit read in);
- `front.png`: her approved front with the bottle (`../bottle/front.png`, matched to the profile by `../bottle/match.py`);
- `idle/` (4): her breath with the bottle (`idle-a`, 0 to 3; 4 is 0 again);
- `spray-jet/` (7): EN, the bottle at arm's length, pressed twice (`jet-a`, 1 to 7; 0 and 8 are her stand);
(`wrist-a`, EO, the bottle to her other wrist, is no longer used: the user kept the one spray, back at herself.)
- `tap/` (7): facing us, annoyed, a foot tapping, her head turning (`tap-b`, 0 and 2 to 7: 1 had a smear by the bottle
  and her hair a row high; 0 is `../bottle/front.png`).

Every profile frame: the jet's own spray taken out (the game draws the puff), loose specks of 12 px or fewer taken out,
and the shirt's blues set to her old shirt's by lightness (the edit had muted them; on the palette they went purple-grey).
The old pictures (no bottle) are kept in `../old/`.

    python assets/source/people/shopper-raw/spray/cut.py"""
import colorsys
from pathlib import Path

from PIL import Image

D = Path(__file__).resolve().parent
RAW = D.parent
OUT = RAW.parent / "shopper"
OLD = RAW / "old"
SPRAY = {(0xf1, 0x5c, 0xa1), (0xf0, 0x8b, 0xb6), (0x9a, 0x35, 0x31)}
CLIPS = {"idle": ("idle-a", [0, 1, 2, 3]), "spray-jet": ("jet-a", range(1, 8)), "tap": ("tap-b", [0, 2, 3, 4, 5, 6, 7])}


def hsv(c):
    return colorsys.rgb_to_hsv(*[q / 255 for q in c])


def is_blue(c):
    h, s, v = hsv(c)
    return 0.52 < h < 0.70 and s > 0.12 and v > 0.12


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


OLD_BLUES = sorted({p[:3] for p in Image.open(OLD / "idle" / "0.png").convert("RGBA").get_flattened_data()
                    if p[3] and is_blue(p[:3])}, key=lum)


def blues(im):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if p[3] and is_blue(p[:3]):
                px[x, y] = min(OLD_BLUES, key=lambda c: abs(lum(c) - lum(p[:3]))) + (p[3],)
    return im


def unspray(im):
    """The jet's own spray: its pinks between her face and the bottle's cap (x 40 to 49), over her arm (rows to 20)."""
    px = im.load()
    for y in range(21):
        for x in range(40, 50):
            if px[x, y][3] and px[x, y][:3] in SPRAY:
                px[x, y] = (0, 0, 0, 0)
    return im


def unspeck(im, most=12):
    """Loose bits of `most` px or fewer, not joined to the figure."""
    px = im.load()
    seen = set()
    for y in range(im.height):
        for x in range(im.width):
            if not px[x, y][3] or (x, y) in seen:
                continue
            stack, part = [(x, y)], []
            seen.add((x, y))
            while stack:
                a, b = stack.pop()
                part.append((a, b))
                for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                    if 0 <= c < im.width and 0 <= d < im.height and (c, d) not in seen and px[c, d][3]:
                        seen.add((c, d))
                        stack.append((c, d))
            if len(part) <= most:
                for a, b in part:
                    px[a, b] = (0, 0, 0, 0)
    return im


def frame(src, i):
    im = Image.open(D / src / f"{i}.png").convert("RGBA")
    if src.startswith("jet"):
        im = unspray(im)
    im = unspeck(im)
    return im if src.startswith("tap") else blues(im)


def main():
    blues(Image.open(RAW / "bottle" / "side.png").convert("RGBA")).save(OUT / "stand.png")
    Image.open(RAW / "bottle" / "front.png").convert("RGBA").save(OUT / "front.png")
    for clip, (src, idx) in CLIPS.items():
        out = OUT / clip
        out.mkdir(exist_ok=True)
        for k, i in enumerate(idx):
            frame(src, i).save(out / f"{k}.png")
        print(clip, len(idx))


if __name__ == "__main__":
    main()
