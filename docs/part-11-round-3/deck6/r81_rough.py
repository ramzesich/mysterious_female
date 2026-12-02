"""Row 81, the Photo Studio's Viking, roughed moving before any art (docs/fill-method.md part 3). The user, 2026-12-02:
"Costume over crew uniform"; he poses "At both ends" of his walk; the pose "Battle cry"; a tangerine: "Hacks at it with his
axe, the tangerine gets cut halfway through, stuck on the axe; the Viking examines the tangerine, while we may pass".

Flat shapes on the game's own picture of the atrium walk (deck 6, 90 to 106 m, `tools/walk.py strip 6 90 106 --name r81`):
his walk from 95.7 m (just aft of the PHOTO SESSION sign) to 100.8 m (in front of the pillar), marching at 0.6 m/s; at
each end the battle cry facing us (axe overhead, shield forward, 2.4 s), she passing in front. Three meetings: she runs
into him marching (the bounce, 10f, she sits); she passes in front of his pose; a tangerine thrown, his chop, the fruit
stuck on the blade, he looks at it (3 s) while she passes. The user on the rough: "When she bounces (from the front,
where his shield is), he simultaneously raises his shield, as if defending himself. Works me, otherwise". Into docs/part-11-round-3/deck6/r81-rough.gif and
r81-rough.png (the layout, still).

    python tools/walk.py strip 6 90 106 --query "?reset&play&did=bb1,lunch,bb_lift" --name r81
    python docs/part-11-round-3/deck6/r81_rough.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import walk  # noqa: E402

OUT = Path(__file__).resolve().parent
FLOOR = walk.TOP
M0 = 90
PINK, CYAN, YEL, ORANGE, GREY, BROWN = (255, 0, 200), (0, 230, 255), (255, 255, 0), (255, 150, 30), (200, 200, 210), (150, 90, 40)
FWD, AFT, SPEED, POSE = 95.7, 100.8, 0.6, 2.4


def px(m, a):
    return round((m - M0) * 48 - a)


def plate(d, at, text, col=YEL):
    b = d.textbbox(at, text)
    d.rectangle((b[0] - 2, b[1] - 1, b[2] + 2, b[3] + 1), fill=(20, 20, 28))
    d.text(at, text, fill=col)


def viking(d, x, face=1, mode="march", step=0.0, k=0.0, fruit=False, washed=False, guard=0.0):
    """face 1 aft (right), -1 forward; mode march / cry (facing us, k the axe's rise) / chop (k the swing) / look."""
    col = tuple(int(c * 0.55 + 230 * 0.45) for c in PINK) if washed else PINK
    f = face
    if mode == "march":
        lift = 8 * abs(((step * 2) % 2) - 1)
        d.line((x, FLOOR - 26, x - 4 * f, FLOOR - 1), fill=col, width=3)
        d.line((x, FLOOR - 26, x + 6 * f, FLOOR - 4 - lift), fill=col, width=3)
    else:
        d.line((x - 4, FLOOR - 26, x - 5, FLOOR - 1), fill=col, width=3)
        d.line((x + 4, FLOOR - 26, x + 5, FLOOR - 1), fill=col, width=3)
    d.rectangle((x - 6, FLOOR - 44, x + 6, FLOOR - 26), outline=col, width=2)
    if mode == "march":
        d.polygon([(x - 6 * f, FLOOR - 44), (x - 13 * f, FLOOR - 22), (x - 5 * f, FLOOR - 24)], outline=BROWN)
    d.ellipse((x - 7, FLOOR - 58, x + 7, FLOOR - 44), outline=col, width=2)
    d.chord((x - 8, FLOOR - 62, x + 8, FLOOR - 48), 180, 360, fill=GREY)
    d.line((x - 8, FLOOR - 56, x - 12, FLOOR - 64), fill=(240, 240, 220), width=2)
    d.line((x + 8, FLOOR - 56, x + 12, FLOOR - 64), fill=(240, 240, 220), width=2)
    if mode == "march":
        up = round(14 * guard)
        d.ellipse((x + (2 + 4 * guard) * f - 8, FLOOR - 44 - up, x + (2 + 4 * guard) * f + 8, FLOOR - 28 - up), outline=BROWN, width=2)
        d.line((x - 2 * f, FLOOR - 42, x - 10 * f, FLOOR - 58), fill=BROWN, width=2)
        d.polygon([(x - 10 * f, FLOOR - 58), (x - 16 * f, FLOOR - 62), (x - 15 * f, FLOOR - 52)], fill=GREY)
    elif mode == "cry":
        d.ellipse((x - 10, FLOOR - 44, x + 4, FLOOR - 28), outline=BROWN, width=2)
        ty = FLOOR - 46 - 26 * k
        d.line((x + 7, FLOOR - 40, x + 9, ty), fill=BROWN, width=2)
        d.polygon([(x + 9, ty), (x + 17, ty - 4), (x + 16, ty + 6)], fill=GREY)
        if k >= 1:
            d.ellipse((x - 2, FLOOR - 50, x + 2, FLOOR - 46), fill=(20, 20, 28))
    else:
        d.ellipse((x - 4 * f - 8, FLOOR - 44, x - 4 * f + 8, FLOOR - 28), outline=BROWN, width=2)
        if mode == "chop":
            hx, hy = x + 6 * f, FLOOR - 40
            tx, ty = x + (6 + 14 * k) * f, FLOOR - 66 + 34 * k
        else:
            hx, hy = x + 5 * f, FLOOR - 38
            tx, ty = x + 14 * f, FLOOR - 54
        d.line((hx, hy, tx, ty), fill=BROWN, width=2)
        d.polygon([(tx, ty), (tx + 7 * f, ty - 3), (tx + 6 * f, ty + 6)], fill=GREY)
        if fruit:
            d.ellipse((tx + 3 * f - 4, ty - 2, tx + 3 * f + 4, ty + 6), fill=ORANGE)


def her(d, x, down=False):
    if down:
        d.rectangle((x - 12, FLOOR - 22, x + 10, FLOOR - 1), outline=CYAN, width=2)
        d.ellipse((x - 4, FLOOR - 36, x + 10, FLOOR - 22), outline=CYAN, width=2)
        return
    d.rectangle((x - 8, FLOOR - 45, x + 8, FLOOR - 1), outline=CYAN, width=2)
    d.ellipse((x - 7, FLOOR - 59, x + 7, FLOOR - 45), outline=CYAN, width=2)


def main():
    base = Image.open(walk.OUT / "r81-strip.png").convert("RGB")
    a = int((98.0 - M0) * 48) - 240
    crop = base.crop((a, 0, a + 480, base.height))
    P = lambda m: px(m, a)

    still = crop.copy()
    d = ImageDraw.Draw(still)
    viking(d, P(FWD), mode="cry", k=1)
    viking(d, P(AFT), mode="cry", k=1)
    viking(d, P(98.2), face=1, step=0.3)
    d.line((P(FWD), FLOOR + 6, P(AFT), FLOOR + 6), fill=PINK, width=2)
    plate(d, (P(FWD) - 10, FLOOR + 9), "his walk 95.7-100.8 m, a battle cry at each end", PINK)
    still.resize((960, still.height * 2), Image.NEAREST).save(OUT / "r81-rough.png")

    frames = []
    run = 2.4 * 48 / 10
    march = SPEED * 48 / 10
    # 1. He marches forward; she runs aft into him: the bounce, she sits.
    hit_at = None
    for i in range(50):
        f = crop.copy(); d = ImageDraw.Draw(f)
        if hit_at is None and P(93.2) + i * run + 14 >= P(AFT) - i * march - 8:
            hit_at = i
        if hit_at is not None:
            j = i - hit_at
            vx = P(AFT) - hit_at * march
            hx = P(93.2) + hit_at * run - min(j, 4) * 8
            her(d, hx, down=j >= 4)
            plate(d, (hx - 40, FLOOR - 84), "the bounce (10f), she sits", CYAN)
        else:
            vx = P(AFT) - i * march
            her(d, P(93.2) + i * run)
        guard = 0.0 if hit_at is None else min(1.0, (i - hit_at + 1) / 2) if i - hit_at < 12 else max(0.0, 1 - (i - hit_at - 12) / 3)
        viking(d, vx, face=-1, step=i / 6 if hit_at is None else hit_at / 6, guard=guard)
        if hit_at is not None and i - hit_at < 12:
            plate(d, (vx - 10, FLOOR - 98), "his shield up", PINK)
        plate(d, (4, 4), "1. she runs into him marching, at his shield")
        frames.append(f)
    # 2. At the forward end he turns to us and cries; she runs past in front, he washed (out of her way).
    for i in range(int(POSE * 10) + 14):
        f = crop.copy(); d = ImageDraw.Draw(f)
        viking(d, P(FWD), mode="cry", k=min(1.0, i / 5), washed=True)
        her(d, P(103.0) - i * run)
        plate(d, (4, 4), "2. his battle cry at the end, facing us: she passes in front")
        frames.append(f)
    # 3. Marching aft; a tangerine thrown at his feet: he chops, it sticks on the blade, he looks at it (3 s); she passes.
    vx = P(97.0)
    for i in range(70):
        f = crop.copy(); d = ImageDraw.Draw(f)
        tx = P(95.0) + min(i, 8) * ((vx + 14 - P(95.0)) / 8)
        if i < 8:
            viking(d, vx - (8 - i) * march, face=1, step=i / 6)
            arc = 16 - (i - 4) ** 2
            d.ellipse((tx - 3, FLOOR - 40 - arc, tx + 3, FLOOR - 34 - arc), fill=ORANGE)
            her(d, P(95.0))
        elif i < 12:
            viking(d, vx, face=1, mode="chop", k=(i - 8) / 3, fruit=i >= 11)
            if i < 11:
                d.ellipse((tx - 3, FLOOR - 7, tx + 3, FLOOR - 1), fill=ORANGE)
            her(d, P(95.0))
        elif i < 42:
            viking(d, vx, face=1, mode="look", fruit=True, washed=True)
            plate(d, (vx - 30, FLOOR - 84), "he looks at the fruit on his axe", PINK)
            her(d, P(95.0) + max(0, i - 14) * run)
        else:
            viking(d, vx + (i - 42) * march, face=1, step=i / 6)
            her(d, min(P(95.0) + (i - 14) * run, 520))
        plate(d, (4, 4), "3. a tangerine: the chop, stuck on the axe; she passes")
        frames.append(f)
    frames = [fr.resize((960, fr.height * 2), Image.NEAREST) for fr in frames]
    frames[0].save(OUT / "r81-rough.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
    print(OUT / "r81-rough.gif", len(frames))


if __name__ == "__main__":
    main()
