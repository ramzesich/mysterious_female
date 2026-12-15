"""Every frame he plays, with the slice where it belongs: frames(): {"calm": [...], "bare": [...], "sneeze": [...], "fresh": [...]}, 96 x 96, he alone (the furniture
under him is still/furniture.png). And the slice itself in its flight (SLICE, four turns)."""
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
PALE, SEED, RIM, EDGE = (232, 244, 178, 255), (186, 214, 120, 255), (58, 126, 66, 255), (32, 78, 44, 255)
ROWS = {  # a slice 6 px across: full, three quarters, its edge
    "full": ("..RR..", ".RPPR.", "RPSPPR", "RPPSPR", ".RPPR.", "..RR.."),
    "half": (".RRRR.", "RPSPPR", "RPPSPR", ".RRRR."),
    "edge": ("RRRRRR", "EEEEEE"),
    "tall": (".RR.", "RPPR", "RPSR", "RSPR", "RPPR", ".RR."),
}


def art(n):
    r = ROWS[n]; im = Image.new("RGBA", (len(r[0]), len(r)))
    for y, l in enumerate(r):
        for x, c in enumerate(l):
            if c != ".":
                im.putpixel((x, y), {"R": RIM, "P": PALE, "S": SEED, "E": EDGE}[c])
    return im


# his eye's middle in the sneeze's first frames (his face tips back under the hood), measured on the enlarged frames
EYE = {0: (49, 40), 1: (49, 40), 2: (53, 41), 3: (53, 41), 4: (53, 41), 5: (47, 39), 6: (44, 39), **{i: (43, 39) for i in range(7, 16)}, 16: (43, 42)}
# the slice in his fingers (x, y of its middle), edge towards us
HELD = {9: (59, 47), 10: (58, 46), 11: (58, 44), 12: (56, 42), 13: (54, 41), 14: (51, 40)}


def lay(im, n, at):
    a = art(n); im.alpha_composite(a, (at[0] - a.width // 2, at[1] - a.height // 2))


def clip(n):
    return [Image.open(p).convert("RGBA") for p in sorted((HERE / "clips" / n).glob("*.png"))]


def frames():
    bare = Image.open(HERE / "still/bare.png").convert("RGBA")
    calm, off = [], []
    for f in clip("calm-1")[:16]:
        g = f.copy(); g.paste(bare.crop((45, 36, 53, 44)), (45, 36)); off.append(g)
        h = g.copy(); lay(h, "full", (49, 40)); calm.append(h)
    sneeze = []
    for i, f in enumerate(clip("sneeze-2")):
        if i == 17:
            for x in range(96):
                for y in range(33, 60):
                    c = f.getpixel((x, y))
                    if c[3] and min(c[:3]) > 200 and x >= 62 and y < 56:
                        f.putpixel((x, y), (0, 0, 0, 0))
        for x in range(60, 96):                          # (a light rag left on his knee as he comes forward)
            for y in range(54, 64):
                c = f.getpixel((x, y))
                if 17 <= i <= 20 and c[3] and x >= 65 and y <= 62 and max(c[:3]) - min(c[:3]) < 30:
                    f.putpixel((x, y), (0, 0, 0, 0))
        if i in EYE:
            lay(f, "full", EYE[i])
        sneeze.append(f)
    fresh = []
    for i, f in enumerate(clip("fresh-2")):
        if i in HELD:
            x0, y0 = HELD[i]
            for x in range(x0 - 3, x0 + 3):
                for y in range(y0 - 4, y0 + 4):
                    c = f.getpixel((x, y))
                    if c[3] and (max(c[:3]) - min(c[:3]) < 26) and not (i < 11 and y > y0 + 2):
                        f.putpixel((x, y), (0, 0, 0, 0) if x > 52 else (237, 174, 135, 255))
            top = f.copy(); lay(f, "tall", (x0, y0))
            for x in range(96):                          # (his fingers over it)
                for y in range(96):
                    c = top.getpixel((x, y))
                    if c[3] and c[0] - c[2] > 40 and x > x0 and abs(x - x0) < 4 and abs(y - y0) < 5:
                        f.putpixel((x, y), c)
        elif i in (15, 16, 17, 18):
            hand = f.copy(); lay(f, "full", (49, 40))
            for x in range(50, 60):
                for y in range(34, 46):
                    c = hand.getpixel((x, y))
                    if c[3] and c[0] - c[2] > 40 and c[0] >= c[1] + 20:
                        f.putpixel((x, y), c)
        elif i >= 19:
            hand = f.copy(); lay(f, "full", (49, 40))
            if i == 19:
                for x in range(52, 60):
                    for y in range(34, 46):
                        c = hand.getpixel((x, y))
                        if c[3] and c[0] - c[2] > 40:
                            f.putpixel((x, y), c)
        fresh.append(f)
    return {"calm": calm, "bare": off, "sneeze": sneeze, "fresh": fresh}


if __name__ == "__main__":
    F, furn, k = frames(), Image.open(HERE / "still/furniture.png"), 6
    pick = [("calm", i) for i in (0, 8)] + [("bare", 0)] + [("sneeze", i) for i in (1, 3, 5, 6, 8, 14, 16, 17, 18, 19, 20, 21)] + [("fresh", i) for i in range(8, 23)]
    s = Image.new("RGB", (6 * 54 * k, 5 * 38 * k)); d = ImageDraw.Draw(s)
    for n, (c, i) in enumerate(pick):
        b = Image.new("RGBA", (96, 96), (222, 230, 214, 255)); b.alpha_composite(furn); b.alpha_composite(F[c][i]); at = (n % 6 * 54 * k, n // 6 * 38 * k)
        s.paste(b.crop((24, 28, 78, 66)).resize((54 * k, 38 * k), 0).convert("RGB"), at); d.text((at[0] + 4, at[1] + 2), f"{c} {i}", fill="black")
    s.save(HERE / "now.png")
