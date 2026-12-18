"""Le Bistro's violinist composed over the game's picture, nothing built: violinist-round.gif (a whole round: beside their table, across
before it, beside it on the other side), violinist-clips.gif (the wrong note as Bumbusik dashes by; a tangerine batted back),
violinist-strip.png (the moments, labelled)."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from build_atrium import washed
from playtest import exact_x, wait
from PIL import Image, ImageDraw, ImageFont, ImageOps
S = "window.__ship"; OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 18)
V, A = R / "assets/source/people/violinist", R / "assets/source/people/anniversary"
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=bistro&cards=all", start=None); b.eval(f"{S}.world.people.byId.amb_bistro_pair.sprite.setAlpha(0); 1"); b.teleport(exact_x(203.2), pt.D12); wait(1.2)
    b.eval(f"{S}.player.setVisible(false); for (const o of {S}.worldLayer.list) if (o.texture?.key === 'people' && Math.abs(o.x - 10382) < 3) o.setVisible(false); 1"); wait(0.1)
    bg = walk.snap(b).convert("RGBA"); v = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
finally: b.close()
pic = {}
def fr(d, clip, i, flip=False, w=0.0):
    k = (d, clip, i, flip, w)
    if k not in pic:
        im = Image.open(d / clip / f"{i}.png").convert("RGBA"); im = ImageOps.mirror(im) if flip else im; pic[k] = washed(im, w) if w else im
    return pic[k]
her = Image.open(R / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84))
import json
def scene(t, vio, extra=()):
    im = bg.copy(); u = t % 7.5
    c = fr(A, "hold", 0, w=0.2) if u < 5 else fr(A, "kiss", min(18, int((u - 5) * 7.5)), w=0.2)
    im.alpha_composite(c, (round(10382 - v[0] - 34), round(416 - v[1] - 70)))
    x, (clip, i, flip, w) = vio; im.alpha_composite(fr(V, clip, i, flip, w), (round(x - v[0] - 40), round(417 - v[1] - 80)))
    for e, ex, ey in extra: im.alpha_composite(e, (round(ex - v[0]), round(ey - v[1])))
    return im.convert("RGB")
X0, X1, SPEED, STAY = 10320, 10440, 36, 3.2; walkS = (X1 - X0) / SPEED; FPS = 15
def at(t):
    u = t % (2 * (walkS + STAY))
    if u < STAY: return X0, ("play", int(u * 8) % 16, True, 0.2)
    u -= STAY
    if u < walkS: return X0 + u * SPEED, ("walk", int(u * 9) % 16, False, 0)
    u -= walkS
    if u < STAY: return X1, ("play", int(u * 8) % 16, False, 0.2)
    u -= STAY; return X1 - u * SPEED, ("walk", int(u * 9) % 16, True, 0)
crop = lambda im, a=150: im.crop((a, 56, a + 330, 196)).resize((990, 420), 0)
n = int(2 * (walkS + STAY) * FPS); G = [crop(scene(k / FPS, at(k / FPS))) for k in range(n)]
G[0].save(OUT / "violinist-round.gif", save_all=True, append_images=G[1:], duration=70, loop=0)
# the wrong note, then the bow's flick (a tangerine in and back)
fruit = Image.new("RGBA", (10, 10)); ImageDraw.Draw(fruit).ellipse((0, 1, 9, 9), fill=(251, 107, 29), outline=(46, 34, 47)); ImageDraw.Draw(fruit).rectangle((4, 0, 6, 1), fill=(35, 144, 99))
H = []; x = 10300
for k in range(8): H.append(("", scene(k / FPS, (x, ("walk", k // 2, False, 0)))))
for k in range(30): H.append(("note", scene(k / FPS, (x, ("note", min(14, k // 2), False, 0)))))
for k in range(8): H.append(("", scene(k / FPS, (x, ("walk", k // 2, False, 0)))))
for k in range(24):
    i = min(11, k // 2); f = max(0, 12 - k) if k < 12 else k - 12
    H.append(("bat", scene(k / FPS, (x, ("bat", i, False, 0)), [(fruit, x + 44 + f * 8, 416 - 38 + (12 - abs(f - 4)) * 0)] if f < 14 else [])))
g = [crop(im, 150) for _, im in H]; g[0].save(OUT / "violinist-clips.gif", save_all=True, append_images=g[1:], duration=70, loop=0)
P = [("beside their table", scene(0, (X0, ("play", 4, True, 0.2)))), ("across before it", scene(0, (10376, ("walk", 11, False, 0)))), ("on the other side", scene(6, (X1, ("play", 2, False, 0.2)))),
     ("the wrong note", scene(0, (x, ("note", 7, False, 0)))), ("the bow drawn back", scene(0, (x, ("bat", 4, False, 0)))), ("batted back", scene(0, (x, ("bat", 7, False, 0)), [(fruit, x + 46, 378)]))]
o = Image.new("RGB", (3 * 666, 2 * 310), "white"); d = ImageDraw.Draw(o)
for i, (t, im) in enumerate(P): a = 256; o.paste(im.crop((a, 70, a + 220, 204)).resize((660, 402), 0).crop((0, 120, 660, 402)), (i % 3 * 666, i // 3 * 310 + 24)); d.text((i % 3 * 666 + 6, i // 3 * 310 + 2), t, "black", F)
o.save(OUT / "violinist-strip.png"); print(v, n / FPS)
