"""The two in their place over the game's own picture of the room without them (a preview): place.py <folder with fwd.png, fwd-bare.png, 208 to 228 m, the floor at row 150>."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[3] / "tools"), str(H)]
from build_atrium import washed
from cut import lady, man
sys.path.append(str(H.parent / "cucina-raw")); from rough import piece                                     # (La Cucina's)
FLOOR, MIDS = 150, dict(lady=662, man=240)                      # (the strip's floor, the tables' middles in it)
def scene(bare, L, M, k=0.12):
    b = bare.convert("RGB").copy()
    for im, mid in ((L, MIDS["lady"]), (M, MIDS["man"])):                # (swapped, the user, 2026-12-19: each in the other's chair, mirrored)
        p = washed(im.transpose(Image.FLIP_LEFT_RIGHT), k); b.paste(p, (mid - 40, FLOOR - 80), p)
        t = piece("seas-table-dinner-lt"); b.paste(t, (mid - t.width // 2, FLOOR - t.height), t)
    return b
if __name__ == "__main__":
    T = Path(sys.argv[1]); now, bare = (Image.open(T / n).convert("RGB") for n in ("fwd.png", "fwd-bare.png")); new = scene(bare, lady(0), man(H / "tries/man-s3.png")); new.save(T / "new.png")
    F = ImageFont.truetype("arialbd.ttf", 22); Y = (255, 214, 80)
    o = Image.new("RGB", (1500, 2 * 350), (14, 14, 20)); d = ImageDraw.Draw(o)
    for i, (t, im) in enumerate((("5ZN  now", now), ("5ZO  swapped: the man in white made again, the lady in the plumed hat", new))): d.text((8, i * 350 + 5), t, font=F, fill=Y); o.paste(im.crop((90, 12, 840, 172)).resize((1500, 320), 0), (0, i * 350 + 32))
    o.save(T / "stills.png")
    o = Image.new("RGB", (4 * 410, 530), (14, 14, 20)); d = ImageDraw.Draw(o)
    for i, (t, im, w) in enumerate((("5ZN  now, 213 m", now, "man"), ("5ZO  213 m", new, "man"), ("5ZN  now, 221.8 m", now, "lady"), ("5ZO  221.8 m", new, "lady"))): x = MIDS[w]; d.text((i * 410 + 6, 5), t, font=F, fill=Y); o.paste(im.crop((x - 40, 60, x + 40, 158)).resize((400, 490), 0), (i * 410, 34))
    o.save(T / "stills-close.png")
