"""Her standing picture's chest (the user, 2026-12-09: "fix her grey pixel on her chest when she is standing"): a
light grey pixel (35, 24) and the greyish pink beside it (34, 24), one speck at the blouse's front, set to the
blouse's light coral under them (f18369). Writes `bagslady/stand.png` in place and the bags clip's padded copy."""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
p = HERE.parent / "bagslady" / "stand.png"
im = Image.open(p).convert("RGBA")
for xy in ((34, 24), (35, 24)):
    im.putpixel(xy, (0xf1, 0x83, 0x69, 255))
im.save(p)
pad = Image.new("RGBA", (96, 64))
pad.alpha_composite(im, (8, 0))
pad.save(HERE / "look" / "stand-96.png")
