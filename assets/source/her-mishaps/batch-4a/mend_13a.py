"""Gag 13a's end mended (the user, 2026-12-10: "Let's fix the door squash gag. Let's try to just fix the final frames of what
we have today"; "The only issue I have with the squash frames is her face. Proportions, size, etc. look fine to me"):
`door-squash/` and `door-slide/` to `door-squash-own/` and `door-slide-own/`, which tools/build_gags.py reads. Her own face,
exactly her front view's (`assets/source/her/rotations/south.png`; the user chose it over the same face with her eyes squeezed
shut, both played in the game, and asked for her sit 2 px lower: "Let's take this one and shift it two px down").

1. Her face: the flattened picture's head (crown to chin, without the blouse) is drawn over by the face's head, set by the
   crown's top row and its middle column 4 rows down (measured in every frame: the head is upright through the slide, and
   the same size as hers); its last three rows only the chin's middle 9 columns, her shoulders and their epaulettes beside it
   kept. The bodies stay as drawn.
3. The slide sinks 2 px lower than drawn (`SINK`, by frame): its first frame stays her flattened picture's place exactly, the
   squash's last, and from her landing (frame 3) she sits 2 px lower.
2. The squash's closing frames, 9 to 11: the generator drew her again each frame in the very place and pose of the last
   (12, her flattened picture exactly) in other shades, so she flickered as the door swung shut, and gave the leaf shades
   and specks of its own. She is frame 12's own pixels (with the face) under the leaf; the leaf, the jamb and the casing are
   the frame's own pixels left of the leaf's free edge (a straight column in each frame, `EDGE`), the generator's dark taken
   out (it went to the door's grey along the jamb), mended as the door's own swing is (`mend_door.mend`), and what lies in
   the doorway apart from them taken out. Frames 0 to 8 are kept exactly.

    python mend_13a.py        (from this folder; then tools/build_gags.py)
"""
from pathlib import Path
from PIL import Image
from mend_door import mend, WALL

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SQUASH, SLIDE = HERE / "door-squash", HERE / "door-slide"
EDGE = {9: 74, 10: 67, 11: 56}      # the leaf's free edge, the last column of it, in each closing frame
DOORWAY = (26, 54)                  # the doorway's columns (the world's dark behind it: 28 px at the door's middle, 40)
DARK = 160                          # r + g + b under this is the doorway's dark (the door's darkest, its outline, is 313)
# Each face: its picture, its crown's row, its chin's row, its head's middle column.
FACES = {"own": (ROOT / "assets/source/her/rotations/south.png", 2, 17, 31)}
SINK = [0, 1, 1, 2, 2, 2, 2, 2, 2]  # the slide's frames, px lower than drawn



def blouse(c):
    return c[2] > c[0] + 10 and sum(c) > 400       # her blouse's light blues: not her head


def hair(c):
    return c[3] and sum(c[:3]) < 330 and not blouse(c[:3])


def crown(im, left=0):
    """The head's top row (the first with 4 hair px right of `left`) and its middle 4 rows down."""
    px = im.load()
    for y in range(im.height):
        xs = [x for x in range(left, im.width) if hair(px[x, y])]
        if len(xs) >= 4:
            lo, hi = min(xs) - 6, max(xs) + 7
            xs = [x for x in range(max(left, lo), min(im.width, hi)) if hair(px[x, y + 4])]
            return y, round((min(xs) + max(xs)) / 2)


def face(im, name, left=0):
    path, top, chin, mid = FACES[name]
    src = Image.open(path).convert("RGBA")
    y0, m0 = crown(im, left)
    im = im.copy()
    px, sp = im.load(), src.load()
    for y in range(top, chin + 1):
        # (Its last rows only at the chin: either side are her shoulders, and their epaulettes, kept as drawn.)
        w = 10 if y < chin - 2 else 4
        for x in range(mid - w, mid + w + 1):
            c = sp[x, y]
            if c[3] and not blouse(c[:3]):
                px[x + m0 - mid, y + y0 - top] = c
    return im


def strays(im, top=52):
    """The pixels in the doorway that are not joined to the leaf, the jamb or the casing (flood from them)."""
    w, h = im.size
    px = im.load()
    seen, stack = set(), []
    for y in range(h):
        for x in range(w):
            inside = DOORWAY[0] <= x < DOORWAY[1] and y >= top
            if px[x, y][3] and not inside:
                stack.append((x, y))
    while stack:
        p = stack.pop()
        if p in seen:
            continue
        seen.add(p)
        x, y = p
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= q[0] < w and 0 <= q[1] < h and q not in seen and px[q][3]:
                stack.append(q)
    return [(x, y) for y in range(h) for x in range(w) if px[x, y][3] and (x, y) not in seen]


def leaf(im, edge, cols):
    door = Image.new("RGBA", im.size)
    door.paste(im.crop((0, 0, edge + 1, im.height)), (0, 0))
    dp = door.load()
    for y in range(door.height):
        for x in range(door.width):
            if dp[x, y][3] and sum(dp[x, y][:3]) < DARK:
                dp[x, y] = (0, 0, 0, 0)
    door = mend(door, cols)
    dp = door.load()
    for x, y in strays(door):
        dp[x, y] = (0, 0, 0, 0)
    return door


def main():
    shut = Image.open(HERE / "door-burst" / "0.png").convert("RGBA")
    cols = sorted(set(p[:3] for p in shut.getdata() if p[3])) + [WALL]
    s = shut.load()
    for name in FACES:
        out = HERE / f"door-squash-{name}"
        out.mkdir(exist_ok=True)
        last = face(Image.open(SQUASH / "12.png").convert("RGBA"), name, left=57)
        l = last.load()
        her = Image.new("RGBA", last.size)
        hp = her.load()
        for y in range(last.height):
            for x in range(last.width):
                if l[x, y][3] and l[x, y] != s[x, y]:
                    hp[x, y] = l[x, y]
        for i in range(13):
            im = Image.open(SQUASH / f"{i}.png").convert("RGBA")
            if i in EDGE:
                im = her.copy()
                im.alpha_composite(leaf(Image.open(SQUASH / f"{i}.png").convert("RGBA"), EDGE[i], cols))
            elif i == 12:
                im = last
            im.save(out / f"{i}.png")
        out = HERE / f"door-slide-{name}"
        out.mkdir(exist_ok=True)
        for i in range(9):
            im = face(Image.open(SLIDE / f"{i}.png").convert("RGBA"), name)
            low = Image.new("RGBA", im.size)
            low.paste(im, (0, SINK[i]))
            low.save(out / f"{i}.png")
        print("wrote", name)


if __name__ == "__main__":
    main()
