"""The funnel top's own telescope (the user, 2026-12-05: "directed out and down in the general direction of the great
outdoors"): a flat rough by rule in the game's own picture of the spot (`spot-bare.png`, the renderer's snapshot at
game px with her and the old telescope hidden; the camera's view at x 9434, y -392), cut to 128 x 128 (`BOX`): a
pedestal on the floor at the old telescope's place (x 9710), a tilting head, the tube down toward the stern (right) at
about 25 degrees, its eyepiece 44 px over the floor (her eye bent to it). Writes set.png and rough.png."""
from pathlib import Path
from PIL import Image, ImageDraw
import math

HERE = Path(__file__).parent
BOX = (212, 52, 340, 180)
FLOOR = 112                     # the floor's row in the crop (screen 164)
X = 276 - BOX[0]                # the old telescope's middle, in the crop
OUT, MID, LIGHT, DARK = (46, 34, 47), (181, 128, 58), (224, 176, 82), (107, 74, 38)
STEEL, STEEL_D = (120, 128, 138), (70, 74, 84)

if __name__ == "__main__":
    bare = Image.open(HERE / "spot-bare.png").convert("RGB").crop(BOX)
    bare.save(HERE / "set.png")
    im = bare.copy()
    d = ImageDraw.Draw(im)
    # the base plate and the pedestal
    d.rectangle((X - 6, FLOOR - 2, X + 6, FLOOR), fill=STEEL_D, outline=OUT)
    d.rectangle((X - 2, FLOOR - 36, X + 2, FLOOR - 2), fill=STEEL, outline=OUT)
    d.line((X - 1, FLOOR - 35, X - 1, FLOOR - 3), fill=(170, 176, 184))
    # the head (a yoke)
    hy = FLOOR - 38
    d.rectangle((X - 3, hy - 2, X + 3, hy + 2), fill=STEEL_D, outline=OUT)
    # the tube: through the head, eyepiece up and toward the bow (left), objective down toward the stern (right)
    a = math.radians(25)
    ux, uy = math.cos(a), math.sin(a)
    def pt(t, s):                # along the tube t px from the head, across it s px
        return (X + ux * t - uy * s, hy + uy * t + ux * s)
    for t0, t1, r in ((-12, 14, 2.2), (14, 18, 3.0)):
        poly = [pt(t0, -r), pt(t1, -r), pt(t1, r), pt(t0, r)]
        d.polygon(poly, fill=MID, outline=OUT)
    d.line([pt(-11, -1), pt(17, -1)], fill=LIGHT)
    ep = [pt(-15, -1.5), pt(-12, -1.5), pt(-12, 1.5), pt(-15, 1.5)]
    d.polygon(ep, fill=DARK, outline=OUT)
    im.save(HERE / "rough.png")
    im.resize((512, 512), Image.NEAREST).save(HERE / "rough-x4.png")
    print("eyepiece at", [round(v) for v in pt(-15, 0)], "over the floor", FLOOR - round(pt(-15, 0)[1]))
