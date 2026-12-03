"""Rows 85 and 86, the sleepwalker and his cabin, roughed moving before any art (docs/fill-method.md part 3; the user's
plan, 2026-12-03, `docs/part-11-round-3-log.md`'s section "85 and 86: the sleepwalker, the user's plan").

Flat shapes on the game's own picture of deck 6's cabin corridor (`tools/walk.py strip 6 50 70 --name r86`): him wrapped
in the ship's white duvet heaped over his head, his face peeking out, blue striped pyjamas at his front, bare feet, arms
out, the duvet's end dragging a metre behind him; shuffling to and fro on a round centred on his cabin door (60.9 m),
turning so that neither he nor the duvet's end ever reaches the cafe's glass door (its frame at 63.96 m; approved),
his forward end at 55.4 m (the user's A);
the two pillows by his door (/_, washed, passable). Cases:
  0  his round
  1  from aft, she walks into him: the bounce (10f)
  2  her hop at him: not cleared (his top over her feet's highest), knocked back, she lands in front of him
  3  her cry: he starts, yawns, stands aside washed 3 s; she walks past in front
  4  a tangerine rolls past him
  5  his cabin, from forward: she waits until he shuffles away from his door, goes in (E), E at the alarm clock: it rings
     loudly; she is held until he comes in at the door, yawning, washed; he lies down and sleeps; the ringing stops by
     itself; she goes out (E); 5 s after, he sleepwalks out to his round again
Into docs/part-11-round-3/deck6/r86-rough.gif (2x, 10 a second) and r86-rough-frames.png (every eighth frame).

    python tools/walk.py strip 6 50 70 --query "?reset&play&did=bb1,lunch,bb_lift" --name r86
    python docs/part-11-round-3/deck6/r86_rough.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import walk  # noqa: E402

OUT = Path(__file__).resolve().parent
FLOOR = walk.TOP
M0 = 50
PINK, CYAN, YEL, NAVY, WHITE, SKIN, BLUE, ORANGE, RED = (255, 0, 200), (0, 230, 255), (255, 255, 0), (40, 50, 110), \
    (245, 245, 245), (252, 167, 144), (80, 120, 230), (255, 150, 20), (230, 60, 60)
DOOR, GLASS = 60.9, 60.9 + 147 / 48         # (the glass door's frame at the floor, measured in the picture: 63.96 m)
TAIL, HALF, ARMS, TOP = 48, 9, 12, 68          # px: the duvet's end behind him, his half width, arms out, his top
SPEED, TURN = 0.6, 0.6                         # m/s shuffling; s a turn
RUN, WALK = 2.9, 1.4                           # her, m/s
AFT_TURN = GLASS - (HALF + TAIL + 6) / 48      # (his middle where he turns: the duvet's end 6 px short of the glass)
FWD_TURN = 55.4                                # (the user's choice A, 2026-12-03: "Stretch his route further to the left")
LEG = (AFT_TURN - FWD_TURN) / SPEED
ROUND = 2 * (LEG + TURN)
DT = 0.1


def where(t):
    """(m, face) at t s into his round from its forward end, setting off aft: face 1 aft, -1 forward, 0 turning."""
    t %= ROUND
    if t < LEG:
        return FWD_TURN + SPEED * t, 1
    t -= LEG
    if t < TURN:
        return AFT_TURN, 0
    t -= TURN
    if t < LEG:
        return AFT_TURN - SPEED * t, -1
    return FWD_TURN, 0


def pillows(d, px, wsh):
    """The two pillows (/_): one lying on the floor, 22 x 7, the other's left end on the floor forward of it, leaning on
    its top's forward corner."""
    edge = wsh((120, 120, 140))
    d.rounded_rectangle((px - 12, FLOOR - 8, px + 10, FLOOR - 1), 3, fill=wsh(WHITE), outline=edge)
    import math
    fx, fy = px - 22, FLOOR - 1                        # (its foot on the floor)
    cx, cy = px - 12, FLOOR - 8                        # (the lying one's top forward corner, under it)
    L, T = 22, 6
    ux, uy = (cx - fx), (cy - fy)
    n = math.hypot(ux, uy); ux, uy = ux / n, uy / n
    vx, vy = uy, -ux                                   # (its thickness, up off the line)
    vx, vy = -abs(vx), -abs(vy)
    pts = [(fx, fy), (fx + L * ux, fy + L * uy), (fx + L * ux + T * vx, fy + L * uy + T * vy), (fx + T * vx, fy + T * vy)]
    d.polygon([(round(x), round(y)) for x, y in pts], fill=wsh(WHITE), outline=edge)


