"""Before row 91, the user's rearrangement (2026-12-05): "having a light room with a catwalk which is not above the stage
makes zero sense. We need to move the door forward, and shift the chair rows back"; then "Let's make a rough before the
actual changes, with the new door location and where it puts the catwalk". The game's own balcony, changed in the page
only: the lighting booth's door and its plate from 206.1 m to 242.6 m, each seat aft of the old door (with its sitter, the
two named ones and the massage pad on the last) one seat forward (0.95 m); and the room's picture laid where it would
stand (its door 1.225 m from its left edge, as now), deck 6 opened under it, before and after.

    python docs/part-11-round-3/deck7/r91_rough.py
Into docs/part-11-round-3/deck7/r91-rough.png (2x).
"""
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
OLD, NEW, STEP, DOOR_IN = 206.1, 241.65, 0.95, 1.225
# (The user, of the first rough: "Let's remove one seat row and move the door to the left one row": the door one seat
# forward of 242.6 m; the seat before the last one (its sitter) taken out, the last one, the empty seat with the massage
# pad, closed up into its place.)
D6 = D7 + 144

FIND = """(test => { const out = []; const walk = l => { for (const o of l) { if (o.list && o.type !== 'Text') walk(o.list);
  else if (o.texture && test(o)) out.push(o); } }; walk(window.__ship.children.list); return out; })"""

MOVE = """(() => {
  const s = %(S)s, find = %(FIND)s, y7 = %(D7)s, dx = %(dx)s, a = %(a)s, b = %(b)s, step = %(step)s;
  const near7 = o => { const bb = o.getBounds(); return bb.bottom > y7 - 130 && bb.bottom < y7 + 8; };
  const n = { seats: 0, door: 0, plate: 0 };
  // The seats and their sitters (map pieces: the empty seat and the eighteen audiences).
  for (const o of find(o => o.texture.key === 'shipart' && /^(audience-[0-9]+|theatre-seat-side)/.test(String(o.frame.name)))) {
    if (near7(o) && o.x > a && o.x < b) { o.x -= step; n.seats++; }
  }
  for (const id of ['amb_balcony_1', 'amb_balcony_2']) { const p = s.world.people.byId[id]; if (p) { p.x -= step; s.world.people.place(p); n.seats++; } }
  const pad = s.world.things.find(t => t.id === 'keep_pad');
  if (pad) for (const i of pad.items || []) if (i) i.x -= 2 * step;
  // One seat out: the one before the last (after the step, its middle 240.3 m), the last (the pad's) into its place.
  const last = %(last)s;
  for (const o of find(o => o.texture.key === 'shipart' && /^(audience-[0-9]+|theatre-seat-side)/.test(String(o.frame.name)))) {
    if (!near7(o)) continue;
    const cx = o.getBounds().centerX;
    if (Math.abs(cx - (last - step)) < 12) { o.setVisible(false); n.out = (n.out || 0) + 1; }
    else if (Math.abs(cx - last) < 12) { o.x -= step; n.closed = (n.closed || 0) + 1; }
  }
  // The door and its plate.
  const ox = %(ox)s;
  for (const o of find(o => (/^door/.test(o.texture.key) || /^door/.test(String(o.frame.name))) && near7(o) && Math.abs(o.getBounds().centerX - ox) < 30)) { o.x += dx; n.door++; }
  for (const o of find(o => /^sign:.*LIGHTING/.test(o.texture.key) && near7(o))) { o.x += dx; n.plate++; }
  // Its card reader and the reader's light (a rectangle).
  const all = []; const walk = l => { for (const o of l) { if (o.list && o.type !== 'Text') walk(o.list); else all.push(o); } };
  walk(s.children.list);
  for (const o of all) { if (!o.getBounds) continue; const bb = o.getBounds();
    if ((o.texture?.key === 'reader' || o.type === 'Rectangle') && Math.abs(bb.centerX - (ox - 22)) < 6 && bb.bottom > y7 - 60 && bb.bottom < y7 - 20) { o.x += dx; n.reader = (n.reader || 0) + 1; } }
  return n;
})()"""


