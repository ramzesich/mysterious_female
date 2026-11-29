"""F9 (the user's play, 2026-11-29: "he is munching, and she is standing there with the closed dish"; of three ways to
mend it, "1": he takes the tray, lifts the lid, eats). The start of his new clips: his own standing picture with the
game's own lunch (its tray and cloche, drawn in code by src/world/carry.js: read out of the running game) at his chest,
where the game sets it as she hands it over: its middle 14 px ahead of his, its foot 30 px over his feet. On an
80 x 72 canvas, his middle at column 28, his feet on row 70.

    python assets/source/people/officer-raw/lunch/rough.py        (from the repo's root)

Writes tray.png (the lunch as the game draws it, 26 x 15) and rough.png here."""
import base64
import io
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402

W, H, MID, FLOOR = 80, 72, 28, 70


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play", start=None)
        b.wait(0.5)
        pics = {}
        for key in ("tray", "load-cloche"):
            data = b.eval(f"window.__game.textures.getBase64('{key}')")
            pics[key] = Image.open(io.BytesIO(base64.b64decode(data.split(",")[1]))).convert("RGBA")
    finally:
        b.close()
    tray, cloche = pics["tray"], pics["load-cloche"]
    lunch = Image.new("RGBA", (tray.width, cloche.height + 3))
    lunch.alpha_composite(cloche, ((tray.width - cloche.width) // 2, 0))        # (its foot 3 px over the tray's)
    lunch.alpha_composite(tray, (0, lunch.height - tray.height))
    lunch.save(HERE / "tray.png")
    stand = Image.open(ROOT / "assets/source/people/officer/stand.png").convert("RGBA")
    box = stand.getbbox()
    mid = (box[0] + box[2]) // 2
    rough = Image.new("RGBA", (W, H))
    rough.alpha_composite(stand, (MID - mid, FLOOR + 1 - box[3]))
    rough.alpha_composite(lunch, (MID + 14 - lunch.width // 2, FLOOR + 1 - 30 - lunch.height))
    rough.save(HERE / "rough.png")
    print(lunch.size, rough.getbbox())
    rough.resize((W * 6, H * 6), Image.NEAREST).save(ROOT / "docs/part-11-round-3/f9/rough.png")


if __name__ == "__main__":
    main()
