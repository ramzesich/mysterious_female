"""His cap rolling on its side like a wheel (the user, 2026-12-13: "The cap cannot roll like this. It should roll on its side"), its
open underside to us, after the generated picture of it so (`tries/cap-edge-2`, its colours): the white crown's rim, the
brown sweatband, the dark inside, the gold braid and the visor. A thing that turns is drawn at each angle, never turned px by px: the
rings and their light stay as they are, the visor, its braid and the braid's two buttons go round. `wheel/<n>.png`, 29 x 29,
sixteen angles of a turn the way he runs, its middle px (14, 14). (Turned down before: tumbling over itself in profile; seen from
its top, a plain white disc, it read as a ball.)"""
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
N, S, C, R = 16, 8, 14.5, 7.5
OUT, WHITE, SHADE, DARK = (4, 3, 4), (236, 243, 247), (169, 181, 203), (124, 136, 164)
BROWN, BROWN2, NAVY, NAVY2 = (150, 84, 40), (96, 46, 22), (50, 54, 78), (28, 29, 44)
GOLD, VISOR, LIT = (240, 190, 80), (26, 26, 32), (96, 100, 118)
(HERE / "wheel").mkdir(exist_ok=True)
for n in range(N):
    a0 = 2 * math.pi * n / N
    im = Image.new("RGBA", (29, 29))
    for y in range(29):
        for x in range(29):
            votes = {}
            for j in range(S):
                for i in range(S):
                    px, py = x + (i + .5) / S - C, y + (j + .5) / S - C
                    r, th = math.hypot(px, py), math.atan2(py, px)
                    a = (th - a0 + math.pi) % (2 * math.pi) - math.pi
                    lit = math.cos(th - math.radians(-125))           # (the light from up and behind)
                    vis = R + 4 * max(0, math.cos(a * 90 / 58)) ** .7 if abs(a) < math.radians(58) else 0
                    if r < 4.25: k = NAVY if lit * r < -1.2 else NAVY2
                    elif r < 5.35: k = BROWN if lit < 0 else BROWN2
                    elif r < 6.75: k = WHITE if lit > -.25 else SHADE if lit > -.8 else DARK
                    elif r < R + .25 and vis: k = GOLD
                    elif r < R: k = OUT
                    elif vis and r < vis - .9: k = LIT if -.55 < a < -.05 else VISOR
                    elif vis and r < vis: k = OUT
                    else: k = None
                    votes[k] = votes.get(k, 0) + 1
            k = max(votes, key=votes.get)
            if k:
                im.putpixel((x, y), (*k, 255))
    im.save(HERE / f"wheel/{n}.png")
