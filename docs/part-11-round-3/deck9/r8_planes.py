"""Item 8 (P), SA: the cadets in their doorways, both doors ajar as the game draws them (UD at 44 m facing aft, his back
cut at the door's left edge; UG at 52 m facing forward, leaning out: her back in the gap in front of the leaf, her front
over the door's left jamb, in front of it), throwing in turns; the plane (UI, in their hands and in the air) leaves the
hand at frame 3 and glides from there down to the floor before the other door,
lies a second and is gone. Over r8-doors.png at the game's px: r8-planes.gif, r8-planes-strip.png.

    python docs/part-11-round-3/deck9/r8_planes.py"""
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from playtest import floor_y  # noqa: E402

OUT = Path(__file__).resolve().parent
C = ROOT / "assets/source/people/cadets-raw"
bare = Image.open(OUT / "r8-doors.png").convert("RGBA")
info = json.loads((OUT / "r8-doors.json").read_text())
vx, vy = info["view"]
FLOOR = floor_y(9) - vy
(hl, hw, _, _, _), (fl, fw, _, _, _) = info["doors"]
hl, fl = hl - vx, fl - vx
him = [Image.open(C / f"throw/tm2-ui/{i:02d}.png").convert("RGBA") for i in range(13)]
her = [Image.open(C / f"throw/tf2-ui/{i:02d}.png").convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT) for i in range(13)]
PLANE = Image.open(C / "plane-ui.png").convert("RGBA").crop(Image.open(C / "plane-ui.png").getbbox())   # 15 x 12, nose right
PLANE.resize((PLANE.width * 8, PLANE.height * 8), Image.NEAREST).save(OUT / "r8-plane-8x.png")
FEET = 62                                           # the cadets' feet row in their 64 px canvas
HIM_X = hl + 12 - 30                                # his canvas' left: his middle (canvas x 30) 12 px in from the door's left
HER_X = fl + 9 - 33                                 # hers, flipped: her middle 9 px in from the door's left, her front over its jamb
EDGE_H = hl + 4


def put(im, pic, x, cut_left=None, cut_right=None):
    p = pic.copy()
    a = np.array(p)
    if cut_left is not None:
        a[:, :max(0, cut_left - x)] = 0
    if cut_right is not None:
        a[:, max(0, cut_right - x):] = 0
    im.alpha_composite(Image.fromarray(a), (x, FLOOR - FEET))


# where the plane is at the release (frame 2's plane, then forward of the hand): his canvas (37, 16) top-left
R_H = (HIM_X + 50, FLOOR - FEET + 9)                # where the generator had its plane in frame 3 (x 52 to 62, rows 14 to 20)
R_F = (HER_X + 64 - 64 - 2, FLOOR - FEET + 9)        # hers, flipped (x 56 to 63 -> 0 to 7)
LAND_H = fl - 26                                    # his plane lands short of her (her front reaches 10 px past her door)
LAND_F = hl + hw + 10                               # hers short of his, clear of his feet
FLY = 22
# (the user: "when either one of them throws the plane, stop their hand at their pocket. Make them take out the plane at
# the start of their next throw"): each waits at the pocket frame (his 7, her 8); a throw is the clip from there on round
# to the release (frame 3) and back down to the pocket.
POCKET = {"him": 7, "her": 8}
order = lambda who: list(range(POCKET[who] + 1, 13)) + list(range(0, POCKET[who] + 1))
frames = []
turns = []
for who in ("him", "her"):
    seq = order(who)
    rel = seq.index(3)
    turns.append((who, seq, rel))
LULL = 10
for who, seq, rel in turns:
    for n in range(len(seq) + FLY + LULL):
        im = bare.copy()
        hi = seq[n] if (who == "him" and n < len(seq)) else POCKET["him"]
        fi = seq[n] if (who == "her" and n < len(seq)) else POCKET["her"]
        put(im, him[hi], HIM_X, cut_left=EDGE_H)
        put(im, her[fi], HER_X)
        k = n - rel
        if k >= 0:
            f = k / FLY
            if who == "him":
                x0, y0, x1, pic = R_H[0], R_H[1], LAND_H, PLANE
            else:
                x0, y0, x1, pic = R_F[0], R_F[1], LAND_F, PLANE.transpose(Image.FLIP_LEFT_RIGHT)
            y1 = FLOOR - PLANE.height + 1
            # (the user: "it should land at least 2px lower, so continue its path until it reaches 2px down")
            path = lambda f: (x0 + (x1 - x0) * f, y0 + (y1 - y0) * f ** 1.3)
            fe = ((y1 + 2 - y0) / (y1 - y0)) ** (1 / 1.3)
            if f <= fe:
                x, y = path(f)
                im.alpha_composite(pic, (round(x), round(y)))
            elif k < FLY + 10:
                x, y = path(fe)
                im.alpha_composite(pic, (round(x), round(y)))
        frames.append(im)
big = [f.crop((40, 95, 470, 215)).resize((1290, 360), Image.NEAREST).convert("P", palette=Image.ADAPTIVE) for f in frames]
big[0].save(OUT / "r8-planes.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
H = len(turns[0][1]) + FLY + LULL
keys = [0, 3, 6, 9, 14, 22, H + 4, H + 7, H + 16]
strip = Image.new("RGBA", (3 * 450, 3 * 125))
for j, k in enumerate(keys):
    strip.alpha_composite(frames[k].crop((20, 90, 470, 215)), ((j % 3) * 450, (j // 3) * 125))
strip.resize((strip.width * 2, strip.height * 2), Image.NEAREST).save(OUT / "r8-planes-strip.png")
print(len(frames))
# The landings enlarged (his near her door, hers near his): a frame in the air and one lying, each.
land = Image.new("RGBA", (4 * 120, 70))
for j, (k, x) in enumerate(zip((turns[0][2] + 19, turns[0][2] + 26, H + turns[1][2] + 19, H + turns[1][2] + 26), (LAND_H - 70, LAND_H - 70, LAND_F - 30, LAND_F - 30))):
    land.alpha_composite(frames[k].crop((x, FLOOR - 60, x + 120, FLOOR + 10)), (j * 120, 0))
land.resize((land.width * 4, land.height * 4), Image.NEAREST).save(OUT / "r8-planes-land.png")
