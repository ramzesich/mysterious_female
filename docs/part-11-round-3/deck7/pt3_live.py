"""Deck 7's play-test, 3, in the game: the room as built (pt3-live.png), then the drone hits her (frames), a can, and after the
catch. python docs/part-11-round-3/deck7/pt3_live.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_entourage')"


def view(b, lo, hi):
    b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({X((lo + hi) / 2)}, {D7 - 60}); }})()")
    b.advance(0.1, draw=False)
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(X(lo) - v[0]), int(D7 - 136 - v[1]), int(X(hi) - v[0]), int(D7 + 10 - v[1])))


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=entourage7&cards=all", start=None)
        pt.wait(1.5)
        print("errors:", b.eval("window.__errors || []"))
        print(b.eval(f"JSON.stringify({Q}.state())"))
        rows = [view(b, 57, 65.6), view(b, 65.6, 74.2)]
        # the flight sampled: is it ever within a ring but off its opening; how low
        b.eval(f"(() => {{ const m = {Q}; window.__fl = []; const u = m.update.bind(m); m.update = (d, t) => {{ u(d, t); window.__fl.push([m.x, m.h, m.px, m.def.y - m.py]); }}; }})()")
        b.advance(40, draw=False)
        fl = b.eval("window.__fl")
        g = b.eval(f"{Q}.def.rings")
        bad = [f for f in fl if any(abs(f[2] - r) < 32 and not 53 < f[3] < 86 for r in g)]
        z = [sum(1 for f in fl if f[0] < g[0]), sum(1 for f in fl if g[0] <= f[0] < g[1]), sum(1 for f in fl if f[0] >= g[1])]
        print("frames", len(fl), "off an opening", len(bad), bad[:3], "lowest", min(f[3] for f in fl), "highest", max(f[3] for f in fl), "zones", z)
        sh = Image.new("RGB", (rows[0].width, rows[0].height * 2 + 4), (255, 255, 255))
        for i, r in enumerate(rows):
            sh.paste(r, (0, i * (r.height + 4)))
        sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST).save(OUT / "pt3-live.png")
        # the hit: standing between the rings until it comes
        b.eval(f"{S}.cameras.main.startFollow({S}.player)")
        b.teleport(X(68.6), D7)
        t = 0
        while t < 40 and not b.eval(f"{Q}.state().on"):
            b.advance(0.1, draw=False)
            t += 0.1
        print("hit after", round(t, 1), b.eval(f"{S}.lastMishap?.id"))
        fr = []
        for k in range(24):
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            x0, y0 = int(b.eval(f"{S}.player.x") - v[0]) - 40, int(D7 - v[1])
            fr.append(img.crop((x0, y0 - 90, x0 + 80, y0 + 8)))
            b.advance(0.16, draw=False)
        print(b.eval(f"JSON.stringify({Q}.state())"))
        sh = Image.new("RGB", (8 * 82, 3 * 100), (255, 255, 255))
        for i, f in enumerate(fr):
            sh.paste(f, (i % 8 * 82, i // 8 * 100))
        sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST).save(OUT / "pt3-live-hit.png")
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()


if __name__ == "__main__":
    main()
