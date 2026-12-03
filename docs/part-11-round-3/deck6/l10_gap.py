"""Row L10 (2026-12-03): the lobby's glass door at 74 m opens against the new checkpoint door's frame (73 m, built).
Ways to leave a strip of wall between them, laid in the running game (the checkpoint's door and lamp and the fern moved
in the page), each with the glass door shut and open as she has just come through it going forward (she hidden at 69 m), the lamp lit, from the renderer snapshot.

    python docs/part-11-round-3/deck6/l10_gap.py
Into docs/part-11-round-3/deck6/l10-gap.png (3x).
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
WAYS = [("as built: door 73.0 m, fern 72.35 m", 73.0, 72.35), ("1: door 72.86 m, fern 72.2 m (gaps 4, 4, 6 px)", 72.86, 72.2),
        ("2: door 72.75 m, fern at the entrance 64.95 m", 72.75, 64.95)]


def main():
    x = exact_x(73)
    b = pt.Browser(stepped=True)
    rows = []
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {exact_x(69)}, y: {D6}, route: 'inside'}}); {S}.scareContact = () => false")
        wait(1.5)
        b.eval(f"{S}.player.setAlpha(0); {S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({x - 20}, {D6 - 60})")
        b.eval(f"""window.__fern = {S}.worldLayer.list.concat({S}.children.list).filter(o => o.frame && /^fern/.test(o.frame.name) && Math.abs(o.x - {exact_x(72.35)}) < 30);
                   window.__cp = {S}.checkpoints.find(c => c.id === 'cp_6_cafe'); {S}.reachCheckpoint(window.__cp);
                   {S}.tweens.killTweensOf(window.__cp.glow); window.__cp.glow.setAlpha(0.4);
                   window.__doors = {S}.bulkheads.filter(d => Math.abs(d.x - {exact_x(74)}) < 4);""")
        wait(0.3)
        b.advance(1 / 60, draw=True)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        for label, dm, fm in WAYS:
            b.eval(f"""(() => {{ const cp = window.__cp, nx = {exact_x(dm)}; cp.items.forEach(o => o.x = nx); cp.x = nx;
                window.__fern.forEach(o => o.x = {exact_x(fm)}); }})()""")
            pics = []
            for open_ in (False, True):
                b.eval(f"window.__doors.forEach(d => {{ d.held = new Set(['check']); {S}.setBulkheadOpen(d, {str(open_).lower()}); }})")
                wait(0.6)
                b.advance(1 / 60, draw=True)
                b.advance(1 / 60, draw=True)
                pics.append(walk.snap(b).convert("RGB"))
            rows.append((label, pics))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    sx, fy = x - v[0], D6 - v[1]
    box = (int(sx - 70), int(fy - 92), int(sx + 50), int(fy + 6))
    Z, cw, ch = 3, box[2] - box[0], box[3] - box[1]
    out = Image.new("RGB", (cw * Z * 2 + 6, len(rows) * (ch * Z + 16)), (255, 255, 255))
    d = ImageDraw.Draw(out)
    for i, (label, pics) in enumerate(rows):
        y0 = i * (ch * Z + 16)
        for k, p in enumerate(pics):
            out.paste(p.crop(box).resize((cw * Z, ch * Z), Image.NEAREST), (k * (cw * Z + 6), y0 + 14))
        d.text((4, y0 + 1), label + "   (left: the glass door shut; right: open)", fill=(0, 0, 0))
    out.save(OUT / "l10-gap.png")


if __name__ == "__main__":
    main()
