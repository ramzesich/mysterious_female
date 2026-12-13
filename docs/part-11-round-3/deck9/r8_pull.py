"""Item 8 (P), the couple's hit as the user gave it (2026-12-13: "they are just pulled in, like spun with them a few rounds,
dazzled, and then left on the ground sitting, dazzled"), composed from the game's own frames over the bare corridor at 37 m:
the couple waltz forward (their 16 frames, 0.5 m/s at 10 a second); she runs aft into them head on; caught, she goes round
them spinning (the jogger's spin, 9a, five frames a turn), in front of them on the near half of the round and behind them
on the far half, carried along with them; a round and a half puts her on their trailing side, where she is let go, sits
(the spin's own sit) and stays dazed (her dazed sit with the butterflies) as they waltz on: r8-pull.gif, r8-pull-strip.png.

    python docs/part-11-round-3/deck9/r8_pull.py"""
import json
import math
import sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
bare = Image.open(OUT / "r8-bare.png").convert("RGBA")
vx, vy = json.loads((OUT / "r8-bare.json").read_text())
FLOOR = floor_y(9) - vy
couple = [Image.open(ROOT / f"assets/source/people/waltz/waltz/{i}.png").convert("RGBA") for i in range(16)]
gags, gm = Image.open(ROOT / "assets/sprites/gags.png").convert("RGBA"), json.loads((ROOT / "assets/sprites/gags.json").read_text())
her, hm = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA"), json.loads((ROOT / "assets/sprites/her.json").read_text())


def cell(sheet, size, cols, n):
    return sheet.crop(((n % cols) * size, (n // cols) * size, (n % cols + 1) * size, (n // cols + 1) * size))


def lowest(im):
    return int(np.nonzero(np.array(im)[..., 3] > 0)[0].max())


G, GC = gm["cell"], gags.width // gm["cell"]
spin = [cell(gags, G, GC, n) for n in gm["anims"]["jog-spin1"]]   # facing aft (east), as she runs
run = [cell(her, 84, hm["cols"], n) for n in hm["anims"]["run"]]
dazed = [cell(her, 84, hm["cols"], n) for n in hm["anims"]["dazed-sit"]]
x0, x1 = gm["jog"]["spin"]
L = len(spin)

PXM = X(1) - X(0)
FPS = 10                                     # the couple's own pace, the GIF's 100 ms
cv = -0.5 * PXM / FPS                        # the couple, forward (left) at 0.5 m/s
hv = 140 / FPS                               # she runs aft (right), into them head on
R = 24                                       # her middle's distance from theirs on the round
ROUNDS = 1.5                                 # from their leading side to their trailing side
cx = X(38.0) - vx
hx = cx - 150
# Round them the way they turn (clockwise seen from above: west, behind them, east, in front of them), one round to a
# turn of theirs (16 frames), she facing their middle all the while: her spin's frame by her place on the round
# (west facing east 6, behind them facing us 2, east facing west 3, in front her back to us 4, then 5).
BY_ANGLE = [6, 2, 3, 4, 5]


def put(im, pic, x, y):
    im.alpha_composite(pic, (round(x), round(y)))


def couple_at(im, x, k):
    pic = couple[int(k) % 16]
    put(im, pic, x - 48, FLOOR - lowest(pic) + 1)


frames, ck, state, k0 = [], 0.0, "run", 0
N = round(ROUNDS * 16)
OUTSPIN = [4, 5, 6] + list(range(7, L - 1))        # let go: she spins out on her own at the spin's pace and sits
for f in range(200):
    im = bare.copy()
    if state == "run":
        couple_at(im, cx, ck)
        put(im, run[f % 8], hx - 42, FLOOR + 1 - 83)
        hx += hv
        if hx >= cx - R:
            state, k0 = "round", f
    elif state == "round":
        j = f - k0
        a = 2 * math.pi * j / 16                    # 0 west, then behind them (north), east, in front (south)
        sx, behind = cx - R * math.cos(a), math.sin(a) > 0.2
        pic = spin[BY_ANGLE[int(round(j / 16 * 5)) % 5]]
        if behind:
            put(im, pic, sx - x0, FLOOR + 1 - gm["floor"])
        couple_at(im, cx, ck)
        if not behind:
            put(im, pic, sx - x0, FLOOR + 1 - gm["floor"])
        if j == N:
            state, k0, hx = "out", f, sx
    elif state == "out":
        j = f - k0
        couple_at(im, cx, ck)
        if j < len(OUTSPIN):
            i = OUTSPIN[j]
            put(im, spin[i], hx - x0, FLOOR + (5 if i >= L - 3 else 1) - gm["floor"])
        else:
            d = dazed[1 + (j - len(OUTSPIN)) // 2 % 5]   # the loop without its first frame (the pose before it), as the game
            put(im, d, hx + (x1 - x0) - 42, FLOOR + 3 - 84)
            if j - len(OUTSPIN) >= 17:                  # 9a's 1.7 s, then her checkpoint
                frames.append(im)
                break
    cx += cv
    ck += 1
    frames.append(im)

lo = int(X(38.0) - vx) - 200
crop = [f.crop((lo, FLOOR - 110, lo + 300, FLOOR + 14)) for f in frames]
big = [c.resize((c.width * 3, c.height * 3), Image.NEAREST).convert("P", palette=Image.ADAPTIVE) for c in crop]
big[0].save(OUT / "r8-pull.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
pick = list(range(10, 10 + 4 * 9, 3))
strip = Image.new("RGBA", (len(pick) * 150, 124))
for n, f in enumerate(pick):
    strip.alpha_composite(crop[f].crop((40, 0, 190, 124)), (n * 150, 0))
strip.resize((strip.width * 2, strip.height * 2), Image.NEAREST).save(OUT / "r8-pull-strip.png")
print(len(frames), "frames")
