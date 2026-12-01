"""The Windjammer's blues guitarist previewed with his art in place (step 5; the user's answers in the round's log,
"Step 5: the art, and the Windjammer's guitarist"). On the game's own picture of the Windjammer with the bar 0.5 m
forward (the user: "Let's also shift the bar with the bar stools a bit to the left"; re-shot from the rebuilt map):
him at 144.6 m facing forward, his amp at the wall at 144.95 m, his cable on the floor 144.05 to 144.95 m (drawn by rule,
as a line is), his audience (the coral guest and a man in the armchairs, two on the sofa facing him), washed 20% as the
place's props; every 6 s his lean back into the solo (the tell) and the blast sweeping the floor forward of him
(142.0 to 144.1 m, drawn by rule); her two meetings: running aft into the blast (her new clip `blast`), running forward
onto the cable (her built `stumble` and `tripfall`).

    python docs/part-11-round-3/deck6_guitar_preview.py
Into docs/part-11-round-3/deck6/p-guitarist.gif and p-guitarist.png (a still).
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image, ImageDraw  # noqa: E402

import deck6_preview as P6  # noqa: E402

T = P6.TRIES
HIM, AMP, CAB, ZONE = 144.6, 144.95, (144.05, 144.95), (142.0, 144.1)
PERIOD, TELL, ON = 6.0, 1.0, 1.2
M0 = 117


def frames(name, keep_end=False):
    return P6.clip(name, keep_end)


def main():
    base = P6.strip("deck6-inside-strip.png")
    px = lambda m: P6.px(m, M0)
    # the audience, still, washed as the place
    P6.putw(base, P6.GUEST, px(139.15), 20, low=-3)
    P6.putw(base, P6.load(T / "aud-burgundy.png"), px(140.05), 20, low=-3, flip=True)
    P6.putw(base, P6.load(T / "aud-wine.png"), px(146.05), 20, low=-2, flip=True)
    P6.putw(base, P6.load(T / "aud-beer.png"), px(146.65), 20, low=-2, flip=True)
    amp = P6.trim(P6.load(ROOT / "assets/source/things/tries/deck6/amp.png"))
    P6.putw(base, amp, px(AMP), 20)
    play, solo, blast = frames("guitar-play"), frames("guitar-solo", True), frames("blast", True)
    run = [P6.her("run", i) for i in range(8)]
    stumble = [P6.her("stumble", i) for i in range(len(P6.META["anims"]["stumble"]))]
    fall = [P6.her("tripfall", i) for i in range(len(P6.META["anims"]["tripfall"]))]

    def cable(d):
        a, b = px(CAB[0]), px(CAB[1])
        pts = [(a + (b - a) * k / 24, P6.FLOOR - 1 - round(2 * abs(math.sin(k / 24 * math.pi * 1.5)))) for k in range(25)]
        d.line(pts, fill=(28, 26, 30), width=1)
        d.line((px(HIM) - 5, P6.FLOOR - 27, pts[0][0], pts[0][1]), fill=(28, 26, 30), width=1)

    def draw(f, t):
        d = ImageDraw.Draw(f, "RGBA")
        cable(d)
        q = t % PERIOD
        if q < PERIOD - ON - TELL:
            P6.put(f, play[int(t * 7) % len(play)], px(HIM), flip=True)
        else:
            k = (q - (PERIOD - ON - TELL)) / (TELL + ON)
            P6.put(f, solo[min(len(solo) - 1, int(k * len(solo)))], px(HIM), flip=True)
        if q >= PERIOD - ON:                              # the blast: arcs rolling forward along the floor from him
            k = (q - (PERIOD - ON)) / ON
            for i in range(5):
                r = (k * 1.4 - i * 0.12)
                if 0 <= r <= 1:
                    x = px(ZONE[1]) - r * (px(ZONE[1]) - px(ZONE[0]))
                    a = int(200 * (1 - r))
                    d.arc((x - 7, P6.FLOOR - 46, x + 7, P6.FLOOR - 2), 100, 260, fill=(255, 236, 200, a), width=2)
        if t < 6.0:                                       # she runs aft into the blast at its worst
            hit = PERIOD - ON + 0.2
            x0 = px(138.4)
            stop = px(ZONE[1] - 0.7)
            hx = x0 + max(0.0, t - (hit - (stop - x0) / (2.4 * 48))) * 2.4 * 48
            if t < hit:
                P6.put(f, run[int(t * 12) % 8], min(hx, stop))
            else:
                u = t - hit
                i = min(len(blast) - 1, 1 + int(u * 9))     # (from its lean: frame 0 is her stand, and she was running)
                P6.put(f, blast[i], stop - min(1.0, u / 1.2) * 40)
        else:                                             # she runs forward onto the cable and trips
            u = t - 6.0
            x0, at = px(148.6), px(CAB[1] - 0.15)
            hx = x0 - u * 2.4 * 48
            if hx > at:
                P6.put(f, run[int(t * 12) % 8], hx, flip=True)
            else:
                v = u - (x0 - at) / (2.4 * 48)
                seq = stumble + fall
                P6.put(f, seq[min(len(seq) - 1, int(v * 10))], at - min(1.0, v / 0.6) * 24, flip=True)

    still = base.copy()
    draw(still, PERIOD - ON + 0.5)
    a = int(px(144.0)) - 240
    still.crop((a, 0, a + 480, still.height)).convert("RGB").resize((960, still.height * 2), Image.NEAREST).save(P6.OUT / "p-guitarist.png")
    out = []
    for i in range(130):
        f = base.copy()
        draw(f, i / 10)
        out.append(f.crop((a, 0, a + 480, f.height)).convert("RGB").resize((960, f.height * 2), Image.NEAREST))
    out[0].save(P6.OUT / "p-guitarist.gif", save_all=True, append_images=out[1:], duration=100, loop=0)
    print(P6.OUT / "p-guitarist.gif")


if __name__ == "__main__":
    main()
