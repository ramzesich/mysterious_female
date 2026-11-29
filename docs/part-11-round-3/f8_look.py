"""F8: the two pillows in the laundry cart's place (deck 4, 145.0 m), recorded in the running game with real keys: the
lunch carried forward under the shelf, onto them and off; and her climb, hands free, from the floor onto them and
from them onto the feather's shelf. Run from the repo's root:

    python docs/part-11-round-3/f8_look.py

Into docs/part-11-round-3/f8/: lunch-over.gif, climb.gif (50 ms a frame, the game's pixels three times), placed.png."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D4, exact_x  # noqa: E402

OUT = Path(__file__).resolve().parent / "f8"
S, W = "window.__ship", "window.__ship.world"
AT = exact_x(145.0)
WD, HT, K = 300, 130, 3


def crop(b):
    img = walk.snap(b)
    cam = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
    x = max(0, min(480 - WD, int(round(AT + 30 - cam[0])) - WD // 2))
    y = int(round(D4 - cam[1])) - HT + 16
    return img.crop((x, y, x + WD, y + HT)).resize((WD * K, HT * K), Image.NEAREST)


def gif(name, frames):
    frames[0].save(OUT / f"{name}.gif", save_all=True, append_images=frames[1:], duration=50, loop=0, disposal=2)
    print(name, len(frames))


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=deck4-aft", start=None)
        b.wait(1.0)
        # (The vacuum that crosses this stretch held forward of it: this is the pillows' picture.)
        b.eval(f"(v => {{ v.minX = {exact_x(119)}; v.maxX = {exact_x(124)}; v.sprite.x = {exact_x(120)}; }})({S}.vacuums[0])")
        b.teleport(AT - 80, D4)
        b.eval(f"{S}.player.setFlipX(false)")
        b.wait(1.0)
        crop(b).save(OUT / "placed.png")
        # The lunch, from aft: under the shelf, a hop onto the pillows once clear of it, off their forward side.
        b.eval(f"{W}.carryBox.take('lunch')")
        b.teleport(AT + 150, D4)
        b.wait(0.8)
        frames, t, hopped = [], 0.0, False
        b.key("left", True)
        while t < 3.2:
            x = walk.js(b, f"{S}.player.x")
            if not hopped and x <= AT + 38:
                b.key("space", True)
                hopped = True
            if x < AT - 70:
                break
            frames.append(crop(b))
            b.wait(0.05)
            t += 0.05
        b.key("left", False)
        b.key("space", False)
        print("the lunch:", pt.her(b)["carry"], pt.her(b)["m"])
        gif("lunch-over", frames)
        b.eval(f"if ({W}.carry) {W}.carryBox.drop()")
        b.wait(0.5)
        # Her climb, hands free: from the floor onto the pillows, from them onto the shelf.
        b.teleport(AT - 90, D4)
        b.wait(0.8)
        frames, t, step, on = [], 0.0, 0, 0.0
        b.key("right", True)
        while t < 5.0:
            s = pt.her(b)
            down = walk.js(b, f"{S}.player.body.blocked.down || {S}.player.body.touching.down")
            if step == 0 and s["x"] >= AT - 44:
                b.key("space", True)                     # a jump at the pillows
                step = 1
            elif step == 1 and s["x"] >= AT - 2:
                b.key("right", False)                    # the way let go over them: she comes down on them
                step = 2
            elif step == 2 and down and D4 - s["y"] > 8:
                b.key("space", False)
                step, on = 3, t
            elif step == 3 and t >= on + 0.35:
                b.key("right", True)                     # from them, a jump at the shelf
                b.key("space", True)
                step = 4
            elif step == 4 and down and D4 - s["y"] >= 66:
                b.key("right", False)
                b.key("space", False)
                step = 5
                t = max(t, 4.3)
            frames.append(crop(b))
            b.wait(0.05)
            t += 0.05
        b.key("right", False)
        b.key("space", False)
        print("the climb: step", step, "her feet", round(D4 - pt.her(b)["y"]), "px up")
        gif("climb", frames)
        print(b.errors[-2:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
