"""Row 84, the jammed printer in the running game (2026-12-03), from the renderer's snapshot, 10 frames a second:
  watch  his round from late in his typing: the printer jams (red, smoke), he rolls over, thumps it (green), rolls back
  pass   she walks aft past him while he is at the smoking printer (the smoke does nothing to her); she waits aft of the printer until he is there

    python docs/part-11-round-3/deck6/r84_play.py watch|pass
Into docs/part-11-round-3/deck6/r84-play-<case>.gif (2x, the cafe) and r84-play-<case>-full.png (the game's whole view
at the thump); his leg and her state printed.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
M = f"{S}.world.movers.find(m => m.def && m.def.id === 'haz_tech_6')"
BOX = (3570, 1186, 3970, 1286)


def state(b):
    return b.eval(f"(m => {{ const [l, t] = m.where({S}.time.now); return [l.what, +t.toFixed(2), Math.round(m.p.cx), Math.round({S}.player.x), {S}.mode, {S}.lastMishap ?? '', m.wisps.length, m.pr ? Math.round(m.pr.x) : null]; }})({M})")


def main():
    case = sys.argv[1] if len(sys.argv) > 1 else "watch"
    b = pt.Browser(stepped=True)
    frames, full = [], None
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: 2400, y: {D6}, route: 'inside'}})")
        wait(1.0)
        for _ in range(400):
            st = state(b)
            if st[0] == "type" and 0.8 < st[1] < 1.0:
                break
            b.advance(0.05, draw=False)
        # (She watches from aft of the printer, out of his way, or waits forward of it to walk past.)
        b.eval(f"{S}.spawnAt({{x: 3955, y: {D6}, route: 'inside'}})")
        b.advance(0.1, draw=False)
        b.eval(f"(() => {{ const s = {S}; s.player.setFlipX({'true' if case == 'watch' else 'false'}); s.viewOverride = 6; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(BOX[0] + BOX[2]) // 2}, {D6 - 65}); }})()")
        held = False
        for i in range(85):
            st = state(b)
            if case == "pass" and st[0] == "turnk" and st[3] > 3900:
                b.eval(f"{S}.spawnAt({{x: 3800, y: {D6}, route: 'inside'}})")
                b.advance(0.05, draw=False)
                b.eval(f"(() => {{ const s = {S}; s.player.setFlipX(false); s.cameras.main.stopFollow(); s.cameras.main.centerOn({(BOX[0] + BOX[2]) // 2}, {D6 - 65}); }})()")
            if case == "pass" and st[0] == "thump" and not held:
                b.key("right", True); held = True
            if held and st[3] > 3960:
                b.key("right", False); held = False
            b.advance(0.1, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            frames.append(img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))))
            if full is None and st[0] == "thump" and st[1] > 0.4:
                full = img
            if i % 5 == 0:
                print(round(i / 10, 1), st)
        if held:
            b.key("right", False)
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    big = [f.resize((w * 2, h * 2), Image.NEAREST) for f in frames]
    big[0].save(OUT / f"r84-play-{case}.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
    if full is not None:
        full.resize((full.width * 2, full.height * 2), Image.NEAREST).save(OUT / f"r84-play-{case}-full.png")


if __name__ == "__main__":
    main()
