"""The card players on deck 9's occupied balcony (part 11's row 79, the user, 2026-12-12): their loop's sixteen frames
(`assets/source/things/balc-cards-loop/`, its README has the jobs) brought to the game's size as the things' build brings
the breakfast couple (46 px tall by box resampling, alpha on or off, the palette), every frame cut by one box (their
union: a frame cut by its own would move the picture), into one strip `assets/ship/balc-cards.png` with
`assets/ship/balc-cards.json` (the frame's size). Played by `Occupied` (`src/world/outside.js`, `OCCUPIED_LOOP` in the
config).

    python tools/build_balc_cards.py"""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from palettize import palettize  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets/source/things/balc-cards-loop"
OUT = ROOT / "assets/ship"
HEIGHT = 46            # the breakfast couple's (`SCALE` in tools/build_things.py)


def build():
    raw = [Image.open(p).convert("RGBA") for p in sorted(SRC.glob("*.png"))]
    boxes = [im.getbbox() for im in raw]
    box = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
    w = round((box[2] - box[0]) * HEIGHT / (box[3] - box[1]))
    frames = []
    for im in raw:
        im = im.crop(box).resize((w, HEIGHT), Image.BOX)
        im.putdata([(r, g, b, 255 if a >= 128 else 0) for r, g, b, a in im.get_flattened_data()])
        frames.append(palettize(im))
    strip = Image.new("RGBA", (w * len(frames), HEIGHT), (0, 0, 0, 0))
    for i, im in enumerate(frames):
        strip.alpha_composite(im, (i * w, 0))
    strip.save(OUT / "balc-cards.png")
    (OUT / "balc-cards.json").write_text(json.dumps({"w": w, "h": HEIGHT, "frames": len(frames)}), encoding="utf-8")
    print(f"wrote assets/ship/balc-cards.png: {len(frames)} frames of {w} x {HEIGHT}")


if __name__ == "__main__":
    build()
