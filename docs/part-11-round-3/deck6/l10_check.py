"""Row L10 built (2026-12-03): deck 6's checkpoint on the Internet Cafe's aft wall (`cp_6_cafe`, the white crew door at
72.86 m, the fern at 72.2 m), in the running game from the renderer snapshot: she walks forward from 78 m past it (shut
before, lit after: the game's full view each time), then is sent back from the cabins at 55 m.

    python docs/part-11-round-3/deck6/l10_check.py
Into docs/part-11-round-3/deck6/l10-built.png (2x: before above, after below).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, exact_x, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"


def view(b, cx):
    b.eval(f"{S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({cx}, {D6 - 60})")
    b.advance(1 / 60, draw=True)
    b.advance(1 / 60, draw=True)
    return walk.snap(b).convert("RGB")


def main():
    x = exact_x(72.86)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        # (The forward lobby's door across the deck at 74 m held open: her walk is the lamp's test, not the door's.)
        b.eval(f"{S}.bulkheads.filter(d => Math.abs(d.x - {exact_x(74)}) < 4).forEach(d => {{ d.held = new Set(['check']); {S}.setBulkheadOpen(d, true); }})")
        b.eval(f"{S}.spawnAt({{x: {exact_x(78)}, y: {D6}, route: 'inside'}})")
        wait(1.5)
        print("before:", b.eval(f"{S}.save.lastCheckpoint"))
        before = view(b, x - 20)
        b.eval(f"{S}.cameras.main.startFollow({S}.player)")
        b.key("left", True)
        for _ in range(200):
            b.advance(0.05, draw=False)
            if b.eval(f"{S}.player.x") < exact_x(71.5):
                break
        b.key("left", False)
        wait(0.6)
        print("passed at", round(b.eval(f"{S}.player.x")), "->", b.eval(f"{S}.save.lastCheckpoint"))
        b.eval(f"{S}.spawnAt({{x: {exact_x(78)}, y: {D6}, route: 'inside'}})")
        wait(1.0)
        b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setVelocityX(0); {S}.player.setFlipX(true)")
        after = view(b, x - 20)
        b.eval(f"{S}.spawnAt({{x: {exact_x(55)}, y: {D6}, route: 'inside'}})")
        wait(1.0)
        b.eval(f"{S}.respawn()")
        wait(2.0)
        px = b.eval(f"{S}.player.x")
        print("hit at 55 m, back at x", round(px), "=", round((px - exact_x(0)) / (exact_x(1) - exact_x(0)), 2), "m; door x", x,
              "deck", b.eval(f"{S}.player.y"), D6)
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    both = Image.new("RGB", (before.width, before.height * 2 + 4), (255, 255, 255))
    both.paste(before, (0, 0))
    both.paste(after, (0, before.height + 4))
    both.resize((both.width * 2, both.height * 2), Image.NEAREST).save(OUT / "l10-built.png")


if __name__ == "__main__":
    main()