def plate(d, at, text, col=YEL):
    b = d.textbbox(at, text)
    d.rectangle((b[0] - 2, b[1] - 1, b[2] + 2, b[3] + 1), fill=(20, 20, 28))
    d.text(at, text, fill=col)


def walker(d, x, f, wall, washed=False, k=0.0):
    """Him in his duvet, facing `f` (1 aft, -1 forward, 0 to us); `k` his shuffle's phase."""
    w = (lambda c: tuple(int(v * 0.6 + wc * 0.4) for v, wc in zip(c, wall))) if washed else (lambda c: c)
    bob = 1 if int(k * 4) % 2 else 0
    if f == 0:
        # Turned to us: the duvet's end swung round under him, both sides.
        d.polygon([(x - HALF - 20, FLOOR - 1), (x + HALF + 20, FLOOR - 1), (x + HALF, FLOOR - 24), (x - HALF, FLOOR - 24)], fill=w(WHITE), outline=w(PINK))
        d.rectangle((x - HALF, FLOOR - 56, x + HALF, FLOOR - 2), fill=w(WHITE), outline=w(PINK))
        d.rectangle((x - 3, FLOOR - 46, x + 3, FLOOR - 14), fill=w(BLUE))
        d.ellipse((x - 11, FLOOR - TOP, x + 11, FLOOR - 50), fill=w(WHITE), outline=w(PINK))
        d.rectangle((x - 4, FLOOR - 56, x + 4, FLOOR - 49), fill=w(SKIN))
        return
    back = x - HALF * f
    d.polygon([(back, FLOOR - 30), (back, FLOOR - 1), (back - TAIL * f, FLOOR - 1), (back - (TAIL - 8) * f, FLOOR - 5)], fill=w(WHITE), outline=w(PINK))
    d.rectangle((x - HALF, FLOOR - 56 - bob, x + HALF, FLOOR - 2), fill=w(WHITE), outline=w(PINK))
    d.rectangle((x + 3 * f, FLOOR - 46, x + 7 * f, FLOOR - 10) if f > 0 else (x - 7, FLOOR - 46, x - 3, FLOOR - 10), fill=w(BLUE))
    d.ellipse((x - 11, FLOOR - TOP - bob, x + 11, FLOOR - 50 - bob), fill=w(WHITE), outline=w(PINK))
    fx = (x + 4, x + 9) if f > 0 else (x - 9, x - 4)
    d.rectangle((fx[0], FLOOR - 56 - bob, fx[1], FLOOR - 49 - bob), fill=w(SKIN))
    d.line((x + 6 * f, FLOOR - 42, x + (HALF + ARMS) * f, FLOOR - 43), fill=w(SKIN), width=3)
    d.rectangle((x + 2 * f, FLOOR - 3, x + 8 * f, FLOOR - 1) if f > 0 else (x - 8, FLOOR - 3, x - 2, FLOOR - 1), fill=w(SKIN))


def lying(d, x0, wall):
    w = lambda c: tuple(int(v * 0.6 + wc * 0.4) for v, wc in zip(c, wall))
    d.rounded_rectangle((x0 + 6, FLOOR - 38, x0 + 74, FLOOR - 26), 5, fill=w(WHITE), outline=w(PINK))
    d.rectangle((x0 + 62, FLOOR - 38, x0 + 70, FLOOR - 31), fill=w(SKIN))
    plate(d, (x0 + 30, FLOOR - 56), "zzz", (200, 200, 255))


