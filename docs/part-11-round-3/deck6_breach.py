"""The user's rule for every change of layering (2026-12-01): "While we doing the layering, always check that the hull is
not breached by anything, and that when we're on surrounding decks/areas, nothing breaches the dim."

For pictures not built into the data yet (`tools/check_layers.py` sees only what the game builds): each surrounding
view is shot from the renderer twice, without and with the pictures laid in at their layers, and the two compared
pixel by pixel. Any pixel that differs in a view where the place is closed or dimmed is a breach. The views here: deck 6
inside at the spot (where they must show: the control), deck 5 under it and deck 7 over it (their dims), the promenade
outside the Windjammer's wall (the hull from deck 6's outside), and the outside view (O) at the spot.

    python docs/part-11-round-3/deck6_breach.py
Into docs/part-11-round-3/deck6/breach-<view>.png (without | with | the differing pixels in red) and a line per view.
"""
import base64
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageChops  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D5, D6, D7, wait  # noqa: E402

SAVED = ROOT / "docs/editor/2026-12-01-213642/placements.json"
TAKE = {"guitarist", "amp", "audience: burgundy man", "audience: wine lady", "audience: beer man", "guest in coral"}
# (The amp back at its saved depth, behind the floor's edge: the user, "Ok, the amp layering fix: reverse it. Others look good".)
LAYERS = {"guitarist": 8, "audience: burgundy man": 3.101, "guest in coral": 3.101}
OUT = Path(__file__).resolve().parent / "deck6"
S = "window.__ship"
X = 142.6 * 48 + 480


def add_take(b):
    items = [it for it in json.load(open(SAVED))["items"] if it["id"] in TAKE and not it.get("removed")]
    for it in items:
        data = base64.b64encode((ROOT / it["src"]).read_bytes()).decode()
        key = "take:" + it["id"]
        b.eval(f"""new Promise(done => {{ const s = {S}; const put = () => {{
            const img = s.add.image({it['x']}, {it['y']}, {json.dumps(key)}).setOrigin(0.5, 1)
                .setDepth({LAYERS.get(it['id'], it['depth'])}).setFlipX({str(bool(it.get('flip'))).lower()});
            s.worldLayer.add(img); (s.__take ||= []).push(img); done(true); }};
            if (s.textures.exists({json.dumps(key)})) return put();
            const im = new Image(); im.onload = () => {{ s.textures.addImage({json.dumps(key)}, im); put(); }};
            im.src = 'data:image/png;base64,{data}'; }})""")
    cr = json.load(open(ROOT / "assets/source/things/tries/deck6/cable-rule.json"))           # the cable, by rule
    data = base64.b64encode((ROOT / "assets/source/things/tries/deck6/cable-rule.png").read_bytes()).decode()
    b.eval(f"""new Promise(done => {{ const s = {S}; const im = new Image(); im.onload = () => {{
        if (!s.textures.exists('take:cable')) s.textures.addImage('take:cable', im);
        const c = s.add.image({cr['x']}, {cr['y']}, 'take:cable').setOrigin(0, 0).setDepth(8.01); s.worldLayer.add(c);
        (s.__take ||= []).push(c); done(true); }};
        im.src = 'data:image/png;base64,{data}'; }})""")
    for x in (7158, 7204):
        b.eval(f"""(() => {{ const s = {S}; const o = s.worldLayer.list.find(q => q.texture && q.texture.key === 'shipart'
            && q.frame.name === 'club-chair-side-w20' && Math.abs(q.x - {x}) < 1);
            const c = s.add.image(o.x, o.y, 'shipart', o.frame.name).setOrigin(0.5, 1).setFlipX(o.flipX).setDepth(3.102);
            s.worldLayer.add(c); s.__take.push(c); }})()""")


def show_take(b, on):
    b.eval(f"({S}.__take || []).forEach(o => o.setVisible({str(on).lower()}))")


VIEWS = [  # (name, her deck floor, route, camera: 'follow' or 'outside', expect: 'show' or 'hidden')
    ("deck6-inside", D6, "inside", "follow", "show"),
    ("deck5-under", D5, "inside", "follow", "hidden"),
    ("deck7-over", D7, "inside", "follow", "hidden"),
    ("promenade-outside-the-wall", D6, "promenade", "follow", "hidden"),
    ("outside-view", D6, "inside", "outside", "hidden"),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    b = pt.Browser(stepped=True)
    res = []
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        add_take(b)
        for name, floor, route, cam, expect in VIEWS:
            b.eval(f"{S}.spawnAt({{x: {X}, y: {floor}, route: '{route}'}}); {S}.safeUntil = 1e12")
            wait(1.5)
            if cam == "outside":
                b.tap("o")
                wait(1.5)
            b.eval(f"{S}.player.setAlpha(0); {S}.balconyPic?.setVisible(false)")
            shots = []
            for on in (False, True):
                show_take(b, on)
                b.advance(1 / 60, draw=True)
                shots.append(walk.snap(b))
            if cam == "outside":
                b.tap("o")
                wait(1.0)
            # (Only where the new pictures are, on the screen: anything else moves on its own between two shots, the
            # gallery's handlers, her blink, the sea's waves.)
            rects = b.eval(f"""(() => {{ const s = {S}, c = s.cameras.main, v = c.worldView;
                return s.__take.map(o => {{ const r = o.getBounds();
                    const k = c.zoom * 480 / c.width;    // (the shot is the canvas halved: 480 px across)
                    return [(r.left - v.x) * k, (r.top - v.y) * k, (r.right - v.x) * k, (r.bottom - v.y) * k]; }}); }})()""")
            mask = Image.new("L", shots[0].size, 0)
            from PIL import ImageDraw
            for x0, y0, x1, y1 in rects:
                ImageDraw.Draw(mask).rectangle((x0, y0, x1, y1), fill=255)
            diff = ImageChops.difference(shots[0], shots[1]).convert("L").point(lambda v: 255 if v > 8 else 0)
            diff = ImageChops.multiply(diff, mask)
            n = sum(1 for v in diff.get_flattened_data() if v)
            red = shots[1].copy()
            red.paste((255, 0, 0), mask=diff)
            sheet = Image.new("RGB", (shots[0].width * 3 + 8, shots[0].height), (20, 20, 28))
            for i, im in enumerate((shots[0], shots[1], red)):
                sheet.paste(im, (i * (shots[0].width + 4), 0))
            sheet.save(OUT / f"breach-{name}.png")
            ok = (n > 0) if expect == "show" else (n == 0)
            res.append((name, expect, n, ok))
            print(f"{name:30} must be {expect:6}: {n:5} px differ  {'ok' if ok else 'BREACH' if expect == 'hidden' else 'NOT SHOWN'}")
        print(b.errors[-3:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
