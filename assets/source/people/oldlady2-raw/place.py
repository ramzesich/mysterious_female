"""Her pictures on the lounger cut free of the generator's own copy of it and laid on the game's lounger (`sunlounger-long-w20`, as deck 12's two), in
the game's picture of the spot, with Bumbusik aft of her.   python place.py <out.png> <letter>=<try> ..."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont
from scipy import ndimage
H = Path(__file__).resolve().parent
R = H.parents[3]
P = R / "docs/part-11-round-3/deck11/cocktail"
from rough import bed, LX, W, HT  # noqa: E402
D = json.load(open(R / "assets/ship/ship.json", encoding="utf8"))["frames"]["sunlounger-long-w20"]["frame"]
game_bed = Image.open(R / "assets/ship/ship.png").convert("RGBA").crop((D["x"], D["y"], D["x"] + D["w"], D["y"] + D["h"]))


def cut(im):
    """Her alone: what is solid and is not the lounger's greys under the backrest's line; the largest piece, its holes filled."""
    a = np.array(im.convert("RGBA")).astype(int)
    b = np.zeros_like(a); b[HT - bed.height:, LX:LX + bed.width] = np.array(bed)
    solid = a[..., 3] > 200
    same = (b[..., 3] > 0) & (np.abs(a[..., :3] - b[..., :3]).sum(-1) < 90)
    r, g, bl = a[..., 0], a[..., 1], a[..., 2]
    grey = (g >= r - 4) & (b[..., 3] > 0)               # (the lounger's pale greens and greys, where it stands)
    m = solid & ~same & ~grey
    lab, n = ndimage.label(m, np.ones((3, 3)))
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    m = lab == 1 + int(np.argmax(sizes))
    inside = ndimage.binary_fill_holes(m)
    m |= inside & solid
    a[..., 3] = np.where(m, 255, 0)
    return Image.fromarray(a.astype("uint8"))


if __name__ == "__main__":
    F = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 22)
    bare, her = (Image.open(P / f"block-{k}.png").convert("RGB") for k in ("bare", "her"))
    bx = ImageChops.difference(bare, her).convert("L").point(lambda v: 255 if v > 24 else 0)
    keep = Image.new("L", bx.size, 0); keep.paste(bx.crop((215, 100, 265, 168)), (215, 100))
    me = her.convert("RGBA"); me.putalpha(keep)
    out, X, G, k = [], 160, 164, 4
    for spec in sys.argv[2:]:
        n, t = spec.split("=")
        c = cut(Image.open(H / "tries" / f"{t}.png")); c.save(H / "tries" / f"{t}-cut.png")
        im = bare.convert("RGBA")
        for b, x in (("bag", X - 56), ("duffel", X + 56)):
            q = Image.open(R / f"assets/ship/horn/lady-{b}.png").convert("RGBA"); im.alpha_composite(q, (x - q.width // 2, G - q.height))
        at = (X - W // 2, G - HT)
        im.alpha_composite(game_bed, (at[0] + LX, G - game_bed.height)); im.alpha_composite(c, at)
        im.alpha_composite(me, (15, 0))
        p = im.convert("RGB").crop((X - 76, G - 78, X + 124, G + 12)).resize((200 * k, 90 * k), 0)
        ImageDraw.Draw(p).text((10, 6), n, font=F, fill=(20, 20, 40))
        out.append(p)
    s = Image.new("RGB", (out[0].width, sum(p.height + 6 for p in out)), (20, 20, 28)); y = 0
    for p in out: s.paste(p, (0, y)); y += p.height + 6
    s.save(H / "tries" / sys.argv[1])
