"""Snorkel kid D's scoop on the run: frames 2 to 6 from the user's Paint edit (raw/sno-scoop2-by-hand.png, five 96 x 80
cells side by side, magenta empty; the user's file, never written here), the rest as generated; into raw/sno-scoop2-hand/."""
from PIL import Image
from pathlib import Path
H = Path(__file__).resolve().parent.parent
S, O = H / "raw" / "sno-scoop2", H / "raw" / "sno-scoop2-hand"
O.mkdir(exist_ok=True)
hand = Image.open(H / "raw" / "sno-scoop2-by-hand.png").convert("RGB")
for i in range(9):
    if 2 <= i <= 6:
        cell = hand.crop(((i - 2) * 96, 0, (i - 1) * 96, 80))
        im = Image.new("RGBA", (96, 80))
        for y in range(80):
            for x in range(96):
                p = cell.getpixel((x, y))
                if p != (255, 0, 255):
                    im.putpixel((x, y), p + (255,))
    else:
        im = Image.open(S / f"{i}.png").convert("RGBA")
    im.save(O / f"{i}.png")
