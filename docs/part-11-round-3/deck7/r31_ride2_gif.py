"""Row 31's ride as the user had it after playing (2026-12-06): the carton in the shop's middle; she runs forward from
the start place, hops onto it, is held standing where she lands while it rolls on to the forward glass door, then hops on
the spot facing aft and rides it all the way to the aft door, taking the basket's tangerine on the way. In the game,
stepped, shot from the renderer every third frame (20 a second), the camera following her as in play. Into
docs/part-11-round-3/deck7/r31-ride2.gif (2x) and r31-ride2.png (eight moments).

    python docs/part-11-round-3/deck7/r31_ride2_gif.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
M = f"{S}.world.movers.find(m => m.def?.id === 'haz_carton_7')"


def main():
    b = pt.Browser(stepped=True)
    frames = []
    try:
        b.open("?reset&play&at=carton7", start=None)
        pt.wait(1.0)
        v = lambda: b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")

        def grab():
            img = walk.snap(b)
            wx, wy = v()
            top = int(D7 - 110 - wy)
            frames.append(img.crop((0, top, img.width, top + 124)).convert("RGB"))

        def run(n, act=None):
            for i in range(n):
                b.advance(1 / 60, draw=False)
                if act and act(i):
                    return i
                if i % 3 == 0:
                    grab()
            return n

        st = {"j": None}

        def approach(i):
            dx = abs(b.eval(f"{S}.player.x - {M}.x"))
            if st["j"] is None and dx <= 44:
                b.key("space", True); st["j"] = i
            if st["j"] is not None and i - st["j"] == 5:
                b.key("space", False)
            if st["j"] is not None and dx <= 8:
                b.key("left", False)
            return st["j"] is not None and b.eval(f"{M}.rolling === null && {S}.mode === 'play'") and i - st["j"] > 40

        run(10)
        b.key("left", True)
        run(400, approach)
        b.key("left", False)
        run(20)
        b.key("right", True); b.advance(3 / 60, draw=False); b.key("right", False)
        run(10)
        b.key("space", True); b.advance(6 / 60, draw=False); b.key("space", False)
        run(400, lambda i: i > 30 and b.eval(f"{M}.rolling === null"))
        run(30)
        print("errors:", b.eval("window.__errors || []"), "frames", len(frames), b.state())
    finally:
        b.close()
    Z = 2
    big = [f.resize((f.width * Z, f.height * Z), Image.NEAREST) for f in frames]
    big[0].save(OUT / "r31-ride2.gif", save_all=True, append_images=big[1:], duration=50, loop=0)
    n = len(frames)
    picks = [int(k * (n - 1) / 7) for k in range(8)]
    w, h = frames[0].size
    sheet = Image.new("RGB", (w * 2 + 6, (h + 6) * 4), (255, 255, 255))
    for k, i in enumerate(picks):
        sheet.paste(frames[i], ((k % 2) * (w + 6), (k // 2) * (h + 6)))
    sheet.save(OUT / "r31-ride2.png")


if __name__ == "__main__":
    main()
