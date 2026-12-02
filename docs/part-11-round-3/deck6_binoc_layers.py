"""The binoculars on deck 6's promenade sill drawn in front of her (the user's D5, 2026-12-02: "Place her behind the
binoculars in terms of depth"), checked by the user's rule for every change of layering (2026-12-01: "always check that the
hull is not breached by anything, and that when we're on surrounding decks/areas, nothing breaches the dim").

Each surrounding view is shot from the renderer three times: the binoculars hidden, at their old depth (the promenade's
things', exterior + 0.13) and at the new one (just over her, player + 0.02), and compared where the binoculars are.
A: hidden against new, where the spot is closed or dimmed, must not differ (where it is open, it must: the control).
B: old against new: only her body behind them may differ (where she stands at them), nothing anywhere else.

    python docs/part-11-round-3/deck6_binoc_layers.py
Into docs/part-11-round-3/deck6/binoc-<view>.png (hidden | old | new | A's pixels red | B's pixels red), a line a view.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageChops, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D5, D6, D7, wait  # noqa: E402

OUT = Path(__file__).resolve().parent / "deck6"
S = "window.__ship"
BX = 101.2 * 48 + 480
FIND = f"{S}.world.things.find(t => t.kind === 'binoculars').items[0]"
VIEWS = [  # name, her x, her floor, route, camera, A must be: show / hidden, B: her (may differ where she is) / none
    ("promenade-at-them", BX, D6, "promenade", "follow", "show", "her"),
    ("promenade-a-metre-off", BX + 48, D6, "promenade", "follow", "show", "none"),
    ("promenade-walking-past", BX - 6, D6, "promenade", "follow", "show", "her"),
    ("deck6-inside", BX, D6, "inside", "follow", "hidden", "none"),
    ("deck5-under", BX, D5, "inside", "follow", "hidden", "none"),
    ("deck7-over", BX, D7, "inside", "follow", "hidden", "none"),
    ("deck7-outside-above", BX, D7, "promenade", "follow", "show", "none"),
    ("outside-view", BX, D6, "inside", "outside", "hidden", "none"),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    b = pt.Browser(stepped=True)
    bad = 0
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        old, new = b.eval(f"{S}.DEPTH.exterior + 0.13"), b.eval(f"{S}.DEPTH.player + 0.02")
        for name, x, floor, route, cam, a_must, b_may in VIEWS:
            b.eval(f"{S}.spawnAt({{x: {x}, y: {floor}, route: '{route}'}}); {S}.scareContact = () => false")
            wait(1.5)
            # (her blink after the move stopped; where she is not the point, she is hidden)
            b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setAlpha({1 if b_may == 'her' else 0})")
            if name == "promenade-at-them":
                b.eval(f"{S}.pose('front')")        # (as she looks through them)
            if cam == "outside":
                b.tap("o")
                wait(1.5)
            shots = []
            shown = b.eval(f"{FIND}.visible")          # (as the game shows it here: never forced)
            for vis, depth in ((False, new), (shown, old), (shown, new)):
                b.eval(f"(o => {{ o.setVisible({str(vis).lower()}); o.setDepth({depth}); }})({FIND})")
                b.advance(1 / 60, draw=True)
                shots.append(walk.snap(b).convert("RGB"))
            if cam == "outside":
                b.tap("o")
                wait(1.0)
            # (where the binoculars are on the screen: anything else moves by itself between two shots)
            r = b.eval(f"""(() => {{ const s = {S}, c = s.cameras.main, v = c.worldView, o = {FIND}, q = o.getBounds();
                const k = c.zoom * 480 / c.width; return [(q.left - v.x) * k, (q.top - v.y) * k, (q.right - v.x) * k, (q.bottom - v.y) * k]; }})()""")
            mask = Image.new("L", shots[0].size, 0)
            ImageDraw.Draw(mask).rectangle(r, fill=255)
            def differ(a, c):
                d = ImageChops.difference(a, c).convert("L").point(lambda v: 255 if v > 8 else 0)
                return ImageChops.multiply(d, mask)
            dA, dB = differ(shots[0], shots[2]), differ(shots[1], shots[2])
            nA = sum(1 for v in dA.get_flattened_data() if v)
            nB = sum(1 for v in dB.get_flattened_data() if v)
            okA = (nA > 0) if a_must == "show" else nA == 0
            okB = (nB == 0) if b_may == "none" else True
            bad += (not okA) + (not okB)
            reds = []
            for d in (dA, dB):
                im = shots[2].copy(); im.paste((255, 0, 0), mask=d); reds.append(im)
            W = shots[0].width
            sheet = Image.new("RGB", (W * 5 + 16, shots[0].height), (20, 20, 28))
            for i, im in enumerate(shots + reds):
                sheet.paste(im, (i * (W + 4), 0))
            sheet.save(OUT / f"binoc-{name}.png")
            b.eval(f"{FIND}.setVisible({str(shown).lower()})")
            print(f"{name:26} shown by the game: {str(shown):5}  A ({a_must:6}): {nA:5} px {'ok' if okA else 'BREACH' if a_must == 'hidden' else 'NOT SHOWN'}"
                  f"   B ({b_may}): {nB:4} px {'ok' if okB else 'CHANGED'}")
        print("errors", b.errors[-3:])
    finally:
        b.close()
    print("ALL OK" if not bad else f"{bad} FAULTS")


if __name__ == "__main__":
    main()
