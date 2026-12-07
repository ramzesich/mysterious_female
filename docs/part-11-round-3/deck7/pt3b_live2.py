"""The florist seen from everywhere: past the rope, at the lift, at the aft urn, from decks 6 and 8, outside, after the catch, with a
tangerine and a tray; and 60 s of runs through by real keys. Into pt3b-live2.png. python docs/part-11-round-3/deck7/pt3b_live2.py"""
import random
import sys

from PIL import Image

import pt3b_live as L
from pt3b_live import D7, OUT, Q, S, X, pt, ready, shots, st, wait, wait_js, walk


def shoot(b, what, dy=0):
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    y = int(D7 - 136 - v[1]) + dy
    shots.append(img.crop((0, max(0, y), 480, max(0, y) + 144)))
    print(len(shots), what, st(b))


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&stay&at=lobby7&tangerines=infinite", start=None)
        wait(1.0)
        b.teleport(X(82.6), D7)
        for m in (79.0, 80.0):
            L.place(b, m, 1)
            wait(0.05)
            shoot(b, f"at {m}")
        print(wait_js(b, f"{Q}.stage === 'fuss'", 8))
        wait(1.0)
        shoot(b, "the aft urn")
        # A tangerine at her, walking.
        b.teleport(X(77.0), D7)
        wait(0.4)
        L.place(b, 79.0, -1)
        b.key("right", True); wait(0.05); b.key("right", False); wait(0.05)
        b.key("f", True); wait(0.1); b.key("f", False)
        print("turned", wait_js(b, f"({Q}.people[0].turnedUntil ?? 0) > {S}.time.now", 3))
        wait(0.4)
        shoot(b, "a tangerine")
        for name, dy in (("deck 8", -144), ("deck 6", 144)):
            b.teleport(X(78.0), D7 + dy)
            wait(1.6)
            shoot(b, name)
            img = walk.snap(b)
            shots.append(img.crop((0, 40, 480, 184)))
        b.teleport(X(78.0), D7)
        wait(0.5)
        b.key("o", True); wait(0.1); b.key("o", False); wait(2.5)
        shots.append(walk.snap(b).resize((480, walk.snap(b).height * 480 // walk.snap(b).width)).crop((0, 60, 480, 204)))
        b.key("o", True); wait(0.1); b.key("o", False); wait(2)
        # Runs through at random, real keys: how often she is hit, waiting for nothing; and waiting for her back.
        for mode in ("run", "wait"):
            n = hits = 0
            for k in range(24):
                d = 1 if k % 2 else -1
                b.teleport(X(81.65) if d < 0 else X(74.4), D7)
                wait(random.uniform(1.2, 5))
                if mode == "wait":
                    wait_js(b, f"{Q}.stage === 'fuss' && {S}.time.now - {Q}.t0 < 700 && {Q}.at === {0 if d > 0 else 1}", 25)
                ready(b)
                key = "right" if d > 0 else "left"
                b.key(key, True)
                wait_js(b, f"!!{S}.lastMishap || {S}.player.x {'>' if d > 0 else '<'} {X(81.5 if d > 0 else 74.5)}", 6)
                b.key(key, False)
                n += 1
                hits += bool(b.eval(f"!!{S}.lastMishap"))
                wait_js(b, f"{S}.mode === 'play' && !{S}.scareFrom", 8)
            print(mode, hits, "of", n)
        # Stood in the middle for a minute: never hit.
        b.teleport(X(78.0), D7)
        ready(b)
        seen = set()
        for _ in range(120):
            wait(0.5)
            seen.add((st(b)["stage"], st(b)["at"]))
        print("stood", b.eval(f"{S}.lastMishap"), b.eval(f"{S}.player.x - {X(78.0)}"), seen)
        print("errors:", b.eval("window.__errors || []"))
        b.open("?reset&play&stay&at=lobby7&did=catch", start=None)
        wait(1.5)
        b.teleport(X(77.0), D7)
        wait(1)
        shoot(b, "after the catch")
        b.eval(f"{S}.teleport?.()") if False else None
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    o = Image.new("RGB", (968, 148 * -(-len(shots) // 2)), (255, 255, 255))
    for i, im in enumerate(shots):
        o.paste(im, (i % 2 * 484, i // 2 * 148))
    o.resize((o.width * 2, o.height * 2), 0).save(OUT / "pt3b-live2.png")


if __name__ == "__main__":
    main()
