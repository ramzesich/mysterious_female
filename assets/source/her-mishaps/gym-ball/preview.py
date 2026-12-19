"""The gag over the game's own gym (12BT): gag.gif, gag.png. Its clock is the game's (`GAGS.gymball` in src/config.js): `step(t)` -> her frame, how far the ball has come, its turn."""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
from sets import H, R, her
sys.path.insert(0, str(R / "tools"))
OUT = R / "docs/part-11-round-3/deck12"; HOP = 170
PLAY = [(i, 75) for i in range(0, 5)] + [(5, 210)] + [(i, 65) for i in range(6, 13)] + [(13, 170)] + [(i, 60) for i in range(12, 5, -1)] + [(5, 150)] + [(i, 55) for i in range(6, 13)] + [(13, 260)] + [(14, 60)] + [(i, 65) for i in range(15, 21)] + [(21, 90), (22, 70), (23, 80), (24, 120)] + [(i, 95) for i in list(range(25, 33)) * 2]
SLIP = HOP + sum(ms for i, ms in PLAY[:next(k for k, (i, _) in enumerate(PLAY) if i == 14)]); END = HOP + sum(ms for _, ms in PLAY)
def step(t):
    if t < HOP: return None, 0, t / HOP
    u = t - HOP
    for i, ms in PLAY:
        if u < ms: break
        u -= ms
    sway = 4 * math.sin((t - HOP) / 150) * min(1, (t - HOP) / 300) if t < SLIP else 0
    k = max(0, t - SLIP) / 1000; return i, round(sway + (150 * k - 45 * k * k if k < 1.66 else 125)), 1
if __name__ == "__main__":
    import walk, playtest as pt
    from playtest import exact_x, floor_y, wait
    b = pt.Browser(stepped=True); S = "window.__ship"
    try:
        b.open("?start=deck11", start=None); wait(0.5); b.eval(f"{S}.world.movers.filter(m => /gymball/.test(m.def?.id)).forEach(m => {{ m.parked = true; m.sprite.setVisible(false); }}); {S}.player.setAlpha(0); 1"); b.teleport(exact_x(92.3), floor_y(11)); wait(1.2); b.eval(f"{S}.player.setAlpha(0); 1"); bg = walk.snap(b).convert("RGB"); cx, cy = b.eval(f"[{S}.player.x - {S}.cameras.main.worldView.x, {S}.player.y - {S}.cameras.main.worldView.y]")
    finally: b.close()
    cx, cy = round(cx), round(cy); ball = [Image.open(R / f"assets/source/things/gym-ball-purple-{i:02d}.png").convert("RGBA") for i in range(32)]; F = ImageFont.truetype("arialbd.ttf", 15)
    def shot(t):
        im = bg.copy(); i, dx, h = step(t); x = cx + dx; im.paste(ball[round(dx / (2 * math.pi * 12) * 32) % 32], (x - 12, cy - 24), ball[round(dx / (2 * math.pi * 12) * 32) % 32])
        if i is None: f = her("rise" if h < 0.5 else "apex"); im.paste(f, (round(cx - 22 * (1 - h)) - 42, round(cy + 1 - 24 * h - 14 * 4 * h * (1 - h)) - 84), f)
        else: f = Image.open(H / f"clip/{i:02d}.png"); hx = cx + (dx if t < SLIP else 0); im.paste(f, (hx - 52, cy + 1 - 106 + (0 if i > 14 else 0)), f)
        return im
    G = [shot(t).crop((cx - 130, cy - 118, cx + 190, cy + 12)).resize((960, 390), 0) for t in range(0, END, 50)]; G[0].save(OUT / "ball-gag.gif", save_all=True, append_images=G[1:], duration=50, loop=0)
    ts = [60, 130, HOP + 190, HOP + 480, HOP + 820, HOP + 1080, HOP + 1500, SLIP - 100, SLIP + 90, SLIP + 220, SLIP + 350, SLIP + 470, SLIP + 620, SLIP + 800, SLIP + 1300, SLIP + 1700]
    o = Image.new("RGB", (4 * 648, 4 * 290), "white"); d = ImageDraw.Draw(o)
    for k, t in enumerate(ts): x, y = k % 4 * 648, k // 4 * 290; d.text((x + 3, y + 1), f"12BT  {k + 1}: {t / 1000:.2f} s", "black", F); o.paste(shot(t).crop((cx - 130, cy - 118, cx + 190, cy + 12)).resize((640, 260), 0), (x, y + 20))
    o.save(OUT / "ball-gag.png"); print("slip", SLIP, "end", END)