def grab(b, x0, x1, y0, y1):
    """A world rectangle of any size, from the renderer's snapshots of the camera's views laid side by side."""
    out = Image.new("RGB", (x1 - x0, y1 - y0), (255, 255, 255))
    b.eval(f"{S}.cameras.main.stopFollow()")
    ty = y0
    while ty < y1:
        tx = x0
        while tx < x1:
            b.eval(f"{S}.cameras.main.centerOn({tx + 240}, {ty + 135})")
            b.advance(0.05, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            a, c = max(tx, int(v[0])), min(x1, int(v[0]) + 480)
            d, e = max(ty, int(v[1])), min(y1, int(v[1]) + 270)
            out.paste(img.crop((a - int(v[0]), d - int(v[1]), c - int(v[0]), e - int(v[1]))), (a - x0, d - y0))
            tx += 440
        ty += 250
    return out


def shots(b, tag, door_m):
    out = {}
    for name, (a, c) in (("fwd", (202.5, 214.5)), ("aft", (232.5, 254.5))):
        out[name] = grab(b, int(X(a)), int(X(c)), D7 - 112, D7 + 4)
    # The cross-section: deck 6 opened under deck 7, the room's picture where it stands (as when she is in it).
    x0r = X(door_m - DOOR_IN)
    b.eval(f"""(() => {{ const s = {S}; s.world.lookOpen ??= {{}};
      if (!s.__r91) {{ s.__r91 = true; s.world.movers.filter(m => m.constructor.name === 'Lookout').forEach(m => {{ m.update = () => {{}}; }});
        s.world.lookOpen[6] = 1; }}
      const h = s.textures.get('room-lighting').getSourceImage().height;
      if (s.__r91room) s.__r91room.destroy();
      s.__r91room = s.add.image({x0r}, {D7} - h, 'room-lighting').setOrigin(0).setDepth(s.DEPTH.player + 5);
      s.world.add([s.__r91room]); }})()""")
    x0, x1 = int(X(door_m - 4.0)), int(X(door_m + 12.0))
    b.advance(0.6, draw=False)
    out["cut"] = grab(b, x0, x1, D7 - 150, D6 + 6)
    b.eval(f"{S}.__r91room.destroy(); {S}.__r91room = null")
    print(tag, "errors:", b.eval("window.__errors || []"))
    return out


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(229.6)}, y: {D7}, route: 'inside'}})")
        pt.wait(1.0)
        before = shots(b, "before", OLD)
        print(b.eval(MOVE % dict(S=S, FIND=FIND, D7=D7, dx=X(NEW) - X(OLD), a=X(OLD + 0.3), b=X(243.0), step=STEP * 48,
                                  ox=X(OLD), last=X(241.25))))
        b.advance(0.2, draw=False)
        after = shots(b, "after", NEW)
    finally:
        b.close()
    Z = 2
    rows = [("Before: the balcony's forward end (the door at 206.1 m)", before["fwd"]),
            ("After: the seats closed up, no door here", after["fwd"]),
            ("Before: the aft end, the parapet over the stage at 244 m", before["aft"]),
            ("After: one seat out, the door at 241.65 m, a seat forward", after["aft"]),
            ("Before: the room where it is now (204.9 to 214.9 m), over deck 6's stalls", before["cut"]),
            ("After: the room at 240.4 to 250.4 m, its catwalk over the stage", after["cut"])]
    W = max(im.width for _, im in rows) * Z
    H = sum(im.height * Z + 16 for _, im in rows)
    sheet = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    y = 0
    for label, im in rows:
        d.text((2, y + 2), label, fill=(0, 0, 0))
        sheet.paste(im.resize((im.width * Z, im.height * Z), Image.NEAREST), (0, y + 14))
        y += im.height * Z + 16
    sheet.save(OUT / "r91-rough.png")


if __name__ == "__main__":
    main()
