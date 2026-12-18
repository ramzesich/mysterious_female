"""Los Lobos' blender, the rough: the key pictures over the game's own view: blender-rough.png (12AV's beats)."""
import sys, json
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "tools")]
import numpy as np
import playtest as pt, walk
from build_atrium import washed
from playtest import exact_x, wait
from PIL import Image, ImageDraw, ImageFont, ImageOps
S = "window.__ship"; OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 20); P = R / "assets/source/people/lobos-raw"; W = 0.20
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=terrace&cards=all", start=None); b.teleport(exact_x(210.2), pt.D12); wait(1.2); b.eval(f"{S}.player.setVisible(false); 1"); wait(0.1)
    bg = walk.snap(b).convert("RGBA"); v = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
finally: b.close()
RX, FL = round(exact_x(208) - v[0]), round(416 - v[1])
def key(f):
    a = np.array(Image.open(f).convert("RGB")); c = a.astype(int); m = np.minimum(c[..., 0], c[..., 2]) - c[..., 1]; al = np.where(m > 110, 0, 255).astype(np.uint8)
    t = (al > 0) & (m > 40); a[t, 0] = a[t, 1]; a[t, 2] = a[t, 1]; return a, al
def him(n, judder=0):
    a, al = key(P / f"tries/{n}.png"); c = a.astype(int); al[82:] = 0
    juice = (c[..., 1] > c[..., 0] + 4) & (c[..., 1] > c[..., 2] + 50); juice[:, :] &= al > 0
    fly = juice.copy(); fly[64:] = False
    if not n.startswith("burst"): fly[:] = False
    man = al.copy(); man[fly] = 0
    if judder: man[60:82, 66:84] = np.roll(man[60:82, 66:84], judder, 1); a[60:82, 66:84] = np.roll(a[60:82, 66:84], judder, 1)
    return washed(Image.fromarray(np.dstack((a, man))), W), Image.fromarray(np.dstack((a, np.where(fly, 255, 0).astype(np.uint8))))
sh = Image.open(R / "assets/sprites/her.png").convert("RGBA"); A = json.load(open(R / "assets/sprites/her.json"))["anims"]; N = sh.width // 84
def her(clip, i): k = A[clip][i]; return ImageOps.mirror(sh.crop((k % N * 84, k // N * 84, k % N * 84 + 84, k // N * 84 + 84)))
def green(n): a, al = key(P / f"tries/{n}.png"); return ImageOps.mirror(Image.fromarray(np.dstack((a, al))).crop((6, 8, 90, 92)))
def scene(n, h, x, judder=0):
    im = bg.copy(); m, fly = him(n, judder); at = (RX + 16, FL - 124); im.alpha_composite(m, at); im.alpha_composite(h, (RX + x - 42, FL + 1 - 84)); im.alpha_composite(fly, at); return im.convert("RGB")
cut = lambda im: im.crop((RX - 20, FL - 134, RX + 220, FL + 10)).resize((960, 576), 0)
L = (("1  He tosses his bottle; the blender stands open", scene("toss-1", her("stand", 0), 186)), ("2  As she comes he presses the button: it judders", scene("press-2", her("run", 2), 166, 1)),
     ("3  It bursts out and comes down in front of the bar", scene("burst-1", her("run", 5), 112)), ("4  Both of them green", scene("green-1", green("her-1"), 104)))
o = Image.new("RGB", (1930, 2 * 608), "white"); d = ImageDraw.Draw(o)
for i, (t, im) in enumerate(L): x, y = i % 2 * 970, i // 2 * 608; d.text((x + 6, y + 4), t, "black", F); o.paste(cut(im), (x, y + 30))
o.save(OUT / "blender-rough.png")
