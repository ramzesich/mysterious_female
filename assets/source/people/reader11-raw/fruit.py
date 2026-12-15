"""The game's own tangerine (src/textures.js FRUIT) in her hands, for her clips with it: starts/catch.png (her stretch, it over her palms) and
starts/hold.png (sat pushed back, it in her hands: gen/tan-1.png, its own ball taken out)."""
from pathlib import Path
import numpy as np
from PIL import Image
from cut import cut, specks
from sets import CHAIR, GREEN, H, W, furniture
HERE = Path(__file__).resolve().parent
P = {"K": "2e222f", "o": "fb6b1d", "O": "ea4f36", "h": "fdcbb0", "l": "239063", "L": "165a4c"}
ROWS = ["....K.KK..", "...KlKllK.", "..KollLK..", ".KoooooOK.", "KoohhooOOK", "KohoooooOK", "KOoOoooOOK", ".KOOOOOOK.", "..KOOOOK..", "...KKKK..."]


def tangerine():
    im = Image.new("RGBA", (10, 10))
    for y, r in enumerate(ROWS):
        for x, c in enumerate(r):
            if c != ".":
                im.putpixel((x, y), (*bytes.fromhex(P[c]), 255))
    return im


def orange(a):
    r, g, b = [a[..., i].astype(int) for i in range(3)]
    return (a[..., 3] > 0) & (r > 150) & (r > b + 110) & (r > g + 40)


def flat(her, dx):
    im = Image.new("RGBA", (W, H), GREEN)
    furniture(im, CHAIR + dx)
    im.alpha_composite(her)
    return im


if __name__ == "__main__":
    her = np.array(cut(HERE / "gen/tan-1.png")[0])
    her[orange(her)] = 0
    for y in range(50, 62):                                  # (what was left of its own ball: above her palm)
        for x in range(60, 70):
            if her[y, x, 3] and y < 60:
                her[y, x] = 0
    # (her own head, from her reading, over the generator's dark face; and the colours of her reading picture)
    z = np.array(Image.open(HERE / "clips/tab-3/00.png").convert("RGBA"))
    pal = np.unique(z[z[..., 3] > 0][:, :3], axis=0).astype(int)
    for y in range(H):
        for x in range(W):
            if her[y, x, 3] and not (63 <= y <= 69 and x >= 74):
                c = her[y, x, :3].astype(int)
                her[y, x, :3] = pal[((pal - c) ** 2).sum(1).argmin()]
    her[36:54, 40:62] = 0
    her = Image.fromarray(her)
    her.alpha_composite(Image.fromarray(z).crop((56, 38, 73, 53)), (44, 39))
    her.save(HERE / "still/hold-empty.png")
    im = Image.new("RGBA", (W, H))
    im.alpha_composite(tangerine(), (59, 51))
    im.alpha_composite(her)
    im.save(HERE / "still/hold.png")
    flat(im, -17).convert("RGB").save(HERE / "starts/hold.png")
    flat(her, -17).convert("RGB").save(HERE / "starts/empty.png")
    up = Image.new("RGBA", (W, H))
    up.alpha_composite(tangerine(), (36, 19))
    up.alpha_composite(Image.open(HERE / "clips/tab-3/29.png").convert("RGBA"))
    flat(up, -17).convert("RGB").save(HERE / "starts/catch.png")
