import sys
from pathlib import Path
ROOT = Path("C:/Users/ramze/Development/mysterious_female-fill-ship")
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image
import playtest as pt, walk
from build_ship_map import FLOOR_ROW, TILE, exact_x
OUT = Path("C:/Users/ramze/AppData/Local/Temp/deck8")
S = "window.__ship"
fy = FLOOR_ROW[8] * TILE
HIDE = """(() => { const out = []; const walkL = (l) => { for (const o of (l.list || l.getChildren?.() || [])) {
  if (o.texture && o.texture.key === 'people' && +o.frame.name >= 1248 && +o.frame.name <= 1258) { o.setVisible(false); o.setVisible = () => o; o.setAlpha(0); o.setAlpha = () => o; out.push(o.x); }
  if (o.list) walkL(o); } }; walkL(%s.children); return out; })()""" % S
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&cards=all&at=gangway", start=None)
    pt.wait(1.5)
    b.eval(f"{S}.scareContact = () => false")
    b.eval(f"{S}.spawnAt({{x: {exact_x(54.6)}, y: {fy}, route: 'inside'}})")
    b.advance(1.5, draw=False)
    b.eval(f"(p => {{ p.setAlpha(0); p.setAlpha = () => p; }})({S}.player)")
    vy = b.eval(f"{S}.cameras.main.worldView.y")
    for tag in ("noher",):
        pass
        parts = []
        for x0 in (exact_x(53.5), exact_x(53.5) + 480):
            b.eval(f"(c => {{ c.stopFollow(); c.setScroll({x0} - c.width/2 + c.worldView.width/2, c.scrollY); }})({S}.cameras.main)")
            b.advance(0.3, draw=False)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            parts.append((walk.snap(b).convert("RGB"), v))
        im = Image.new("RGB", (960, 270))
        im.paste(parts[0][0], (0, 0)); im.paste(parts[1][0], (int(parts[1][1][0] - parts[0][1][0]), 0))
        im.save(OUT / f"conga-bg-{tag}.png")
        print(tag, parts[0][1], parts[1][1])
    print("x0", parts[0][1][0], "floor", fy, "metre px", exact_x(60) - exact_x(59))
finally:
    b.close()
