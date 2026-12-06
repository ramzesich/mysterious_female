"""Row 93 as built (2026-12-06): the Stardust balcony's stage tech on his ladder (`haz_lamp_7`, `LampSparker`) in the
running game, from the renderer: two rounds with her standing forward of him (224.9 m), then she is put under the lamp as a
tell begins and the discharge shocks her (29). Into docs/part-11-round-3/deck7/r93-built.gif (15 a second) and
r93-built.png (every 0.5 s).

    python docs/part-11-round-3/deck7/r93_built.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
L = f"{S}.world.movers.find(m => m.def?.id === 'haz_lamp_7')"
MID = 11373
BOX = (MID - 150, D7 - 150, MID + 150, D7 + 4)


def main():
    b = pt.Browser(stepped=True)
    frames = []
    try:
        b.open("?reset&play&at=lamp7", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(224.9)}, y: {D7}, route: 'inside'}})")
        b.wait(0.5)
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({MID}, {D7 - 72}); }})()")

        def grab(n):
            for _ in range(n):
                b.advance(1 / 15, draw=False)
                img = walk.snap(b)
                v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
                frames.append(img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))))
        # from a round's start
        while b.eval(f"(m => m.phase({S}.time.now)[0])({L})") != "quiet":
            b.advance(0.05, draw=False)
        while b.eval(f"(m => m.phase({S}.time.now)[0])({L})") != "tell":
            b.advance(1 / 60, draw=False)
        grab(105)
        while b.eval(f"(m => m.phase({S}.time.now)[0])({L})") != "tell":
            b.advance(1 / 60, draw=False)
        b.eval(f"{S}.player.body.reset({b.eval(f'{L}.def.x')}, {S}.player.y)")
        grab(75)
        print("mishap:", b.eval(f"{S}.lastMishap"), "errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 2
    big = [f.resize((f.width * Z, f.height * Z), Image.NEAREST) for f in frames]
    big[0].save(OUT / "r93-built.gif", save_all=True, append_images=big[1:], duration=1000 // 15, loop=0)
    picks = frames[::8][:22]
    w, h = picks[0].size
    sheet = Image.new("RGB", (w * 2 + 4, (h + 4) * ((len(picks) + 1) // 2)), (255, 255, 255))
    for i, f in enumerate(picks):
        sheet.paste(f, ((i % 2) * (w + 4), (i // 2) * (h + 4)))
    sheet.save(OUT / "r93-built.png")


if __name__ == "__main__":
    main()
