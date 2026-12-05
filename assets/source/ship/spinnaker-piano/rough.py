"""The Spinnaker's grand piano in side view (the user, 2026-12-05, refinement 10: "It has to be shown more from the
side ... she plays by hitting the keys"; she stands at the keys, deck 12 only): a flat rough by rule in the game's own
picture of the spot (`spot-bare.png`, the renderer's snapshot at game px with her and the old piano hidden; the
camera's view at x 2773, y 251.5), cut to 128 x 128 (`BOX`): the keyboard at the left end where she stands (her middle
at x 3025, facing aft), the case running aft to its curved tail, the lid propped open, two legs and the pedal lyre.
Sizes at her scale (59 px is 1.65 m): keys 26 px over the floor, the rim 37, the case 1.75 m long. Writes set.png and
rough.png."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).parent
BOX = (230, 52, 358, 180)
FLOOR = 112                     # the floor's row in the crop (screen 164)
HER = 3025 - 2773 - BOX[0]      # her middle in the crop (22)
OUT, BODY, MIDT, LIT = (22, 18, 28), (44, 38, 52), (70, 64, 82), (120, 114, 134)
KEY, KEYD, BRASS = (236, 234, 226), (60, 56, 66), (196, 160, 80)

if __name__ == "__main__":
    bare = Image.open(HERE / "spot-bare.png").convert("RGB").crop(BOX)
    bare.save(HERE / "set.png")
    im = bare.copy()
    d = ImageDraw.Draw(im)
    k0, k1 = HER + 8, HER + 19          # the keys' front and back
    c0, c1 = k1 - 2, k1 + 62            # the case's front (cheek) and the tail's end
    rim, under = FLOOR - 37, FLOOR - 24  # the case's top and its bottom
    ky = FLOOR - 26                      # the keys' top
    # legs: under the keyboard's end and under the tail; the lyre with its pedals between
    for lx in (c0 + 3, c1 - 8):
        d.rectangle((lx - 2, under, lx + 2, FLOOR - 1), fill=BODY, outline=OUT)
        d.rectangle((lx - 2, FLOOR - 2, lx + 2, FLOOR - 1), fill=BRASS)
    lyre = c0 + 14
    d.rectangle((lyre - 2, under, lyre + 2, FLOOR - 4), fill=BODY, outline=OUT)
    d.line((lyre - 3, FLOOR - 3, lyre + 3, FLOOR - 3), fill=BRASS)
    # the case: straight at the front, the tail rounded
    d.rectangle((c0, rim, c1 - 8, under), fill=BODY, outline=OUT)
    d.pieslice((c1 - 18, rim, c1, under + 2), 270, 90, fill=BODY, outline=OUT)
    d.line((c0 + 1, rim + 1, c1 - 6, rim + 1), fill=LIT)
    # the keybed and the keys sticking out at the front, the key slip under them
    d.rectangle((k0, ky, c0 + 2, ky + 3), fill=KEY, outline=OUT)
    d.line((k0, ky + 1, c0, ky + 1), fill=KEYD)
    d.rectangle((k0, ky + 4, c0 + 2, ky + 7), fill=BODY, outline=OUT)
    # the cheek block at the keys' back, the music desk tilted back over them
    d.rectangle((c0 - 2, rim, c0 + 3, ky + 3), fill=BODY, outline=OUT)
    d.polygon([(c0 + 2, rim - 1), (c0 + 6, rim - 12), (c0 + 9, rim - 12), (c0 + 5, rim - 1)], fill=MIDT, outline=OUT)
    # the lid propped open: hinged along the rim, its underside to us, rising toward the tail
    d.polygon([(c0 + 8, rim - 1), (c0 + 14, rim - 16), (c1 - 14, rim - 34), (c1 - 4, rim - 30), (c1 - 1, rim - 1)],
              fill=MIDT, outline=OUT)
    d.line((c0 + 15, rim - 15, c1 - 14, rim - 32), fill=LIT)
    # the prop stick
    d.line((c1 - 22, rim, c1 - 26, rim - 24), fill=OUT)
    im.save(HERE / "rough.png")
    im.resize((512, 512), Image.NEAREST).save(HERE / "rough-x4.png")
    her = Image.open(HERE / "spot-her.png").convert("RGB").crop(BOX)
    print("keys", k0, k1, "case", c0, c1, "her", HER)
