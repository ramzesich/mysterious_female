"""The angry poker player's clips' inputs (row 50, 2026-12-07): the cowboy's stills on 96 x 96, his feet on row 90; into in/."""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "cowboy"
for n in ("stand", "front", "back"):
    im = Image.open(SRC / f"{n}.png").convert("RGBA")
    c = Image.new("RGBA", (96, 96))
    c.paste(im, (16, 91 - im.getbbox()[3]))
    c.save(HERE / f"in/{n}.png")
