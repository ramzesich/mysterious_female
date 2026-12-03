"""The new pair's eating hand, frame by frame (2026-12-03), traced as the approved eaters' were
(assets/source/people/tries-eat/trace2.py): the skin not where the standing picture has it, its biggest lump, the hand
that lump's end furthest up and forward. In the game's terms (`FISTS` in src/world/people.js: the fruit's middle, px
ahead of the figure's middle and over its feet) as the approved ones were laid: 4 px back from the traced point and
2 px up, the frame set as tools/build_people.py sets it (its canvas centred, its lowest row on the floor).
Checked on the built sheet: each frame with the fruit laid where the game lays it, over the hand (`FRUIT_OVER`).

    python fists.py        (from this folder, after tools/build_people.py)
Prints FISTS; writes fists.json and fists-check.png (6x).
"""
import json
import math
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
import colorsys  # noqa: E402

# (tries-eat/trace.py's skin test and lumps, and its fists.py's fruit pictures: those files run on import.)


def hand(n, c):
    h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in c[:3]))
    return (h < 0.11 or h > 0.97) and 0.18 < s < 0.8 and v > 0.3


def comps(pts):
    pts = set(pts)
    out = []
    while pts:
        st, c = [pts.pop()], []
        while st:
            q = st.pop()
            c.append(q)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    r = (q[0] + dx, q[1] + dy)
                    if r in pts:
                        pts.remove(r)
                        st.append(r)
        out.append(c)
    return sorted(out, key=len, reverse=True)


PAL = {'K': '#2e222f', 'o': '#fb6b1d', 'O': '#ea4f36', 'h': '#fdcbb0', 'l': '#239063', 'L': '#165a4c', 'y': '#fbb954'}
ROWS = ['....K.KK..', '...KlKllK.', '..KollLK..', '.KoooooOK.', 'KoohhooOOK', 'KohoooooOK', 'KOoOoooOOK', '.KOOOOOOK.', '..KOOOOK..', '...KKKK...']
BIT1 = ['..........', '..........', '..KKK.....', '.KoooK....', 'KoohhyK...', 'KohooyyKK.', 'KOoOoooyOK', '.KOOOOOOK.', '..KOOOOK..', '...KKKK...']
BIT2 = ['..........'] * 5 + ['KyyyyyyyyK', 'KOoOoooOOK', '.KOOOOOOK.', '..KOOOOK..', '...KKKK...']


def _pic(rows):
    im = Image.new('RGBA', (10, 10))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.':
                im.putpixel((x, y), tuple(int(PAL[ch][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return im


BITES = [_pic(ROWS), _pic(BIT1), _pic(BIT2)]

PEOPLE = HERE.parent
meta = json.loads((ROOT / "assets" / "sprites" / "people.json").read_text(encoding="utf-8"))
sheet = Image.open(ROOT / "assets" / "sprites" / "people.png").convert("RGBA")
C, COLS = meta["cell"], meta["cols"]


def low(im):
    return im.getbbox()[3] - 1


res, rows = {}, []
for who in ("atriumwoman", "railman"):
    st = Image.open(PEOPLE / who / "stand.png").convert("RGBA")
    fr = [Image.open(PEOPLE / who / "bite" / f"{i}.png").convert("RGBA") for i in range(8)]
    top, out = st.getbbox()[1], []
    for f in fr:
        pts = [(x, y) for y in range(top + 6, top + 44) for x in range(f.width)
               if f.getpixel((x, y))[3] > 128 and hand(who, f.getpixel((x, y)))
               and not (st.getpixel((x, y))[3] > 128 and hand(who, st.getpixel((x, y))))]
        c = comps(pts)[0]
        tip = max(c, key=lambda p: p[0] - p[1])
        near = [p for p in c if math.hypot(p[0] - tip[0], p[1] - tip[1]) <= 3]
        hx, hy = round(sum(p[0] for p in near) / len(near)), round(sum(p[1] for p in near) / len(near))
        out.append([hx - (f.width // 2) - 4, low(f) + 3 - hy])
    res[who] = out
    print(f"    {who}: {json.dumps(out).replace(' ', '').replace('],[', '], [')},")
    # The check: the built frames, the fruit where the game lays it (whole, then bitten at 3 and 5 as BITE_AT says).
    cells = []
    for i, n in enumerate(meta["people"][who]["anims"]["bite"]):
        cell = sheet.crop(((n % COLS) * C, (n // COLS) * C, (n % COLS) * C + C, (n // COLS) * C + C))
        fx, fy = out[i]
        pic = BITES[0 if i < 3 else 1 if i < 5 else 2]
        cell.alpha_composite(pic, (C // 2 + fx - 5, C - fy - 5))
        cells.append(cell)
    rows.append(cells)
json.dump(res, open(HERE / "fists.json", "w"))
chk = Image.new("RGBA", (8 * C, 2 * C), (146, 182, 214, 255))
for r, cells in enumerate(rows):
    for i, cell in enumerate(cells):
        chk.alpha_composite(cell, (i * C, r * C))
chk = chk.crop((0, 0, chk.width, chk.height))
chk.resize((chk.width * 6, chk.height * 6), Image.NEAREST).save(HERE / "fists-check.png")
