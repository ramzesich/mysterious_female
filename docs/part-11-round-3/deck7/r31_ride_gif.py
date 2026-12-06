"""Row 31's ride as built (2026-12-06): in the game, stepped and shot from the renderer every second frame (30 a second):
she runs forward from the Arcade's doorway, hops onto the duty-free carton, it rolls 2.5 m forward with her on it and
stops; then she hops off forward. The camera held still on Tradewinds' aft end. Into
docs/part-11-round-3/deck7/r31-ride.gif (3x) and r31-ride.png (six moments).

    python docs/part-11-round-3/deck7/r31_ride_gif.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
M = f"{S}.world.movers.find(m => m.def?.id === 'haz_carton_7')"
L, R = int(X(178.6)), int(X(186.6))
TOP, BOT = D7 - 92, D7 + 6


def main():
    b = pt.Browser(stepped=True)
    frames = []
    try:
        b.open("?reset&play&at=carton7", start=None)
        pt.wait(1.0)
        x = b.eval(f"{M}.x")
        b.teleport(x + 88, D7, "inside")
        pt.wait(0.5)
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D7 - 50}); }})()")
        b.advance(0.2, draw=False)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        box = (int(L - v[0]), int(TOP - v[1]), int(R - v[0]), int(BOT - v[1]))

        def grab():
            frames.append(walk.snap(b).crop(box).convert("RGB"))

        for _ in range(8):
            b.advance(2 / 60, draw=False); grab()
        b.key("left", True)
        j, phase = 0, "run"
        for i in range(200):
            b.advance(1 / 60, draw=False)
            dx = abs(b.eval(f"{S}.player.x - {M}.x"))
            if phase == "run" and dx <= 44:
                b.key("space", True); j = 1; phase = "hop"
            elif phase == "hop":
                j += 1
                if j == 6:
                    b.key("space", False)
                if dx <= 6:
                    b.key("left", False); phase = "ride"
            elif phase == "ride" and b.eval(f"{M}.rolling === null") and i > 0 and j > 0:
                j = -1
                phase = "rest"; rest = i
            elif phase == "rest" and i - rest == 24:
                b.key("left", True); b.key("space", True); phase = "off"; off = i
            elif phase == "off" and i - off == 10:
                b.key("space", False)
            elif phase == "off" and i - off == 40:
                b.key("left", False); break
            if i % 2 == 0:
                grab()
        for _ in range(10):
            b.advance(2 / 60, draw=False); grab()
        print("errors:", b.eval("window.__errors || []"), "frames", len(frames))
    finally:
        b.close()
    Z = 3
    big = [f.resize((f.width * Z, f.height * Z), Image.NEAREST) for f in frames]
    big[0].save(OUT / "r31-ride.gif", save_all=True, append_images=big[1:], duration=33, loop=0)
    picks = [0, len(frames) // 6, len(frames) // 3, len(frames) // 2, 2 * len(frames) // 3, len(frames) - 1]
    w, h = big[0].size
    sheet = Image.new("RGB", (w * 2 + 6, (h + 6) * 3), (255, 255, 255))
    for k, n in enumerate(picks):
        sheet.paste(big[n], ((k % 2) * (w + 6), (k // 2) * (h + 6)))
    sheet.save(OUT / "r31-ride.png")


if __name__ == "__main__":
    main()
