"""Le Bistro with its second guest and the violinist's stops at the two tables, composed over the game's picture: lady-looks.png (three
ladies, labelled; the violinist at her table), violinist-stops.png (where she stands at each table)."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "tools"), str(R / "assets/source/people/anniversary-raw")]
import numpy as np
import playtest as pt, walk
from build_atrium import washed
from clean import key
from playtest import exact_x, wait
from PIL import Image, ImageDraw, ImageFont, ImageOps
S = "window.__ship"; OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 18); P = R / "assets/source/people"; W = 0.20
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=bistro&cards=all", start=None); b.teleport(exact_x(203.0), pt.D12); wait(1.2)
    b.eval(f"{S}.player.setVisible(false); for (const o of {S}.worldLayer.list) if (o.texture?.key === 'people' && Math.abs(o.x - 10382) < 3) o.setVisible(false); 1"); wait(0.1)
    bg = walk.snap(b).convert("RGBA"); v = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
finally: b.close()
X = lambda x: round(x - v[0]); Y = lambda y: round(y - v[1])
a = np.array(bg); rx, ry = X(10176), Y(288)         # the laid table out of the room's picture: the dado's own columns
a[ry + 91:ry + 128, rx + 84:rx + 140] = a[ry + 91:ry + 128, rx + 24:rx + 80]; a[ry + 91:ry + 128, rx + 140:rx + 146] = a[ry + 91:ry + 128, rx + 60:rx + 66]
a[ry + 88:ry + 91, rx + 80:rx + 146] = a[ry + 88:ry + 91, rx + 114:rx + 115]
bg = Image.fromarray(a)
def cut(f):
    c = np.array(Image.open(f).convert("RGB")); k = key(c); g = c.astype(int); t = ~k & (g[..., 1] > np.maximum(g[..., 0], g[..., 2]) + 14); c[t, 1] = np.maximum(c[t, 0], c[t, 2])
    return Image.fromarray(np.dstack((c, np.where(k, 0, 255).astype(np.uint8))))
pair = washed(Image.open(P / "anniversary/stand.png").convert("RGBA"), W)
def scene(lady, vio=()):
    im = bg.copy(); im.alpha_composite(washed(cut(P / f"extravagant-raw/tries/{lady}.png"), W), (X(10176 + 114 - 43), Y(416 - 84))); im.alpha_composite(pair, (X(10382 - 34), Y(416 - 70)))
    for x, clip, i, flip, w in vio:
        q = Image.open(P / "violinist" / clip / f"{i}.png").convert("RGBA"); q = ImageOps.mirror(q) if flip else q; im.alpha_composite(washed(q, w) if w else q, (X(x) - 40, Y(417) - 80))
    return im.convert("RGB")
cut_ = lambda im: im.crop((X(10176) - 6, Y(288) - 2, X(10464) + 4, Y(424))).resize((298 * 4, 138 * 4), 0)
if __name__ == "__main__":
    L = (("turban", "12AN"), ("hat", "12AO"), ("beehive", "12AP")); o = Image.new("RGB", (298 * 4, 3 * (138 * 4 + 28)), "white"); d = ImageDraw.Draw(o)
    for i, (n, t) in enumerate(L): d.text((6, i * 580 + 4), t, "black", F); o.paste(cut_(scene(n)), (0, i * 580 + 26))
    o.save(OUT / "lady-looks.png")
