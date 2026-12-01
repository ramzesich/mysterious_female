"""Deck 6's eaters (docs/people-rules.md B and C): the eating hand traced in every frame of each new clip (the skin that is
not where the standing picture has it, its biggest lump, the lump's end furthest up and forward, as
tries-eat/trace2.py), the tangerine laid over it (bitten at 3, the bitten picture from 5 on, three rounds), checked on a
sheet beside an approved eater (railman) frame by frame. Run from this folder: python eat.py
Into fists.json and C:/Users/ramze/AppData/Local/Temp/d6people/eat-check.png."""
import colorsys
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PEOPLE = HERE.parent
EAT = {  # who: their standing picture
    "studio": PEOPLE / "studio/stand.png", "modelguest": PEOPLE / "modelguest/stand.png",
    "gallery_a": PEOPLE / "gallery_a/stand.png", "gallery_b": PEOPLE / "gallery_b/stand.png",
    "gallery_e": PEOPLE / "gallery_e/stand.png",
    "walkher": HERE / "chars/walkher/Idle/rotations/east.png", "walkhim": HERE / "chars/walkhim/Idle/rotations/east.png",
}
PAL = {"K": "#2e222f", "o": "#fb6b1d", "O": "#ea4f36", "h": "#fdcbb0", "l": "#239063", "L": "#165a4c", "y": "#fbb954"}
FRUIT = {
    0: ['....K.KK..', '...KlKllK.', '..KollLK..', '.KoooooOK.', 'KoohhooOOK', 'KohoooooOK', 'KOoOoooOOK', '.KOOOOOOK.', '..KOOOOK..', '...KKKK...'],
    1: ['..........', '..........', '..KKK.....', '.KoooK....', 'KoohhyK...', 'KohooyyKK.', 'KOoOoooyOK', '.KOOOOOOK.', '..KOOOOK..', '...KKKK...'],
    2: ['..........', '..........', '..........', '..........', '..........', 'KyyyyyyyyK', 'KOoOoooOOK', '.KOOOOOOK.', '..KOOOOK..', '...KKKK...'],
}


def fruit(k):
    im = Image.new("RGBA", (10, 10))
    for y, row in enumerate(FRUIT[k]):
        for x, c in enumerate(row):
            if c != ".":
                h = PAL[c]
                im.putpixel((x, y), (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255))
    return im


def skin(c):
    h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in c[:3]))
    return (h < 0.11 or h > 0.97) and 0.18 < s < 0.8 and v > 0.3


def comps(pts):
    pts = set(pts)
    out = []
    while pts:
        st = [pts.pop()]
        c = []
        while st:
            p = st.pop()
            c.append(p)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    q = (p[0] + dx, p[1] + dy)
                    if q in pts:
                        pts.remove(q)
                        st.append(q)
        out.append(c)
    return sorted(out, key=len, reverse=True)


def frames(n):
    d = HERE / "clips-clean" / f"bite-{n}"
    return [Image.open(d / f"{i}.png").convert("RGBA") for i in range(9)]


def trace(n):
    st = Image.open(EAT[n]).convert("RGBA")
    top = st.getbbox()[1]
    # (Only in front of the body's middle, from under the chin's line to the waist: a leg, a hip or a face moved
    # by the clip is not the hand; the middle from the standing picture's rows under the head.)
    body = [x for y in range(top + 22, top + 40) for x in range(64) if st.getpixel((x, y))[3] > 128]
    mid = (min(body) + max(body)) / 2
    out = []
    for f in frames(n):
        pts = [(x, y) for y in range(top + 8, top + 36) for x in range(int(mid) + 1, 64)
               if f.getpixel((x, y))[3] > 128 and skin(f.getpixel((x, y)))
               and not (st.getpixel((x, y))[3] > 128 and skin(st.getpixel((x, y))))]
        cs = comps(pts)
        if not cs:
            out.append(None)
            continue
        tip = max(cs[0], key=lambda p: p[0] - p[1])
        near = [p for p in cs[0] if math.hypot(p[0] - tip[0], p[1] - tip[1]) <= 3]
        out.append([round(sum(p[0] for p in near) / len(near)), round(sum(p[1] for p in near) / len(near))])
    return out


def with_fruit(f, at, k):
    f = f.copy()
    if at and k is not None:
        f.alpha_composite(fruit(k), (at[0] - 5, at[1] - 6))
    return f


def bite_state(i, rnd):
    """Which picture the fruit shows at frame i of round rnd (0..2): whole until the first bite, bitten at 5."""
    if rnd == 0:
        return 0 if i < 5 else 1
    if rnd == 1:
        return 1 if i < 5 else 2
    return 2 if i < 5 else None


def main():
    res = {n: trace(n) for n in EAT}
    for n, v in res.items():
        print(n, v)
    json.dump(res, open(HERE / "fists.json", "w"))
    rows = [("railman (approved)", [Image.open(PEOPLE / f"tries-eat/hold/clip-railman/{i}.png").convert("RGBA") for i in range(8)],
             json.load(open(PEOPLE / "tries-eat/hold/fists.json"))["railman"])]
    rows += [(n, frames(n)[:8], res[n]) for n in EAT]
    c = 68
    im = Image.new("RGBA", (8 * c + 120, len(rows) * c), (70, 74, 90, 255))
    d = ImageDraw.Draw(im)
    for r, (n, fr, fi) in enumerate(rows):
        d.text((4, r * c + 4), n, fill=(255, 255, 0))
        for i, f in enumerate(fr):
            im.alpha_composite(with_fruit(f, fi[i], bite_state(i, 0)), (120 + i * c, r * c))
    im.resize((im.width * 2, im.height * 2), Image.NEAREST).save("C:/Users/ramze/AppData/Local/Temp/d6people/eat-check.png")


if __name__ == "__main__":
    main()
