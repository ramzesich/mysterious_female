"""Le Bistro's whole scene composed over the game's picture, nothing built: bistro-round.gif (the violinist at the lady's table, across, at
the couple's, back; the kiss while she is away), bistro-strip.png (its moments), ladies-sips.gif (the three ladies side by side)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lady_looks import *
import lady_looks as L
A, Z, SPEED, STAY, FPS = 10312, 10387, 30, 4.0, 15; GO = (Z - A) / SPEED; ROUND = 2 * (STAY + GO)
def person(path, flip=False, w=0.0):
    q = Image.open(path).convert("RGBA"); q = ImageOps.mirror(q) if flip else q; return washed(q, w) if w else q
def moment(t):
    u = t % ROUND; im = bg.copy(); s = (t + 2.2) % 7.0
    im.alpha_composite(person(P / f"extravagant-raw/clean/beehive/{min(15, int((s - 5) * 8)) if s > 5 else 0}.png", w=W), (X(10290) - 40, Y(416) - 80))
    k = u - 0.5; im.alpha_composite(person(P / (f"anniversary/kiss/{int(k * 7.5)}.png" if 0 <= k < 19 / 7.5 else "anniversary/stand.png"), w=W), (X(10382 - 34), Y(416 - 70)))
    i = int(t * 8) % 16
    if u < STAY: v_ = (A, "play", i, True, W)
    elif u < STAY + GO: v_ = (A + (u - STAY) * SPEED, "walk", int((u - STAY) * 9) % 16, False, 0)
    elif u < 2 * STAY + GO: v_ = (Z, "play", i, False, W)
    else: v_ = (Z - (u - 2 * STAY - GO) * SPEED, "walk", int((u - 2 * STAY - GO) * 9) % 16, True, 0)
    x, clip, j, flip, w = v_; im.alpha_composite(person(P / f"violinist/{clip}/{j}.png", flip, w), (X(x) - 40, Y(417) - 80))
    return im.convert("RGB")
if __name__ == "__main__":
    crop = lambda im, s=4: im.crop((X(10176) - 6, Y(330), X(10464) + 4, Y(424))).resize((298 * s, 94 * s), 0)
    G = [crop(moment(i / FPS)) for i in range(round(ROUND * FPS))]
    G[0].save(OUT / "bistro-round.gif", save_all=True, append_images=G[1:], duration=70, loop=0)
    T = ((1.7, "at the lady's table; the couple's kiss"), (STAY + 1.2, "on her way across"), (STAY + GO + 1.6, "at the couple's table")); o = Image.new("RGB", (298 * 4, 3 * 404), "white"); d = ImageDraw.Draw(o)
    for i, (t, n) in enumerate(T): d.text((6, i * 404 + 3), n, "black", F); o.paste(crop(moment(t)), (0, i * 404 + 25))
    o.save(OUT / "bistro-strip.png")
    S3 = []
    for i in [0] * 10 + list(range(16)):
        c = Image.new("RGB", (3 * 320, 320), (196, 194, 188))
        for j, n in enumerate(("beehive", "turban", "hat")): q = Image.open(P / f"extravagant-raw/clean/{n}/{i}.png").resize((320, 320), 0); c.paste(q, (j * 320, 0), q)
        S3.append(c)
    S3[0].save(OUT / "ladies-sips.gif", save_all=True, append_images=S3[1:], duration=130, loop=0); print(round(ROUND, 1), "s a round")
