"""Deck 11's towel war (the user's VS, 2026-12-13; src/world/towelwar.js): the two ladies and the ship's towel between them, from
the cleaned clips (assets/source/people/towelwar-raw/, its README) into assets/ship/towelwar.png, a sheet of frames of 180 x 96
(their soles on row 93, the middle between them column 90), in their own colours as approved, and towelwar.json: the tug's and the
flight's frames, and the towel's two ends in each of the tug's (columns of the cell).

    python assets/source/people/towelwar-raw/clean.py     (the clips made clean, after a change to them)
    python tools/build_towelwar.py"""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets/source/people/towelwar-raw/clean"
OUT = ROOT / "assets/ship"
W, H, COLS = 180, 96, 8
FLY = range(2, 12)          # (its first two are the towel still tight; its last is the tug's first)


def main():
    frames = [SRC / f"tug/{i:02d}.png" for i in range(16)] + [SRC / f"fly/{i:02d}.png" for i in FLY]
    sheet = Image.new("RGBA", (COLS * W, -(-len(frames) // COLS) * H), (0, 0, 0, 0))
    for i, p in enumerate(frames):
        im = Image.open(p).convert("RGBA")
        assert im.size == (W, H), p
        sheet.paste(im, (i % COLS * W, i // COLS * H))
    sheet.save(OUT / "towelwar.png")
    ends = [e[:2] for e in json.loads((SRC / "towel.json").read_text("utf8"))]
    (OUT / "towelwar.json").write_text(json.dumps({"w": W, "h": H, "cols": COLS, "mid": 90, "floor": 94, "tug": 16, "fly": len(FLY),
                                                   "cloth": [54, 73], "ends": ends}), encoding="utf-8")
    print(f"wrote assets/ship/towelwar.png: {len(frames)} frames, {sheet.size}")


if __name__ == "__main__":
    main()
