"""Magnum's sitters and the waiter's gag (deck 7; part 11's third round, row 32 made over, the user, 2026-12-06 and 07):

- `assets/ship/magnums/sitters.png`: the gentleman, the wife and the husband, each one picture with their club chair
  (`assets/source/people/magnums-raw/sip/<name>/0..7.png`), a row each, eight 64 x 64 cells, the sip; in their own colours,
  washed 8% as Magnum's props are.
- `assets/ship/magnums/smash.png`: a glass smashing (`magnums-raw/smash/red`, `green`), a row each, five 48 x 32 cells.
- `assets/ship/magnums/bits.png`: what flies, 20 x 20 cells, each piece's middle the cell's: his tray at 24 turns (15
  degrees each, anticlockwise), the red glass at its four quarter turns, the green at its four.
- `assets/ship/magnums/magnums.json`: the cells' numbers.

The README there has the jobs. The new club chair and marble table are the ship's pieces (`club-armchair`,
`cocktail-table`, tools/build_ship_art.py).

    python tools/build_magnums.py
"""
import json
from pathlib import Path

from PIL import Image

from build_ship_art import muted

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "assets/source/people/magnums-raw"
OUT = ROOT / "assets/ship/magnums"
WASH = 0.08
NAMES = ("gentleman", "wife", "husband")
TRAY = (38, 18, 52, 22)             # the tray in his side view
TURNS, C = 24, 20


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sit = Image.new("RGBA", (8 * 64, len(NAMES) * 64))
    for r, n in enumerate(NAMES):
        for i in range(8):
            sit.alpha_composite(Image.open(RAW / f"sip/{n}/{i}.png").convert("RGBA"), (i * 64, r * 64))
    muted(sit, WASH).save(OUT / "sitters.png")
    smash = Image.new("RGBA", (5 * 48, 2 * 32))
    for r, n in enumerate(("red", "green")):
        for i in range(5):
            smash.alpha_composite(Image.open(RAW / f"smash/{n}/{i}.png").convert("RGBA"), (i * 48, r * 32))
    smash.save(OUT / "smash.png")
    tray = Image.open(RAW / "waiter/side.png").convert("RGBA").crop(TRAY)
    px = tray.load()
    for y in range(tray.height):            # (his palm's skin out of it)
        for x in range(tray.width):
            if px[x, y][3] and px[x, y][0] > px[x, y][2] + 40:
                px[x, y] = (0, 0, 0, 0)
    tray = tray.crop(tray.getbbox())
    pics = [tray.rotate(i * 360 / TURNS, Image.NEAREST, expand=True) for i in range(TURNS)]
    for n in ("red", "green"):
        g = Image.open(RAW / f"smash/{n}.png").convert("RGBA")
        pics += [g.rotate(90 * q, Image.NEAREST, expand=True) for q in range(4)]
    bits = Image.new("RGBA", (8 * C, (len(pics) + 7) // 8 * C))
    for i, p in enumerate(pics):
        p = p.crop(p.getbbox())
        bits.alpha_composite(p, ((i % 8) * C + (C - p.width) // 2, (i // 8) * C + (C - p.height) // 2))
    bits.save(OUT / "bits.png")
    (OUT / "magnums.json").write_text(json.dumps({
        "names": NAMES, "sip": 8, "turns": TURNS, "red": TURNS, "green": TURNS + 4, "trayH": tray.height, "smash": 5}) + "\n", encoding="utf8")
    print("sitters", sit.size, "smash", smash.size, "bits", bits.size, "tray", tray.size)


if __name__ == "__main__":
    main()
