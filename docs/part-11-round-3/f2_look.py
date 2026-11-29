"""F2 (the user's play, 2026-11-29: "The rival here should hold his net, now it just stands in front of him"): the rival
at his search rope on deck 5, as he is (his `idle`, the net standing by itself) and with the new idle (`hold`: his
hand on the pole), in the running game's own picture. Run from the repo's root:

    python docs/part-11-round-3/f2_look.py

Into docs/part-11-round-3/f2/: before.png, after.png (the game's pixels three times), hold.gif."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D5, exact_x  # noqa: E402

OUT = Path(__file__).resolve().parent / "f2"
S = "window.__ship"
P = f"{S}.world.people.byId.riv_rope"
W, H, K = 240, 130, 3


def shot(b):
    img = walk.snap(b)
    cam = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
    x = int(round(exact_x(80.2) - cam[0])) - W // 2
    y = int(round(D5 - cam[1])) - H + 18
    return img.crop((x, y, x + W, y + H)).resize((W * K, H * K), Image.NEAREST)


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=atrium-floor", start=None)
        b.wait(1.0)
        # (She where the user stood in their screenshot, by the lift's door, facing him.)
        b.teleport(exact_x(79.9), D5)
        b.eval(f"{S}.player.setFlipX(false)")
        b.eval(f"(c => {{ c.stopFollow(); c.centerOn({exact_x(80.2)}, {D5 - 45}); }})({S}.cameras.main)")
        b.wait(0.8)
        print("he:", b.eval(f"[{P}.x, {P}.dir, {P}.sprite.anims.currentAnim?.key, {P}.sprite.flipX]"))
        shot(b).save(OUT / "before.png")
        b.wait(0.3)
        print("now:", b.eval(f"[{P}.sprite.anims.currentAnim?.key, {P}.sprite.anims.currentAnim?.frameRate]"))
        shot(b).save(OUT / "after.png")
        frames = []
        # (The idles' clock is a frame a second: eight seconds, two rounds of his four frames.)
        for _ in range(32):
            frames.append(shot(b))
            b.wait(0.25)
        frames[0].save(OUT / "hold.gif", save_all=True, append_images=frames[1:], duration=250, loop=0, disposal=2)
        print(b.errors[-3:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
