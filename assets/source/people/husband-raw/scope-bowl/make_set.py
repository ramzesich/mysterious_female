"""The machine's spot (the game's own shot, machine-bare.png, the camera at 10641, 396) cut to 128 px, turned green
(lightness kept), with him (tries/a1.png mirrored, facing the spout) standing at the counter's aft end: set-green.png,
start-green.png."""
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).parent
BOX = (80, 40, 208, 168)          # the shot's px; the deck's floor at row 124
AT = (24, 38)                     # where the mirrored 96 px try is laid


def green(im):
    a = np.asarray(im.convert("RGB")).astype(float)
    l = a.mean(axis=2)
    g = np.stack([l * 0.35, 80 + l * 0.65, l * 0.35], axis=2)
    return Image.fromarray(g.clip(0, 255).astype(np.uint8)).convert("RGBA")


if __name__ == "__main__":
    place = Image.open(HERE / "machine-bare.png").convert("RGBA").crop(BOX)
    s = green(place)
    s.save(HERE / "set-green.png")
    him = Image.open(HERE / "tries" / "a1.png").convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT)
    st = s.copy(); st.alpha_composite(him, AT); st.save(HERE / "start-green.png")
    pl = place.copy(); pl.alpha_composite(him, AT); pl.save(HERE / "start.png.preview.png")
