"""She crawls through the children's fort, every few px (r27-tent.png, 3x): nothing of her under its foot. Counted: her own px on the
rows under the tent's lowest, between its chairs, by their colours."""
import sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt, walk  # noqa: E402
OUT = Path(__file__).resolve().parent; S = "window.__ship"
# (Her ink, her legs' two pinks, her skirt: none of them is in the floor there.)
HERS = {(46, 34, 47), (246, 129, 129), (253, 203, 176), (252, 167, 144), (50, 51, 83)}
b = pt.Browser(stepped=True, closeups=False)
try:
    b.open("?play&at=steward&did=bb1,lunch,bb2,bb3,pills,stage_clear,hint_throw,hint_crawl,bb4&cards=all", start=None); b.wait(0.8)
    door = b.eval(f"{S}.rooms.find(r => r.route === 'adjoin').doors[0].outX")
    b.eval(f"{S}.player.body.reset({door}, 848)"); b.wait(0.2); b.tap("e"); b.wait(1.0)
    b.key("right", True); b.wait(2.0); b.key("down", True); b.wait(0.1)
    # (Once through for its tangerines, back out, and in again: nothing else moves there then.)
    b.wait(2.5); b.key("right", False); b.key("left", True); b.wait(3.5); b.key("left", False); b.wait(1.2); b.key("right", True)
    shots, under, n_in = [], 0, 0
    for i in range(160):
        b.advance(1 / 60, draw=False); f = walk.snap(b); vx, vy, x, cr = b.eval(f"(c => [c.worldView.x, c.worldView.y, {S}.player.x, {S}.crawling])({S}.cameras.main)")
        low = b.eval(f"{S}.world.low.find(l => l.route === 'adjoin')"); x0, x1 = low["x0"] + 18, low["x1"] - 18
        if not (cr and x0 - 30 < x < x1 + 30): continue
        fy = int(848 - vy); a, z = int(x0 - vx) + 6, int(x1 - vx) - 6
        n = sum(f.getpixel((px, py)) in HERS for px in range(a, z) for py in range(fy + 1, fy + 8)) if x0 < x < x1 else 0; n_in += x0 < x < x1; under = max(under, n)
        if x0 - 20 < x < x1 + 20 and i % 4 == 0: shots.append(f.crop((int((x0 + x1) / 2 - vx) - 60, fy - 60, int((x0 + x1) / 2 - vx) + 60, fy + 10)))
    print(n_in, "frames of her inside; most px of hers seen at the tent's foot in any frame:", under)
    s = Image.new("RGB", (6 * 122, ((len(shots) + 5) // 6) * 72), (20, 20, 28))
    for i, c in enumerate(shots): s.paste(c, (i % 6 * 122, i // 6 * 72))
    s.resize((s.width * 3, s.height * 3), Image.NEAREST).save(OUT / "r27-tent.png")
finally: b.close()
