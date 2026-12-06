"""The hammock's clips cut out of their green (2026-12-06): every px that is not the green, less what the game draws
itself (the walkway's railing in front, the hull's outer wall forward of x 30, the ceiling strap), less loose specks
(pieces under 24 px). The canvas is in the frames (it sags under her): while a clip plays the world's empty hammock is
hidden. Held frames the generator left at a clip's ends are left out, and each clip's pinned ends are the pictures
themselves, so the hand-over is exact: `in` starts on her standing frame over the empty hammock and ends on DG (the
user's touched picture), `out` starts on DG and ends on her standing frame.
raw/<clip>-a/ -> cut/<clip>/<i>.png (160 x 96, the crop of start.py), and `rail.png`, the mask of what is in front.

    python assets/source/things/hammock/clips/cut.py"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
GREEN = (0, 200, 0)
EDGE = 30
STRAP_C = (74, 84, 98)             # the strap's colour (h_cy.py); its columns are found in the set
# (frames kept, in order; "S" her standing picture over the empty hammock, "E" the end picture, DG)
# (`out` leaves out its frame 13, her standing 2 px lower than the game draws her: from 12, still rising, to her own.)
KEEP = {"in": ["S"] + list(range(3, 16)) + ["E"], "out": ["E"] + list(range(1, 13)) + ["S"]}
# (The reading sway, `raw/sway-a/`, is not used: the user, "We don't need the reading animation, no other place have it".)
SHOE = (46, 34, 47)                # her shoes' colour in her standing frame: the generator drew them maroon in a few frames


def greenish(p):
    r, g, b = p[:3]
    return g > r + 50 and g > b + 50          # (also the green the generator blended into edges; the canvas's pale stripes come a little green, kept)


def cut(img, set_):
    img = img.convert("RGB")
    w, h = img.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ip, op, sp = img.load(), out.load(), set_.load()
    for y in range(h):
        for x in range(w):
            p = ip[x, y]
            if x < EDGE or greenish(p):
                continue
            # what the set already has there that is not the hammock (the railing, the strap, the floor): the game's
            if rail(x, y):
                continue
            op[x, y] = p + (255,)
    # her shoes: the generator's maroon under the railing's top (rows 70 down: only her shins and shoes are there)
    for y in range(70, h):
        for x in range(w):
            r, g, b, al = op[x, y]
            if al and r < 150 and r > b + 20 and r > g + 20:
                op[x, y] = SHOE + (255,)
    # loose specks
    seen = set()
    for y in range(h):
        for x in range(w):
            if (x, y) in seen or not op[x, y][3]:
                continue
            comp, todo = [], [(x, y)]
            while todo:
                q = todo.pop()
                if q in seen or not (0 <= q[0] < w and 0 <= q[1] < h) or not op[q][3]:
                    continue
                seen.add(q); comp.append(q)
                todo += [(q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)]
            if len(comp) < 24:
                for q in comp:
                    op[q] = (0, 0, 0, 0)
    return out


def main():
    global rail
    set_ = Image.open(HERE / "set.png").convert("RGB")
    # what the game draws in front: in the set, the non-green, non-hammock px under the hammock's rows = the railing
    # and floor (rows 60 down) and the outer wall; the strap by its columns over the canvas
    sp = set_.load()
    w, h = set_.size
    strap = [x for x in range(w) if sp[x, 5] == STRAP_C]
    railm = Image.new("L", (w, h), 0)
    for y in range(h):
        for x in range(w):
            c = sp[x, y]
            if x < EDGE or (c != GREEN and sum(c) > 690):          # the railing's and the floor's whites
                railm.putpixel((x, y), 255)
            if min(strap) - 3 <= x <= max(strap) + 3 and y < 28:   # the strap (and the generator's copy of it)
                railm.putpixel((x, y), 255)
    railm.save(HERE / "rail.png")
    rp = railm.load()
    rail = lambda x, y: rp[x, y] > 0  # noqa: E731
    pics = {"S": Image.open(HERE / "stand.png"), "E": Image.open(HERE / "end.png")}
    for clip, keep in KEEP.items():
        d = HERE / "cut" / clip
        d.mkdir(parents=True, exist_ok=True)
        for old in d.glob("*.png"):
            old.unlink()
        for k, i in enumerate(keep):
            src = pics[i] if isinstance(i, str) else Image.open(HERE / "raw" / f"{clip}-a" / f"{i}.png")
            cut(src, set_).save(d / f"{k}.png")
        print(clip, len(keep))


if __name__ == "__main__":
    main()
