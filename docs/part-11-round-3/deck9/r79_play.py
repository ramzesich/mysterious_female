"""Row 79 built (2026-12-12): deck 9's card players and the gull at 88.1 m in the running game, as she meets them.
1. The card players' loop as the game plays it (a frame every 0.1 s for 4.8 s), she on the balcony forward of them:
   r79-play-cards.gif (3x).
2. The gull perched on its balcony's rail, she two balconies forward: r79-play-gull.png (3x).
3. Her round the partition at 107.1 m with real keys (→ to the partition, Space): how far she gets, what is said, the gag:
   a frame every 0.15 s, r79-play-round.gif (3x).

    python docs/part-11-round-3/deck9/r79_play.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
D9 = floor_y(9)
X0, X1 = 5625, 5750


def view(b, cx, w=300, top=110, bottom=8):
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(cx - w / 2 - v[0]), int(D9 - top - v[1]), int(cx + w / 2 - v[0]), int(D9 + bottom - v[1])))


def gif(frames, name, ms):
    big = [f.resize((f.width * 3, f.height * 3), Image.NEAREST) for f in frames]
    big[0].save(OUT / name, save_all=True, append_images=big[1:], duration=ms, loop=0)


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        b.wait(1.0)
        b.eval(f"{S}.progress.learn('socks')")
        b.eval(f"{S}.spawnAt({{x: {X0 - 40}, y: {D9}, route: 'promenade'}})")
        b.wait(1.0)
        cards, seen = [], []
        for _ in range(48):
            b.advance(0.1, draw=False)
            cards.append(view(b, X0 + 20))
            seen.append(b.eval(f"{S}.world.movers.find(m => m.def?.id === 'haz_cards').img.frame.name"))
        print("frames shown:", sorted(set(seen), key=int))
        gif(cards, "r79-play-cards.gif", 100)
        gx = b.eval(f"{S}.world.movers.find(m => m.def?.id === 'gull_9_4').sprite.x")
        b.eval(f"{S}.spawnAt({{x: {gx - 190}, y: {D9}, route: 'promenade'}})")
        b.wait(1.0)
        g = view(b, gx - 80, w=320)
        g.resize((g.width * 3, g.height * 3), Image.NEAREST).save(OUT / "r79-play-gull.png")
        print("gull at m", round((gx - 480) / 48, 2), b.eval(f"{S}.world.movers.find(m => m.def?.id === 'gull_9_4').state"))
        # Round the partition at 107.1 m, from the balcony forward of it.
        b.eval(f"{S}.spawnAt({{x: {X0 - 60}, y: {D9}, route: 'promenade'}})")
        b.wait(1.0)
        rounds, far, log = [], 0, []
        b.key("right", True)
        t = 0
        while not b.eval(f"!!{S}.partitionAt()") and t < 3:
            b.advance(0.05, draw=False); t += 0.05
        b.key("space", True); b.advance(0.08, draw=False); b.key("space", False)
        for _ in range(40):
            b.advance(0.15, draw=False)
            st = b.state()
            far = max(far, st["x"])
            log.append((st["mode"], round(st["x"]), b.eval(f"{S}.lastMishap?.gag || ''")))
            rounds.append(view(b, X0, w=300))
        b.key("right", False)
        gif(rounds, "r79-play-round.gif", 150)
        print("furthest x", far, "partition", X0, "log", log[::4])
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()


if __name__ == "__main__":
    main()
