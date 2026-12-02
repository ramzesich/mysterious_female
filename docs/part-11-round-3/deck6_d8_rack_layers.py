"""Deck 6's dress rack drawn in front of her (the user's D8, 2026-12-02: waded through as deck 4's racks, `GarmentRail`,
`DEPTH.player + 0.04`, faded with deck 6's cut-away by `behindShell`; it was a map piece behind her), checked by the user's
rule for every change of layering (2026-12-01: "always check that the hull is not breached by anything, and that when
we're on surrounding decks/areas, nothing breaches the dim"), as `deck6_binoc_layers.py` does.

Each view is shot twice from the renderer, the rack hidden and as the game shows it (never forced), and compared where
the rack is: inside deck 6 it must show (the control); from deck 5 under it, deck 7 over it, the promenade outside it,
the boat walkway over that and the outside view (O) nothing may differ.

    python docs/part-11-round-3/deck6_d8_rack_layers.py
Into docs/part-11-round-3/deck6/rack-<view>.png (hidden | shown | the differing pixels red), a line a view.
"""
import json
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
PICS = f"""(() => {{ const all = []; const w = l => l.forEach(o => {{ if (o.list) w(o.list); else all.push(o); }});
    w({S}.children.list); return all.filter(o => /shop-rack/.test(String(o.texture?.key)) || /shop-rack/.test(String(o.frame?.name))); }})()"""
RX = round(130.6042 * 48 + 480)
VIEWS = [  # name, her x, her floor, route, camera, must: show / hidden, her shown
    ("deck6-in-it", RX, D6, "inside", "follow", "show", True),
    ("deck6-two-metres-off", RX - 96, D6, "inside", "follow", "show", False),
    ("deck5-under", RX, D5, "inside", "follow", "hidden", False),
    ("deck7-over", RX, D7, "inside", "follow", "hidden", False),
    ("promenade-by-it", RX, D6, "promenade", "follow", "hidden", False),
    ("walkway-over-it", RX, D7, "promenade", "follow", "hidden", False),
    ("outside-view", RX, D6, "inside", "outside", "hidden", False),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    b = pt.Browser(stepped=True)
    bad = 0
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        print("pictures", b.eval(f"{PICS}.map(o => [o.texture.key, o.frame.name, Math.round(o.x), Math.round(o.y), o.depth])"))
        for name, x, floor, route, cam, must, her in VIEWS:
            b.eval(f"{S}.spawnAt({{x: {x}, y: {floor}, route: '{route}'}}); {S}.scareContact = () => false")
            wait(1.5)
            # (her blink after the move stopped; where she is not the point, she is hidden)
            b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setAlpha({1 if her else 0})")
            if cam == "outside":
                b.tap("o")
                wait(1.5)
            shown = b.eval(f"{PICS}.map(o => o.visible)")
            shots = []
            for vis in (False, None):
                b.eval(f"{PICS}.forEach((o, i) => o.setVisible({'false' if vis is False else f'{json.dumps(shown)}[i]'}))")
                b.advance(1 / 60, draw=True)
                shots.append(walk.snap(b).convert("RGB"))
            if cam == "outside":
                b.tap("o")
                wait(1.0)
            r = b.eval(f"""(() => {{ const s = {S}, c = s.cameras.main, v = c.worldView, k = c.zoom * 480 / c.width;
                let l = 1e9, t = 1e9, rr = -1e9, bb = -1e9;
                for (const o of {PICS}) {{ const q = o.getBounds(); l = Math.min(l, q.left); t = Math.min(t, q.top); rr = Math.max(rr, q.right); bb = Math.max(bb, q.bottom); }}
                return [(l - v.x) * k, (t - v.y) * k, (rr - v.x) * k, (bb - v.y) * k]; }})()""")
            mask = Image.new("L", shots[0].size, 0)
            ImageDraw.Draw(mask).rectangle(r, fill=255)
            d = ImageChops.difference(shots[0], shots[1]).convert("L").point(lambda v: 255 if v > 8 else 0)
            d = ImageChops.multiply(d, mask)
            n = sum(1 for v in d.get_flattened_data() if v)
            ok = (n > 0) if must == "show" else n == 0
            bad += not ok
            red = shots[1].copy()
            red.paste((255, 0, 0), mask=d)
            w, h = shots[0].size
            sheet = Image.new("RGB", (w * 3 + 20, h), (0, 0, 0))
            for i, im in enumerate((shots[0], shots[1], red)):
                sheet.paste(im, (i * (w + 10), 0))
            sheet.save(OUT / f"rack-{name}.png")
            print(f"{'OK ' if ok else 'BAD'} {name}: must {must}, {n} px differ")
        print("ALL OK" if not bad else f"{bad} BAD")
    finally:
        b.close()


if __name__ == "__main__":
    main()