def her(d, x, face=-1, mode="stand", k=0.0):
    if mode == "sit":
        d.rectangle((x - 12, FLOOR - 22, x + 10, FLOOR - 1), outline=CYAN, width=2)
        d.ellipse((x - 4, FLOOR - 36, x + 10, FLOOR - 22), outline=CYAN, width=2)
        return
    lift = round(k)
    d.rectangle((x - 8, FLOOR - 45 - lift, x + 8, FLOOR - 1 - lift), outline=CYAN, width=2)
    d.ellipse((x - 7, FLOOR - 59 - lift, x + 7, FLOOR - 45 - lift), outline=CYAN, width=2)
    d.line((x, FLOOR - 52 - lift, x + 6 * face, FLOOR - 52 - lift), fill=CYAN, width=2)


def main():
    base = Image.open(walk.OUT / "r86-strip.png").convert("RGB")
    x0 = walk.x_of(M0)
    wall = base.getpixel((walk.x_of(DOOR - 1.6) - x0, FLOOR - 70))
    a = walk.x_of(59.3) - x0 - 240               # (the view: 54.3 to 64.3 m, his whole round and the glass door)
    crop = base.crop((a, 0, a + 480, base.height))
    P = lambda m: round(walk.x_of(m) - x0 - a)
    D = ImageDraw.Draw(crop)
    # The two pillows by his door (/_), washed as the place's props.
    wsh = lambda c: tuple(int(v * 0.8 + wc * 0.2) for v, wc in zip(c, wall))
    px = P(DOOR) - 36                          # (clear of the open door's 34 px)
    pillows(D, px, wsh)
    # His door ajar (the game's own open cabin door, as the corridor washes it).
    import json
    atlas = Image.open(ROOT / "assets/ship/ship.png").convert("RGBA")
    fr_ = json.loads((ROOT / "assets/ship/ship.json").read_text(encoding="utf8"))["frames"]
    g = fr_["door-cabin-ajar-bg"]["frame"]
    ajar = atlas.crop((g["x"], g["y"], g["x"] + g["w"], g["y"] + g["h"]))
    crop.paste(ajar, (P(DOOR) - ajar.width // 2, FLOOR - ajar.height), ajar)
    frames = []

    def frame(t, label, extra=None, his=True, hw=False, hx=None, hf=None):
        fr = crop.copy(); d = ImageDraw.Draw(fr)
        m, f = where(t)
        if his:
            walker(d, P(m) if hx is None else hx, f if hf is None else hf, wall, washed=hw, k=t)
        if extra:
            extra(d, m)
        plate(d, (4, 4), label)
        frames.append(fr)
        return m, f

    # 0. His round.
    for i in range(round(ROUND / DT)):
        frame(i * DT, f"0. his round: {FWD_TURN:.1f} to {AFT_TURN:.1f} m, turning short of the glass door")

    # 1. From aft she walks into him as he shuffles aft at her: the bounce.
    t0, sx, hit = 1.0, P(GLASS) + 4, None
    for i in range(36):
        m, f = where(t0 + i * DT)
        x = sx - i * WALK * 48 * DT if hit is None else P(m) + HALF + ARMS + 14
        if hit is None and x - 8 <= P(m) + HALF + ARMS:
            hit = i
        frame(t0 + (i if hit is None else hit) * DT, "1. from aft she walks into him: the bounce (10f), then her checkpoint",
              lambda d, m, x=x, j=i: her(d, x, -1, "stand" if hit is None else "sit") or (hit is not None and plate(d, (x - 30, FLOOR - 84), "10f: she bounces off", CYAN)))

    # 2. Her hop at him from aft as he shuffles aft at her: her feet never over his top; she meets his arms and is
    # knocked back, down in front of him.
    t0 = 0.5
    x, lift, vy, hit, took = P(GLASS) - 12, 0.0, 0.0, None, False
    for i in range(34):
        m, f = where(t0 + i * DT)
        front = P(m) + HALF + ARMS
        if hit is None:
            x -= RUN * 48 * DT
            if not took and x - front < 60:
                took, vy = True, 65 * 2 / 0.45
            if took:
                lift = max(0.0, lift + vy * DT)
                vy -= 65 * 2 / 0.45 / 0.45 * DT
                if x - 8 <= front + 2 and lift < TOP:
                    hit, x = i, front + 10
        else:
            x = min(x + 7, front + 70)
            lift = max(0.0, lift - 14)
        note = None if hit is None else "knocked back: his top over her feet"
        frame(t0 + i * DT, f"2. a hop at him: her feet rise 65 px, his top {TOP}: knocked back, down in front of him",
              lambda d, m, x=x, lift=lift, note=note: her(d, x, -1, "air", lift) or (note and plate(d, (x - 40, FLOOR - 96), note, CYAN)))

    # 3. Her cry: he starts, yawns, stands aside washed 3 s; she walks past in front.
    t0 = 2.0
    m0, _ = where(t0)
    hx = P(m0)
    for i in range(55):
        x = hx + 70 if i < 8 else hx + 70 - (i - 8) * WALK * 48 * DT
        if i < 8:
            frame(t0, "3. her cry: he starts, yawns and stands aside 3 s, washed; she walks past",
                  lambda d, m, x=x, i=i: her(d, x) or (i >= 2 and plate(d, (x - 30, FLOOR - 84), "Kisiunichka!!!", CYAN)))
        elif i < 12:
            frame(t0, "3. her cry: he starts, yawns and stands aside 3 s, washed; she walks past",
                  lambda d, m, x=x: her(d, x) or plate(d, (hx - 4, FLOOR - TOP - 16), "!" if i < 10 else "yawn", YEL), hx=hx, hf=0)
        else:
            frame(t0, "3. her cry: he starts, yawns and stands aside 3 s, washed; she walks past",
                  lambda d, m, x=x: her(d, x), hw=True, hx=hx, hf=0)

    # 4. A tangerine rolls past him.
    t0 = 3.0
    m0, _ = where(t0)
    for i in range(30):
        tx = P(m0) + 90 - i * 9
        frame(t0 + i * DT, "4. a tangerine rolls past him",
              lambda d, m, tx=tx: her(d, P(m0) + 110) or d.ellipse((tx - 3, FLOOR - 7, tx + 3, FLOOR - 1), fill=ORANGE))

    # 5. His cabin, from forward.
    room = (P(DOOR) - 144, FLOOR - 144, P(DOOR) + 144, FLOOR)
    bed = P(DOOR) + 40
    shelf = (P(DOOR) + 122, FLOOR - 44, P(DOOR) + 140, FLOOR - 40)
    clock = (shelf[0] + 5, FLOOR - 52)

    def cabin(d, ringing=False, sleeping=False):
        d.rectangle(room, fill=(214, 200, 180), outline=PINK)
        plate(d, (room[0] + 6, room[1] + 6), "his cabin (a new picture), in the corridor's place", PINK)
        d.rectangle((P(DOOR) - 14, FLOOR - 74, P(DOOR) + 14, FLOOR), outline=(120, 80, 60), width=2)
        d.rectangle((bed, FLOOR - 26, bed + 80, FLOOR - 1), fill=(240, 240, 240), outline=PINK)
        d.rectangle((bed + 74, FLOOR - 48, bed + 82, FLOOR - 1), fill=(150, 110, 80))
        d.rectangle(shelf, fill=(150, 110, 80))
        d.rectangle((clock[0], clock[1], clock[0] + 8, clock[1] + 8), fill=RED if ringing else (200, 60, 60), outline=(40, 20, 20))
        if ringing:
            for r in (6, 10):
                d.arc((clock[0] - r + 4, clock[1] - r + 4, clock[0] + r + 4, clock[1] + r + 4), 200, 340, fill=YEL, width=2)
            plate(d, (clock[0] - 30, clock[1] - 26), "RRRING!", YEL)
        if sleeping:
            lying(d, bed, (214, 200, 180))

    L5 = "5. his cabin, from forward: behind him, in as he is past his door; the alarm, he comes in, sleeps; out, 5 s"
    t = 0.0
    while where(t)[1] != 1 or where(t)[0] < 57.5:
        t += DT
    # She follows him aft, behind his duvet's end, until he is past his door; then she walks to it.
    while True:
        m, f = where(t)
        x = P(m) - HALF - TAIL - 16
        if m > DOOR + 0.4:
            break
        frame(t, L5, lambda d, m, x=x: her(d, x, 1))
        t += DT
    while x < P(DOOR):
        frame(t, L5, lambda d, m, x=x: her(d, x, 1))
        x += WALK * 48 * DT
        t += DT
    frame(t, L5, lambda d, m: her(d, P(DOOR), 1) or plate(d, (P(DOOR) - 4, FLOOR - 84), "E", CYAN))
    # Inside: to the clock.
    x = P(DOOR)
    while x < clock[0] - 6:
        frame(t, L5, lambda d, m, x=x: cabin(d) or her(d, x, 1), his=False)
        x += WALK * 48 * DT
    for i in range(4):
        frame(t, L5, lambda d, m, x=x, i=i: cabin(d, ringing=i > 1) or her(d, x, 1) or (i < 2 and plate(d, (x - 4, FLOOR - 84), "E", CYAN)), his=False)
    # Held while it rings; he comes in at the door, yawning, washed, to his bed, lies down.
    for i in range(30):
        def scene(d, m, i=i):
            cabin(d, ringing=i < 26, sleeping=i >= 20)
            her(d, x, 1)
            if 6 <= i < 20:
                hx = P(DOOR) + min(i - 6, 9) * 6
                walker(d, hx, 1, (214, 200, 180), washed=True, k=i / 10)
                if i < 12:
                    plate(d, (hx - 10, FLOOR - TOP - 16), "yawn", YEL)
            plate(d, (x - 40, FLOOR - 100), "held" if i < 6 else "held until he is in" if i < 20 else "hers again", CYAN)
        frame(t, L5, scene, his=False)
    # She goes out (E); he sleeps inside; 5 s after she has left he sleepwalks out to his round.
    while x > P(DOOR):
        frame(t, L5, lambda d, m, x=x: cabin(d, sleeping=True) or her(d, x, -1), his=False)
        x -= WALK * 48 * DT
    left = 0
    x = P(DOOR)
    for i in range(80):
        out = i >= 50
        hx = P(DOOR) + max(0, i - 50) * SPEED * 48 * DT
        frame(t, L5, lambda d, m, x=x, i=i, hx=hx: her(d, x, 1) or plate(d, (P(DOOR) - 40, FLOOR - 100), f"{max(0, 5 - i / 10):.1f} s" if i < 50 else "out again", YEL),
              his=out, hx=hx, hf=1)
        x += RUN * 48 * DT if i < 30 else 0
    pick = frames[::8]
    sheet = Image.new("RGB", (480 * 4 + 12, ((len(pick) + 3) // 4) * (crop.height + 4)), (255, 255, 255))
    for n, fr in enumerate(pick):
        sheet.paste(fr, ((n % 4) * 484, (n // 4) * (crop.height + 4)))
    sheet.save(OUT / "r86-rough-frames.png")
    big = [fr.resize((960, fr.height * 2), Image.NEAREST) for fr in frames]
    big[0].save(OUT / "r86-rough.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
    print(len(frames), "frames; turns at", round(FWD_TURN, 2), round(AFT_TURN, 2), "m; a round", round(ROUND, 1), "s")


if __name__ == "__main__":
    main()
