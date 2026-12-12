"""Item 6 built (2026-12-12): deck 9's golfer in the running game, from his start link's place.
1. His whole round, she standing aft of the stairs' spot: a frame every 0.1 s, r6-play-round.gif (3x), and his state's log.
2. Her dash through him with real keys (from aft, D 60 px short): a frame every 1/15 s, r6-play-dash.gif.
3. A tangerine thrown to him (F from 45 px forward of him): it drops at his putter's head; his ball putted, then it; a frame
   every 0.1 s until it lies, r6-play-fruit.gif, and a
   still of where it lies with her by it, r6-play-fruit.png.

    python docs/part-11-round-3/deck9/r6_play.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
D9 = floor_y(9)
K = f"{S}.world.movers.find(m => m.def?.id === 'haz_golfer_9')"


def view(b, cx, w=340, top=100, bottom=8):
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(cx - w / 2 - v[0]), int(D9 - top - v[1]), int(cx + w / 2 - v[0]), int(D9 + bottom - v[1])))


def gif(frames, name, ms):
    big = [f.resize((f.width * 3, f.height * 3), Image.NEAREST) for f in frames]
    big[0].save(OUT / name, save_all=True, append_images=big[1:], duration=ms, loop=0)


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=golfer9", start=None)
        b.wait(0.5)
        print("errors:", b.eval("window.__errors || []"))
        print(b.eval(f"{K}.state()"))
        b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({X(105.5)}, {D9 - 60}); }})()")
        fr, log, last = [], [], None
        for i in range(140):
            b.advance(0.1, draw=False)
            fr.append(view(b, X(105.3)))
            st = b.eval(f"{K}.state()")
            key = (st["phase"], st["ball"])
            if key != last:
                log.append((round(i * 0.1, 1), st["phase"], st["ball"], round(st["x"], 1), st["dir"]))
                last = key
        gif(fr, "r6-play-round.gif", 100)
        for i, k in enumerate((0, 20, 40, 70, 100, 130)):
            fr[k].resize((fr[k].width * 3, fr[k].height * 3), Image.NEAREST).save(OUT / f"r6-play-{i + 1}.png")
        for row in log:
            print(row)
        hold = (f"(q => {{ q.phase = 'address'; q.k = -1e9; q.ballState = 'rest'; delete q.jug; const p = q.people[0];"
                f" p.x = q.home; p.dir = 1; }})({K})")
        # 2. Her dash.
        b.eval(f"(() => {{ const c = {S}.cameras.main; c.startFollow({S}.player); }})()")
        b.eval(hold)
        b.eval(f"{S}.save.verbs.push('dash'); {S}.save.tangerines = 5")
        x = X(103.4)
        b.eval(f"{S}.spawnAt({{x: {x + 120}, y: {D9}, route: 'inside'}})")
        b.wait(0.6)
        b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({x}, {D9 - 60}); }})()")
        b.key("left", True)
        fr, tapped = [], False
        for i in range(45):
            b.advance(1 / 15, draw=False)
            hx = b.eval(f"{S}.player.x")
            if not tapped and hx - x < 60:
                b.tap("d")
                tapped = True
            if hx < x - 60:
                b.key("left", False)
            fr.append(view(b, x, w=300))
        b.key("left", False)
        gif(fr, "r6-play-dash.gif", 67)
        # 3. A tangerine.
        b.eval(hold)
        b.eval(f"{S}.spawnAt({{x: {x - 45}, y: {D9}, route: 'inside'}})")
        b.wait(0.6)
        b.eval(f"{S}.save.tangerines = 3; {S}.player.setFlipX(false)")
        b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({x + 40}, {D9 - 60}); }})()")
        b.tap("f")
        fr, end = [], 0
        b.wait_for(f"{K}.state().fruit !== null", timeout=5)
        b.eval(f"{K}.k = 0")
        for i in range(90):
            b.advance(0.1, draw=False)
            fr.append(view(b, x + 40, w=300))
            st = b.eval(f"{K}.state()")
            if st["fruit"] is None and i > 10:
                end += 1
                if end > 8:
                    break
        gif(fr, "r6-play-fruit.gif", 100)
        fr[-1].resize((fr[-1].width * 3, fr[-1].height * 3), Image.NEAREST).save(OUT / "r6-play-fruit.png")
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()


main()
