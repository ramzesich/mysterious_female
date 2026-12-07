"""The small strips of tablets with their last tablet popped out, as the close-up has it (the user, 2026-12-07: "the close-up is
missing one pill, let's update the mini versions accordingly"): the world's (za.png, the user's Z1) into ../../pills-strip.png,
the HUD's (p-gen.png) into assets/source/hud/strip.png."""
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent
hx = lambda s: tuple(int(s[k:k + 2], 16) for k in (1, 3, 5)) + (255,)
im = Image.open(H / "za.png").convert("RGBA")
for (x, y), c in {(7, 4): "#464f5c", (8, 4): "#464f5c", (7, 5): "#464f5c", (8, 5): "#66737f"}.items():
    im.putpixel((x, y), hx(c))
im.save(H.parents[1] / "pills-strip.png")
im = Image.open(H / "p-gen.png").convert("RGBA")
HOLE = ["..d..", ".ddd.", ".dddl", ".sdl."]          # from (16, 7): the hole, the foil's torn flap on its right
for j, row in enumerate(HOLE):
    for i, c in enumerate(row):
        if c != ".":
            im.putpixel((16 + i, 7 + j), hx({"d": "#434b58", "s": "#66737f", "l": "#e6eaed"}[c]))
im.save(H.parents[2] / "hud" / "strip.png")
