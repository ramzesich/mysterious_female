"""Champs Bar (deck 12, 82 to 102 m), redecorated after the real bar (the user, 2026-12-17: 12J, "the real Champs, brought
inside"): its navy penny mosaic with CHAMPS in white run round the whole room, the honey counter with its round stools and its
bottles between white shutters under a sailcloth, white boards and cream panels, two long windows on the sea, one big screen;
the old leather sofa turned navy.

From the generated pieces in `assets/source/champs/tries/` (its README has the jobs) into `assets/ship/champs/`:

- `room.png`: the whole back of the room as one picture, 960 x 128 (the ceiling to the floor), washed `WASH` toward the corridor
  wall. The mosaics are laid by rule: generated, they came as noise. The panes are empty: the game's live sea shows through.
- `champs.json`: its size and the panes' boxes, px from its top left corner (`src/world/roompicture.js`).

    python tools/build_champs.py"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

from build_atrium import washed

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "champs" / "tries"
OUT = ROOT / "assets" / "ship" / "champs"
W, H = 960, 128
WASH = 0.20                         # the user's, 2026-12-17, of 12% and 20%
BAR = 318                           # the bar's picture (256 px), its left edge
WINDOWS = ((107, 4), (690, 5))      # each window's frame, its left edge, its panes
SCREEN = 582                        # the screen's frame, its left edge
SOFA = 740                          # the sofa's left edge
PITCH = 47                          # from one pane to the next
NAVY = ((50, 70, 112), (96, 120, 168), (34, 46, 78))        # a round tile, its light, the joint
PALE = ((204, 216, 228), (236, 242, 246), (160, 178, 198))


def piece(name):
    return Image.open(SRC / f"{name}.png").convert("RGBA")


def mosaic(im, a, y0, b, y1, tones, keep=None):
    """Round tiles 3 px across in rows set half a tile apart, from a to b, y0 to y1 (b, y1 not in it); `keep`: pixels left alone."""
    tile, light, joint = tones
    px = im.load()
    for y in range(y0, y1):
        row, j = divmod(y - y0, 3)
        for x in range(a, b):
            if keep is not None and keep[y, x]:
                continue
            i = (x + (row % 2) * 2) % 4
            px[x, y] = (*(joint if i == 3 or j == 2 else light if (i, j) == (0, 0) else tile), 255)


def wall():
    """The room's plain wall: the generated one's own rows, its boards and its panels repeated."""
    g = piece("wall-s3")
    im = Image.new("RGBA", (W, H))
    for x in range(0, W, 240):
        im.paste(g.crop((0, 0, 240, H)), (x, 0))
    for x in range(0, W, 24):
        im.paste(g.crop((0, 23, 24, 83)), (x, 23))
    panel = g.crop((20, 95, 60, 123))
    for x in range(0, W, 40):
        im.paste(panel, (x, 95))
    mosaic(im, 0, 10, W, 20, NAVY), mosaic(im, 0, 85, W, 92, PALE)
    return im


def window(panes):
    g = piece("wall-s3")
    g.paste(g.crop((96, 45, 102, 46)).resize((6, 28)), (96, 45))        # (the first mullion's chipped foot)
    im = Image.new("RGBA", (19 + PITCH * panes, 54))
    im.paste(g.crop((43, 29, 97, 83)), (0, 0))
    for k in range(panes - 2):
        im.paste(g.crop((97, 29, 97 + PITCH, 83)), (54 + PITCH * k, 0))
    im.paste(g.crop((191, 29, 250, 83)), (54 + PITCH * (panes - 2), 0))
    return im


def bar():
    a = np.array(piece("bar-s11"))
    # (The generated tap was lost on the bottles: the shelf's own bottles again, and the old counter's tap and glasses in front.)
    a[70:89, 57:78] = a[70:89, 98:119]
    # (The name by its own shape in the sketch: the generated one's thin strokes are too dim to tell from the tiles.)
    letters = np.zeros((H, 256), bool)
    letters[14:29] = (np.array(Image.open(SRC.parent / "rough-bar.png").convert("RGB"))[14:29] == (240, 240, 236)).all(2)
    letters[:, :66] = letters[:, 190:] = False
    a[letters] = (246, 246, 242, 255)
    g = Image.fromarray(a).copy()
    mosaic(g, 6, 15, 251, 28, NAVY, letters), mosaic(g, 32, 95, 225, 101, PALE)
    old = Image.open(ROOT / "assets" / "source" / "ship" / "champs-bar-long" / "frame_0.png").convert("RGBA")
    g.alpha_composite(old.crop((18, 7, 24, 23)), (48, 74)), g.alpha_composite(old.crop((100, 16, 111, 23)), (196, 83))
    return g


def sofa():
    """The leather sofa (`sofa-champs`) in navy: its own lights and shades on a navy scale. His handheld lies on it (`keep_handheld`)."""
    im = Image.open(ROOT / "assets" / "source" / "ship" / "sofa-champs" / "frame_0.png").convert("RGBA")
    a = np.array(im.crop(im.getbbox())).astype(float)
    light, solid = a[..., :3] @ (0.3, 0.59, 0.11), a[..., 3] > 0
    low, high = light[solid].min(), light[solid].max()
    k = np.clip((light - low) / (high - low) * 4, 0, 3.999)
    i = k.astype(int)
    scale = np.array(((20, 24, 44), (36, 48, 88), (58, 78, 132), (98, 122, 176), (150, 172, 212)), float)
    a[..., :3] = scale[i] + (scale[i + 1] - scale[i]) * (k - i)[..., None]
    return Image.fromarray(a.round().astype(np.uint8))


def room(wash=WASH):
    im = wall()
    for x, n in WINDOWS:
        im.paste(window(n), (x - 4, 29))
    im.paste(piece("screen-s3").crop((10, 32, 91, 79)), (SCREEN, 32))
    g = bar()
    im.paste(g.crop((2, 0, 254, 33)), (BAR + 2, 0)), im.paste(g.crop((12, 33, 245, H)), (BAR + 12, 33))
    s = sofa()
    im.alpha_composite(s.crop((0, 0, s.width, s.height - 1)), (SOFA, H + 1 - s.height))      # (its feet a px into the floor)
    c = np.array(im)[..., :3].astype(int)
    pane, glass = np.abs(c - np.array((143, 204, 242))).sum(2) < 60, np.zeros((H, W), bool)
    im = washed(im, wash)
    a, panes = np.array(im), []
    for (x, n), (y0, y1) in zip(WINDOWS, ((33, 75), (33, 75))):
        box = np.zeros((H, W), bool)
        box[y0:y1, x:x + 60 + PITCH * (n - 1)] = True
        glass |= box & pane
        ys, xs = np.where(box & pane)
        panes.append([int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)])
    a[glass] = 0
    return Image.fromarray(a), panes


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    im, panes = room()
    im.save(OUT / "room.png")
    (OUT / "champs.json").write_text(json.dumps({"width": W, "height": H, "wash": WASH, "panes": panes}, separators=(",", ":")) + "\n", encoding="utf8")
    print(f"room {W} x {H}, {len(panes)} windows")
