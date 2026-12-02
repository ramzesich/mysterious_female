"""Where the tangerine rides on the Viking's axe, frame by frame (2026-12-02): the blade's cutting edge in each frame
of the clips that carry it, measured as the approved preview placed it (docs/part-11-round-3/deck6/r81_preview.py:
the forward-most piece of light grey px; forward is the left in his `-w` clips), as the fruit's middle in px from his
sprite's foot (its origin: the cell's bottom middle), the frame set on the floor as tools/build_people.py sets it.

    python blades.py        (from this folder, after export.py)
Into assets/sprites/viking-blades.json: {clip: [[dx, dy] per frame]}.
"""
import json
from pathlib import Path
from PIL import Image

SRC = Path("../viking")
OUT = Path("../../../sprites/viking-blades.json")
CELL = 80
CLIPS = ["catch-a", "catch-b", "catch-wa", "catch-wb", "chop", "chop-w", "lift", "lift-w", "lower", "lower-w"]


def blade(im, west):
    px = im.load()
    grey = set()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a > 200 and max(r, g, b) - min(r, g, b) < 26 and 110 < (r + g + b) / 3 < 235:
                grey.add((x, y))
    seen, best = set(), None
    for p in grey:
        if p in seen:
            continue
        st, comp = [p], []
        seen.add(p)
        while st:
            q = st.pop()
            comp.append(q)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (q[0] + dx, q[1] + dy)
                    if n in grey and n not in seen:
                        seen.add(n)
                        st.append(n)
        if len(comp) >= 6:
            mx = min(c[0] for c in comp) if west else max(c[0] for c in comp)
            if best is None or (mx < best[0] if west else mx > best[0]):
                best = (mx, comp)
    mx, comp = best
    ys = [c[1] for c in comp if abs(c[0] - mx) <= 1]
    return mx, sum(ys) // len(ys)


out = {}
for clip in CLIPS:
    west = clip.endswith("-w") or clip.startswith("catch-w")
    rows = []
    for f in sorted((SRC / clip).glob("*.png"), key=lambda p: int(p.stem)):
        im = Image.open(f).convert("RGBA")
        bx, by = blade(im, west)
        low = im.getbbox()[3] - 1
        cx = bx if west else bx + 1                 # the fruit's middle: on the edge, cut halfway (as the preview)
        rows.append([cx - (im.width // 2), by - low - 1])
    out[clip] = rows
OUT.write_text(json.dumps(out), encoding="utf-8")
print({k: v[-1] for k, v in out.items()})
