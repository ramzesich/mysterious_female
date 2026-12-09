"""Her conga step, made of the two parts that were each right (the user, 2026-12-09: "Her steps look awful. Regenerate from
scratch ... carefully, learning from mistakes"): from the waist up her approved lean (`lean-1.png`: her hands forward and
down on the tail's shoulders), from the waist down her character's own walk (skeleton-v3, the engine's `walk` move,
`../conga-walk/`), whose legs alternate as no generated clip of hers did (each kicked or strode with the near leg only).
Each walk frame is set with its feet on row 83 and its skirt's back edge on the lean's; the lean rides the walk's bob (its
skirt top's row against the walk's mean). Below the seam the walk's skirt and legs; above it, and her hands in front of
the skirt, the lean. Writes `walk/0..7.png` on her 84 px canvas."""
import sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[3] / "tools"))
from palettize import palettize, hex_rgb

def navy(c):
    return c[3] and c[2] > c[0] + 15 and c[2] < 130 and c[0] < 90

def skirt(img):
    W, H = img.size
    rows = {}
    for y in range(H):
        xs = [x for x in range(W) if navy(img.getpixel((x, y)))]
        if xs:
            rows[y] = (min(xs), max(xs))
    return rows

lean = Image.open(HERE / "lean-1.png").convert("RGBA")
L = skirt(lean)
# (The lean's skirt as a block: rows where it is 7 px wide or more.)
lt = min(y for y, (a, b) in L.items() if b - a >= 6)
lback = L[lt + 5][0]
SEAM = lt + 4                                  # (rows above from the lean, the rest from the walk)
LFRONT = max(b for y, (a, b) in L.items() if y >= lt)
REMAP = {"3e3546": "45293f", "966c6c": "f68181"}         # (her sheet's own swaps, tools/build_sprites.py)
REMAP = {hex_rgb(a): hex_rgb(b) for a, b in REMAP.items()}
walks = [palettize(Image.open(HERE.parent / "conga-walk" / f"{i}.png").convert("RGBA"), REMAP) for i in range(8)]
tops = []
for w in walks:
    S = skirt(w)
    tops.append(min(y for y, (a, b) in S.items() if b - a >= 6))
mean = sum(tops) / len(tops)
(HERE / "walk").mkdir(exist_ok=True)
for i, w in enumerate(walks):
    S = skirt(w)
    wt = tops[i]
    feet = w.getbbox()[3] - 1
    dy = 83 - feet
    dx = lback - S[wt + 5][0]
    bob = round(wt - mean)
    out = Image.new("RGBA", (84, 84))
    # Below the seam: the walk's skirt and legs.
    for y in range(w.height):
        ty = y + dy
        if ty < SEAM + bob or ty > 83:
            continue
        for x in range(w.width):
            c = w.getpixel((x, y))
            tx = x + dx
            if c[3] and 0 <= tx < 84:
                out.putpixel((tx, ty), c)
    # Above the seam: the lean, riding the bob; and its hands and forearms in front of its skirt.
    for y in range(84):
        ty = y + bob
        if not 0 <= ty < 84:
            continue
        for x in range(84):
            c = lean.getpixel((x, y))
            if not c[3]:
                continue
            if y < SEAM or (x > LFRONT and y < 76 and not navy(c)):
                out.putpixel((x, ty), c)
    out.save(HERE / "walk" / f"{i}.png")
print("seam", SEAM, "lean skirt top", lt, "back", lback, "front", LFRONT, "walk tops", tops)
