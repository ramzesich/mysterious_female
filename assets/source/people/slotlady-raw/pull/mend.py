"""Run after cut.py. (1) Out of every frame of the pull, what the generator drew of a lever of its own right of her
fist: past x 73, anything that is not her skin or touching it. (3) The reels' pixels beside her head. (2) Her fist onto the game's knob (crop x 73 to 76,
straight down its column): her level forearm lengthened by repeating its column at x 66, `SHIFT` px, where she holds
the knob, tapering as she lets go."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
HERE = Path(__file__).parent
SHIFT = {("down", 1): 1, ("down", 2): 4, ("down", 3): 3, ("down", 4): 4, ("back", 0): 4, ("back", 1): 4,
         ("back", 2): 2, ("back", 3): 1}
COL, ROWS = 66, (24, 41)
from cut import her_colours
COLS = her_colours()
LOW = {("down", 2), ("down", 3), ("down", 4)} | {("back", j) for j in range(9)}


def skin(a):
    r, g, b, al = (a[:, :, i].astype(int) for i in range(4))
    return (al > 0) & (r > 170) & (g > 100) & (g < 215) & (b < 180) & (r - b > 40)


for clip, n in (("reach", 9), ("down", 5), ("back", 9)):
    for i in range(n):
        q = HERE / clip / f"{i}.png"
        a = np.array(Image.open(q).convert("RGBA"))
        s = skin(a)
        near = ndimage.binary_dilation(s, structure=np.ones((3, 3)))
        drop = (a[:, :, 3] > 0) & ~near
        drop[:, :73] = False
        a[drop] = 0
        # (3) the reels' white and light greens the cut took in beside her head (her head never passes x 63; her
        # hair's highlight is the same white, so only past it), rows 16 to 30.
        r, g, b = (a[:, :, j].astype(int) for j in range(3))
        reel = (a[:, :, 3] > 0) & (((r > 230) & (g > 230) & (b > 220)) | ((g > 200) & (r < 190)))
        reel[:22] = False; reel[29:] = False; reel[:, :64] = False
        # (and past x 63 in the reels' rows, anything not of her own colours: a symbol's yellow, its teal)
        al = a[:, :, 3] > 0
        for y in range(18, 31):
            for x in range(64, 80):
                if al[y, x] and np.abs(COLS - a[y, x, :3].astype(int)).sum(axis=1).min() > 30:
                    reel[y, x] = True
        # (in the frames with her arm down, nothing of hers is past x 63 at head height but her opening hand: there
        # only true skin (bluer than the reels' yellow) and the outline touching it are kept)
        if (clip, i) in LOW:
            r, g, b = (a[:, :, j].astype(int) for j in range(3))
            true = (a[:, :, 3] > 0) & (r > 170) & (g > 100) & (g < 215) & (b > 105) & (r - b > 40)
            rim = ndimage.binary_dilation(true, structure=np.ones((3, 3))) & (r + g + b < 260)
            box = np.zeros_like(true); box[18:30, 64:] = True
            reel |= box & (a[:, :, 3] > 0) & ~true & ~rim
        a[reel] = 0
        k = SHIFT.get((clip, i), 0)
        if k:
            y0, y1 = ROWS
            band = a[y0:y1].copy()
            out = band.copy()
            out[:, COL + 1 + k:] = band[:, COL + 1:band.shape[1] - k]
            for j in range(1, k + 1):
                out[:, COL + j] = band[:, COL]
            a[y0:y1] = out
        Image.fromarray(a).save(q)
        print(clip, i, "lever px out", int(drop.sum()), "reels px out", int(reel.sum()), "forearm +", k)

# (4) Her fist on the knob, drawn by pixels (the user, 2026-12-06: "Fix the wobbly hand on these frames", 9 to 12 as
# played; then, of the copied hand: two finger spikes, a broken outline, holes in the arm; "Let me see it"): in down 2,
# down 3, down 4, back 0 (the knob 10, 12, 12, 12 px down) one closed fist round the knob, the knob's red showing under
# the knuckles; in back 1 (letting go, the knob 6 px down and springing up) the same hand opened flat. The forearm from
# where her sleeve ends (x 62) to the hand, one even band: an outline, three skin rows (light, mid, shade), an outline.
O, H, MID, S = (0x2E, 0x22, 0x2F), (0xFC, 0xBB, 0xA2), (0xFA, 0xAE, 0x97), (0xD8, 0x78, 0x59)
FIST = [".OOOO.",                        # (wider than her wrist: knuckles lit, the fingers' lines shaded)
        "OHHHHO",
        "OMHMHO",
        "OMMMMO",
        "OSMSMO",
        ".OOOO."]
OPEN = [".OOOOO.",
        "OHHHHHO",
        "OMMMMO.",
        ".OOOO.."]
COLOUR = {"O": O, "H": H, "M": MID, "S": S}
# (clip, frame): (the hand, its top row); the hand's left column is x 71
HANDS = {("down", 2): (FIST, 27), ("down", 3): (FIST, 29), ("down", 4): (FIST, 29), ("back", 0): (FIST, 29),
         ("back", 1): (OPEN, 29)}
X_ARM, X_HAND = 62, 71
ELBOW = 34                  # (the same in all five: her arm holds still while the knob does)


def skin_rows(a, x):
    r, g, b = (a[:, x, j].astype(int) for j in range(3))
    return [y for y in range(26, 42) if a[y, x, 3] and r[y] > 170 and b[y] > 80 and r[y] - b[y] > 40]


for (clip, i), (hand, top) in HANDS.items():
    q = HERE / clip / f"{i}.png"
    a = np.array(Image.open(q).convert("RGBA"))
    elbow = ELBOW
    # (the old forearm and hand out: from x 65 every row; by her shoulder, x 62 to 64, only from the band's top down,
    # so her sleeve's edge stays)
    a[24:44, X_ARM + 3:] = 0
    a[elbow - 2:44, X_ARM:X_ARM + 3] = 0
    mid = top + (len(hand) - 1) // 2 + (1 if hand is FIST else 0)
    put = lambda x, y, c: a.__setitem__((y, x), c + (255,))
    band = {}
    for x in range(X_ARM, X_HAND + 1):
        band[x] = round(elbow + (mid - elbow) * (x - X_ARM) / (X_HAND - X_ARM))
    for x, c in band.items():                       # the outlines first, then the skin over them (no gaps on a step)
        put(x, c - 2, O); put(x, c + 2, O)
    for x, c in band.items():                       # (the wrist, the last 2 px, a row thinner)
        if x >= X_HAND - 2:
            put(x, c - 1, H); put(x, c, S); put(x, c + 1, O)
        else:
            put(x, c - 1, H); put(x, c, MID); put(x, c + 1, S)
    for j, row in enumerate(hand):
        for k, ch in enumerate(row):
            if ch == ".":
                continue
            x, y = X_HAND + k, top + j
            if k == 0 and ch == "O" and abs(y - band[X_HAND]) <= 1:
                continue                            # (the forearm runs into the hand there: no outline across it)
            put(x, y, COLOUR[ch])
    Image.fromarray(a).save(q)
    print("hand", clip, i, "elbow row", elbow, "hand rows", top, top + len(hand) - 1)

# (5) A lone outline pixel under her elbow in down 4 and back 0 (x 61, row 38; the user, 2026-12-06: "Remove this black
# pixel on two frames").
for clip, i in (("down", 4), ("back", 0)):
    q = HERE / clip / f"{i}.png"
    a = np.array(Image.open(q).convert("RGBA"))
    a[38, 61] = 0
    Image.fromarray(a).save(q)
    print("pixel out", clip, i)
