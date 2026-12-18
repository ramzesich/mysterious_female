"""The Internet Cafe's girl's round (deck 6; the user, 2026-12-18): she types, her head nodding to her headphones; every 8 s something on the
screen makes her laugh, a hand to her mouth. Her frames into `assets/source/people/surfer_braids/online/`, at the game's size (her picture no longer
shrunk as it is built: `still.png` is what was built of `stand-64.png`), from two PixMiniMax clips (README.md) cut out of their green, on her own colours:
  0 to 13: her nod's seven frames, each with her fingers up and then 1 px down on the keys (by rule);
  14 to 18: the laugh: her mouth open, her hand up, her hand to her mouth high and low (her shoulders' shake), the hand coming down.
`ROUND` is what tools/cast.py plays of them (its "cut").    python assets/source/people/surfer_braids-raw/cut.py, then tools/build_people.py"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools"))
import build_horn as H

OUT = HERE.parent / "surfer_braids"
STILL = Image.open(HERE / "still.png").convert("RGBA")
B = STILL.getbbox()
AT = (B[0] - 16, B[1] - 18)                      # a clip's canvas in the still's
COLOURS = sorted({c[:3] for _, c in STILL.getcolors(6400) if c[3]})
NOD, LAUGH = (0, 2, 3, 4, 5, 6, 7), (2, 3, 4, 5, 15)
LEGS = B[1] - 18 + 43                            # from this row down she is always her still


def cut(path):
    a = np.array(Image.open(path).convert("RGB")).astype(int)
    her = np.abs(a - np.array((0, 177, 64))).sum(-1) > 60
    o = np.dstack([a, np.where(her, 255, 0)]).astype("uint8")
    o[~her] = 0
    c = Image.new("RGBA", STILL.size)
    c.alpha_composite(H.recolour(H.clean(Image.fromarray(o, "RGBA"), largest=True), COLOURS), AT)
    c.paste(STILL.crop((0, LEGS, *STILL.size)), (0, LEGS))
    return c


def tap(im):
    """Her fingers 1 px down: the hand's pixels past the wrist."""
    o = im.copy()
    x0, y0, x1, y1 = AT[0] + 36, AT[1] + 34, AT[0] + 39, AT[1] + 38
    o.paste((0, 0, 0, 0), (x0, y0, x1, y1 + 1))
    o.paste(im.crop((x0, y0, x1, y1)), (x0, y0 + 1))
    o.paste(im.crop((x0, y1, x1, y1 + 1)), (x0, y1), im.crop((x0, y1, x1, y1 + 1)))
    return o


# Four bars of eight steps, the nod's beat; a letter a step: fingers up (A) or down (B).
BARS = ("ABABBABA", "ABABAAAA", "BABABABA", "ABBABAAA")
BEAT = (0, 1, 2, 3, 4, 5, 6, 0)
TYPE = [BEAT[i] * 2 + (c == "B") for bar in BARS for i, c in enumerate(bar)]
ROUND = TYPE * 2 + [0, 0, 14, 14, 15] + [16, 17] * 7 + [18, 0, 0]
if __name__ == "__main__":
    shutil.rmtree(OUT / "online", ignore_errors=True)
    (OUT / "online").mkdir(parents=True)
    nod = [cut(HERE / "nod-s11" / f"{i:02d}.png") for i in NOD]
    frames = [g for f in nod for g in (f, tap(f))] + [cut(HERE / "laugh-s11" / f"{i:02d}.png") for i in LAUGH]
    for x, y in ((29, 27), (29, 29)):                # (the grin one row of teeth)
        frames[14].putpixel((AT[0] + x, AT[1] + y), (110, 39, 39, 255))
    for n, f in enumerate(frames):
        f.save(OUT / "online" / f"{n}.png")
    frames[0].save(OUT / "stand.png")
    print(len(frames), "frames; frame 0 is the still:", frames[0].tobytes() == STILL.tobytes(), "; the round", len(ROUND), "steps:", ROUND)
