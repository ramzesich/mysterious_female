"""The cleaner's mop clip set on deck 5's midship stairs (plan-the-rest §7l, 2; the user, 2026-12-18: "The mop placement
should match the stairs"): her own `mop` frames with the mop's head lifted onto the step ahead of hers (9 px up, the hall's
steps 11 px along), its sweep kept to that step (its middle 56 to 62 px across the 96 px frame), the handle redrawn from her
gloves to it, row by row (a brown core between two dark px); what was the mop's in rows 51 and under is told by its colours
(the head's beiges only it has, the handle's browns and the shades joined to them), the old handle's leftover outline taken
out with every piece not joined to her. Free: no generation. Writes ../cleaner/mop-stairs/0..7.png.

    python assets/source/people/cleaner-raw/mop_stairs.py
"""
from pathlib import Path
from PIL import Image
import sys
HERE = Path(__file__).resolve().parent
SRC = str(HERE.parent / "cleaner" / "mop") + "/"
OUT = str(HERE.parent / "cleaner" / "mop-stairs") + "/"
ONLY = {'96714d', '341f0c', '7e6d5d', 'bfb3a2', 'd5caba', '958574', 'e2dacb', 'ada08e', 'a88157', '5b4e40'}
BROWN = {'7b5524', '4f3517', '774b3e', '67420c', '49373c', '2a1813'}
SHADE = {'504333', '6c5b4b', '3b382c', '222826', '0d1212', '5a6b64', '191e1e'}
LIFT, STEP_MID, CUT = 9, 48 + 11, 51
hexc = lambda p: '%02x%02x%02x' % p[:3]
for i in range(8):
    im = Image.open(SRC + f"{i}.png").convert("RGBA")
    px = {(x, y): hexc(im.getpixel((x, y))) for y in range(CUT, 77) for x in range(96) if im.getpixel((x, y))[3]}
    mop = {p for p, c in px.items() if c in ONLY and p[0] >= 50}
    grow = list(mop)
    while grow:                                     # browns and shades join through what is joined
        x, y = grow.pop()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                q = (x + dx, y + dy)
                if q in mop or q not in px: continue
                c = px[q]
                if c in BROWN or (c in SHADE and q[0] >= 53):
                    mop.add(q); grow.append(q)
    # the dark outline round it: a dark px 4-next to the mop, right of her boots' toe
    dark = {q for q, c in px.items() if q not in mop and sum(int(c[k:k + 2], 16) for k in (0, 2, 4)) < 60 and q[0] >= 53
            and any((q[0] + a, q[1] + b) in mop for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    mop |= dark
    rows = {}
    for (x, y) in mop: rows.setdefault(y, []).append(x)
    top = 76
    while top > CUT and len(rows.get(top - 1, [])) >= 5: top -= 1
    head = {(x, y) for (x, y) in mop if y >= top}
    hx = [x for x, _ in head]; c = (min(hx) + max(hx)) / 2
    sx = round(56 + (min(max(c, 53), 75) - 53) * 6 / 22 - c)
    # the handle: from its last px left above the cut (rows CUT-3..CUT-1, x >= 50) to the head's top
    above = [x for y in range(CUT - 3, CUT) for x in range(50, 96) if im.getpixel((x, y))[3] and hexc(im.getpixel((x, y))) in BROWN | ONLY]
    x0 = sum(above) / len(above) if above else min(hx) + sx
    att = sorted(rows.get(top - 1, []) or rows.get(top, [c])); x1 = (att[0] + att[-1]) / 2 + sx
    y0, y1 = CUT, top - LIFT
    new = im.copy()
    for p in mop: new.putpixel(p, (0, 0, 0, 0))
    # (what is left of the old handle's outline: every piece not joined to her goes)
    seen, parts = set(), []
    for y in range(96):
        for x in range(96):
            if (x, y) in seen or not new.getpixel((x, y))[3]: continue
            part, todo = [], [(x, y)]; seen.add((x, y))
            while todo:
                a, b = todo.pop(); part.append((a, b))
                for da in (-1, 0, 1):
                    for db in (-1, 0, 1):
                        q = (a + da, b + db)
                        if 0 <= q[0] < 96 and 0 <= q[1] < 96 and q not in seen and new.getpixel(q)[3]: seen.add(q); todo.append(q)
            parts.append(part)
    parts.sort(key=len)
    for part in parts[:-1]:
        for p in part: new.putpixel(p, (0, 0, 0, 0))
    layer = Image.new("RGBA", im.size)
    for (x, y) in head: layer.putpixel((x + sx, y - LIFT), im.getpixel((x, y)))
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, y1 - y0); x = round(x0 + (x1 - x0) * t)
        for dx, col in ((-1, (5, 1, 1, 255)), (0, (123, 85, 36, 255)), (1, (5, 1, 1, 255))):
            if layer.getpixel((x + dx, y))[3] == 0: layer.putpixel((x + dx, y), col)
    layer.alpha_composite(new)
    layer.save(OUT + f"{i}.png")
    print(i, "head x", min(hx), max(hx), "rows", top, "shift", sx, "handle", (round(x0, 1), y0), "->", (x1, y1), "mop px", len(mop))
