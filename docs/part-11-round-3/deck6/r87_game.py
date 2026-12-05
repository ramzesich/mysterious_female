"""Row 87 in the running game (src/world/doorjet.js): the sticker door's kid and his jet.
    python docs/part-11-round-3/deck6/r87_game.py watch|walk|robot
  watch  she stands forward of the door, out of the jet's way: one round, 30 a second, cropped as r87-kid-play.gif
  walk   she walks forward from 45.5 m into the jet;  robot  she rides the robot's top through it
-> r87-game-<case>.gif (3x for watch, 2x the whole view otherwise)"""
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
M = f"{S}.world.movers.find(m => m.def && m.def.id === 'haz_doorjet_6')"
R = f"{S}.world.movers.find(m => m.def && m.def.id === 'haz_robot')"


def main():
    case = sys.argv[1] if len(sys.argv) > 1 else "watch"
    b = pt.Browser(stepped=True)
    frames = []
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        start = {"watch": walk.x_of(37.6), "walk": walk.x_of(45.5), "robot": walk.x_of(46)}[case]
        b.eval(f"{S}.spawnAt({{x: {start}, y: {D6}, route: 'inside'}})")
        wait(1.0)
        # (from the round's start: wait for the door to be shut and the round to begin)
        for _ in range(400):
            if b.eval(f"({M}.where({S}.time.now)[0])") == "shut":
                break
            b.advance(0.05, draw=False)
        for _ in range(400):
            if b.eval(f"({M}.where({S}.time.now)[0])") != "shut":
                break
            b.advance(1 / 60, draw=False)
        if case == "robot":
            b.eval(f"(R => {{ R.x = {walk.x_of(47)}; R.dir = -1; R.pausedUntil = 0; R.sprite.x = R.zone.x = R.x; R.zone.body.updateFromGameObject(); }})({R})")
            b.eval(f"(R => {S}.spawnAt({{x: R.x, y: {D6} - R.h - 2, route: 'inside'}}))({R})")
            b.advance(0.3, draw=False)
        b.eval(f"{S}.player.setFlipX(true)")
        left = b.eval(f"{M}.door.left")
        print("door", b.eval(f"[{M}.door.left, {M}.door.img.depth, {M}.p.sprite.depth, {S}.player.depth, {M}.outX, {M}.inX]"))
        cam = walk.x_of(41.6)
        held = None
        n = 150 if case == "watch" else 130
        step = 1 / 30 if case == "watch" else 0.1
        for i in range(n):
            b.eval(f"(c => {{ c.stopFollow(); c.centerOn({cam}, {D6 - 60}); }})({S}.cameras.main)")
            if case == "walk" and i == 2:
                b.key("left", True); held = "left"
            if held and b.eval(f"{S}.mode") != "play":
                b.key(held, False); held = None
            b.advance(step, draw=False)
            img = walk.snap(b)
            if case == "watch":
                v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
                ox, oy = int(left - v[0]), int(D6 - v[1])
                img = img.crop((ox - 40, oy - 90, ox + 200, oy + 8))
            frames.append(img)
        if held:
            b.key(held, False)
        print("errors:", b.eval("window.__errors || []"), "mishap:", b.eval(f"({S}.lastMishap || {{}}).id || ''"))
    finally:
        b.close()
    Z = 3 if case == "watch" else 2
    big = [f.resize((f.width * Z, f.height * Z), Image.NEAREST) for f in frames]
    big[0].save(OUT / f"r87-game-{case}.gif", save_all=True, append_images=big[1:], duration=33 if case == "watch" else 100, loop=0)
    if case == "watch":
        pick = [8, 14, 22, 30, 45, 62, 80, 92]
        w, h = frames[0].size
        sheet = Image.new("RGB", (w * 2 * 4, h * 2 * 2))
        for k, i in enumerate(pick):
            sheet.paste(frames[i].resize((w * 2, h * 2), Image.NEAREST), ((k % 4) * w * 2, (k // 4) * h * 2))
        sheet.save(OUT / "r87-game-watch.png")
    print(OUT / f"r87-game-{case}.gif")


if __name__ == "__main__":
    main()
