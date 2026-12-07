"""Deck 7's play-test, 3: her spin from the hit in a jump (frames), a lying can under her (frames), standing on one."""
from pt3_live2 import D7, OUT, Q, S, X, near, pt, sheet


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
        fr, k, when = [], [], []
        for i in range(48):
            b.advance(1 / 20, draw=False)
            if i % 2 == 0 or i < 14:
                fr.append(near(b, 130))
            q = b.eval(f"[{S}.player.visible, {S}.grounded, !!{S}.gagPending, {Q}.gag?.k ?? null]")
            when.append(q)
        b.key("left", False)
        b.key("space", False)
        print("jump:", b.eval(f"{S}.lastMishap?.id"), when[:16])
        sheet(fr[:32], "pt3-live-jump.png")
        t = 0
        while t < 12 and b.eval(f"{S}.mode !== 'play' || !!{S}.scareFrom || {S}.isSafe()"):
            b.advance(0.2, draw=False)
            t += 0.2
        print("back:", b.eval(f"[{S}.mode, {S}.player.visible, {S}.player.alpha]"), round(t, 1))
        # a lying can, run onto
        b.eval(f"{S}.lastMishap = null")
        b.teleport(X(64.2), D7)
        for i in range(120):
            b.advance(0.1, draw=False)
            c = [c for c in b.eval(f"{Q}.cans.map(c => [c.x, c.rolling, c.way])") if c[1] is False and c[2] > 0]
            if c:
                break
        b.eval(f"{Q}.shot.at = 1e12")
        print("lying:", c)
        b.teleport(c[0][0], D7)
        b.advance(0.4, draw=False)
        print("standing on it:", b.eval(f"{S}.lastMishap?.id ?? null"))
        b.teleport(c[0][0] + 50, D7)
        b.eval(f"{Q}.cans.forEach(c => c.t0 += 1000)")
        b.key("left", True)
        fr = []
        for i in range(16):
            b.advance(0.07, draw=False)
            fr.append(near(b, 80))
        b.key("left", False)
        print("run onto:", b.eval(f"{S}.lastMishap?.id ?? null"), b.eval("window.__errors || []"))
        sheet(fr, "pt3-live-can.png")
    finally:
        b.close()


if __name__ == "__main__":
    main()
