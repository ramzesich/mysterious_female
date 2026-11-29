"""F8 (the user's play, 2026-11-29: "Let's replace the cart with something low she can low-hop over, like you already
suggested before. But make it so that she still can normal-jump from it to the shelf"): what a low thing in the laundry
cart's place must be, measured in the running game before any picture is made. The cart's solid (deck 4, 144.9 m,
`climb_0`) is made a box of each size at each place in turn (its picture hidden), and:

- with the lunch, every take-off 12 to 76 px short of it, both ways (`walk.take_off`): how many get by (past it, or onto
  it: she steps off the far side);
- hands free, standing on it at each px of its top, a full jump held toward the shelf (146.37 m, 66 px up, 31 px wide):
  from how many she lands on the shelf;
- hands free from the floor forward of it, a jump at the shelf: never (the cart's puzzle stays: not from the floor).

    python docs/part-11-round-3/f8_proto.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D4, exact_x  # noqa: E402

S, W = "window.__ship", "window.__ship.world"
BOX = f"{W}.solids.find(t => t.id === 'climb_0')"
SHELF = exact_x(146.37)
UP = 66


def box(b, x, w, h):
    b.eval(f"(t => {{ t.items[0].setVisible(false); t.zone.setPosition({x}, {D4}); t.zone.setSize({w}, {h}); t.zone.body.updateFromGameObject(); t.x = {x}; }})({BOX})")


def to_shelf(b, x, w, h):
    """Standing on the box at each 2 px of its top (her middle), a full jump aft: where she comes down."""
    got = []
    for dx in range(-(w // 2) - 4, w // 2 + 5, 2):
        b.eval(f"{S}.spawnAt({{x: {x + dx}, y: {D4 - h}, route: 'inside'}})")
        b.wait(0.35)
        on = D4 - walk.js(b, f"{S}.player.y")
        if abs(on - h) > 1.5:
            continue                    # (off its top at this px: she stood on the floor)
        b.key("right", True)
        b.key("space", True)
        for i in range(90):
            b.advance(1 / 60)
            if i > 10 and walk.js(b, f"{S}.player.body.blocked.down || {S}.player.body.touching.down"):
                break
        b.key("right", False)
        b.key("space", False)
        b.wait(0.15)
        up = round(D4 - walk.js(b, f"{S}.player.y"))
        got.append((dx, up))
    return got


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=deck4-aft", start=None)
        b.wait(1.0)
        print("the shelf's middle", SHELF, "the cart's", b.eval(f"{BOX}.zone.x"), "its zone", b.eval(f"[{BOX}.zone.width, {BOX}.zone.height]"))
        # (From the floor, hands free, a jump at the shelf from each 4 px forward of it: never on it.)
        b.eval(f"(t => {{ t.items[0].setVisible(false); t.zone.setPosition(-9999, {D4}); t.zone.body.updateFromGameObject(); }})({BOX})")
        floor = []
        for off in range(20, 121, 4):
            b.eval(f"{S}.spawnAt({{x: {SHELF - off}, y: {D4}, route: 'inside'}})")
            b.wait(0.3)
            b.key("right", True)
            b.key("space", True)
            for i in range(90):
                b.advance(1 / 60)
                if i > 10 and walk.js(b, f"{S}.player.body.blocked.down || {S}.player.body.touching.down"):
                    break
            b.key("right", False)
            b.key("space", False)
            b.wait(0.15)
            floor.append(round(D4 - walk.js(b, f"{S}.player.y")))
        print("from the floor, no box: on the shelf from", sum(1 for u in floor if u == UP), "of", len(floor), "take-offs")
        # (The two pillows as generated: 31 x 13, their body 25 x 10 as a solid's is, 6 px narrower and 3 lower.)
        for (w, h) in ((25, 10),):
            for back in (62, 66, 70, 74):
                x = SHELF - back
                box(b, x, w, h)
                res = to_shelf(b, x, w, h)
                on = [dx for dx, up in res if up == UP]
                line = f"box {w} x {h}, its middle {back} px forward of the shelf's: on the shelf from {len(on)} of {len(res)} spots on its top"
                for side, way in ((1, "forward"), (-1, "aft")):
                    out = [walk.take_off(b, 4, x, side, off, "lunch")[0] for off in range(12, 77, 4)]
                    ok = sum(1 for o in out if o in ("past", "on top"))
                    line += f"; the lunch going {way}: {ok} of {len(out)}"
                    b.eval(f"if ({W}.carry) {W}.carryBox.drop()")
                    b.wait(0.4)
                print(line)
        print(b.errors[-2:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
