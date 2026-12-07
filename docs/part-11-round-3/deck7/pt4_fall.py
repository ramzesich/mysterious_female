"""Her forward fall over the bulge, frame by frame from the game, both ways: where her picture's back and front edges are (px
from where it caught her, along her run). Into pt4-fall.png.   python docs/part-11-round-3/deck7/pt4_fall.py"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image
import playtest as pt, walk
from playtest import D7, exact_x as X, wait, wait_js
OUT = Path(__file__).resolve().parent
S = "window.__ship"
Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_fitter_7')"
JS = f"""(() => {{ const q = {Q}, g = q.gag; if (!g) return null; const f = g.pic.frame, src = f.source.image;
 const c = window.__c ??= document.createElement('canvas'); c.width = f.cutWidth; c.height = f.cutHeight; const x = c.getContext('2d', {{willReadFrequently: true}});
 x.drawImage(src, f.cutX, f.cutY, f.cutWidth, f.cutHeight, 0, 0, f.cutWidth, f.cutHeight); const d = x.getImageData(0, 0, c.width, c.height).data; let lo = 999, hi = -1, low = -1;
 for (let j = 0; j < c.height; j++) for (let i = 0; i < c.width; i++) {{ const k = (j * c.width + i) * 4; if (d[k + 3] > 127 && !(d[k] > 200 && d[k+2] < 110)) {{ lo = Math.min(lo, i); hi = Math.max(hi, i); low = Math.max(low, j); }} }}
 const o = c.width * 0.5, X = (g.pic.x - g.x) * g.dir; return [Math.round(X + lo - o), Math.round(X + hi - o), g.pic.texture.key + ':' + f.name]; }})()"""
b = pt.Browser(stepped=True)
shots = []
try:
    b.open("?reset&play&stay&at=carpet7", start=None)
    wait(1)
    for way in (1, -1):
        b.eval(f"{Q}.hitAt = 1e12")
        wait_js(b, f"{S}.mode === 'play' && !{S}.scareFrom", 8)
        b.teleport(X(92.6), D7); wait(0.5)
        b.eval(f"(q => {{ q.hitAt = 0; q.people[0].x = {X(87.4 if way > 0 else 95.2)}; q.stage = 'walk'; q.b = {{ at: 'up', x: {X(92.6)} + {way * 40}, t0: {S}.time.now - 1000 }}; {S}.lastMishap = null; {S}.safeUntil = 0; }})({Q})")
        k = "right" if way > 0 else "left"
        b.key(k, True); wait_js(b, f"!!{Q}.gag", 3); b.key(k, False)
        last = None
        for i in range(70):
            r = b.eval(JS)
            if r and r[2] != last:
                print(way, i, r); last = r[2]
            if i % 4 == 0 and i < 64:
                im = walk.snap(b); v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)"); x = int(b.eval(f"{Q}.gag.x") - v[0]); y = int(D7 - v[1])
                shots.append(im.crop((x - 70 if way > 0 else x - 150, y - 90, x + 150 if way > 0 else x + 70, y + 8)))
            else:
                b.advance(1 / 60, draw=False)
        wait_js(b, f"!{Q}.gag", 8)
finally:
    b.close()
o = Image.new("RGB", (8 * 222, 4 * 100))
for i, im in enumerate(shots): o.paste(im, (i % 8 * 222, i // 8 * 100))
o.save(OUT / "pt4-fall.png")
