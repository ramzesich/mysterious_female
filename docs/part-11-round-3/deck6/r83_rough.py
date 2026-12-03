"""Row 83, the computer technician on a wheeled office chair, roughed moving before any art (docs/fill-method.md
part 3). The user, 2026-12-03: "Crew IT, shirt and lanyard"; a collision "As the housekeeper" (head-on 9a, at her back
9e, she into him 9d); at his two stops "Side-on, facing it" (washed, she passes in front). On the first rough: "Let's
simplify a bit. He is always rolling with his back forward, by pushing out with his legs. The roll is fast. So he needs
turn-around animations. If he ends up sitting at the printer desk, then the plant has to be removed, and the printer
desk spaced evenly with the other desks".

Flat shapes on the game's own picture of the Internet Cafe (deck 6, 62 to 76 m, `tools/walk.py strip 6 62 76 --name
r83`), changed as the user said: his chair taken off its place at the forward PC desk (65.6 m); the printer desk moved
to 72.15 m, the PC desks' pitch of 2 m (66.15, 68.15, 70.15), 4.5 px from the checkpoint's crew door; the fern gone.
His round: typing at the PC desk 3 s, facing aft; he turns the chair round to face forward (0.5 s); pushes off with his
legs and rolls back first, aft, fast (2.6 m/s, easing in and out) to the printer desk (his chair at 71.6 m, as the
others' to theirs); turns round to face it (0.5 s); at the printer 3 s; pushes off and rolls back first, forward, to his
desk, arriving facing it. Rolling he is in her way in full colour; at a stop washed, out of her way. Five meetings:
he rolls aft at her as she runs forward (9a); he rolls forward into her back as she walks ahead of him (9e); she runs
aft into him as he sets off away from her (9d); she passes in front of him at the printer; her hop over him rolling. Into
docs/part-11-round-3/deck6/r83-rough.gif, r83-rough-frames.png (every sixth frame) and r83-rough.png (the round, still).

    python tools/walk.py strip 6 62 76 --query "?reset&play&did=bb1,lunch,bb_lift" --name r83
    python docs/part-11-round-3/deck6/r83_rough.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import walk  # noqa: E402

OUT = Path(__file__).resolve().parent
FLOOR = walk.TOP
M0 = 62
PINK, CYAN, YEL, GREY, NAVY, WHITE = (255, 0, 200), (0, 230, 255), (255, 255, 0), (90, 90, 100), (40, 50, 110), (245, 245, 245)
DESK, PRINTER = 65.6, 71.6                     # his chair's middle at each stop (m)
PRINTER_DESK_NOW, PRINTER_DESK = 3901, 72.15   # (the printer desk today, px; the user's even spacing, m)
WORK, TURN, SPEED, EASE = 3.0, 0.5, 2.6, 0.35  # s at a stop; s a turn; m/s rolling; s easing in and out
LEN = PRINTER - DESK
T_ROLL = LEN / SPEED + EASE                    # (easing in and out costs half of each)
ROUND = WORK + TURN + T_ROLL + TURN + WORK + T_ROLL
RUN, WALK = 2.4, 1.2


def rolled(t):
    """m rolled t s into a roll, easing in and out over EASE s."""
    v = SPEED
    if t < EASE:
        return v * t * t / (2 * EASE)
    if t > T_ROLL - EASE:
        r = T_ROLL - t
        return LEN - v * r * r / (2 * EASE)
    return v * EASE / 2 + v * (t - EASE)


def where(t):
    """(m, what, face, k) at t s into his round: face 1 aft, -1 forward, 0 to us (mid-turn)."""
    t %= ROUND
    for what, s in (("type", WORK), ("turn-f", TURN), ("roll-aft", T_ROLL), ("turn-a", TURN), ("print", WORK), ("roll-fwd", T_ROLL)):
        if t < s:
            break
        t -= s
    if what == "type":
        return DESK, what, 1, t
    if what == "turn-f":
        return DESK, what, (1 if t < TURN / 3 else 0 if t < 2 * TURN / 3 else -1), t
    if what == "roll-aft":
        return DESK + rolled(t), what, -1, t
    if what == "turn-a":
        return PRINTER, what, (-1 if t < TURN / 3 else 0 if t < 2 * TURN / 3 else 1), t
    if what == "print":
        return PRINTER, what, 1, t
    return PRINTER - rolled(t), what, 1, t


def plate(d, at, text, col=YEL):
    b = d.textbbox(at, text)
    d.rectangle((b[0] - 2, b[1] - 1, b[2] + 2, b[3] + 1), fill=(20, 20, 28))
    d.text(at, text, fill=col)


def tech(d, x, what, f, k, washed=False):
    """Seated on his chair facing `f` (1 aft, -1 forward, 0 to us): the chair, his legs, white shirt, lanyard, head."""
    w = (lambda c: tuple(int(v * 0.6 + 225 * 0.4) for v in c)) if washed else (lambda c: c)
    d.line((x - 9, FLOOR - 1, x + 9, FLOOR - 1), fill=w(GREY), width=2)
    d.line((x, FLOOR - 2, x, FLOOR - 16), fill=w(GREY), width=2)
    d.rectangle((x - 9, FLOOR - 19, x + 8, FLOOR - 16), fill=w(GREY))
    if f == 0:
        d.rectangle((x - 8, FLOOR - 40, x + 8, FLOOR - 20), fill=w(GREY))
        d.rectangle((x - 6, FLOOR - 40, x + 6, FLOOR - 22), fill=w(WHITE), outline=w(PINK))
        d.line((x - 4, FLOOR - 20, x - 5, FLOOR - 2), fill=w(NAVY), width=3)
        d.line((x + 4, FLOOR - 20, x + 5, FLOOR - 2), fill=w(NAVY), width=3)
        d.line((x, FLOOR - 39, x, FLOOR - 30), fill=w(NAVY), width=1)
        d.ellipse((x - 6, FLOOR - 52, x + 6, FLOOR - 40), outline=w(PINK), width=2)
        return
    d.rectangle((x - 12 * f, FLOOR - 40, x - 9 * f, FLOOR - 18) if f > 0 else (x + 9, FLOOR - 40, x + 12, FLOOR - 18), fill=w(GREY))
    # legs: on a roll, the feet push out in front of him (the way he faces) and pull back, kick after kick
    if what.startswith("roll"):
        s = (k * 3.0) % 1
        foot = x + f * (6 + round(12 * (1 - abs(2 * s - 1))))
    else:
        foot = x + 12 * f
    d.line((x - 4 * f, FLOOR - 21, x + 9 * f, FLOOR - 21), fill=w(NAVY), width=4)
    d.line((x + 9 * f, FLOOR - 21, foot, FLOOR - 2), fill=w(NAVY), width=3)
    body = (x - 7, FLOOR - 40, x + 3, FLOOR - 22) if f > 0 else (x - 3, FLOOR - 40, x + 7, FLOOR - 22)
    d.rectangle(body, fill=w(WHITE), outline=w(PINK))
    d.line((x + 1 * f, FLOOR - 38, x + 2 * f, FLOOR - 30), fill=w(NAVY), width=1)
    d.ellipse((x - 6, FLOOR - 52, x + 6, FLOOR - 40), outline=w(PINK), width=2)
    if what in ("type", "print"):
        d.line((x + f, FLOOR - 34, x + 14 * f, FLOOR - 30), fill=w(PINK), width=2)
    else:
        d.line((x + f, FLOOR - 34, x - 4 * f, FLOOR - 24), fill=w(PINK), width=2)   # (hands on the seat's edge)


def her(d, x, face=-1, mode="stand", k=0.0):
    if mode == "spin":
        d.ellipse((x - 9, FLOOR - 59, x + 9, FLOOR - 1), outline=CYAN, width=2)
        d.line((x, FLOOR - 59, x + (9 if int(k * 6) % 2 else -9), FLOOR - 30), fill=CYAN, width=2)
        return
    if mode == "belly":
        d.rectangle((x - 28, FLOOR - 12, x + 28, FLOOR - 1), outline=CYAN, width=2)
        hx = x - 34 if face < 0 else x + 22
        d.ellipse((hx, FLOOR - 14, hx + 12, FLOOR - 2), outline=CYAN, width=2)
        return
    if mode == "sit":
        d.rectangle((x - 12, FLOOR - 22, x + 10, FLOOR - 1), outline=CYAN, width=2)
        d.ellipse((x - 4, FLOOR - 36, x + 10, FLOOR - 22), outline=CYAN, width=2)
        return
    lift = round(k) if mode == "air" else 0
    d.rectangle((x - 8, FLOOR - 45 - lift, x + 8, FLOOR - 1 - lift), outline=CYAN, width=2)
    d.ellipse((x - 7, FLOOR - 59 - lift, x + 7, FLOOR - 45 - lift), outline=CYAN, width=2)
    d.line((x, FLOOR - 52 - lift, x + 6 * face, FLOOR - 52 - lift), fill=CYAN, width=2)


def main():
    base = Image.open(walk.OUT / "r83-strip.png").convert("RGB")
    x0 = walk.x_of(M0)
    wall = base.getpixel((walk.x_of(64.8) - x0, FLOOR - 70))
    D = ImageDraw.Draw(base)
    # (His chair taken off its place; the printer desk with its printer moved to the PC desks' pitch; the fern gone.)
    cx = walk.x_of(DESK) - x0
    D.rectangle((cx - 14, FLOOR - 40, cx + 14, FLOOR - 1), fill=wall)
    px0 = PRINTER_DESK_NOW - x0
    piece = base.crop((px0 - 15, FLOOR - 50, px0 + 15, FLOOR))
    D.rectangle((px0 - 16, FLOOR - 50, walk.x_of(72.06) - x0 + 14, FLOOR - 1), fill=wall)
    nx = walk.x_of(PRINTER_DESK) - x0
    base.paste(piece, (nx - 15, FLOOR - 50))
    a = round((68.8 - M0) * 48) - 240
    crop = base.crop((a, 0, a + 480, base.height))
    P = lambda m: walk.x_of(m) - x0 - a

    still = crop.copy()
    d = ImageDraw.Draw(still)
    tech(d, P(DESK), "type", 1, 0, washed=True)
    tech(d, P(PRINTER), "print", 1, 0, washed=True)
    tech(d, P(68.6), "roll-aft", -1, 0.1)
    d.line((P(DESK), FLOOR + 6, P(PRINTER), FLOOR + 6), fill=PINK, width=2)
    plate(d, (P(DESK) - 10, FLOOR + 9), f"his round {DESK}-{PRINTER} m, rolling back first both ways", PINK)
    still.resize((960, still.height * 2), Image.NEAREST).save(OUT / "r83-rough.png")

    frames = []
    dt = 0.1

    def scene(label, t0, hx_of, face, touch, after, n, note, at):
        hit = None
        for i in range(n):
            t = t0 + (i if hit is None else hit) * dt
            m, what, f, k = where(t)
            tx = P(m)
            if hit is None and touch(hx_of(i), tx, what):
                hit = i
            fr = crop.copy(); d = ImageDraw.Draw(fr)
            tech(d, tx, what, f, k, washed=what in ("type", "print"))
            if hit is None:
                her(d, hx_of(i), face=face)
            else:
                after(d, tx, i - hit)
                plate(d, (tx + at, FLOOR - 84), note, CYAN)
            plate(d, (4, 4), label)
            frames.append(fr)
        print(label, "hit at frame", hit)

    never = lambda hx, tx, what: False
    # 0. His whole round, she not there.
    scene("0. his round: type, turn, roll aft back first, turn, print, roll forward back first", 0.0, lambda i: -100, -1,
          never, None, round(ROUND / dt), "", 0)
    # 1. He rolls aft at her as she runs forward: 9a.
    scene("1. he rolls aft at her, she runs into him: 9a", WORK + TURN, lambda i: P(73.0) - i * RUN * 48 * dt, -1,
          lambda hx, tx, what: what == "roll-aft" and hx - 8 <= tx + 14,
          lambda d, tx, j: her(d, tx + 24, mode="spin" if j < 14 else "sit", k=j / 10), 40, "head-on: 9a, she spins", 0)
    # 2. He rolls forward, back first, into her back as she walks forward ahead of him: 9e.
    scene("2. he rolls forward into her back: 9e", WORK + TURN + T_ROLL + TURN + WORK - 0.3, lambda i: P(70.6) - i * WALK * 48 * dt, -1,
          lambda hx, tx, what: what == "roll-fwd" and tx - 14 <= hx + 8,
          lambda d, tx, j: her(d, tx - 24 - min(j, 6) * 4, mode="stand" if j < 3 else "belly", face=-1), 40,
          "at her back: 9e, she belly-flops", -110)
    # 3. She runs aft into him as he rolls away from her, aft: 9d.
    scene("3. she runs aft into him: 9d", WORK + TURN, lambda i: P(64.6) + i * RUN * 48 * dt, 1,
          lambda hx, tx, what: hx + 8 >= tx - 14,
          lambda d, tx, j: her(d, tx - 22 - min(j, 4) * 6, mode="stand" if j < 4 else "sit", face=1), 40,
          "into him: 9d, she bounces off", -120)
    # 4. At the printer, washed, out of her way: she passes in front.
    scene("4. at the printer, side-on, washed: she passes in front", WORK + TURN + T_ROLL + TURN, lambda i: P(73.6) - i * RUN * 48 * dt, -1,
          never, None, 30, "", 0)
    # 5. Her hop over him rolling at her.
    t0 = WORK + TURN
    meet = next(i for i in range(60) if P(73.6) - i * RUN * 48 * dt <= P(where(t0 + i * dt)[0]))
    for i in range(meet + 12):
        x = P(73.6) - i * RUN * 48 * dt
        arc = 65 * (1 - ((i - meet) / 8) ** 2) if meet - 8 <= i <= meet + 8 else 0
        m, what, f, k = where(t0 + i * dt)
        fr = crop.copy(); d = ImageDraw.Draw(fr)
        tech(d, P(m), what, f, k)
        her(d, x, mode="air" if arc else "stand", k=arc)
        plate(d, (4, 4), "5. a hop over him rolling (his top 52 px over the floor)")
        frames.append(fr)

    pick = frames[::6]
    sheet = Image.new("RGB", (480 * 4 + 12, ((len(pick) + 3) // 4) * (crop.height + 4)), (255, 255, 255))
    for n, fr in enumerate(pick):
        sheet.paste(fr, ((n % 4) * 484, (n // 4) * (crop.height + 4)))
    sheet.save(OUT / "r83-rough-frames.png")
    frames = [fr.resize((960, fr.height * 2), Image.NEAREST) for fr in frames]
    frames[0].save(OUT / "r83-rough.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
    print(OUT / "r83-rough.gif", len(frames), "round", round(ROUND, 1), "s; a roll", round(T_ROLL, 2), "s")


if __name__ == "__main__":
    main()
