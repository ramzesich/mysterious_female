"""Row 23 in the running game (2026-12-06, the user's one spray: "She has to hold it like on the jet preview. And the
spray has to go back at herself, and cover her in the perfume cloud"): Bumbusik at 176.6 m, out of reach; a spray begun
and the renderer's picture taken at moments of it (s after its start; the presses at 0.375 and 0.625). Into
docs/part-11-round-3/deck7/r23-live.png (3x) and r23-live.gif (the whole spray, 3x, at 20 frames a second).

    python docs/part-11-round-3/deck7/r23_live.py"""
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
L, R = int(X(172.4)), int(X(177.2))
PF = f"{S}.world.movers.find(m => m.def?.id === 'haz_perfume_7')"
AT = [0.3, 0.45, 0.6, 0.9, 1.4, 2.0]


def main():
    b = pt.Browser(stepped=True)
    frames = []
    try:
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(176.6)}, y: {D7}}})")
        pt.wait(0.5)
        b.eval(f"{S}.player.setFlipX(true)")
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D7 - 60}); }})()")
        b.eval(f"(m => {{ m.next = 1e12; }})({PF})")       # (her own spray, begun as she came, waited out)
        b.advance(2.5, draw=False)
        b.eval(f"(m => m.begin())({PF})")
        t = 0.0
        while t < 2.4:
            b.advance(0.05, draw=False)
            t += 0.05
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            frames.append((round(t, 2), img.crop((int(L - v[0]), int(D7 - 84 - v[1]), int(R - v[0]), int(D7 + 4 - v[1]))).convert("RGB")))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 3
    w, h = (R - L) * Z, 88 * Z
    big = [f.resize((w, h), Image.NEAREST) for _, f in frames]
    big[0].save(OUT / "r23-live.gif", save_all=True, append_images=big[1:], duration=50, loop=0)
    picks = [min(frames, key=lambda f: abs(f[0] - a)) for a in AT]
    sheet = Image.new("RGB", (w * 3 + 16, (h + 16) * 2), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for i, (t, f) in enumerate(picks):
        x, y = (i % 3) * (w + 8), (i // 3) * (h + 16)
        sheet.paste(f.resize((w, h), Image.NEAREST), (x, y))
        d.text((x + 4, y + h + 2), f"{t} s", fill=(0, 0, 0))
    sheet.save(OUT / "r23-live.png")


if __name__ == "__main__":
    main()
