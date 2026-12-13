"""The paper plane made again (the user: "those don't look like paper planes at all"; UI of three, generated at its
size: plane/p2.png -> plane-ui.png) put in both cadets' hands in every frame they hold one. The old plane is taken out
inside boxes measured on each frame's map (rows: [x0, x1]); in them only its own pixels (near-black or blue-grey and
white), never the fingers (reddish). UI is held by its tail: its lower-left corner at the front fingertip, one row into
it, then 4 px toward them and 2 down, drawn over the hand (the user). throw/tm2-clean -> throw/tm2-ui; throw/tf2-clean -> throw/tf2-ui; the standing pictures are
frame 0 of each."""
from pathlib import Path
import shutil
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parent
UI = np.array(Image.open(D / "plane-ui.png").convert("RGBA"))
ys, xs = np.nonzero(UI[..., 3] > 0)
UI_LEFT, UI_BOTTOM = int(xs.min()), int(ys.max())
UI_TAILX = int(xs[ys == UI_BOTTOM].min())
SHIFT = (4, 2)                                   # toward them, down
BOXES = {
    ("tm2", 0): {16: (37, 48), 17: (37, 48), 18: (37, 48), 19: (37, 48), 20: (37, 42)},
    ("tm2", 1): {17: (35, 44), 18: (35, 44), 19: (35, 44), 20: (34, 43), 21: (34, 38)},
    ("tm2", 2): {17: (37, 41), 18: (32, 40), 19: (32, 40), 20: (32, 39), 21: (31, 35)},
    ("tm2", 11): {17: (41, 46), 18: (40, 52), 19: (39, 50), 20: (40, 49)},
    ("tf2", 0): {16: (43, 47), 17: (38, 46), 18: (37, 46), 19: (37, 45), 20: (36, 39)},
    ("tf2", 1): {15: (42, 46), 16: (37, 45), 17: (36, 45), 18: (35, 44), 19: (34, 38)},
    ("tf2", 2): {15: (42, 46), 16: (37, 45), 17: (36, 45), 18: (34, 44), 19: (33, 38)},
    ("tf2", 11): {22: (46, 50), 23: (41, 49), 24: (40, 49), 25: (39, 48), 26: (40, 45)},
}
# frame 10: the plane coming out of the pocket (the generator's small one), the hand rising with it
BOXES[("tm2", 10)] = {26: (37, 41), 27: (37, 41), 28: (37, 41), 29: (38, 42), 30: (39, 43), 31: (39, 43), 32: (39, 43),
                      33: (39, 44), 34: (40, 44), 35: (42, 44)}
BOXES[("tf2", 10)] = {32: (33, 35), 33: (33, 35), 34: (33, 36), 35: (33, 36), 36: (33, 36), 37: (33, 36), 38: (33, 36)}
TIPS_IN = {("tm2", 10), ("tf2", 10)}      # (their fingertips are inside the box's rows there, not under it)
BOXES[("tm2", 12)] = BOXES[("tm2", 0)]
BOXES[("tf2", 12)] = BOXES[("tf2", 0)]


def reddish(p, outline=False):
    # skin; with `outline` the fingers' dark brown outline too (27, 11, 5), never the plane's black (3, 3, 3). (The held
    # frames were approved as placed without it, 2026-12-12; frame 10, added after, keeps its hand's outline.)
    if outline:
        return p[3] > 0 and int(p[0]) > int(p[2]) + 15 and int(p[0]) + int(p[1]) + int(p[2]) > 30
    return p[3] > 0 and int(p[0]) > int(p[2]) + 20 and int(p[0]) + int(p[1]) + int(p[2]) > 60


def mend(src, dst, box, tips_in=False):
    a = np.array(Image.open(src).convert("RGBA"))
    bottom = max(box)
    for y, (x0, x1) in box.items():
        for x in range(x0, x1 + 1):
            if a[y, x, 3] and not reddish(a[y, x], tips_in):
                a[y, x] = 0
    # the front fingertip: the frontmost reddish pixel from the plane's bottom row down 4 rows, in front of the box's left
    left = min(x0 for x0, _ in box.values())
    rows = range(min(box) - 2, bottom + 1) if tips_in else range(bottom - 1, bottom + 5)
    if tips_in:
        tips = [(x, y) for y in rows for x in range(left - 6, 64) if reddish(a[y, x]) and int(a[y, x, :3].sum()) > 200]
    else:
        tips = [(x, y) for y in rows for x in range(left, 64) if reddish(a[y, x])]
    fx = max(x for x, _ in tips)
    fy = min(y for x, y in tips if x >= fx - 1)
    # (the user, 2026-12-12: "shift it 4px towards them, 2px down, and make the plane obscure the hand")
    dx, dy = fx - 2 - UI_TAILX - SHIFT[0], fy + 1 - UI_BOTTOM + SHIFT[1]
    for y in range(UI.shape[0]):
        for x in range(UI.shape[1]):
            if not UI[y, x, 3]:
                continue
            X, Y = x + dx, y + dy
            if 0 <= X < 64 and 0 <= Y < 64:
                a[Y, X] = UI[y, x]
    Image.fromarray(a).save(dst)
    return (fx, fy)


for s in ("tm2", "tf2"):
    (D / f"throw/{s}-ui").mkdir(exist_ok=True)
    for i in range(13):
        src, dst = D / f"throw/{s}-clean/{i:02d}.png", D / f"throw/{s}-ui/{i:02d}.png"
        if (s, i) in BOXES:
            print(s, i, mend(src, dst, BOXES[(s, i)], (s, i) in TIPS_IN), end="; ")
        else:
            shutil.copy(src, dst)
    shutil.copy(D / f"throw/{s}-ui/00.png", D / ("cadet-m-ui.png" if s == "tm2" else "cadet-f-ui.png"))
print()
