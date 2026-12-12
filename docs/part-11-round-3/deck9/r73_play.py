"""Row 73 built (2026-12-12): deck 9's holiday granny on her scooter in the running game.
1. Her lap end (the flip, no turning clip), Bumbusik standing by the gallery's forward end: a frame every 0.1 s,
   r73-play-lap.gif (3x).
2. Her dash with real keys (→, D near her): a frame every 1/15 s, r73-play-dash.gif.
3. A tangerine thrown to her (F from 45 px): a frame every 0.1 s until she has eaten it, r73-play-eat.gif; and an 8x
   still of each bite frame's hand, r73-play-fist.png.

    python docs/part-11-round-3/deck9/r73_play.py"""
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
K = f"{S}.world.movers.find(m => m.def?.id === 'haz_scooter_9')"


def view(b, cx, w=320, top=100, bottom=8):
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(cx - w / 2 - v[0]), int(D9 - top - v[1]), int(cx + w / 2 - v[0]), int(D9 + bottom - v[1])))


def gif(frames, name, ms):
    big = [f.resize((f.width * 3, f.height * 3), Image.NEAREST) for f in frames]
    big[0].save(OUT / name, save_all=True, append_images=big[1:], duration=ms, loop=0)


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=scooter9", start=None)
        b.wait(1.0)
        b.eval(f"{S}.reachCheckpoint('cp_9_arrive')")
        # 1. Her lap's aft end, then back.
        b.eval(f"{S}.spawnAt({{x: {X(81.5)}, y: {D9}, route: 'inside'}})")
        b.eval(f"(q => {{ q.people[0].x = {X(88.0)}; q.dir = 1; q.waitUntil = 0; }})({K})")
        b.wait(0.5)
        b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({X(87.0)}, {D9 - 60}); }})()")
        fr = []
        for _ in range(60):
            b.advance(0.1, draw=False)
            fr.append(view(b, X(88.3)))
        gif(fr, "r73-play-lap.gif", 100)
        fr[0].resize((fr[0].width * 3, fr[0].height * 3), Image.NEAREST).save(OUT / "r73-play-still.png")
        b.eval(f"(() => {{ const s = {S}, c = s.cameras.main; c.startFollow(s.player); }})()")
        # 2. Her dash through her.
        b.eval(f"{S}.save.verbs.push('dash'); {S}.save.tangerines = 5")
        b.eval(f"(q => {{ q.people[0].x = {X(87.0)}; q.dir = -1; q.waitUntil = {S}.time.now + 60000; }})({K})")
        x = X(87.0)
        b.eval(f"{S}.spawnAt({{x: {x - 130}, y: {D9}, route: 'inside'}})")
        b.wait(0.8)
        b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({x}, {D9 - 60}); }})()")
        b.key("right", True)
        fr, tapped = [], False
        for i in range(36):
            b.advance(1 / 15, draw=False)
            if not tapped and x - b.eval(f"{S}.player.x") < 70:
                b.tap("d")
                tapped = True
            if i == 14:
                b.key("right", False)
            fr.append(view(b, x))
        b.key("right", False)
        gif(fr, "r73-play-dash.gif", 67)
        # 3. A tangerine.
        b.eval(f"{S}.spawnAt({{x: {x - 45}, y: {D9}, route: 'inside'}})")
        b.wait(0.6)
        b.eval(f"(q => {{ q.people[0].x = {x}; q.dir = -1; q.waitUntil = {S}.time.now + 60000; }})({K})")
        b.eval(f"{S}.save.tangerines = 3; {S}.player.setFlipX(false)")
        b.tap("f")
        fr, fists, seen = [], [], set()
        for _ in range(90):
            b.advance(0.1, draw=False)
            st = b.eval(f"{K}.state()")
            img = view(b, x, w=200)
            fr.append(img)
            f = st["frame"]
            if st["eating"] and f not in seen and len(fists) < 8:
                seen.add(f)
                fists.append(view(b, x, w=60, top=70, bottom=2))
        gif(fr, "r73-play-eat.gif", 100)
        row = Image.new("RGB", (len(fists) * 62, fists[0].height), (255, 255, 255))
        for i, f in enumerate(fists):
            row.paste(f, (i * 62, 0))
        row.resize((row.width * 6, row.height * 6), Image.NEAREST).save(OUT / "r73-play-fist.png")
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()


if __name__ == "__main__":
    main()
