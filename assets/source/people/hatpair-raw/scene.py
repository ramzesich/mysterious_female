"""The couple's whole round on one clock, from the cut clips in three layers: he from row BODY down (breathing, calm-1, all the time), all over him in the clip under way (his head, the
hat, her arms over it), and she. steps(): [(her frame, his head's frame, her chair's px, ms)], a frame as (clip, number). picture(): one moment, 144 x 104, transparent."""
import json
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image
import cut as C
HERE = Path(__file__).resolve().parent
SPLIT = 74                      # (px from here on are his side of the table)
BREATH = 190                    # (ms a frame of his breathing: 16 of them, 3 s a breath)


@lru_cache(None)
def cell(clip, f):
    return C.cut(HERE / f"gen/{clip}/{f:02d}.png", still=False)


SKIN = (222, 170, 132)


def clean(a, n):
    """What the generator left on her: her hands dark (reaching up, coming down, on her knee), red px on her chair's leg as she sits, specks along her shins."""
    a = a.copy()
    clip, f = n
    rows, cols = np.mgrid[0:C.H, 0:C.W]
    on = a[..., 3] > 0
    r, g, b = [a[..., i].astype(int) for i in range(3)]
    inner = C.nd.binary_erosion(on, C.EIGHT)
    if clip == "give-1" and f in (1, 2, 3):
        hand = ((cols > 57) | (rows > 56)) & (cols > 51) & (cols < 73) & (rows > 46) & (rows < 72) & on & (r < 135) & (r - b < 70) & ~((r > 120) & (g < 60))
        a[hand & inner, :3] = SKIN
    sits = clip == "slip-3" or (clip == "down-8" and f > 2) or clip.startswith("laugh")
    if sits:
        dark = on & (r + g + b < 230)
        core = C.nd.convolve(dark.astype(int), np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]])) >= 3
        box = (cols > 56) & (cols < 75) & (rows > 52) & (rows < 76)
        a[dark & core & box, :3] = SKIN
        a[(rows > 77) & (rows < 88) & (r > 130) & (g < 80) & (b < 90) & (cols < 66)] = 0
    pale = on & (g > r + 6) & (g > b + 4) & (r + g + b > 400) & (rows < C.BODY)     # (the ground's green in the hat's white)
    a[pale, :3] = (203, 199, 192)
    a[on & (g > r + 6) & (g > b + 4) & (r + g + b > 400) & (rows >= C.BODY) & (cols < SPLIT)] = 0      # (and on her dress's edge)
    for _ in range(3):
        on = a[..., 3] > 0
        few = C.nd.convolve(on.astype(int), C.EIGHT.astype(int)) < 5
        a[on & few & (rows > 70) & (rows < 89) & (cols < SPLIT)] = 0
    return a


SHIRT, SHADE, LINE = (33, 192, 165), (8, 157, 135), (13, 39, 32)


def one_hand(a):
    """His far hand, or his bare belly, a patch of skin under the near one, taken away (the user, 2026-12-15: "remove what seems to be his far hand under his belly"): his shirt comes down to his shorts there;
    and the skin-coloured specks on the shirt under his elbow."""
    dark = lambda y, x: a[y, x, 3] and a[y, x, :3].astype(int).sum() < 330
    under = next(y for y in range(65, 70) if dark(y, 79) and (dark(y, 78) or dark(y, 80)))      # (the near hand's lower outline)
    for k, y in enumerate(range(under + 1, 71)):
        edge = 79 if y < 69 else 78                 # (the belly's front, down to the shorts' top at 77)
        a[y, SPLIT:edge] = 0
        a[y, edge] = (*LINE, 255)
        for x in range(edge + 1, 84):
            r, g, b = [int(v) for v in a[y, x, :3]]
            if not (a[y, x, 3] and g > r + 40 and g + b > 150):
                a[y, x] = (*(SHADE if k == 0 else SHIRT), 255)
    for y in range(under + 3, 73):
        for x in range(89, 95):
            r, g, b = [int(v) for v in a[y, x, :3]]
            if a[y, x, 3] and r > 100:
                a[y, x, :3] = (17, 112, 104)
    return a


