"""Row 89's two at the plaques (deck 7, 2026-12-05; docs/people-rules.md B and C): their walk and their eating clip
cleaned and laid into their people folders, the eating hand traced in every frame.

- Cleaned to their standing picture: a pixel within 60 (summed RGB) of `stand.png`'s is `stand.png`'s (the generator
  shifts tones over the whole figure); the walk's first frame is the standing picture itself, the eating clip's first
  the holding pose (`hold-1.png`, cleaned the same way).
- Into `../plaquewoman/walk/0..7.png`, `bite/0..7.png` (and the man's).
- The hand traced as `tries-deck6/eat.py` traces it (the skin not where the standing picture has it, in front of the
  body's middle, its biggest lump's end furthest up and forward), in the game's terms ([px ahead of the canvas's
  middle, px over the lowest row]) for `FISTS` in src/world/people.js; a sheet with the fruit laid on (whole until the
  bite at 3, bitten from 6, where these clips' hands come down) beside the approved railman, into `eat-check.png`.

    python assets/source/people/plaquewoman-raw/build.py
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PEOPLE = HERE.parent
sys.path.insert(0, str(PEOPLE / "tries-deck6"))
from eat import comps, fruit, skin  # noqa: E402

WHO = ("plaquewoman", "plaqueman")
BITE, DOWN = 3, 6


def clean(im, st):
    im, a, b = im.copy(), st.load(), None
    b = im.load()
    for y in range(64):
        for x in range(64):
            p, q = a[x, y], b[x, y]
            if p[3] > 128 and q[3] > 128 and sum(abs(p[k] - q[k]) for k in range(3)) <= 60:
                b[x, y] = p
    return im


def trace(st, fr):
    top = st.getbbox()[1]
    body = [x for y in range(top + 22, top + 40) for x in range(64) if st.getpixel((x, y))[3] > 128]
    mid = (min(body) + max(body)) / 2
    out = []
    for f in fr:
        pts = [(x, y) for y in range(top + 8, top + 36) for x in range(int(mid) + 1, 64)
               if f.getpixel((x, y))[3] > 128 and skin(f.getpixel((x, y)))
               and not (st.getpixel((x, y))[3] > 128 and skin(st.getpixel((x, y))))]
        cs = comps(pts)
        if not cs:
            out.append(None)
            continue
        tip = max(cs[0], key=lambda p: p[0] - p[1])
        near = [p for p in cs[0] if abs(p[0] - tip[0]) <= 3 and abs(p[1] - tip[1]) <= 3]
        out.append([round(sum(p[0] for p in near) / len(near)), round(sum(p[1] for p in near) / len(near))])
    return out


def main():
    rows, fists = [], {}
    for who in WHO:
        raw = PEOPLE / f"{who}-raw"
        st = Image.open(PEOPLE / who / "stand.png").convert("RGBA")
        hold = clean(Image.open(raw / "hold-1.png").convert("RGBA"), st)
        walk = [st] + [clean(Image.open(raw / "walk" / f"{i:02d}.png").convert("RGBA"), st) for i in range(1, 8)]
        bite = [hold] + [clean(Image.open(raw / "bite-a" / f"{i:02d}.png").convert("RGBA"), st) for i in range(1, 8)]
        for name, fr in (("walk", walk), ("bite", bite)):
            d = PEOPLE / who / name
            d.mkdir(exist_ok=True)
            for i, f in enumerate(fr):
                f.save(d / f"{i}.png")
        t = trace(st, bite)
        low = st.getbbox()[3] - 1
        fists[who] = {"canvas": t, "game": [[x - 32, low - y] if x is not None else None for x, y in t]}
        print(who, "low", low, "fists", fists[who]["game"])
        rows.append((who, bite, t))
    json.dump(fists, open(HERE / "fists.json", "w"))
    rail = [Image.open(PEOPLE / f"tries-eat/hold/clip-railman/{i}.png").convert("RGBA") for i in range(8)]
    rf = json.load(open(PEOPLE / "tries-eat/hold/fists.json"))["railman"]
    rows.insert(0, ("railman (approved)", rail, rf))
    c = 68
    im = Image.new("RGBA", (8 * c + 120, len(rows) * c), (70, 74, 90, 255))
    dr = ImageDraw.Draw(im)
    for r, (n, fr, fi) in enumerate(rows):
        dr.text((4, r * c + 4), n, fill=(255, 255, 0))
        bd = 5 if r == 0 else DOWN
        for i, f in enumerate(fr[:8]):
            g = f.copy()
            k = 0 if i < bd else 1
            if fi[i]:
                g.alpha_composite(fruit(k), (fi[i][0] - 5, fi[i][1] - 6))
            im.alpha_composite(g, (120 + i * c, r * c))
    im.resize((im.width * 3, im.height * 3), Image.NEAREST).save(HERE / "eat-check.png")
    print(HERE / "eat-check.png")


if __name__ == "__main__":
    main()
