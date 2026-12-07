"""Deck 7's play-test, 6: her look at the cat's portrait: a second still (recorded, pt6-look.gif and .png, in real pixels x2), ↑, again
only once she has moved, a key cutting it, the handlers coming up to her.

    python docs/part-11-round-3/deck7/pt6_look.py"""
import sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt
import walk
from playtest import D7, exact_x as X
S = "window.__ship"
G = f"{S}.world.movers.find(m => m.constructor.name === 'GalleryPainting')"
b = pt.Browser(stepped=True)


def mode():
    return b.eval(f"[{S}.mode, {S}.player.anims.currentAnim?.key, Math.round({S}.player.x - {X(140)}), Math.round({G}.x - {X(140)}), {G}.state]")


try:
    b.open("?play&stay&at=gallery7", start=None)
    pt.wait(1)
    # The handlers put away at their forward end for the first checks.
    b.eval(f"{G}.x = {G}.def.x0; {G}.state = 'held'")
    b.teleport(X(140) - 48, D7)
    b.hold("right", 0.22)
    pt.wait(0.2)
    print("walked up", mode())
    frames = []
    for i in range(60):
        b.advance(0.1, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        x, y = int(X(140) - v[0]), int(D7 - v[1])
        frames.append(img.crop((x - 110, y - 100, x + 110, y + 12)).resize((660, 336), 0))
        if i % 5 == 0:
            print(i / 10, mode())
    frames[0].save(HERE / "pt6-look.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
    pick = [frames[k] for k in (6, 14, 17, 22, 28, 34, 38, 42)]
    o = Image.new("RGB", (330 * 4, 168 * 2))
    for i, f in enumerate(pick):
        o.paste(f.resize((330, 168), 0).convert("RGB"), (330 * (i % 4), 168 * (i // 4)))
    o.save(HERE / "pt6-look.png")
    pt.wait(4)
    print("stood on, not again:", mode())
    b.tap("up")
    pt.wait(0.3)
    print("up:", mode())
    b.hold("right", 0.06)
    pt.wait(0.1)
    print("a key cuts it:", mode())
    b.hold("left", 0.06)
    pt.wait(1.5)
    print("moved, a second still:", mode())
    pt.wait(5)
    # The handlers: carrying aft, 70 px forward of her, as she looks.
    b.eval(f"{G}.x = {S}.player.x - 150; {G}.state = 'carry'; {G}.dir = 1; {G}.play('walkE')")
    b.tap("up")
    for i in range(30):
        pt.wait(0.1)
        if i % 3 == 0 or mode()[4] != "carry":
            print(i, mode())
        if mode()[4] != "carry":
            break
finally:
    b.close()
