"""The two in their place over the game's own picture of the room without them (a preview): place.py <folder with fwd.png, fwd-bare.png, 170 to 190 m, the floor at row 150>."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[3] / "tools"), str(H)]
from build_atrium import washed
from cut import lady, man
from rough import piece                                     # (La Cucina's)
FLOOR, MIDS = 150, dict(lady=259, man=682)                      # (the strip's floor, the tables' middles in it)
def scene(bare, L, M, k=0.2):
    b = bare.convert("RGB").copy()
    for im, mid, s in ((L, MIDS["lady"], -1), (M, MIDS["man"], 1)):
        p = washed(im, k); b.paste(p, (mid - 40, FLOOR - 80), p)
        arm = piece("velvet-chair-arm"); arm = arm if s < 0 else arm.transpose(Image.FLIP_LEFT_RIGHT); t = piece("seas-table-flowers-w20")
        b.paste(arm, (mid + s * 19 - 14, FLOOR - arm.height), arm); b.paste(t, (mid - t.width // 2, FLOOR - t.height), t)
    return b
if __name__ == "__main__":
    T = Path(sys.argv[1]); now, bare = (Image.open(T / n).convert("RGB") for n in ("fwd.png", "fwd-bare.png")); new = scene(bare, lady(0), man(H / "tries/man-s3.png")); new.save(T / "new.png")
    F = ImageFont.truetype("arialbd.ttf", 22); Y = (255, 214, 80)
    o = Image.new("RGB", (1500, 2 * 350), (14, 14, 20)); d = ImageDraw.Draw(o)
    for i, (t, im) in enumerate((("5ZL  now", now), ("5ZM  the lady in the turban, the man in burgundy made again", new))): d.text((8, i * 350 + 5), t, font=F, fill=Y); o.paste(im.crop((110, 12, 860, 172)).resize((1500, 320), 0), (0, i * 350 + 32))
    o.save(T / "stills.png")
    o = Image.new("RGB", (4 * 410, 530), (14, 14, 20)); d = ImageDraw.Draw(o)
    for i, (t, im, w) in enumerate((("5ZL  now", now, "lady"), ("5ZM", new, "lady"), ("5ZL  now", now, "man"), ("5ZM", new, "man"))): x = MIDS[w]; d.text((i * 410 + 6, 5), t, font=F, fill=Y); o.paste(im.crop((x - 40, 60, x + 40, 158)).resize((400, 490), 0), (i * 410, 34))
    o.save(T / "stills-close.png")
