"""The round as the game draws it, close: every frame of a push (the trolley's solid pixels the same in each, her distance the same), and
the three deliveries and his going in at the crew door, enlarged (r24-doors.png)."""
import sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt, walk  # noqa: E402
OUT = Path(__file__).resolve().parent
S = "window.__ship"; W = f"{S}.world"; Q = f"{W}.story.round"; C = f"{W}.pushables.find(t => t.id === 'cart_steward')"
b = pt.Browser(stepped=True, closeups=False)
troll = Image.open(ROOT / "assets/source/things/steward-trolley-bare.png").convert("RGBA")
solid = [(x, y) for x in range(8, 30) for y in range(troll.height) if troll.getpixel((x, y))[3] == 255]
try:
    b.open("?play&at=steward&did=bb1,lunch,bb2,bb3,pills,stage_clear,hint_throw,hint_crawl", start=None); b.wait(0.8)
    b.eval(f"{S}.player.body.reset({C}.x + 31, 848)"); b.wait(0.4); b.tap("e"); b.wait(0.3)
    def spot():
        return b.eval(f"(c => [{Q}.img.x - 21 - c.worldView.x, 848 - c.worldView.y, {S}.player.x - {Q}.img.x])({S}.cameras.main)")
    b.key("left", True); bad = n = 0; gaps = set(); tiles = []
    for _ in range(140):
        f = walk.snap(b); x, y, g = spot(); gaps.add(round(g, 2)); n += 1
        best = min(sum(max(abs(p - q) for p, q in zip(f.getpixel((int(x) + d + a, int(y) - troll.height + v)), troll.getpixel((a, v)))) > 6 for a, v in solid[::5]) for d in (0, 1))
        bad += best > 0
        if b.eval(f"{Q}.T !== null"): break
    print(n, "frames of the first push; the trolley drawn wrong in", bad, "; her middle from its", sorted(gaps))
    def near(m, wide=100): 
        f = walk.snap(b); vx, vy = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]"); x = int(m - vx) - 40; y = int(848 - vy)
        c = Image.new("RGB", (wide, 110)); c.paste(f, (-x, 105 - y)); return c
    for i in range(3):
        for _ in range(60 * 9):
            if b.eval(f"{Q}.T !== null && {Q}.served === {i}"): break
            b.advance(1 / 60, draw=False)
        d = b.eval(f"{C}.doors[{i}]"); t0 = b.eval(f"{Q}.T")
        for q in (120, 360, 560, 760, 860, 980, 1120, 1300):
            if i == 2 and q > 1150: break
            while b.eval(f"{S}.time.now") - t0 < q: b.advance(1 / 60, draw=False)
            tiles.append(near(d))
    b.key("left", False)
    for _ in range(600):
        b.advance(1 / 60, draw=False)
        if b.eval(f"{Q}.away"): break
    # (After him, a few steps behind.)
    for _ in range(60 * 40):
        b.advance(1 / 60, draw=False)
        if b.eval(f"!!{Q}.away.open || {Q}.gone"): break
        hx, x = b.eval(f"[{S}.player.x, {Q}.img.x]"); b.key("right", hx < min(x - 70, pt.exact_x(188.5)))
    b.key("right", False)
    for q in range(8): tiles.append(near(pt.exact_x(191.6) - 40)); b.advance(0.27, draw=False)
    s = Image.new("RGB", (8 * 102, 4 * 112), (20, 20, 28)); k = 0
    for i, c in enumerate(tiles):
        j = i if i < 23 else i + 1
        s.paste(c, (j % 8 * 102, j // 8 * 112))
    s.resize((s.width * 2, s.height * 2), Image.NEAREST).save(OUT / "r24-doors.png")
    print("errors", b.eval("window.__errors || []"))
finally: b.close()
