"""Cagney's couple redrawn, in place over the game's view beside her: booth-looks.png (now; 12BB, 12BC, 12BD); booth-bg.png, the view without them."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "tools")]
import numpy as np
import playtest as pt, walk
from build_atrium import washed
from playtest import exact_x, wait
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 22); P = R / "assets/source/people/cagneys-raw"; W = 0.08
def key(im):
    a = np.array(im.convert("RGB")); r, g, b = (a[..., i].astype(int) for i in range(3)); gr = g - np.maximum(r, b) > 60; t = ~gr & (g - np.maximum(r, b) > 12); a[t, 1] = np.maximum(a[t, 0], a[t, 2])
    m = ~gr; sys.path.insert(0, str(R / "assets/source/people/lobos-raw")); from cut import parts        # (the generator's lighter patch of ground over them; only what hangs together)
    o = np.zeros_like(m)
    for q in parts(m)[:1]:
        for yx in q: o[yx] = True
    return Image.fromarray(np.dstack((a, np.where(o, 255, 0).astype(np.uint8))))
def shoot():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=cagneys", start=None); b.teleport(exact_x(171.1), pt.D12); wait(1.2); b.hold("right", 0.04); wait(0.8); now = walk.snap(b).convert("RGBA"); v = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
        b.eval(f"(() => {{ for (const k of ['amb_cagneys_her', 'amb_cagneys_him']) {S}.world.people.byId[k].sprite.setVisible(false); const x0 = {exact_x(164)} + 350; const go = o => {{ if (o.list) return o.list.forEach(go); if (/^(steak-|table-dinner)/.test(o.frame?.name ?? '') && Math.abs(o.x - x0 - 60) < 90) o.setVisible(false); }}; {S}.children.list.forEach(go); }})()"); wait(0.1); return now, walk.snap(b).convert("RGBA"), v
    finally: b.close()
if __name__ == "__main__":
    now, bg, v = shoot(); X, Y = round(exact_x(164) + 355 - v[0]), round(416 - 88 - v[1]); bg.save(OUT / "booth-bg.png"); print("at", X, Y)
    L = [("now", now)]
    for n, t in (("pair-s11", "12BB"), ("pair-s3", "12BC"), ("pair-s27", "12BD")): im = bg.copy(); im.alpha_composite(washed(key(Image.open(P / ("pair.png" if n == "pair-s3" else f"tries/{n}.png"))), W), (X, Y + {"pair-s11": -2, "pair-s3": 0, "pair-s27": 2}[n])); L.append((t, im))
    o = Image.new("RGB", (2 * 970, 2 * 590), "white"); d = ImageDraw.Draw(o)
    for i, (t, im) in enumerate(L): x, y = i % 2 * 970, i // 2 * 590; d.text((x + 6, y + 3), t, "black", F); o.paste(im.convert("RGB").crop((X - 62, Y - 14, X + 130, Y + 98)).resize((960, 560), 0), (x, y + 30))
    o.save(OUT / "booth-looks.png"); z = Image.new("RGB", (3 * 660, 396), (120, 100, 90))
    for i, n in enumerate(("pair-s11", "pair-s3", "pair-s27")): q = key(Image.open(P / ("pair.png" if n == "pair-s3" else f"tries/{n}.png"))).crop((10, 26, 120, 92)).resize((660, 396), 0); z.paste(q, (i * 660, 0), q)
    z.save(P / "tries/close.png")
