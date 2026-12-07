"""Deck 7's play-test, 3, in the game: her crawl the whole way under the drone by real keys; a hit at a run and in a jump (frames);
the cans (their reach, a slip); after the catch; from the decks round it and from outside.
python docs/part-11-round-3/deck7/pt3_live2.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402
from pt3_live import OUT, Q, S, view  # noqa: E402


def near(b, up=100):
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    x0, y0 = int(b.eval(f"{S}.player.x") - v[0]) - 45, int(D7 - v[1])
    return img.crop((x0, y0 - up, x0 + 90, y0 + 8))


def sheet(fr, name, cols=8):
    w, h = fr[0].size
    sh = Image.new("RGB", (cols * (w + 2), -(-len(fr) // cols) * (h + 2)), (255, 255, 255))
    for i, f in enumerate(fr):
        sh.paste(f, (i % cols * (w + 2), i // cols * (h + 2)))
    sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST).save(OUT / name)


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=entourage7&cards=all", start=None)
        pt.wait(1.2)
        hit = lambda: b.eval(f"{S}.lastMishap?.id ?? null")  # noqa: E731
        # 1. the crawl, by keys, from the link's own start
        def fresh(m):
            t = 0
            while t < 12 and b.eval(f"{S}.mode !== 'play' || !!{S}.scareFrom || {S}.isSafe()"):
                b.advance(0.2, draw=False)
                t += 0.2
            b.teleport(X(m), D7)
            b.eval(f"{S}.lastMishap = null; {Q}.hitAt = -1e9; {Q}.slipAt = 0; {S}.safeUntil = 0")
            b.advance(0.2, draw=False)
        won = []
        for k in range(4):
            fresh(72.6)
            b.key("down", True)
            b.advance(0.15, draw=False)
            b.key("left", True)
            t = 0
            while t < 8 and b.eval(f"{S}.player.x") > X(65.0) and not hit():
                b.advance(0.1, draw=False)
                t += 0.1
            won.append((hit(), round(t, 1)))
            b.key("left", False)
            b.key("down", False)
        print("crawled through:", won)
        ran = []
        for k in range(12):
            fresh(72.6)
            b.key("left", True)
            t = 0
            while t < 4 and b.eval(f"{S}.player.x") > X(65.0) and not hit():
                b.advance(0.05, draw=False)
                t += 0.05
            b.key("left", False)
            ran.append(hit())
            if k == 0:
                first = t
            b.advance(0.3, draw=False)
        print("ran through:", ran)
        # 2. a hit at a run (a dive set on her)
        dive = f"(m => {{ const p = {S}.player; m.x = p.x + (p.body.velocity.x || 0) * 0.02; m.h = p.body.bottom < m.def.y - 10 ? m.def.y - p.body.top - 4 : 54; m.legs = []; m.t1 = {S}.time.now; m.leg(300, m.x, m.h); }})({Q})"
        fresh(70.0)
        b.eval(f"{Q}.hitAt = 1e12")
        b.key("left", True)
        b.advance(0.6, draw=False)
        b.eval(f"{Q}.hitAt = -1e9; {dive}")
        fr = []
        for k in range(16):
            b.advance(0.05, draw=False)
            fr.append(near(b))
        b.key("left", False)
        print("run:", hit())
        b.advance(1.4, draw=False)
        # 3. in a jump
        fresh(68.6)
        b.eval(f"{Q}.hitAt = 1e12")
        b.key("space", True)
        b.advance(0.3, draw=False)
        b.key("space", False)
        b.eval(f"{Q}.hitAt = -1e9; {dive}")
        for k in range(16):
            b.advance(0.05, draw=False)
            fr.append(near(b, 130).crop((0, 0, 90, 138)).resize((90, 138)) if False else near(b, 100))
        print("jump:", hit())
        sheet(fr, "pt3-live-run.png")
        # 4. the cans
        fresh(64.4)
        far = [1e9, -1e9]
        fr = []
        for k in range(160):
            b.advance(0.1, draw=False)
            for x, h, live in b.eval(f"{Q}.state().cans"):
                far = [min(far[0], x), max(far[1], x)]
            if 14 <= k < 30:
                fr.append(view(b, 58.4, 63.9))
        b.eval(f"{S}.cameras.main.startFollow({S}.player)")
        print("cans from", [round((f - X(61.0)) / 48, 2) for f in far], "m of the machine; standing at 64.4:", hit())
        sheet(fr, "pt3-live-cans.png", 4)
        slips = []
        for k in range(8):
            fresh(64.4 if k % 2 else 57.2)
            key = "left" if k % 2 else "right"
            b.key(key, True)
            t = 0
            while t < 2.2 and not hit():
                b.advance(0.05, draw=False)
                t += 0.05
            b.key(key, False)
            slips.append(hit())
            b.advance(0.3, draw=False)
        print("run past the machine:", slips)
        # 5. after the catch
        fresh(73.0)
        b.eval(f"{S}.progress.setFlag?.('catch')")
        b.advance(1.0, draw=False)
        print("catch:", b.eval(f"{S}.world.cond('flag:catch')"), b.eval(f"JSON.stringify({Q}.state())"))
        view(b, 65.6, 74.2).resize((826, 292), Image.NEAREST).save(OUT / "pt3-live-after.png")
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()


if __name__ == "__main__":
    main()
