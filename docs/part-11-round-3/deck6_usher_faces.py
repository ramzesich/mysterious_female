"""The faces the theatre usher's torch lights (deck 6's N3; the user, 2026-12-02: "Maybe the face of the sitting person
there should be lit up a bit from the light"): the middle of each sitter's skin between 40 and 60 px over the floor, in
the game's own picture of the rows (walk/deck6-noeaters-strip.png, the preview's `find_face`), in world px, for
tools/population.py's FACE_212, FACE_219.
    python docs/part-11-round-3/deck6_usher_faces.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deck6_preview as V  # noqa: E402

strip = V.strip("deck6-noeaters-strip.png")
M0 = 117


def find_face(m):
    xs, ys = [], []
    for y in range(V.FLOOR - 60, V.FLOOR - 38):
        for x in range(int(V.px(m, M0)) - 18, int(V.px(m, M0)) + 18):
            r, g, b = strip.getpixel((x, y))[:3]
            if r > 170 and r > g + 25 and g > b and g > 100:
                xs.append(x)
                ys.append(y)
    return (sum(xs) / len(xs), sum(ys) / len(ys)) if xs else None


for m in (212.29, 218.96):
    fx, fy = find_face(m)
    # (strip px to world: x + 117 m * 48 + 480; the strip's floor row 150 is the world's row 1280)
    print(m, round(fx + M0 * 48 + 480, 1), round(fy - V.FLOOR + 1280, 1))
