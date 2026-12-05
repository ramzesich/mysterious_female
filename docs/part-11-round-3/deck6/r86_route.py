"""Row 86 (2026-12-03): his round centred on his cabin door (the user: "his door is in the middle of it"), 57.5 to 64.3 m, the cafe's first desk aft of it; made from r85_still.py.
ajar (60.9 m), as the game has it now and with the plan's pieces dropped in (the game's own pillow, `delivery-pillow-mid`,
on the floor; the nearest cabin door swapped for the open one), and the sleepwalker's stretch (row 86, 51.5 to 58 m)
marked. From the renderer's snapshot.
    python docs/part-11-round-3/deck6/r85_still.py   ->  docs/part-11-round-3/deck6/r86-route.png (2x, two rows)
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
PILLOW, DOOR = exact_x(59.7), exact_x(60.9)
CX = exact_x(60.9)


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {exact_x(70)}, y: {D6}, route: 'inside'}})")
        wait(1.0)
        b.eval(f"(() => {{ const s = {S}; s.player.setFlipX(true); s.viewOverride = 6; s.cameras.main.stopFollow(); s.cameras.main.centerOn({CX}, {D6 - 65}); }})()")
        wait(0.5)
        now = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        doors = b.eval(f"""(() => {{ const s = {S}, out = []; const look = o => {{ if (!o) return;
            if (o.frame && /^door-cabin/.test(o.frame.name) && Math.abs(o.x - {DOOR}) < 120) out.push([o.frame.name, Math.round(o.x), Math.round(o.y)]);
            (o.list || []).forEach(look); }}; s.children.list.forEach(look); return out; }})()""")
        print("doors near 60.9 m:", doors)
        b.eval(f"""(() => {{ const s = {S}, D = s.DEPTH; let best = null;
            const look = o => {{ if (!o) return; if (o.frame && /^door-cabin/.test(o.frame.name) && (!best || Math.abs(o.x - {DOOR}) < Math.abs(best.x - {DOOR}))) best = o; (o.list || []).forEach(look); }};
            s.children.list.forEach(look);
            if (best) best.setFrame(best.frame.name.endsWith('-bg') ? 'door-cabin-ajar-bg' : 'door-cabin-ajar');
            const p = s.add.image({PILLOW}, {D6} + 1, 'things', 'delivery-pillow-mid').setOrigin(0.5, 1).setDepth(D.props); s.world.add([p]); }})()""")
        wait(0.3)
        mock = walk.snap(b)
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 2
    w, h = now.size
    sheet = Image.new("RGB", (w * Z, 2 * (h * Z + 18)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for r, (im, lab) in enumerate([(now, "now"), (mock, "his door at 60.9 m ajar, in the middle of his round; the pillow where the plan has it, 59.7 m, now inside his round")]):
        big = im.resize((w * Z, h * Z), Image.NEAREST)
        bd = ImageDraw.Draw(big)
        sx = lambda x: int((x - v[0]) * Z)
        y = int((D6 + 6 - v[1]) * Z)
        bd.line([(sx(exact_x(57.5)), y), (sx(exact_x(64.3)), y)], fill=(230, 60, 60), width=3)
        bd.text((sx(exact_x(57.5)) + 4, y + 4), "his round centred on his door: 57.5 to 64.3 m", fill=(230, 60, 60))
        for m in (59.7, 60.9):
            bd.line([(sx(exact_x(m)), y - 8), (sx(exact_x(m)), y + 2)], fill=(40, 90, 220), width=2)
            bd.text((sx(exact_x(m)) - 14, y + 4 + (12 if m == 60.9 else 0)), f"{m} m", fill=(40, 90, 220))
        sheet.paste(big, (0, r * (h * Z + 18)))
        d.text((4, r * (h * Z + 18) + h * Z + 3), lab, fill=(0, 0, 0))
    sheet.save(OUT / "r86-route.png")


if __name__ == "__main__":
    main()
