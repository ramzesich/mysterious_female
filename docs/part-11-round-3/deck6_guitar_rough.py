"""The Windjammer's blues guitarist, roughed moving before any art (docs/fill-method.md part 3: "A new person or a new gag
is first shown moving, before any art"). The user, 2026-12-01: "In the Windjammer bar, let's add a guitar player";
electric; "Middle-aged bald man, playing hard blues solos on his guitar. In front of a middle-aged audience, sitting in
their armchairs or a sofa"; "Between bar and sofa"; "She's blown back by his solo, and also she can trip over his
cable"; the blast "On his own clock"; the barmaid's round dropped.

Flat shapes on the game's own picture of the Windjammer (the raw strip, 117 m on): him at 144.9 m facing forward to the
armchairs, his amp at the wall at 145.25 m (behind her lane) facing forward, its cable looped across the floor from
144.35 to 145.25 m; every 6 s his lean back (the tell, 0.9 s) and the blast sweeping the floor forward of him (142.3 to
144.4 m, 1.2 s). Her two meetings: running aft into the blast (blown back, she sits), and running forward onto the
cable (she trips). Into docs/part-11-round-3/deck6/r-guitar.gif and r-guitar.png (the layout, still).

    python docs/part-11-round-3/deck6_guitar_rough.py
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import walk  # noqa: E402

OUT = Path(__file__).resolve().parent / "deck6"
FLOOR = walk.TOP
M0 = 117
PINK, CYAN, YEL, BLAST, CABLE, AUD = (255, 0, 200), (0, 230, 255), (255, 255, 0), (255, 170, 60), (40, 40, 40), (150, 200, 150)
# (The user, on the first rough: "Shift a little bit to the left. The figures on the sofa have to face him, not away":
# everything 0.3 m forward, the sofa's two turned to him.)
HIM, AMP, CAB, ZONE = 144.6, 144.95, (144.05, 144.95), (142.0, 144.1)
PERIOD, TELL, ON = 6.0, 0.9, 1.2


def px(m, a):
    return (m - M0) * 48 - a


def plate(d, at, text, col=YEL):
    b = d.textbbox(at, text)
    d.rectangle((b[0] - 2, b[1] - 1, b[2] + 2, b[3] + 1), fill=(20, 20, 28))
    d.text(at, text, fill=col)


def person(d, x, col, lean=0.0, sit=False, seat=0, face=1):
    if sit:
        f = face
        d.rectangle((x - 7 * f, FLOOR - 40 - seat, x + 5 * f, FLOOR - 18 - seat), outline=col, width=2) if f > 0 else d.rectangle((x - 5, FLOOR - 40 - seat, x + 7, FLOOR - 18 - seat), outline=col, width=2)
        d.ellipse((x - 7, FLOOR - 54 - seat, x + 7, FLOOR - 40 - seat), outline=col, width=2)
        d.line((x + 5 * f, FLOOR - 18 - seat, x + 18 * f, FLOOR - 18 - seat), fill=col, width=2)
        d.line((x + 18 * f, FLOOR - 18 - seat, x + 18 * f, FLOOR - 1), fill=col, width=2)
        return
    hx = x - lean * 6                      # leaning back (he faces forward, so back is aft: +x)
    hx = x + lean * 6
    d.line((x, FLOOR - 1, x, FLOOR - 30), fill=col, width=2)
    d.line((x, FLOOR - 30, hx, FLOOR - 46), fill=col, width=3)
    d.ellipse((hx - 7, FLOOR - 60, hx + 7, FLOOR - 46), fill=col)          # bald: a full head
    # the guitar across his front, its neck forward and up
    d.line((x - 3, FLOOR - 28, x - 20, FLOOR - 40 - lean * 6), fill=(200, 40, 40), width=3)
    d.rectangle((x - 6, FLOOR - 32, x + 3, FLOOR - 24), fill=(200, 40, 40))


def her(d, x, col=CYAN, down=False, flat=False):
    if flat:
        d.rectangle((x - 22, FLOOR - 10, x + 14, FLOOR - 1), outline=col, width=2)
        d.ellipse((x - 30, FLOOR - 12, x - 18, FLOOR - 1), outline=col, width=2)
        return
    if down:
        d.rectangle((x - 12, FLOOR - 22, x + 10, FLOOR - 1), outline=col, width=2)
        d.ellipse((x - 4, FLOOR - 36, x + 10, FLOOR - 22), outline=col, width=2)
        return
    d.rectangle((x - 8, FLOOR - 45, x + 8, FLOOR - 1), outline=col, width=2)
    d.ellipse((x - 7, FLOOR - 59, x + 7, FLOOR - 45), outline=col, width=2)


def scene(d, t, a, with_blast=True):
    P = lambda m: px(m, a)
    # the audience: both armchairs and two on the sofa, seated, out of her way
    for m, seat, face in ((139.15, 4, 1), (140.05, 4, -1), (146.05, 2, -1), (146.65, 2, -1)):
        person(d, P(m), AUD, sit=True, seat=seat, face=face)
    # the amp at the wall, its speaker toward the bar
    d.rectangle((P(AMP) - 9, FLOOR - 22, P(AMP) + 9, FLOOR - 1), outline=PINK, width=2)
    d.ellipse((P(AMP) - 7, FLOOR - 18, P(AMP) + 1, FLOOR - 6), outline=PINK)
    # the cable, looped on the floor from his guitar to the amp
    pts = [(P(CAB[0]) + (P(CAB[1]) - P(CAB[0])) * k / 20, FLOOR - 1 - 2 * abs(math.sin(k / 20 * math.pi * 1.5))) for k in range(21)]
    d.line(pts, fill=CABLE, width=2)
    d.line((P(HIM) - 4, FLOOR - 26, pts[0][0], pts[0][1]), fill=CABLE, width=1)
    q = t % PERIOD
    lean = 0.0
    if PERIOD - ON - TELL <= q < PERIOD - ON:
        lean = (q - (PERIOD - ON - TELL)) / TELL
        plate(d, (P(HIM) - 50, FLOOR - 92), "the tell: he leans back into a big solo")
    elif q >= PERIOD - ON:
        lean = 1.0
        k = (q - (PERIOD - ON)) / ON
        if with_blast:
            for i in range(4):
                r = 8 + ((k * 60 + i * 14) % 56)
                x = P(ZONE[1]) - r * 2
                if x > P(ZONE[0]):
                    d.arc((x - 6, FLOOR - 40, x + 6, FLOOR - 2), 100, 260, fill=BLAST, width=2)
        plate(d, (P(HIM) - 50, FLOOR - 92), "the blast sweeps the floor forward of him")
    person(d, P(HIM), PINK, lean=lean)
    return q


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    base = Image.open(walk.OUT / "deck6-inside-strip.png").convert("RGB")
    a = int((143.6 - M0) * 48) - 240
    crop = base.crop((a, 0, a + 480, base.height))
    still = crop.copy()
    d = ImageDraw.Draw(still)
    scene(d, 0.5, a)
    d.line((px(ZONE[0], a), FLOOR + 6, px(ZONE[1], a), FLOOR + 6), fill=BLAST, width=2)
    plate(d, (px(ZONE[0], a), FLOOR + 9), "the blast's floor 142.0-144.1 m")
    plate(d, (px(CAB[0], a) - 10, FLOOR + 20), "cable 144.05-144.95 m")
    plate(d, (px(HIM, a) - 30, FLOOR - 76), "him 144.6 m")
    plate(d, (px(AMP, a) - 6, FLOOR - 40), "amp")
    still.resize((960, still.height * 2), Image.NEAREST).save(OUT / "r-guitar.png")

    frames = []
    for i in range(140):                   # 14 s at 10 a second: two of his rounds, one meeting each
        t = i / 10
        f = crop.copy()
        d = ImageDraw.Draw(f)
        q = scene(d, t, a)
        if t < 6.0:                        # she runs aft (left to right) and meets the blast at its worst
            hx = px(138.6, a) + max(0, t - 2.2) * 2.4 * 48
            hit_at = px(ZONE[1] - 0.6, a)
            if hx < hit_at or t < PERIOD - ON + 0.25:
                her(d, min(hx, hit_at))
            else:
                k = min(1.0, (t - (PERIOD - ON + 0.25)) / 0.6)
                her(d, hit_at - k * 60, down=k >= 1.0)
                plate(d, (hit_at - 80, FLOOR - 82), "blown back, she sits", CYAN)
        else:                              # she runs forward (right to left) from the sofa side onto the cable
            hx = px(148.0, a) - (t - 6.0) * 2.4 * 48
            trip = px(CAB[1] - 0.1, a)
            if hx > trip:
                her(d, hx)
            else:
                her(d, trip - 20, flat=True)
                plate(d, (trip - 70, FLOOR - 40), "tripped on the cable", CYAN)
        frames.append(f.resize((960, f.height * 2), Image.NEAREST))
    frames[0].save(OUT / "r-guitar.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
    print(OUT / "r-guitar.gif")


if __name__ == "__main__":
    main()
