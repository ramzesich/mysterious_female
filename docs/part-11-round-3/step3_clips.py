"""Step 3's two clips, each over its own spot in the running game's picture, for the user's approval before they are
placed: the husband pacing with his phone at Restaurant Reservations (35), and the wheel of parmesan rolling with the
ship in La Cucina (36: the user, 2026-11-29, "A wheel of parmesan"). Run from the repo's root:

    python docs/part-11-round-3/step3_clips.py

Into docs/part-11-round-3/clips/ (the GIFs, a sheet of the wheel's frames) and
assets/source/things/tries/step3/wheel/ (the wheel's sixteen pictures, not yet among the game's things).

**The wheel turns by rule** (as the gym's balls, tools/build_gym_ball.py: "The balls have lines, so they should turn.
The light has to stay still"): the generated disc's outline, rim and shading stay as they are in every frame; its
stamped ring of dots and its paper label are taken off its face and drawn again at each of sixteen angles of a turn."""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import exact_x  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "clips"
OUT.mkdir(exist_ok=True)
T = ROOT / "assets/source/things/tries/step3"
P = ROOT / "assets/source/people"
S = "window.__ship"
N = 16
FACE, SHADE, DOT, LABEL, INK, EDGE = (0xd6, 0xb6, 0x6b), (0xcd, 0xa9, 0x66), (0x7a, 0x49, 0x47), (0xda, 0xd1, 0xc3), (0x61, 0x61, 0x6a), (0xa3, 0x98, 0x8f)
RING_COLOURS = {(0x7a, 0x49, 0x47), (0xac, 0x87, 0x67), (0x85, 0x56, 0x4e), (0x95, 0x6a, 0x5a)}
LABEL_COLOURS = {(0xa3, 0x98, 0x8f), (0xda, 0xd1, 0xc3), (0x61, 0x61, 0x6a), (0x50, 0x51, 0x5b), (0xcb, 0xc0, 0xb4), (0xb3, 0xa7, 0x9c), (0xb3, 0xa1, 0x85)}


def wheel_frames():
    im = Image.open(T / "cheese.png").convert("RGBA")
    im = im.crop(im.getbbox())
    w, h = im.size
    cx, cy = (w - 1) / 2, (h - 1) / 2
    bare = im.copy()
    px = bare.load()
    for y in range(h):
        for x in range(w):
            p = px[x, y]
            r = math.hypot(x - cx, y - cy)
            # (The face's own marks off: the dotted ring, 5 to 8 px out, and the label; the rim and outline stay.)
            if p[3] and ((p[:3] in RING_COLOURS and 4.5 < r < 8.2) or p[:3] in LABEL_COLOURS):
                px[x, y] = (SHADE if x > cx + 3 and r > 5 else FACE) + (255,)
    out = []
    for i in range(N):
        a = 2 * math.pi * i / N
        f = bare.copy()
        q = f.load()
        for k in range(9):                     # the stamped ring: nine dots, 6.6 px out
            t = a + 2 * math.pi * k / 9
            x, y = round(cx + 6.6 * math.cos(t)), round(cy + 6.6 * math.sin(t))
            if q[x, y][3]:
                q[x, y] = DOT + (255,)
        # the label: a 5 x 4 paper patch 2.6 px from the middle, turned with the wheel, a line of print across it
        lx, ly = cx + 2.6 * math.cos(a + math.pi), cy + 2.6 * math.sin(a + math.pi)
        for y in range(h):
            for x in range(w):
                u = (x - lx) * math.cos(a) + (y - ly) * math.sin(a)
                v = -(x - lx) * math.sin(a) + (y - ly) * math.cos(a)
                if abs(u) <= 2.3 and abs(v) <= 2.8 and q[x, y][3] and math.hypot(x - cx, y - cy) < 6:
                    q[x, y] = (INK if abs(u) < 0.6 and abs(v) < 1.9 else LABEL) + (255,)
        out.append(f)
    (T / "wheel").mkdir(exist_ok=True)
    for i, f in enumerate(out):
        f.save(T / "wheel" / f"{i:02d}.png")
    sheet = Image.new("RGBA", (N * (w + 2) + 2, h + 4), (233, 223, 204, 255))
    for i, f in enumerate(out):
        sheet.paste(f, (2 + i * (w + 2), 2), f)
    sheet.resize((sheet.width * 6, sheet.height * 6), Image.NEAREST).save(OUT / "wheel-frames.png")
    return out, w / 2


def walk_frames(folder):
    return [Image.open(f).convert("RGBA") for f in sorted(folder.glob("*.png"), key=lambda q: int(q.stem))]


def main():
    wheel, radius = wheel_frames()
    pacer = walk_frames(P / "res_pacer/walk")
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play", start=None)
        b.wait(1.0)
        b.eval(f"{S}.player.setAlpha(0)")
        K = 2
        # 36: the wheel, to and fro over 160.6 to 163.4 m as the ship rolls (the rollers' own motion: fastest in the
        # middle, 0.9 m/s; a round in 9.8 s), turning by the px it has rolled.
        m0, m1 = 158.6, 165.4
        bare = walk.panorama(b, 5, m0, m1)
        mid, half, period = (162.0 - m0) * 48, 1.4 * 48 - radius, 9.8
        shots = []
        for i in range(98):
            t = i * 0.1
            x = mid - half * math.cos(2 * math.pi * t / period)
            f = wheel[int(round(x / (2 * math.pi * radius) * N)) % N]
            shot = bare.copy()
            shot.paste(f, (round(x - f.width / 2), walk.TOP - f.height), f)
            shots.append(shot.resize((shot.width * K, shot.height * K), Image.NEAREST))
        shots[0].save(OUT / "wheel-rolls.gif", save_all=True, append_images=shots[1:], duration=100, loop=0, disposal=2)
        print(OUT / "wheel-rolls.gif", len(shots))
        # 35: he paces 135.2 to 138.6 m at half a metre a second, his planted foot 4.5 px a frame (187 ms a frame), a
        # stop and a turn at each end.
        m0, m1 = 133.6, 141.6
        bare = walk.panorama(b, 5, m0, m1)
        x0, x1 = (135.2 - m0) * 48, (138.6 - m0) * 48
        stand = Image.open(P / "res_pacer/stand.png").convert("RGBA")
        shots, i = [], 0

        def put(im, x, flip):
            im = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
            box = im.getbbox()
            shot = bare.copy()
            shot.paste(im, (round(x - (box[0] + box[2]) / 2), walk.TOP - box[3]), im)
            shots.append(shot.resize((shot.width * K, shot.height * K), Image.NEAREST))

        for way in (1, -1):
            x = x0 if way > 0 else x1
            while (x1 - x) * way > 0 if way > 0 else x > x0:
                put(pacer[i % len(pacer)], x, way < 0)
                x += way * 4.5
                i += 1
            for _ in range(5):
                put(stand, x, way < 0)
        shots[0].save(OUT / "pacer-walk.gif", save_all=True, append_images=shots[1:], duration=187, loop=0, disposal=2)
        print(OUT / "pacer-walk.gif", len(shots))
        shots[3].save(OUT / "pacer-walk-still.png")
        print(b.errors[-2:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
