"""The chip machine's round as the game will play it, over the game's own shot of the spot (`spot.png`), for the review:
her pull (`preview.SEQ`), the reels spinning and stopping one by one (`slot-reels`), a loss (a mix) and a win (three
sevens), the lights, the chips poured out of the right machine's tray (each out in an arc, a bounce, a roll to where it
lies, as the jackpot's tangerines), lying 4 s, flickering, gone; the next pull's wait counted from the reels' stop
after a loss and from the chips going after a win (the user, 2026-12-06). One clock: every picture a function of it.
Writes `%TEMP%/bumbusik-playtest/slotlady/round.gif` and a strip of moments."""
import json
import math
import os
import random
from pathlib import Path

from PIL import Image, ImageDraw

import preview as P

HERE = Path(__file__).parent
T = Path(os.environ.get("TEMP", ".")) / "bumbusik-playtest" / "slotlady"
A = P.A
M = json.load(open(A / "jackpot.json"))
X0, Y0 = 282, 103                      # the pair's top left in the shot
FLOOR = Y0 + 61                        # the floor's row under it (the pair stands on it)
MID = X0 + 29                          # the pair's middle (the spill's middle, the def's x)
HALF = 43                              # half the spill (0.9 m)
TRAY = (X0 + M["tray"][0] + 8, Y0 + M["tray"][1])   # the right machine's tray, its middle
WASH, WALL = 0.12, (0xE9, 0xDF, 0xCC)

# The clock (ms), as the config will have it.
SLOT = dict(reelMs=60, spinMs=900, stopMs=400, lightsMs=150, lightsFor=1500, pourAfter=200, pourEvery=12, chips=60,
            out=350, hop=5, bounce=180, up=2, roll=220, lie=4000, flicker=700, wait=1500)
CHIP_COLOURS = [(0xE8, 0x3B, 0x3B), (0x4D, 0x9B, 0xE6), (0x1E, 0xBC, 0x73), (0xF3, 0xEC, 0xDD), (0xF9, 0xC2, 0x2B)]


def washed(im):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a:
                px[x, y] = (round(r + (WALL[0] - r) * WASH), round(g + (WALL[1] - g) * WASH), round(b + (WALL[2] - b) * WASH), a)
    return im


# The pull's frames by time: (her picture, the knob's px), and the moment she lets go (back 1).
PULL, t, LETGO = [], 0, None
for clip, i, d, ms in P.SEQ[:-1]:
    if (clip, i) == ("back", 1):
        LETGO = t
    PULL.append((t, ms, clip, i, d))
    t += ms
PULL_MS = t
LADY = {(c, i): washed(Image.open(HERE / c / f"{i}.png").convert("RGBA")) for _, _, c, i, _ in PULL}
STAND = LADY[("reach", 0)]


def plan():
    """The round: (start of a pull, outcome) one after another, each pull's wait counted as the user said."""
    pulls, t = [], 600
    for outcome in ("lose1", "win"):
        pulls.append((t, outcome))
        stopped = t + LETGO + SLOT["spinMs"] + 2 * SLOT["stopMs"]
        if outcome == "win":
            gone = stopped + SLOT["pourAfter"] + SLOT["chips"] * SLOT["pourEvery"] + SLOT["out"] + SLOT["bounce"] + SLOT["roll"] + SLOT["lie"]
            t = gone + SLOT["wait"]
        else:
            t = stopped + SLOT["wait"]
    return pulls, t


def rests(seed=7):
    rnd = random.Random(seed)
    out = []
    for i in range(SLOT["chips"]):
        off = rnd.randint(-HALF + 4, HALF - 4)
        up = rnd.randint(0, 5 if abs(off) < HALF / 2 else 2)
        out.append((MID + off, FLOOR - up, CHIP_COLOURS[i % len(CHIP_COLOURS)]))
    return out


def chip_at(tk, rest):
    """A chip `tk` ms after it leaves the tray: (x, y) of its foot, or None once it lies at its rest."""
    sx, sy = TRAY
    rx, ry = rest
    mid = rx + 2 * (1 if rx > sx else -1)
    if tk < SLOT["out"]:
        u = tk / SLOT["out"]
        return sx + (mid - sx) * u, sy - SLOT["hop"] * math.sin(math.pi * min(1, u * 1.6)) + (ry - sy) * u * u
    tk -= SLOT["out"]
    if tk < SLOT["bounce"]:
        u = tk / SLOT["bounce"]
        return mid, ry - SLOT["up"] * math.sin(math.pi * u)
    tk -= SLOT["bounce"]
    if tk < SLOT["roll"]:
        u = tk / SLOT["roll"]
        return mid + (rx - mid) * (1 - (1 - u) ** 2), ry
    return None


