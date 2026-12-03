"""Row L10's options (2026-12-03): a checkpoint at deck 6's Internet Cafe's aft wall, each door look laid in the running
game by the game's own `addCheckpoint` (shut with its lamp off, then lit as when she has passed it), and the fern's
places, from the renderer snapshot.

    python docs/part-11-round-3/deck6/l10_options.py
Into docs/part-11-round-3/deck6/l10-doors.png and l10-fern.png (3x).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, exact_x, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
DOORS = ["door-crew", "door-walnut", "door-mahogany", "door-theatre-red", "door-theatre-navy"]
FERNS = [("A", 72.35, 73.0), ("B", 73.45, 72.95), ("C", 64.95, 73.0)]   # (option, the fern's m, the door's m)


def snap(b, x, v):
    b.advance(1 / 60, draw=True)
    b.advance(1 / 60, draw=True)
    img = walk.snap(b).convert("RGB")
    return img


def main():
    b = pt.Browser(stepped=True)
    door_rows, fern_rows = [], []
    v2 = None
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        x73 = exact_x(73)
        b.eval(f"{S}.spawnAt({{x: {x73 + 90}, y: {D6}, route: 'inside'}}); {S}.scareContact = () => false")
        wait(1.5)
        b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setVelocityX(0); {S}.player.setFlipX(true)")
        b.eval(f"{S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({x73 - 60}, {D6 - 60})")
        wait(0.3)
        fern = b.eval(f"""(() => {{ const l = {S}.children.list.concat({S}.worldLayer ? {S}.worldLayer.list : []);
            const f = l.filter(o => o.frame && /^fern/.test(o.frame.name) && Math.abs(o.x - {exact_x(72.8)}) < 40);
            window.__fern = f; return f.map(o => [o.frame.name, o.x, o.y, o.originX, o.originY]); }})()""")
        print("fern", fern)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")

        def place_fern(m):
            b.eval(f"window.__fern.forEach(o => o.x = {exact_x(m)})")

        b.eval("window.__fernX0 = window.__fern.length ? window.__fern[0].x : 0")
        x0 = fern[0][1] if fern else exact_x(72.8)
        b.eval(f"window.__fernX0 = {x0}")

        def lay(door, dm):
            return b.eval(f"""(() => {{ const cp = {S}.addCheckpoint('try', {exact_x(dm)}, {D6}, {{ door: '{door}' }});
                {S}.checkpoints.pop(); window.__cp = cp; return true; }})()""")

        def unlay():
            b.eval("window.__cp.items.forEach(o => o.destroy())")

        def lit():
            b.eval(f"{S}.lightCheckpoint(window.__cp, false); {S}.tweens.killTweensOf(window.__cp.glow); window.__cp.glow.setAlpha(0.4)")

        place_fern(72.35)
        for door in DOORS:
            lay(door, 73.0)
            a = snap(b, x73, v)
            lit()
            c = snap(b, x73, v)
            unlay()
            door_rows.append((door, a, c))
        b.eval(f"{S}.cameras.main.centerOn({x73 - 170}, {D6 - 60})")
        wait(0.3)
        v2 = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        for name, fm, dm in FERNS:
            place_fern(fm)
            lay("door-walnut", dm)
            fern_rows.append((f"{name}: fern {fm} m, door {dm} m", snap(b, x73, v), None))
            unlay()
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    def crop(img, l, r, view):
        sx, fy = exact_x(73) - view[0], D6 - view[1]
        return img.crop((int(sx - l), int(fy - 100), int(sx + r), int(fy + 6)))

    Z = 3
    def sheet(rows, l, r, path, two, view):
        cw = l + r
        ch = 106
        w = (cw * Z) * (2 if two else 1) + (6 if two else 0)
        out = Image.new("RGB", (w, len(rows) * (ch * Z + 16)), (255, 255, 255))
        d = ImageDraw.Draw(out)
        for i, (label, a, c) in enumerate(rows):
            y0 = i * (ch * Z + 16)
            out.paste(crop(a, l, r, view).resize((cw * Z, ch * Z), Image.NEAREST), (0, y0 + 14))
            if two:
                out.paste(crop(c, l, r, view).resize((cw * Z, ch * Z), Image.NEAREST), (cw * Z + 6, y0 + 14))
            d.text((4, y0 + 1), label, fill=(0, 0, 0))
        out.save(path)

    sheet(door_rows, 120, 110, OUT / "l10-doors.png", True, v)
    sheet(fern_rows, 405, 65, OUT / "l10-fern.png", False, v2)


if __name__ == "__main__":
    main()
