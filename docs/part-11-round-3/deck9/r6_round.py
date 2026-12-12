"""Item 6's golfer: his whole round composed over the game's own picture of the midship stairs' lobby (deck 9, the
deck-plan man and she hidden), from the raw clips as they are now (PO; putt4 without its turned frames 2-5, trans1,
walk3 mended, pick1, juggle1), the ball by rule (3 px) and the cup (cup/cup4.png, cropped): r6-round.gif (2x) and stills
r6-round-<n>.png. His feet 1 px lower than the deck-plan man's (the user: "Move him 1px down on all of his views").

    python docs/part-11-round-3/deck9/r6_round.py"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402
import numpy as np  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
G = ROOT / "assets/source/people/golfer-raw"
S = "window.__ship"
D9 = floor_y(9)
CX = 105.5
FPS = 10

import json  # noqa: E402
CACHE = OUT / "r6-bare.png"
if not CACHE.exists():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(108.5)}, y: {D9}, route: 'inside'}})")
        b.wait(1.0)
        b.eval(f"(() => {{ const s = {S}; s.player.setAlpha(0); s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(CX)}, {D9 - 72}); }})()")
        b.advance(0.5, draw=False)
        with_man = walk.snap(b)
        b.eval(f"(() => {{ const s = {S}; const L = s.children.list.concat(s.worldLayer ? s.worldLayer.list : []); for (const o of L) if (o.texture?.key === 'people' && o.frame?.name == 1263) o.setVisible(false); }})()")
        b.advance(0.1, draw=False)
        bare = walk.snap(b)
        view = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    finally:
        b.close()
    dif = np.abs(np.array(with_man, int) - np.array(bare, int)).sum(2) > 30
    man_low = int(np.where(dif)[0].max())
    bare.save(CACHE)
    (OUT / "r6-bare.json").write_text(json.dumps([view, man_low]))
bare = Image.open(CACHE).convert("RGB")
view, man_low = json.loads((OUT / "r6-bare.json").read_text())
print("deck-plan man's lowest row", man_low, "floor", D9 - view[1])
FEET = man_low + 1          # his lowest row (the user's 1 px down)
vx = lambda m: X(m) - view[0]


def frames(name, idx=None):
    d = G / "raw" / name
    fs = sorted(d.glob("*.png")) if d.is_dir() else [G / "raw" / f"{name}.png"]
    ims = [Image.open(f).convert("RGBA") for f in fs]
    return [ims[i] for i in idx] if idx else ims


stand = Image.open(G / "pad/east.png").convert("RGBA")
putt = frames("putt4-clean", [0, 1, 1, 6, 7, 8, 9, 10, 11, 12])
trans = frames("trans1")
walkc = frames("walk3-mend")[:8]
pick = frames("pick1")
cup = Image.open(G / "cup/cup4.png").convert("RGBA")
cup = cup.crop(cup.getbbox())
BODY = 50                    # his middle's column on the 96 px canvas (all his clips are registered alike)
LOW = 77                     # his feet's row on the canvas


def head_front(im):
    a = np.array(im)[:, :, 3]
    return int(np.where(a[72:78].max(0) > 128)[0].max())


BALLIM = Image.open(G / "ball.png").convert("RGBA")
WHITE, GREY = (236, 236, 236, 255), (170, 170, 180, 255)
ball_x0 = None
GOLF, CUP = 103.4, 105.8
cup_x = int(vx(CUP)) - 1      # the cup's mouth (its left edge) at 105.8 m
# The cup in two layers: its mouth (rim and inside, the columns before the blue band) under the ball, its body (from the
# band on) over it, so the ball rolls into the opening and is gone behind the cup's wall.
_ca = np.array(cup)
BAND = int(np.where((_ca[:, :, 2].astype(int) > _ca[:, :, 0].astype(int) + 60) & (_ca[:, :, 3] > 0))[1].min())
CUP_MOUTH, CUP_BODY = cup.copy(), cup.copy()
_m, _b = np.array(CUP_MOUTH), np.array(CUP_BODY)
_m[:, BAND:] = 0
_b[:, :BAND] = 0
CUP_MOUTH, CUP_BODY = Image.fromarray(_m), Image.fromarray(_b)
cup_y = FEET - cup.height + 2      # 1 px lower than standing on the floor line (the user, 2026-12-12)


def compose(fig, m, flip=False, ball=None, show_cup=True):
    c = bare.convert("RGBA").copy()
    if show_cup:
        c.alpha_composite(CUP_MOUTH, (cup_x, cup_y))
    if ball is not None:
        c.alpha_composite(BALLIM, (int(round(ball[0])), int(ball[1])))
    if show_cup:
        c.alpha_composite(CUP_BODY, (cup_x, cup_y))
    im = fig.transpose(Image.FLIP_LEFT_RIGHT) if flip else fig
    body = 95 - BODY if flip else BODY
    c.alpha_composite(im, (int(round(vx(m))) - body, FEET - LOW))
    return c


seq = []
add = lambda im, n=1: seq.extend([im] * n)
x0 = head_front(stand) - BODY + int(round(vx(GOLF))) + 2
ball_rest = (x0, FEET - BALLIM.height + 1)
add(compose(stand, GOLF, ball=ball_rest), 8)
roll_T = 1.3
D = cup_x + BAND + 1 - x0   # until its left edge is past the band: wholly inside
t_roll = None
for i, f in enumerate(putt[1:] + [stand] * 16):
    k = i + 1
    if k >= 3 and t_roll is None:
        t_roll = 0
    if t_roll is None:
        ball = ball_rest
    else:
        t = min(1, t_roll / roll_T)
        ball = (x0 + D * (t - 0.3 * t * t) / 0.7, FEET - BALLIM.height + 1)   # slowing, still rolling at the rim
        t_roll += 1 / FPS
    add(compose(f, GOLF, ball=ball if (t_roll is None or t_roll < roll_T + 0.05) else None))
for f in trans[1:]:
    add(compose(f, GOLF))
# walk aft to the cup: stop where the pick's reach is at the cup's mouth
pa = np.array(pick[6])
skin = (pa[:, :, 0] > 200) & (pa[:, :, 1] > 140) & (pa[:, :, 2] < 170) & (pa[:, :, 3] > 128)
sy, sx = np.where(skin)
reach = sx[sy == sy.max()].max() - BODY
stop = (cup_x + 3 - reach + view[0] - 480) / 48
m, step = GOLF, 3 / 48
i = 0
while m < stop:
    add(compose(walkc[i % 8], m)); m = min(stop, m + step); i += 1
for k, f in enumerate(pick):
    add(compose(f, m))
m2 = m
i = 0
while m2 > GOLF:
    add(compose(walkc[i % 8], m2, flip=True)); m2 = max(GOLF, m2 - step); i += 1
for k, f in enumerate(trans[::-1]):
    add(compose(f, GOLF, ball=ball_rest if k >= 2 else None))
add(compose(stand, GOLF, ball=ball_rest), 6)

L, R = int(vx(102.2)), int(vx(110))
crop = (L, FEET - 110, R, FEET + 12)
big = [s.crop(crop).resize(((R - L) * 2, 244), Image.NEAREST).convert("RGB") for s in seq]
big[0].save(OUT / "r6-round.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
for n, k in enumerate((0, 10, 14, len(seq) // 2)):
    big[k].save(OUT / f"r6-round-{n + 1}.png")
print(len(seq), "frames;", "stop at", round(m, 2), "m")
