"""Deck 7's play-test, 3: the drone on her in a jump, frame by frame; the room seen from deck 8, deck 6 and outside."""
from pt3_live2 import D7, OUT, Q, S, X, near, pt, sheet, walk


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=entourage7&cards=all", start=None)
        pt.wait(1.0)
        b.eval(f"{Q}.hitAt = 1e12")
        b.teleport(X(69.0), D7)
        b.advance(0.4, draw=False)
        b.key("left", True)
        b.advance(0.3, draw=False)
        b.key("space", True)
        b.advance(0.25, draw=False)
        b.eval(f"(m => {{ const p = {S}.player; m.x = p.x; m.h = m.def.y - p.body.top - 6; m.legs = []; m.t1 = {S}.time.now; m.leg(400, m.x - 40, m.h); m.hitAt = -1e9; }})({Q})")
        fr = []
        for k in range(16):
            b.advance(0.05, draw=False)
            fr.append(near(b, 130))
        b.key("left", False)
        b.key("space", False)
        print("jump:", b.eval(f"{S}.lastMishap?.id"), b.eval(f"JSON.stringify({Q}.state())"))
        sheet(fr, "pt3-live-jump.png")
        pt.wait(5)
        for name, y in (("deck8", D7 - 144), ("deck6", D7 + 144)):
            b.teleport(X(68.6), y)
            b.advance(1.5, draw=False)
            walk.snap(b).save(OUT / f"pt3-live-{name}.png")
        b.teleport(X(68.6), D7)
        b.advance(0.5, draw=False)
        b.tap("o") if "o" in pt.KEYS else b.eval(f"{S}.toggleOverview?.()")
        b.advance(1.5, draw=False)
        walk.snap(b).save(OUT / "pt3-live-out.png")
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()


if __name__ == "__main__":
    main()
