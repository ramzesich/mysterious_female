"""Deck 8's two new people into their people folders (the user, 2026-12-10: KL the steward polishing the handrail, KO the
gent filming the atrium; their clips approved): the PixMiniMax frames of polisher-raw/clips/ and filmer-raw/clips/ (frame 0
of each job is its input, the pinned end its last) laid out as tools/build_people.py reads them; and the steward's eating
hand traced in each `bite` frame (skin that his kneeling pose does not have there, its lump's end up and forward) into
`FISTS` terms (px ahead of the canvas middle, over the lowest row), with a check picture of the fruit laid there.

    python polisher-raw/setup.py      (from assets/source/people)
"""
import json, math, shutil, colorsys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
PEOPLE = HERE.parent
# clip: (raw folder, the raw frames used)
POLISHER = {"polish": ("polish", range(0, 8)), "shuffle": ("shuffle", range(1, 9)), "start": ("start", range(1, 9)),
            "bite": ("bite", range(0, 8))}
FILMER = {"film": ("film", range(0, 8)), "step-r": ("step-r", range(1, 9)), "step-l": ("step-l", range(1, 9)),
          "look-r": ("look-r", range(1, 13)), "look-l": ("look-l", range(1, 13))}


def lay(who, raw, stand, clips):
    dst = PEOPLE / who
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir()
    shutil.copy(PEOPLE / raw / stand, dst / "stand.png")
    for clip, (src, picks) in clips.items():
        (dst / clip).mkdir()
        for i, k in enumerate(picks):
            shutil.copy(PEOPLE / raw / "clips" / src / f"{k:02d}.png", dst / clip / f"{i}.png")


def skin(c):
    h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in c[:3]))
    return (h < 0.11 or h > 0.97) and 0.18 < s < 0.8 and v > 0.3


def comps(pts):
    pts, out = set(pts), []
    while pts:
        st, c = [pts.pop()], []
        while st:
            p = st.pop(); c.append(p)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    q = (p[0] + dx, p[1] + dy)
                    if q in pts:
                        pts.remove(q); st.append(q)
        out.append(c)
    return sorted(out, key=len, reverse=True)


# (Set by hand on the skin map, the trace off the hand: at 4 it took his hair, the hand at his mouth; at 6 the wrist, the
# palm raised over it.)
BY_HAND = {4: (38, 25), 6: (42, 27)}


def fists():
    kneel = Image.open(HERE / "kneel.png").convert("RGBA")
    out = []
    for i in range(8):
        f = Image.open(PEOPLE / "polisher" / "bite" / f"{i}.png").convert("RGBA")
        top = f.getbbox()[1]
        pts = [(x, y) for y in range(top + 4, top + 40) for x in range(f.width)
               if f.getpixel((x, y))[3] > 128 and skin(f.getpixel((x, y))) and not (kneel.getpixel((x, y))[3] > 128 and skin(kneel.getpixel((x, y))))]
        c = comps(pts)[0]
        tip = max(c, key=lambda p: p[0] - p[1])
        near = [p for p in c if math.hypot(p[0] - tip[0], p[1] - tip[1]) <= 3]
        cx, cy = round(sum(p[0] for p in near) / len(near)), round(sum(p[1] for p in near) / len(near))
        cx, cy = BY_HAND.get(i, (cx, cy))
        low = f.getbbox()[3] - 1
        out.append(((cx, cy), [cx - f.width // 2, low + 1 - cy]))
    return out


if __name__ == "__main__":
    lay("polisher", "polisher-raw", "kneel.png", POLISHER)
    lay("filmer", "filmer-raw", "tablet.png", FILMER)
    res = fists()
    print("FISTS polisher:", json.dumps([g for _, g in res]).replace(" ", ""))
    print("canvas:", [m for m, _ in res])
    json.dump([g for _, g in res], open(HERE / "fists-game.json", "w"))
    # The check: the fruit (10 px) at each traced middle, enlarged.
    import sys
    sys.path.insert(0, str(PEOPLE / "tries-eat"))
    import fists as F
    row = Image.new("RGBA", (8 * 66, 66), (225, 215, 196, 255))
    for i, ((cx, cy), _) in enumerate(res):
        f = Image.open(PEOPLE / "polisher" / "bite" / f"{i}.png").convert("RGBA")
        f.alpha_composite(F.BITES[0 if i < 3 else 1 if i < 6 else 2], (cx - 5, cy - 5))
        row.alpha_composite(f, (i * 66, 1))
    row.resize((row.width * 4, row.height * 4), Image.NEAREST).save(HERE / "fists-check.png")
