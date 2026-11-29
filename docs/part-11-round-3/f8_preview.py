"""F8 (the user, 2026-11-29: "Make a low stack of two pillows instead"): the two tries for the low thing in the laundry cart's place (deck 4, 144.9 m, under the feather's shelf), each in
the running game's own picture of the spot, the cart hidden; and the spot as it is. Run from the repo's root:

    python docs/part-11-round-3/f8_preview.py

Into docs/part-11-round-3/f8/in-place.png (as it is, the two tries of the stack of two pillows; the game's pixels three times)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D4, exact_x  # noqa: E402

OUT = Path(__file__).resolve().parent / "f8"
T = ROOT / "assets/source/things/tries/f8"
S, W = "window.__ship", "window.__ship.world"
BOX = f"{W}.solids.find(t => t.id === 'climb_0')"
AT = exact_x(144.9)
WD, HT, K = 300, 124, 3


def shot(b):
    img = walk.snap(b).convert("RGBA")
    cam = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
    return img, cam


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=deck4-aft", start=None)
        b.wait(1.0)
        b.teleport(AT - 70, D4)
        b.eval(f"{S}.player.setFlipX(false)")
        b.wait(1.2)
        rows = []
        img, cam = shot(b)
        x = int(round(AT + 20 - cam[0])) - WD // 2
        y = int(round(D4 - cam[1])) - HT + 16
        rows.append(img.crop((x, y, x + WD, y + HT)))
        b.eval(f"{BOX}.items[0].setVisible(false)")
        b.wait(0.2)
        bare, cam = shot(b)
        for name in ("pillows-1", "pillows-2"):
            im = Image.open(T / f"{name}.png").convert("RGBA")
            im = im.crop(im.getbbox())
            s = bare.copy()
            # (Stood on the floor line, its middle at the cart's; behind her, as the cart is.)
            s.alpha_composite(im, (int(round(AT - cam[0])) - im.width // 2, int(round(D4 - cam[1])) - im.height))
            rows.append(s.crop((x, y, x + WD, y + HT)))
        sheet = Image.new("RGBA", (WD, HT * 3 + 8), (20, 20, 28, 255))
        for i, r in enumerate(rows):
            sheet.alpha_composite(r, (0, i * (HT + 4)))
        sheet.resize((sheet.width * K, sheet.height * K), Image.NEAREST).save(OUT / "in-place.png")
        print("ok", b.errors[-2:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
