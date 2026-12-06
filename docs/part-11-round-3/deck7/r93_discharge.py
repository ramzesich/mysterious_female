"""Row 93's discharge, three looks (2026-12-06; the user: "The discharge has to look a bit differently from the one that we
already have, it has to cover a narrower area, clear of the sitting neighbors"; the place approved, "Good": the ladder and
the man centred on the middle empty seat, 11373, the lamp flush under the ceiling at 11384). Over the renderer's picture
of the spot (the deck 4 electrician standing in, the ladder and the lamp drawn by rule), each a loop of 2 s: 0.8 s of
sparks falling from the lamp (the tell), 1.2 s of the discharge.
AT a single warm bolt, yellow and white, a splash where it strikes; AU two violet threads twisting round each other in a
faint column, a ring on the floor; AV a straight thin beam with pulses running down it, a flash at the floor.
(The board's on deck 4, for comparison: two or three blue-and-white bolts fanned out over 1.9 m, branching.)
Round 2: AT beside AT made over (`at2_look`), into r93-discharge-2.gif and .png.
Into docs/part-11-round-3/deck7/r93-discharge.gif and .png.

    python docs/part-11-round-3/deck7/r93_discharge.py"""
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
SEAT_MID, LAMP = 11373, 11384
BOX = (SEAT_MID - 90, D7 - 150, SEAT_MID + 90, D7 + 4)
FPS, TELL, N = 15, 12, 30


