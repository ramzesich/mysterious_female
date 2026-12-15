"""The lighting booth's lamp bar (deck 7's catwalk over the stage; the user, 2026-12-14). `src/world/lampbar.js` plays it.

    python tools/build_lamp_bar.py

From `assets/source/lamp-bar/` (its README has the jobs) into `assets/ship/lamp-bar/`, in the room's own colours:
- `truss.png`: the bar with its two clamps, cut from its try by what differs from the bare wall.
- `lamps.png`: the three lamps, each in a cell of 22 px, dark (frames 0 to 2) and lit (3 to 5). Their dark bodies are too near the
  wall's colour to be cut by it: each is filled by its outline, its yoke drawn by rule (the generator's came broken).
- `beams.png`: each lamp's light on the way down to the grating, flat (three frames).
- `press.png`: Bumbusik pressing the console's green key (her standing, then four frames of 96 x 96), her standing picture changed where the
  clip changes, in that picture's colours (run again after `tools/build_sprites.py` if her stand changes).
- `lamp-bar.json`: where each stands in the room with the bar down (px of the room's picture), the cables' columns.
The cables are the game's (they shorten as the bar goes up); the wall behind the old painted lamps is `tools/draw_rooms.py`'s.
"""
import colorsys
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "assets" / "source" / "lamp-bar", ROOT / "assets" / "ship" / "lamp-bar"
X0 = 236                                # the picture's left in the room
TRUSS = (64, 75, 15, 117)               # rows, columns
CLAMPS, CLAMP_TOP = (20, 110), 58
MIDS = (31, 67, 103)                    # the lamps' middles
HOOK, TOP, BOTTOM, RIM = 76, 79, 103, (104, 110)     # a lamp's rows: its hook, its body, its colour frame
CELL = (22, RIM[1] - HOOK + 1)
GELS = ((249, 194, 43), (240, 79, 120), (77, 155, 230))
STEEL, SHADE, LIGHT, INK = (116, 132, 142), (70, 76, 92), (172, 186, 192), (33, 28, 40)
RISE = 45                               # px the bar goes up
GRATING = 127
BEAM = 34
PRESS_AT, SET = (103, 36), 96           # the press's set: its corner in the room, its size


def bar():
    """The lowered bar alone: its pixels and which of them are its."""
    t = np.array(Image.open(SRC / "bar.png").convert("RGB")).astype(int)
    wall = np.array(Image.open(SRC / "wall.png").convert("RGB").crop((X0, 0, X0 + 144, 144))).astype(int)
    tone = np.median((t - wall)[25:60, 30:100].reshape(-1, 3), axis=0)      # (the redraw's wall is a shade off the room's)
    off = np.abs(t - wall - tone).max(2)
    m = np.zeros((144, 144), bool)
    a, b, c, d = TRUSS
    m[a:b + 1, c:d + 1] = off[a:b + 1, c:d + 1] > 6
    m[a:a + 3, c:d + 1] = m[b - 2:b + 1, c:d + 1] = True                    # both its tubes whole
    for x in CLAMPS:
        m[CLAMP_TOP:a, x - 3:x + 4] = off[CLAMP_TOP:a, x - 3:x + 4] > 20
    for mid in MIDS:
        m[HOOK:TOP + 1, mid - 2:mid + 3] |= off[HOOK:TOP + 1, mid - 2:mid + 3] > 9
        for y in range(TOP, BOTTOM + 1):
            w = 7 if y > TOP + 1 else 5
            m[y, mid - w:mid + w] = True
        for y in range(RIM[0], RIM[1] + 1):
            for x in range(mid - 9, mid + 9):
                m[y, x] = mid - 7 <= x < mid + 7 or off[y, x] > 7
        # The yoke: a U of flat bar, knobs at its ends.
        y0 = HOOK + 2
        for x in range(mid - 8, mid + 8):
            if not m[y0, x]:
                t[y0, x], m[y0, x] = STEEL, True
        for s in (-1, 1):
            at = lambda k: mid + k * s - (s > 0)
            for y in range(y0 + 1, y0 + 15):
                t[y, at(9)], m[y, at(9)] = LIGHT if s < 0 and y < y0 + 9 else STEEL, True
            for y in range(y0 + 13, y0 + 16):
                for k, q in ((8, SHADE), (10, INK)):
                    t[y, at(k)], m[y, at(k)] = q, True
            t[y0 + 14, at(9)] = LIGHT
    return t, m


