"""The Stardust Lounge's entrance as the game draws it (deck 6, 203.4 m): the renderer's snapshot round it, at game px,
with its name and without (for the redraw's rough). Into marquee-now.png and marquee-bare.png beside this file.
    python docs/part-11-round-3/deck6/leftovers/marquee_shot.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
X = 10243
BOX = (X - 80, D6 - 150, X + 80, D6 + 10)


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X + 300}, y: {D6}, route: 'inside'}})")
        wait(1.0)
        b.eval(f"(() => {{ const s = {S}; s.player.setAlpha(0); s.cameras.main.stopFollow(); s.cameras.main.centerOn({X}, {D6 - 70}); }})()")
        b.advance(0.3, draw=False)
        for name, hide in (("now", False), ("bare", True)):
            if hide:
                b.eval(f"{S}.children.list.filter(o => o.type === 'Text' && o.text === 'STARDUST LOUNGE').forEach(o => o.setVisible(false))")
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))).save(OUT / f"marquee-{name}.png")
            print(name, v)
    finally:
        b.close()


if __name__ == "__main__":
    main()