@lru_cache(None)
def breath(i):
    a, _ = cell("calm-1", i % 16)
    d = np.abs(a[..., :3].astype(int) - C.HIM[..., :3]).sum(-1)
    a = a.copy()
    same = (C.HIM[..., 3] > 0) & (d < 70)
    a[same] = C.HIM[same]
    a[:, :SPLIT] = 0
    a[:C.BODY] = 0
    a[78:] = C.HIM[78:]       # (shins and shoes still)
    return one_hand(a)


@lru_cache(None)
def top(n):
    """All over his body on his side, in a clip's frame: his head, the hat, her hands."""
    if n == "still":
        a = C.HIM.copy()
    else:
        a = clean(cell(*n)[0], n)
        d = np.abs(a[..., :3].astype(int) - C.HIM[..., :3]).sum(-1)
        same = (C.HIM[..., 3] > 0) & (a[..., 3] > 0) & (d < 110)
        a[same] = C.HIM[same]
        if n[0] == "give-1" and n[1] < 20:      # (his hair is the table's yellow at its edge: the cut's pinholes there)
            hole = (C.HIM[..., 3] > 0) & (a[..., 3] == 0)
            a[hole] = C.HIM[hole]
    a[C.BODY:] = 0
    a[:, :SPLIT] = 0
    return a


@lru_cache(None)
def hers(n):
    if n == "still":
        a = np.zeros((C.H, C.W, 4), np.uint8)
        a[C.FLOOR - 72:C.FLOOR + 8] = np.array(Image.open(HERE / "still/her-3-sat.png").convert("RGBA"))
        return a
    a = clean(cell(*n)[0], n)
    a[:, SPLIT:] = 0
    return a


def picture(her, head, i):
    im = Image.new("RGBA", (C.W, C.H))
    for a in (breath(i), top(head), hers(her)):
        im.alpha_composite(Image.fromarray(a))
    return im


def chair(n):
    return 0 if n == "still" else json.load(open(HERE / f"clips/{n[0]}/chair.json"))[n[1]]


def steps():
    out = []

    def add(her, head, ms):
        out.append((her, head, SLIDE[her] if her in SLIDE else chair(her), ms))

    G, D, S = (lambda f: ("give-1", f)), (lambda f: ("down-8", f)), (lambda f: ("slip-3", f))
    L = lambda f: ("laugh-4", f)
    SLIDE = {S(f): -6 for f in range(25)}
    add("still", "still", 4500)
    # 1: the hat off, up, across, on
    for f in range(1, 33):
        add(G(f), G(f), 80 if f < 10 else 95 if f < 16 else 135 if f < 22 else 90 if f < 28 else 105)
    # 2: down again, and the laugh
    on = lambda f: D(f) if f < 3 else D(10)      # (the hat on him, none of her hands in it)
    for f in range(1, 6):
        add(D(f), on(f), 95)
    # (the laugh, laugh-4: her near hand at her mouth, the far one on her knee. In down-8 the far hand was over her near cheek: the user, "either a wrong hand, or at the
    # wrong side of her mouth")
    for f in [3, 4, 5, 6]:
        add(L(f), D(10), 90)
    for f in [*range(7, 21), *range(7, 21), *range(7, 15)]:
        add(L(f), D(10), 115)
    # 3: his head comes up; she freezes; he sleeps on
    look = [L(14), L(14), L(5), L(4), L(3)] + [S(14)] * 40
    for k, f in enumerate(range(1, 17)):
        add(look[k], S(f), 420 if f == 8 else 120)
    add(S(14), S(16), 1500)
    # 4: up, and the hat back: the way there, backwards
    for f in range(5, -1, -1):
        add(D(f), on(f), 100)
    for f in [32, 31, 30, 29, 28, 26, 24, 22, 21, 20, 19, 18, 17, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1]:
        add(G(f), G(f), 125 if 16 <= f <= 28 else 95 if f > 9 else 85)
    add("still", "still", 2500)
    return out


if __name__ == "__main__":
    s = steps()
    print(len(s), "steps", sum(x[3] for x in s) / 1000, "s")
