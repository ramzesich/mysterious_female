"""The guitarist's four listeners in their places over the game's own picture of the Windjammer without them (a preview; deck 6, plan 7n's place 4): place.py <folder with fwd.png, fwd-bare.png, 137 to 150 m,
the floor at row 150>. The two in the club chairs have their chairs drawn again over them, as in the game (`cover`)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[3] / "tools"), str(H.parent / "cucina-raw")]
from build_atrium import washed                                                     # noqa: E402
from rough import piece                                                             # noqa: E402 (La Cucina's)
FLOOR = 150
# who: (the column of their middle, turned, px lower, the club chair's column over them, it turned)
SEATS = {"burgundy": (109, False, 1, 102, False), "guest": (142, True, 0, 148, True), "beer": (421, True, 1, None, False), "wine": (444, True, 1, None, False)}
def still(who): return Image.open(H.parent / f"wj_{who}/stand.png").convert("RGBA")
def scene(bare, pics, k=0.2):
    b = bare.convert("RGB").copy()
    for who, (x, flip, low, chair, cf) in SEATS.items():
        p = washed(pics[who], k); p = p.transpose(Image.FLIP_LEFT_RIGHT) if flip else p; b.paste(p, (x - p.width // 2, FLOOR - p.height + low), p)
        if chair is not None:
            c = piece("club-chair-side-w20"); c = c.transpose(Image.FLIP_LEFT_RIGHT) if cf else c; b.paste(c, (chair - c.width // 2, FLOOR - c.height), c)
    return b
if __name__ == "__main__":
    T = Path(sys.argv[1]); now, bare = (Image.open(T / n).convert("RGB") for n in ("fwd.png", "fwd-bare.png")); new = scene(bare, {w: still(w) for w in SEATS}); new.save(T / "new.png")
    F = ImageFont.truetype("arialbd.ttf", 22); Y = (255, 214, 80); R = (("6F  now", now), ("6G  the same four in their own colours", new))
    o = Image.new("RGB", (1200, 2 * 300), (14, 14, 20)); d = ImageDraw.Draw(o)
    for i, (t, im) in enumerate(R): d.text((8, i * 300 + 3), t, font=F, fill=Y); o.paste(im.crop((76, 22, 476, 156)).resize((1200, 402), 0).crop((0, 134, 1200, 402)), (0, i * 300 + 30))
    o.save(T / "stills.png")
    o = Image.new("RGB", (2 * 490 + 10, 2 * 400), (14, 14, 20)); d = ImageDraw.Draw(o)
    for i, (t, im) in enumerate(R):
        d.text((8, i * 400 + 3), t, font=F, fill=Y)
        for j, x in enumerate((85, 397)): o.paste(im.crop((x, 98, x + 80, 158)).resize((480, 360), 0), (j * 500, i * 400 + 32))
    o.save(T / "stills-close.png")
