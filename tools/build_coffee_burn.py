"""Her burnt gag at the Great Outdoors' coffee station (the user, 2026-12-06: "she drops the cup, it shatters, she is
burnt gag, respawn"; the clip approved: "Yes"): `assets/source/her/coffee-burn/clip/` (made by its `cut.py`: 17 frames
in a 128 x 128 box, she facing east, her middle on column 64, the floor on row 112) into `assets/ship/coffee-burn.png`,
one strip of frames each cut to what all of them cover, and `coffee-burn.json`: the frame's size, `x0`/`y0` (where the
cut starts in the box), `mid` and `floor` (her middle's column and the floor's row in the box), `fps`, `breakAt` (the
frame the cup breaks on the floor), `heads` (per frame [x, y, top] in the frame's px: where her head is, for the
popups over her, src/popup.js) and `hands` (per frame [x, y]: her frontmost skin's column and its top row, where the
burn's smoke rises from: the user, 2026-12-06, "Add a little bit of smoke when she burns herself"), `smoke` (the frames
it rises in). Played by src/world/coffee.js."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets/source/her/coffee-burn/clip"
OUT = ROOT / "assets/ship"
N, MID, FLOOR, FPS, BREAK_AT = 17, 64, 112, 10, 6      # (frame 0 the start picture itself: her exact frame)
SMOKE = (2, 8)                     # the frames the coffee burns her hands in, and her first shakes


def main():
    frames = [Image.open(SRC / f"{i}.png").convert("RGBA") for i in range(N)]
    boxes = [f.getbbox() for f in frames]
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    w, h = x1 - x0, y1 - y0
    strip = Image.new("RGBA", (w * N, h))
    heads, hands = [], []
    for i, f in enumerate(frames):
        c = f.crop((x0, y0, x1, y1))
        strip.paste(c, (i * w, 0))
        # (Her head: the top row of her own columns, round her middle, and the middle of her hair's widest run in the
        # nine rows under it.)
        a = np.asarray(c)[..., 3] > 0
        lo, hi = max(0, MID - x0 - 14), min(w, MID - x0 + 14)
        rows = np.nonzero(a[:, lo:hi].any(1))[0]
        top = int(rows.min())
        xs = np.nonzero(a[top:top + 9, lo:hi].any(0))[0] + lo
        heads.append([int(round((xs.min() + xs.max()) / 2)), top + 9, top])
        # (Her hand: the frontmost of her skin's colours over her waist, its top row there.)
        p = np.asarray(c).astype(int)
        skin = (p[..., 3] > 0) & (p[..., 0] > 200) & (p[..., 1] > 120) & (p[..., 0] - p[..., 2] > 40)
        sy, sx = np.nonzero(skin[:50])
        front = sx >= sx.max() - 3
        hands.append([int(sx.max()), int(sy[front].min())])
    strip.save(OUT / "coffee-burn.png")
    json.dump(dict(w=w, h=h, frames=N, x0=x0, y0=y0, mid=MID, floor=FLOOR, fps=FPS, breakAt=BREAK_AT, heads=heads,
                   hands=hands, smoke=list(SMOKE)),
              open(OUT / "coffee-burn.json", "w"))
    print(f"coffee-burn: {N} frames of {w} x {h}, from ({x0}, {y0}) in the box")


if __name__ == "__main__":
    main()
    import epaulettes                      # (her navy epaulettes: tools/epaulettes.py)
    epaulettes.scenes("assets/ship/coffee-burn.png")