def draw_chip(d, x, y, colour, alpha=1.0):
    if alpha <= 0:
        return
    x, y = round(x), round(y)
    d.rectangle((x - 3, y - 3, x + 3, y - 1), fill=(0x2E, 0x22, 0x2F))
    d.rectangle((x - 2, y - 3, x + 2, y - 2), fill=colour)
    d.rectangle((x - 1, y - 3, x, y - 3), fill=(255, 255, 255))


def frame_at(ms, pulls, base, chips):
    im = base.copy()
    # Which pull we are in, and the reels' state.
    lady, knob, reels, lights = STAND, 0, "own-lt", None
    for start, outcome in pulls:
        if ms < start:
            break
        k = ms - start
        if k < PULL_MS:
            for t0, dur, c, i, d in PULL:
                if t0 <= k < t0 + dur:
                    lady, knob = LADY[(c, i)], d
        if k >= LETGO:
            s = k - LETGO
            stops = [SLOT["spinMs"] + j * SLOT["stopMs"] for j in range(3)]
            stopped = sum(1 for at in stops if s >= at)
            reels = f"{outcome}-lt" if stopped == 3 else f"{outcome}-s{stopped}-{int(s // SLOT['reelMs']) % M['phases']}-lt"
            if outcome == "win" and stopped == 3 and s - stops[2] < SLOT["lightsFor"]:
                lights = f"{int((s - stops[2]) // SLOT['lightsMs']) % 2}-lt"
    im.alpha_composite(P.frame("slot-reels", reels), (X0 + M["reels"][0], Y0 + M["reels"][1]))
    if lights:
        im.alpha_composite(P.frame("lights", lights), (X0, Y0))
    im.alpha_composite(P.frame("lever", f"{knob}-lt"), (X0, Y0))
    # The chips of the win (under her: out of the tray behind her, in sight under her seat).
    win = [s for s, o in pulls if o == "win"][0]
    pour = win + LETGO + SLOT["spinMs"] + 2 * SLOT["stopMs"] + SLOT["pourAfter"]
    last = pour + (SLOT["chips"] - 1) * SLOT["pourEvery"] + SLOT["out"] + SLOT["bounce"] + SLOT["roll"]
    gone = last + SLOT["lie"]
    d = ImageDraw.Draw(im)
    if pour <= ms < gone:
        flick = gone - ms < SLOT["flicker"] and int(ms // 90) % 2
        if not flick:
            for i, (rx, ry, col) in enumerate(chips):
                tk = ms - pour - i * SLOT["pourEvery"]
                if tk < 0:
                    continue
                p = chip_at(tk, (rx, ry))
                draw_chip(d, *(p if p else (rx, ry)), col)
    im.alpha_composite(lady, (X0 - 20, Y0 - 3))
    return im


if __name__ == "__main__":
    T.mkdir(parents=True, exist_ok=True)
    base = Image.open(HERE / "spot.png").convert("RGBA")
    base.alpha_composite(P.frame("pair", "pair-lt"), (X0, Y0))
    pulls, end = plan()
    chips = rests()
    STEP = 50
    crop = (MID - 110, Y0 - 25, MID + 110, FLOOR + 10)
    frames = [frame_at(ms, pulls, base, chips).crop(crop) for ms in range(0, end, STEP)]
    big = [f.resize((f.width * 3, f.height * 3), Image.NEAREST) for f in frames]
    big[0].save(T / "round.gif", save_all=True, append_images=big[1:], duration=STEP, loop=0)
    print(len(frames), "frames,", end, "ms; pulls", pulls)
    # A strip of moments: the loss's reels stopped, the win's lights, the chips in the air, landing, lying, flickering.
    win = pulls[1][0]
    stop3 = win + LETGO + SLOT["spinMs"] + 2 * SLOT["stopMs"]
    moments = [("loss: reels stopped", pulls[0][0] + LETGO + SLOT["spinMs"] + 2 * SLOT["stopMs"] + 100),
               ("win: her pull", win + 900), ("spinning", win + LETGO + 500), ("three sevens, lights", stop3 + 100),
               ("pouring", stop3 + 450), ("landing", stop3 + 800), ("lying", stop3 + 2500), ("flicker", end - SLOT["wait"] - 300)]
    W, H = (crop[2] - crop[0]) * 3, (crop[3] - crop[1]) * 3
    strip = Image.new("RGBA", (W * 4, (H + 24) * 2), (255, 255, 255, 255))
    dd = ImageDraw.Draw(strip)
    for n, (label, ms) in enumerate(moments):
        x, y = (n % 4) * W, (n // 4) * (H + 24)
        strip.alpha_composite(frame_at(ms, pulls, base, chips).crop(crop).resize((W, H), Image.NEAREST), (x, y + 24))
        dd.text((x + 6, y + 6), f"{label} ({ms} ms)", fill=(0, 0, 0))
    strip.save(T / "round-moments.png")
