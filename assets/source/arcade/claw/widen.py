"""The chosen claw machine (IZ, tries/real-2.png) made wider for the game inside it: cut in three where it is plain
(the star in the middle part), set 16 px apart, the gaps and the old prize door (in the middle of the lower cabinet) masked to be inpainted;
the door is put back under the chute after, and the button (cut by the second gap) on the ledge. python widen.py -> wide-src.png, wide-mask.png"""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
src = Image.open(HERE / "tries" / "real-2.png").convert("RGBA")
W, H = 136, 128
PARTS = [((12, 42), 13), ((42, 61), 59), ((61, 90), 94)]      # (columns from, to), where they go
GAPS = [(43, 59), (78, 94)]
DOOR = (47, 87, 73, 121)                                       # the old door's box in the source
BUTTON = (53, 70, 64, 80)                                      # the red button's, cut by the second gap: put back after
out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for (a, b), at in PARTS:
    out.alpha_composite(src.crop((a, 0, b, H)), (at, 0))
mask = Image.new("RGB", (W, H), (0, 0, 0))
for a, b in GAPS:
    mask.paste((255, 255, 255), (a, 0, b, H))
# the old door where it now stands (its two pieces and the gap between), to be filled with the cream panel
mask.paste((255, 255, 255), (DOOR[0] - 42 + 59 - 1, DOOR[1] - 1, DOOR[2] - 61 + 94 + 1, DOOR[3] + 1))
mask.paste((255, 255, 255), (BUTTON[0] - 42 + 59 - 1, BUTTON[1], BUTTON[2] - 61 + 94 + 1, BUTTON[3]))
out.save(HERE / "wide-src.png")
mask.save(HERE / "wide-mask.png")
src.crop(DOOR).save(HERE / "door.png")
src.crop(BUTTON).save(HERE / "button.png")
print(out.getbbox(), mask.getbbox())
