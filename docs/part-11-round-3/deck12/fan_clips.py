"""Row 56: her clips on their spot at the game's pixels, three parts in turn: the round as it is; her dash through the fan, both ways; a tangerine each way.
fan-clips.gif (2x) and fan-strip.png. Run from tools/: python ../docs/part-11-round-3/deck12/fan_clips.py"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import json
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).parent; C = R / "assets/source/people/champs_fan-raw/clean"; BG = HERE / "fan-bg.png"
if not BG.exists():
    import playtest as pt, walk
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=shuffle12&did=bb1,bb5&regions=1,2,3,4,5,6,7,8", start=None); b.wait(1)
        b.teleport(pt.exact_x(94.8), pt.floor_y(12)); b.wait(1.2); b.hold("left", 0.05); b.wait(1.0)
        b.eval("(() => { const s = window.__ship; s.world.story.who('amb_champs_b').sprite.setAlpha(0); s.player.setAlpha(0); s.cameras.main.stopFollow(); s.cameras.main.centerOn(5030, 386); })()"); b.wait(0.1)
        print(walk.js(b, "(() => { const v = window.__ship.cameras.main.worldView; return [v.x, v.y]; })()")); walk.snap(b).convert("RGB").save(BG)
    finally: b.close()
bg = Image.open(BG).convert("RGBA"); VX, VY = 5030 - 240, 386 - 135; FX, FLOOR = 5030 - VX, 416 - VY
clip = {d.name: [Image.open(f).convert("RGBA") for f in sorted(d.glob("*.png"))] for d in C.iterdir()}
her = Image.open(R / "assets/sprites/her.png").convert("RGBA"); meta = json.load(open(R / "assets/sprites/her.json")); HC = her.width // 48
def hcell(i): return her.crop((i % 48 * 84, i // 48 * 84, i % 48 * 84 + 84, i // 48 * 84 + 84))
px = bg.load(); grass = [(x, y) for x in range(FX - 45, FX + 60) for y in range(FLOOR - 110, FLOOR - 40) if px[x, y][1] > px[x, y][0] + 25 and px[x, y][1] > px[x, y][2] + 25]
X0, X1, Y0, Y1 = min(a for a, _ in grass), max(a for a, _ in grass), min(c for _, c in grass), max(c for _, c in grass); print("screen", X0, Y0, X1, Y1, "her floor", FLOOR, "fan x", FX)
WALL = (0xE9, 0xDF, 0xCC)
def wash(im, k):
    o = Image.blend(im.convert("RGB"), Image.new("RGB", im.size, WALL), k).convert("RGBA"); o.putalpha(im.getchannel("A")); return o
CY = (Y0 + Y1) // 2
WAY = [(0, X0 + 40, CY), (0.5, X0 + 30, CY - 9), (1.0, X0 + 46, CY - 14), (1.5, X0 + 38, CY + 6), (2.0, X0 + 52, CY + 10), (2.5, X0 + 48, CY - 6), (2.9, X0 + 62, CY - 11), (3.25, X0 + 60, CY + 5), (3.65, X1 - 2, CY)]
GOAL = 3.65; LEAP = 3.2; FPS = 14; LAND = LEAP + 0.45 + 6 / FPS; OUT = LAND + 6 / FPS + 1.5 - 0.4; TURN = 12 / FPS; ROUND = OUT + TURN
def fan(t):     # (the picture, how faded, px lower than at the screen: 3 in her way)
    if t < LEAP: return clip["watch"][int(t * 5) % 16], 0.2, 0
    if t < LEAP + 0.45: return clip["leap"][1 + min(3, int((t - LEAP) / 0.45 * 4))], 0, 0
    if t < LAND + 6 / FPS:
        i = 5 + int((t - LEAP - 0.45) * FPS); return clip["leap"][min(16, i)], 0, 0 if i < 7 else min(3, i - 6)
    if t < OUT: return clip["cheer"][int((t - LAND - 6 / FPS) * FPS) % 12], 0, 3
    k = min(11, int((t - OUT) * FPS)); return clip["turn"][k], 0 if k < 5 else 0.2 * (k - 4) / 7, 3 if k < 4 else max(0, 7 - k)
def frame(t, act=None, at=0):
    s = bg.copy(); d = ImageDraw.Draw(s)
    if t < GOAL + 0.0:
        for (a, x, y), (b2, x2, y2) in zip(WAY, WAY[1:]):
            if a <= t < b2: k = (t - a) / (b2 - a); bx, by = round(x + (x2 - x) * k), round(y + (y2 - y) * k); d.rectangle((bx, by, bx + 1, by + 1), fill=(255, 255, 255, 255))
    elif t < GOAL + 1.5:
        on = t < GOAL + 0.12 or 0.24 < t - GOAL < 0.36 or 0.48 < t - GOAL < 0.6
        if on: f = Image.new("RGBA", s.size); ImageDraw.Draw(f).rectangle((X0, Y0, X1, Y1), fill=(255, 250, 200, 170)); s = Image.alpha_composite(s, f); d = ImageDraw.Draw(s)
        G = {"G": ("01110", "10000", "10011", "10001", "01110"), "O": ("01110", "10001", "10001", "10001", "01110"), "A": ("01110", "10001", "11111", "10001", "10001"), "L": ("10000", "10000", "10000", "10000", "11111"), "!": ("00100", "00100", "00100", "00000", "00100")}
        x = (X0 + X1) // 2 - 29; d.rectangle((x - 4, Y0 + 8, x + 62, Y0 + 24), fill=(28, 40, 84, 255))
        for ch in "GOAL!":
            for r, row in enumerate(G[ch]):
                for c, v in enumerate(row):
                    if v == "1": d.rectangle((x + c * 2, Y0 + 11 + r * 2, x + c * 2 + 1, Y0 + 12 + r * 2), fill=(250, 226, 110, 255))
            x += 12
    im, k, low = fan(t)
    if act: im = clip[act][min(12, int(at * (15.5 if act[0] == 'b' else FPS)))] if at < 13 / FPS else im
    im = wash(im, k) if k else im; s.alpha_composite(im, (FX - 47, FLOOR - 2 + low - 105)); return s
def label(s, t):
    ImageDraw.Draw(s).text((8, 6), t, fill=(255, 235, 120), font=ImageFont.load_default(14)); return s
def anim(n):
    a = meta.get("anims", meta.get("clips", {})).get(n); return a
if __name__ == "__main__":
    out = []; dt = 0.07; n = round(ROUND / dt)
    for i in range(n): out.append(label(frame(i * dt), "1. The round: " + ("watching (walked past)" if i * dt < LEAP else "the tell" if i * dt < LEAP + 0.45 else "goal!" if i * dt < LAND else "in her way" if i * dt < OUT + 0.28 else "back to the match")))
    for act in ("pointl", "pointr"):
        for i in range(17): out.append(label(frame(LAND + 0.45 + (i * dt) % 0.42, act, i * dt), f"2. Her dash goes by to the {'left' if act[-1] == 'l' else 'right'}"))
    tan = Image.open(R / "assets/source/tangerine/game.png") if (R / "assets/source/tangerine/game.png").exists() else None
    for act in ("batl", "batr"):
        w = -1 if act[-1] == "l" else 1; hit = 0.2
        for i in range(-4, 18):
            t = i * dt; s = frame(LAND + 0.45 + (t % 0.42), act if t >= 0 else None, max(0, t)); d = ImageDraw.Draw(s)
            x = FX + w * (36 + (hit - t) * 150) if t < hit else FX + w * (36 + (t - hit) * 130); y = FLOOR - 12 - (max(0, 0.48 - abs(t - hit)) * 0 if t >= hit else (hit - t) * 22) + (min(8, (t - hit) * 60) if t > hit else 0)
            d.ellipse((x - 3, y - 4, x + 3, y + 2), fill=(240, 140, 40, 255), outline=(150, 70, 30, 255)); out.append(label(s, f"3. A tangerine from the {'left' if w < 0 else 'right'} is batted back"))
    big = [f.convert("RGB").crop((60, 0, 420, 190)).resize((1080, 570), 0) for f in out]
    big[0].save(HERE / "fan-clips.gif", save_all=True, append_images=big[1:], duration=70, loop=0); print(len(out), "frames", "round", round(ROUND, 2))
    pick = [(1.0, None, 0, "watching"), (LEAP + 0.38, None, 0, "the tell: she crouches"), (GOAL + 0.1, None, 0, "goal!"), (GOAL + 0.28, None, 0, "the spin"), (LAND + 0.1, None, 0, "lands, in the way"), (LAND + 0.8, None, 0, "cheers 1.5 s"),
            (OUT + 0.36, None, 0, "turns back"), (OUT + 0.8, None, 0, "watching again"), (LAND + 0.6, "pointl", 0.45, "a dash to the left"), (LAND + 0.6, "pointr", 0.45, "a dash to the right"), (LAND + 0.6, "batl", 0.25, "bats to the left"), (LAND + 0.6, "batr", 0.25, "bats to the right")]
    S = 3; w, h = 130, 128; o = Image.new("RGB", (4 * (w * S + 8), 3 * (h * S + 34)), (28, 30, 40)); d = ImageDraw.Draw(o)
    for k, (t, a, at, l) in enumerate(pick):
        x, y = k % 4 * (w * S + 8), k // 4 * (h * S + 34); s = frame(t, a, at).crop((FX - 62, FLOOR - 118, FX + 68, FLOOR + 10)).convert("RGB").resize((w * S, h * S), 0); o.paste(s, (x, y + 30)); d.text((x + 6, y + 3), f"{k + 1}. {l}", fill=(255, 255, 255), font=ImageFont.load_default(20))
    o.save(HERE / "fan-strip.png"); print(o.size)