def gel(p, c, lit):
    """A pixel of a lamp's colour frame, the lamp on or off; anything else as it is."""
    h, s, v = colorsys.rgb_to_hsv(*(p / 255))
    if s <= 0.42 or v <= 0.2:
        return p
    return np.array(c) * (0.55 + 0.5 * min(1, v * 1.3)) if lit else p * 0.62 + np.array((10, 9, 14))


def press():
    stand = Image.open(ROOT / "assets" / "sprites" / "her.png").convert("RGBA").crop((0, 0, 84, 84))
    q = np.array(stand)
    hers = np.unique(q[q[..., 3] > 0][:, :3], axis=0).astype(int)
    bare = np.array(Image.open(SRC / "press-bare.png").convert("RGB")).astype(int)
    still = np.array(Image.open(SRC / "press-set.png").convert("RGB")).astype(int)
    first = Image.new("RGBA", (SET, SET))
    first.alpha_composite(stand, (SET // 2 - 42, GRATING - PRESS_AT[1] - 84 + 1))
    out = Image.new("RGBA", (SET * 5, SET))
    out.paste(first, (0, 0))
    # (Her skirt is too near the desk's grey to be cut by it: each frame is her standing picture, changed where the clip changes.)
    for i in range(1, 5):
        f = np.array(Image.open(SRC / "press" / f"{i}.png").convert("RGB")).astype(int)
        a = np.array(first)
        moved = np.abs(f - still).sum(2) > 60
        lab, n = ndimage.label(moved, np.ones((3, 3)))
        for k in range(1, n + 1):
            part = lab == k
            if part.sum() < 4 or not (ndimage.binary_dilation(part) & (a[..., 3] > 0)).any():
                continue                                       # (the desk's own flicker)
            here = part & (np.abs(f - bare).sum(2) > 45)
            a[part & ~here] = 0
            a[here] = np.c_[hers[np.abs(f[here][:, None] - hers[None]).sum(2).argmin(1)], np.full(here.sum(), 255)]
        out.paste(Image.fromarray(a), (i * SET, 0))
    out.save(OUT / "press.png")


def main():
    t, m = bar()
    OUT.mkdir(parents=True, exist_ok=True)
    rgba = np.zeros((144, 144, 4), np.uint8)
    rgba[..., :3], rgba[..., 3] = t, m * 255
    a, b, c, d = TRUSS
    Image.fromarray(rgba[CLAMP_TOP:b + 1, c:d + 1]).save(OUT / "truss.png")
    lamps = Image.new("RGBA", (CELL[0] * 6, CELL[1]))
    for lit in (0, 1):
        for i, mid in enumerate(MIDS):
            q = rgba[HOOK:RIM[1] + 1, mid - 11:mid + 11].copy()
            for y in range(RIM[0] - HOOK, CELL[1]):
                for x in range(CELL[0]):
                    if q[y, x, 3]:
                        q[y, x, :3] = np.clip(gel(q[y, x, :3].astype(float), GELS[i], lit), 0, 255)
            lamps.paste(Image.fromarray(q), ((i + 3 * lit) * CELL[0], 0))
    lamps.save(OUT / "lamps.png")
    top = RIM[1] + 1 - RISE
    h = GRATING - 1 - top
    beams = Image.new("RGBA", (BEAM * 3, h))
    for i, q in enumerate(GELS):
        one = Image.new("RGBA", (BEAM, h))
        ImageDraw.Draw(one).polygon([(10, 0), (23, 0), (33, h - 1), (0, h - 1)], fill=q + (34,))
        beams.paste(one, (i * BEAM, 0))
    beams.save(OUT / "beams.png")
    meta = dict(truss=[X0 + c, CLAMP_TOP, d - c + 1], lamps=[[X0 + mid - 11, HOOK] for mid in MIDS], beams=[[X0 + mid - 17, top] for mid in MIDS],
                cables=[X0 + x - 1 for x in CLAMPS], foot=RIM[1] + 1, rise=RISE, grating=GRATING, beam=h)
    meta["press"] = list(PRESS_AT)
    press()
    (OUT / "lamp-bar.json").write_text(json.dumps(meta) + "\n", encoding="utf8")
    print(meta)


if __name__ == "__main__":
    main()