def base():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(224.0)}, y: {D7}, route: 'inside'}})")
        b.wait(1.0)
        b.eval(f"{S}.player.setAlpha(0)")
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({SEAT_MID}, {D7 - 72}); }})()")
        b.advance(0.3, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    img = img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))).convert("RGBA")
    d = ImageDraw.Draw(img)
    fy, cy = D7 - BOX[1], (D7 - 128) - BOX[1]
    man = Image.open(ROOT / "assets/source/people/electrician/stand.png").convert("RGBA")
    man = man.crop(man.getbbox())
    mx, top = SEAT_MID - BOX[0], fy - 58
    alu, dark = (196, 204, 214), (110, 118, 132)
    d.line([(mx - 6, top), (mx - 15, fy - 1)], fill=alu, width=2)
    d.line([(mx + 6, top), (mx + 15, fy - 1)], fill=dark, width=2)
    d.rectangle([mx - 8, top - 2, mx + 8, top], fill=alu)
    for k in range(1, 5):
        y = top + k * 11
        w = 6 + 9 * (y - top) / 58
        d.line([(mx - w, y), (mx - w + 5, y)], fill=alu, width=1)
    img.alpha_composite(man, (mx - man.width // 2, top - 2 - man.height))
    lx = LAMP - BOX[0]
    d.rectangle([lx - 7, cy, lx + 7, cy + 3], fill=(150, 150, 160))
    d.rectangle([lx - 5, cy + 4, lx + 5, cy + 5], fill=(110, 110, 120))
    d.rectangle([lx - 3, cy + 6, lx + 3, cy + 7], fill=(255, 240, 170))
    return img, lx, cy + 8, fy


def jag(rnd, x, y0, y1, amp, step=5):
    pts = [(x, y0)]
    for y in range(y0 + step, y1, step):
        k = (y - y0) / (y1 - y0)
        pts.append((x + round((rnd.random() * 2 - 1) * amp * math.sqrt(math.sin(math.pi * k))), y))
    pts.append((x, y1))
    return pts


class Sparks:
    """The tell: sparks out of the lamp falling with gravity, a short trail, a bounce on the floor."""
    def __init__(self, seed, colour):
        self.rnd, self.colour, self.live = random.Random(seed), colour, []

    def step(self, d, lx, y0, fy, emit):
        if emit:
            for _ in range(self.rnd.choice((1, 2, 2, 3))):
                self.live.append([lx + self.rnd.uniform(-3, 3), y0, self.rnd.uniform(-1.6, 1.6), self.rnd.uniform(-1, 1), 0])
        for s in self.live:
            s[3] = min(s[3] + 0.6, 7.0)      # (a spark falls no faster than 7 px a frame: its trail is drawn 3 px long at most)
            s[0] += s[2]
            s[1] += s[3]
            k = min(1.0, 3.0 / max(1e-6, math.hypot(s[2], s[3])))
            px, py = s[0] - s[2] * k, s[1] - s[3] * k
            if s[1] >= fy - 1:
                s[1], s[3], s[4] = fy - 1, -s[3] * 0.3, s[4] + 1
            d.line([(round(px), round(py)), (round(s[0]), round(s[1]))], fill=self.colour[0])
            d.point((round(s[0]), round(s[1])), fill=self.colour[1])
        self.live = [s for s in self.live if s[4] < 2]


def at_look(rnd, d, ov, lx, y0, fy, f):
    pts = jag(rnd, lx, y0, fy - 1, 4)
    for ox in (-1, 1):
        d.line([(x + ox, y) for x, y in pts], fill=(255, 176, 48))
    d.line(pts, fill=(255, 250, 210))
    for _ in range(4):
        a = rnd.uniform(-2.6, -0.5)
        r = rnd.uniform(3, 7)
        d.line([(lx, fy - 1), (round(lx + math.cos(a) * r), round(fy - 1 + math.sin(a) * r))], fill=(255, 210, 90))
    od = ImageDraw.Draw(ov)
    od.ellipse([lx - 9, y0 - 6, lx + 9, y0 + 6], fill=(255, 230, 150, 90))


def au_look(rnd, d, ov, lx, y0, fy, f):
    od = ImageDraw.Draw(ov)
    od.rectangle([lx - 4, y0, lx + 4, fy - 1], fill=(170, 120, 255, 55))
    ph = f * 0.9
    for k, col in ((0, (200, 160, 255)), (math.pi, (255, 255, 255))):
        pts = [(round(lx + 3.5 * math.sin((y - y0) / 7 + ph + k) + rnd.choice((-1, 0, 0, 1))), y) for y in range(y0, fy, 2)]
        d.line(pts, fill=col)
    w = 6 + (f % 3) * 2
    od.ellipse([lx - w, fy - 3, lx + w, fy + 1], outline=(220, 180, 255, 255))


def av_look(rnd, d, ov, lx, y0, fy, f):
    od = ImageDraw.Draw(ov)
    od.rectangle([lx - 2, y0, lx + 2, fy - 1], fill=(120, 220, 255, 70))
    d.line([(lx, y0), (lx, fy - 1)], fill=(190, 240, 255))
    L = fy - y0
    for k in range(3):
        y = y0 + ((f * 23 + k * L // 3) % L)
        d.rectangle([lx - 1, y - 2, lx + 1, y + 2], fill=(255, 255, 255))
    r = 4 + (f % 2) * 3
    od.ellipse([lx - r * 2, fy - r, lx + r * 2, fy + 1], fill=(160, 235, 255, 140))


def at2_look(rnd, d, ov, lx, y0, fy, f):
    """AT made over (the user: "Let's take AT as a basis. Draw two thinner lines for the discharge instead of one thick. We
    can make them further apart and less straight, also"): two bolts of a white core with one px of orange glow on its
    outer side, out of the lamp's two ends to the floor 9 px either side of it, knees up to 7 px across."""
    for side in (-1, 1):
        x0, x1 = lx + side * 4, lx + side * 9
        n = (fy - 1 - y0) // 5
        pts = []
        for i in range(n + 1):
            k = i / n
            off = 0 if i in (0, n) else (rnd.random() * 2 - 1) * 7 * math.sqrt(math.sin(math.pi * k))
            pts.append((round(x0 + (x1 - x0) * k + off), y0 + round((fy - 1 - y0) * k)))
        d.line([(x + side, y) for x, y in pts], fill=(255, 176, 48))
        d.line(pts, fill=(255, 250, 210))
        for _ in range(2):
            a = rnd.uniform(-2.6, -0.5)
            r = rnd.uniform(3, 6)
            d.line([(x1, fy - 1), (round(x1 + math.cos(a) * r), round(fy - 1 + math.sin(a) * r))], fill=(255, 210, 90))
    od = ImageDraw.Draw(ov)
    od.ellipse([lx - 9, y0 - 6, lx + 9, y0 + 6], fill=(255, 230, 150, 90))


LOOKS = [("AT", at_look, ((255, 150, 40), (255, 245, 200))),
         ("AT, two bolts", at2_look, ((255, 150, 40), (255, 245, 200)))]


def main():
    img, lx, y0, fy = base()
    Z = 3
    panels = []
    for label, look, scol in LOOKS:
        rnd, sp, frames = random.Random(7), Sparks(11, scol), []
        for f in range(N * 2):
            fr = img.copy()
            d = ImageDraw.Draw(fr)
            ov = Image.new("RGBA", fr.size, (0, 0, 0, 0))
            ff = f % N
            sp.step(d, lx, y0, fy, emit=ff < TELL)
            if ff >= TELL:
                look(rnd, d, ov, lx, y0, fy, f)
            fr.alpha_composite(ov)
            frames.append(fr.convert("RGB"))
        panels.append((label, frames))
    w, h = img.width * Z, img.height * Z
    out = []
    for f in range(N * 2):
        sheet = Image.new("RGB", ((w + 8) * len(panels), h + 24), (255, 255, 255))
        sd = ImageDraw.Draw(sheet)
        for i, (label, frames) in enumerate(panels):
            sd.text((i * (w + 8) + 6, 6), label, fill=(0, 0, 0))
            sheet.paste(frames[f].resize((w, h), Image.NEAREST), (i * (w + 8), 22))
        out.append(sheet)
    out[0].save(OUT / "r93-discharge-2.gif", save_all=True, append_images=out[1:], duration=1000 // FPS * 1, loop=0)
    # the still: a tell frame and two discharge frames of each
    still = Image.new("RGB", ((w + 8) * len(panels), (h + 24) * 3), (255, 255, 255))
    for r, f in enumerate((N + 8, N + 16, N + 22)):
        still.paste(out[f], (0, r * (h + 24)))
    still.save(OUT / "r93-discharge-2.png")


if __name__ == "__main__":
    main()
