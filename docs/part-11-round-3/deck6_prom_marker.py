"""(deck6_prom_marker.py: the same strip with a magenta box at her depth over the promenade's floor, 80 px up: whatever
covers the box is drawn in front of her, the rail. Into prom6-marker-strip.png; the user, 2026-12-02: "all of those have
to be behind the rails".)
Deck 6's promenade as one raw strip at the game's px, for deck 6's roughs (`tools/walk.py strip` shoots only inside):
she stands on the promenade's route, hidden and untouchable, and the camera goes screen by screen along it, as the
measure's pictures were shot. Into %TEMP%/bumbusik-playtest/walk/prom6-strip.png (and prom6.png in rows).

    python docs/part-11-round-3/deck6_prom_strip.py [m0 m1] [query]
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402

S = "window.__ship"


def main():
    m0, m1 = (float(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) > 2 else (98.0, 233.0)
    query = sys.argv[3] if len(sys.argv) > 3 else "?reset&play&did=bb1,lunch,bb_lift"
    b = pt.Browser(stepped=True)
    try:
        b.open(query, start=None)
        wait(1.0)
        x0, x1 = int(walk.x_of(m0)), int(walk.x_of(m1))
        strip = Image.new("RGB", (x1 - x0, walk.TOP + walk.BOTTOM))
        b.eval(f"(s => {{ const r = s.add.rectangle({x0}, {D6} + 1, {x1 - x0}, 81, 0xff00ff).setOrigin(0, 1)"
               f".setDepth(s.DEPTH.player); s.worldLayer.add(r); }})({S})")
        x = x0
        while x < x1:
            b.eval(f"{S}.spawnAt({{x: {x + 240}, y: {D6}, route: 'promenade'}}); {S}.player.setAlpha(0); {S}.safeUntil = 1e12")
            wait(1.5 if x == x0 else 0.6)
            b.eval(f"(c => {{ c.stopFollow(); c.centerOn({x + 240}, {D6 - 65}); }})({S}.cameras.main)")
            wait(0.2)
            b.eval(f"{S}.player.setVisible(false); {S}.balconyPic?.setVisible(false)")
            img = walk.snap(b)
            sx, sy = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
            dx, dy = int(round(sx)) - x, int(round(sy)) - (D6 - 200)
            strip.paste(img.crop((-dx, 200 - walk.TOP - dy, 480 - dx, 200 + walk.BOTTOM - dy)), (x - x0, 0))
            x += 480
        walk.OUT.mkdir(parents=True, exist_ok=True)
        strip.save(walk.OUT / "prom6-marker-strip.png")
        walk.rows_of(strip, m0, label=f"deck 6's promenade, {m0:g} to {m1:g} m").save(walk.OUT / "prom6-marker.png")
        print(walk.OUT / "prom6-marker.png", b.errors[-3:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
