"""Snorkel kid D's run (raw/sno-run4): in frames 2 to 6 the generator swung his snorkel's tube round in front of his face; in
his still (and frames 0, 1, 7, 8) it runs down the far side of his head, its tip over his crown. His head in those frames is
frame 0's head, set at each frame's own height (its bob), its chin and neck to the front edge as frame 0 has them.
Into raw/sno-run4-mend/."""
from PIL import Image
from pathlib import Path
H = Path(__file__).resolve().parent.parent
S, O = H / "raw" / "sno-run4", H / "raw" / "sno-run4-mend"
O.mkdir(exist_ok=True)
f0 = Image.open(S / "0.png").convert("RGBA")
T0 = f0.getbbox()[1]
for i in range(9):
    im = Image.open(S / f"{i}.png").convert("RGBA")
    if 2 <= i <= 6:
        dy = im.getbbox()[1] - T0
        for y in range(T0, T0 + 19):
            for x in range(40, 64):
                if y - T0 >= 17 and x < 46:
                    continue                        # (his back and shoulder below the chin: the frame's own)
                im.putpixel((x, y + dy), f0.getpixel((x, y)))
    im.save(O / f"{i}.png")
print("ok")
