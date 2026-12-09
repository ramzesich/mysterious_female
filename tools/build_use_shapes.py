"""The shapes of what she can use inside a room: `assets/ship/rooms/use-shapes.json`, read by src/highlight.js.

A door, a mirror, a ladder drawn into a room's picture pulses (and rests washed) by its own pixels only. The game used
to cut each out of the picture by flooding the wall's colour away from the edge of a box round it, which was right while
every room had a flat wall; the rooms have been redrawn with tiles and wallpaper since, and the wall stayed in (the
user, 2026-12-09: "a wider area pulsing, than the object itself"; a balcony door and the lifeboat's ladder pulsed as
stray lines). So the shapes are worked out here, once, from what the builders know, and looked at:

- a door stood from the atlas (`door-crew`, `door-restroom`, `door-cabin`, `door-cabin-ajar`: tools/draw_rooms.py's
  `Room.door`): the piece's own outline, where it matches the room's picture pixel for pixel;
- any other door: the box the game takes for it (17 px either side of its middle, 84 up from the floor), the wall
  flooded away from its edge with a tolerance, the largest piece of what is left, its holes filled, nothing of the floor;
- what needs its own rule is in `DOORS` (by room and door) and `THINGS` (by room), each with its reason.

Each shape: `{"id", "box": [x, y, w, h], "rows": [[y, x0, x1], ...]}` in the picture's px, under its texture's key.
The game takes the shape whose box overlaps the box it asks for.

Run after any room builder (tools/draw_rooms.py, draw_cabin.py, draw_linen.py, draw_chapel.py, redecorate_rooms.py):
    python tools/build_use_shapes.py [--sheet DIR]
`--sheet DIR` also writes `use-shapes-<n>.png` there: every shape enlarged, the room as it is beside the room with
everything outside the shape dimmed. **Look at it** after a room's picture has changed.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from draw_rooms import atlas

ROOT = Path(__file__).resolve().parent.parent
GAME = ROOT / "assets" / "ship"
OUT = GAME / "rooms" / "use-shapes.json"
FLOOR = 128                       # the floor's row in every room picture (tools/draw_rooms.py)
BOX_HALF, BOX_UP = 17, 84         # src/highlight.js's `doorBox`
PIECES = ("door-crew", "door-restroom", "door-cabin", "door-cabin-ajar")

# The rooms that are not in maps/world.json's list: (texture key, file, [(door's x in the picture, its kind)]).
OWN = [("linen-room", GAME / "linen-room.png", [(180, "")]),
       ("cabin-8206", GAME / "cabin-8206.png", [(59, "")]),
       ("chapel-room", GAME / "chapel-room.png", [(59, "")])]


def rooms():
    world = json.loads((ROOT / "maps" / "world.json").read_text(encoding="utf-8"))
    out = list(OWN)
    for r in world["rooms"]:
        p = GAME / "rooms" / f"{r['id']}.png"
        if r.get("art") and p.exists():
            out.append((f"room-{r['id']}", p, [(d["x"] - r["x0"], d.get("kind", "")) for d in r["doors"]]))
    return out


# --- Ways of finding a shape: each gives a mask of the picture's size ---------------------------------------------------
def piece_at(a, frame, x, dy=0, flip=False):
    """An atlas piece's outline where tools/draw_rooms.py's `stand` stands it (`flip`: mirrored, the galley's door), and
    how much of it the picture has pixel for pixel (1: all of it)."""
    p = np.array(atlas(frame))
    if flip:
        p = p[:, ::-1]
    h, w = p.shape[:2]
    x0, y0 = x - w // 2, FLOOR - dy - h
    m = np.zeros(a.shape[:2], bool)
    if x0 < 0 or y0 < 0 or x0 + w > a.shape[1]:
        return m, 0.0
    on = p[:, :, 3] > 127
    m[y0:y0 + h, x0:x0 + w] = on
    same = (np.abs(a[y0:y0 + h, x0:x0 + w, :3].astype(int) - p[:, :, :3].astype(int)).max(2) <= 2) & on
    return m, same.sum() / max(1, on.sum())


def pieces(m):
    """The connected pieces of a mask (8 neighbours), largest first."""
    seen, out = np.zeros(m.shape, bool), []
    H, W = m.shape
    for y0, x0 in zip(*np.nonzero(m)):
        if seen[y0, x0]:
            continue
        todo, part = [(y0, x0)], []
        seen[y0, x0] = True
        while todo:
            y, x = todo.pop()
            part.append((y, x))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < H and 0 <= xx < W and m[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True
                        todo.append((yy, xx))
        out.append(part)
    return sorted(out, key=len, reverse=True)


def only(m, least=1, largest=False):
    """A mask's pieces of `least` px or more (or its largest piece alone)."""
    out = np.zeros(m.shape, bool)
    for part in pieces(m)[:1 if largest else None]:
        if len(part) >= least:
            ys, xs = zip(*part)
            out[ys, xs] = True
    return out


def filled(m):
    """A mask with the holes it encloses filled (what the outside cannot reach by 4 neighbours)."""
    H, W = m.shape
    out = np.zeros((H + 2, W + 2), bool)
    pad = np.pad(m, 1)
    todo = [(0, 0)]
    out[0, 0] = True
    while todo:
        y, x = todo.pop()
        for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= yy < H + 2 and 0 <= xx < W + 2 and not out[yy, xx] and not pad[yy, xx]:
                out[yy, xx] = True
                todo.append((yy, xx))
    return ~out[1:-1, 1:-1]


def rect(a, *boxes):
    """Boxes (x0, y0, x1, y1), both ends in."""
    m = np.zeros(a.shape[:2], bool)
    for x0, y0, x1, y1 in boxes:
        m[y0:y1 + 1, x0:x1 + 1] = True
    return m


def poly(a, *points):
    im = Image.new("L", (a.shape[1], a.shape[0]), 0)
    ImageDraw.Draw(im).polygon(points, fill=255, outline=255)
    return np.array(im) > 0


def unlike(a, where, wall, tol=10):
    """The pixels of `where` whose colour is not within `tol` a channel of any colour found in `wall` (a mask of bare
    wall), and that are drawn at all."""
    cols = np.unique(a[wall][:, :3].reshape(-1, 3), axis=0).astype(int)
    px = a[:, :, :3].astype(int)
    near = np.zeros(a.shape[:2], bool)
    for c in cols:
        near |= np.abs(px - c).max(2) <= tol
    return where & ~near & (a[:, :, 3] > 127)


def door_box(a, x):
    x0, x1 = max(0, x - BOX_HALF), min(a.shape[1], x + BOX_HALF + 1)
    return x0, FLOOR - BOX_UP, x1 - 1, FLOOR - 1


def flooded(a, x, tol=10):
    """A door by its box: the wall's tones (those along the box's top and sides) flooded away from the edge, the largest
    piece of the rest, its holes filled."""
    x0, y0, x1, y1 = door_box(a, x)
    sub = a[y0:y1 + 1, x0:x1 + 1]
    h, w = sub.shape[:2]
    ring = np.zeros((h, w), bool)
    ring[0, :] = True
    ring[:-1, 0] = True
    ring[:-1, -1] = True
    cols = np.unique(sub[ring][:, :3].reshape(-1, 3), axis=0).astype(int)
    px = sub[:, :, :3].astype(int)
    wallish = np.zeros((h, w), bool)
    for c in cols:
        wallish |= np.abs(px - c).max(2) <= tol
    out = np.zeros((h, w), bool)
    todo = [(y, xx) for y, xx in zip(*np.nonzero(ring)) if wallish[y, xx]]
    for y, xx in todo:
        out[y, xx] = True
    while todo:
        y, xx = todo.pop()
        for yy, xn in ((y + 1, xx), (y - 1, xx), (y, xx + 1), (y, xx - 1)):
            if 0 <= yy < h and 0 <= xn < w and not out[yy, xn] and wallish[yy, xn]:
                out[yy, xn] = True
                todo.append((yy, xn))
    m = np.zeros(a.shape[:2], bool)
    m[y0:y1 + 1, x0:x1 + 1] = filled(only(~out & (sub[:, :, 3] > 127), largest=True))
    return m


CABIN_EDGE, CABIN_WOOD = (0x9e, 0x45, 0x39), (0xcd, 0x68, 0x3d)      # tools/draw_rooms.py's CAB_WOOD_DARK, CAB_WOOD


def door(a, x):
    """A door at x: the atlas piece that the picture has there pixel for pixel (either way round); a cabin door's
    inside face as tools/draw_rooms.py's `cabin_door` draws it (29 px wide, from 80 px up to 5 px over the floor: its
    dark edge either side and wood between, read from the picture); else the box's flood."""
    # (A px either way too: the galley's door, in a room drawn mirrored, stands a px off its x.)
    best = max(((piece_at(a, f, x + dx, flip=flip), f + (" mirrored" if flip else "") + (f" {dx:+d} px" if dx else ""))
                for f in PIECES for flip in (False, True) for dx in (0, -1, 1)), key=lambda v: v[0][1])
    (m, same), frame = best
    if same >= 0.9:
        return m, f"{frame} ({same:.0%} of its px)"
    px = lambda xx, yy: tuple(int(v) for v in a[yy, xx, :3])
    if all(px(x - 14, y) == CABIN_EDGE and px(x + 14, y) == CABIN_EDGE and px(x - 8, y) == CABIN_WOOD for y in (52, 100, 122)) and px(x, FLOOR - 80) == CABIN_EDGE:
        return rect(a, (x - 14, FLOOR - 80, x + 14, FLOOR - 5)), "a cabin door's inside face, by its edges"
    return flooded(a, x), f"flooded (nearest piece {frame}, {same:.0%})"


# --- What needs its own rule ----------------------------------------------------------------------------------------------
def balcony_door(room):
    """A balcony's sliding glass door from inside: the whole door, glass and all (tools/redecorate_rooms.py's panes, the
    posts between them, 243 to 280 across, 45 down to the floor), so that it pulses as a door and not as the few px of
    its posts; where the door stands open, less the curtain blown in over it (what is drawn inside the builder's curtain
    outline for that cabin). **Its glass is see-through in the picture:** the game fills those px itself (`boxPicture`)."""
    from redecorate_rooms import CABINS

    def rule(a, x):
        m = rect(a, (243, 45, 280, FLOOR - 1))
        outline = CABINS[room]["door"]["curtain"]
        if not outline:
            return m
        curtain = poly(a, *outline)
        curtain |= np.roll(curtain, 1, 1) | np.roll(curtain, -1, 1)
        return m & ~(curtain & (a[:, :, 3] > 127))
    return rule


def lifeboat_ladder(a, x):
    """The lifeboat's way out: its ladder and the hatch over it, by their own tones (white, steel, the sky in the hatch)
    against the hull's orange, in the boxes tools/redecorate_rooms.py pastes them back by."""
    r, b = a[:, :, 0].astype(int), a[:, :, 2].astype(int)
    return only(rect(a, (100, 0, 124, 16), (103, 17, 121, FLOOR - 1)) & (r - b < 90), least=4)


def crew_mirror(a):
    """Her mirror in her crew cabin (the builder's own, pasted back by its shape): what is not the wallpaper's, the
    skirting's or the floor's tones, in its box. The wall seen between its legs is not it."""
    wall = rect(a, (27, 20, 42, 133))
    return only(unlike(a, rect(a, (2, 56, 26, 130)), wall, tol=12), least=6)


def restroom_mirror(a):
    """The restroom's mirror (the redraw's, moved 18 px down by its outline: tools/redecorate_rooms.py's `moves`): its
    steel frame, darker than the tiles, and the glass it encloses (the glass is the tiles' own pale tone)."""
    box = poly(a, (4, 52), (22, 54), (22, 107), (4, 109))
    lum = a[:, :, :3].astype(int).sum(2)
    return filled(only(box & (lum < 560), largest=True))


def bed_8206(a):
    """Cabin 8206's bed: its own front, `cabin-8206-bed.png`, is its shape (tools/draw_cabin.py)."""
    return np.array(Image.open(GAME / "cabin-8206-bed.png").convert("RGBA"))[:, :, 3] > 127


# A door, by (texture key, the door's number): a function of the picture and the door's x.
DOORS = {
    # The Chapel's amber glass doors: their walnut frame's box (its edge columns and rows read from the picture).
    ("chapel-room", 0): lambda a, x: rect(a, (45, 48, 73, 124)),
    # The sleepwalker's cabin door, redrawn ajar: its leaf and the lit gap beside it, nothing of the floor under it.
    ("room-sleeper6", 0): lambda a, x: only(flooded(a, x) & rect(a, (166, 44, 196, 124)), largest=True),
    ("room-lifeboat", 0): lifeboat_ladder,
    **{(f"room-{r}", 1): balcony_door(r) for r in ("balcabin9", "balcabin8m", "balcabin8a", "balcabin9a", "balcabin10a", "guest10")},
}
# Other things she uses, by texture key: [(id, a function of the picture)]. Their boxes must overlap the boxes
# src/highlight.js asks for (`IN_ROOM`).
THINGS = {
    "room-crewcabin": [("mirror", crew_mirror)],
    "room-restroom": [("mirror", restroom_mirror)],
    "cabin-8206": [("bed", bed_8206)],
}


def build():
    shapes, notes, pictures = {}, [], {}
    for key, path, doors in rooms():
        a = np.array(Image.open(path).convert("RGBA"))
        pictures[key] = a
        made = []
        for i, (x, kind) in enumerate(doors):
            if (key, i) in DOORS:
                m, how = DOORS[(key, i)](a, x), "its own rule"
            elif kind in ("bookcase",):
                continue                                    # (the nook's way out: a gap, muted as it is)
            else:
                m, how = door(a, x)
            made.append((f"door:{i}", m, f"{kind or 'door'} at {x}: {how}"))
        for tid, rule in THINGS.get(key, []):
            made.append((tid, rule(a), "its own rule"))
        for tid, m, how in made:
            ys, xs = np.nonzero(m)
            if not len(ys):
                notes.append(f"{key} {tid}: EMPTY ({how})")
                continue
            rows = []
            for y in range(ys.min(), ys.max() + 1):
                xr = np.nonzero(m[y])[0]
                if not len(xr):
                    continue
                start = prev = xr[0]
                for xx in xr[1:]:
                    if xx != prev + 1:
                        rows.append([int(y), int(start), int(prev)])
                        start = xx
                    prev = xx
                rows.append([int(y), int(start), int(prev)])
            box = [int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)]
            shapes.setdefault(key, []).append({"id": tid, "box": box, "rows": rows})
            notes.append(f"{key} {tid}: {int(m.sum())} px in {box}  ({how})")
    return shapes, notes, pictures


def sheet(shapes, pictures, folder, per=12, K=4, pad=10):
    """Every shape enlarged: the room as it is, and with what is outside the shape dimmed."""
    cells = []
    for key, items in shapes.items():
        a = pictures[key]
        for s in items:
            x, y, w, h = s["box"]
            m = np.zeros(a.shape[:2], bool)
            for yy, x0, x1 in s["rows"]:
                m[yy, x0:x1 + 1] = True
            box = (max(0, x - pad), max(0, y - pad), min(a.shape[1], x + w + pad), min(a.shape[0], y + h + pad))
            back = np.full((a.shape[0], a.shape[1], 3), (24, 24, 32), np.uint8)
            al = a[:, :, 3:4] / 255
            flat = (a[:, :, :3] * al + back * (1 - al)).astype(np.uint8)
            dim = (flat * 0.3 + np.array([70, 0, 70]) * 0.7).astype(np.uint8)
            dim[m] = flat[m]
            pair = [Image.fromarray(v).crop(box) for v in (flat, dim)]
            cells.append((f"{key}  {s['id']}", pair))
    cw = max(p[0].width for _, p in cells) * K * 2 + 6
    ch = max(p[0].height for _, p in cells) * K + 20
    cols = 4
    paths = []
    for n in range(0, len(cells), per):
        part = cells[n:n + per]
        im = Image.new("RGB", (cols * (cw + 10) + 10, ((len(part) + cols - 1) // cols) * (ch + 8) + 8), (24, 24, 32))
        d = ImageDraw.Draw(im)
        for i, (label, pair) in enumerate(part):
            x0, y0 = 10 + (i % cols) * (cw + 10), 8 + (i // cols) * (ch + 8)
            d.text((x0, y0), f"{n + i + 1}. {label}", fill=(255, 235, 120))
            for j, p in enumerate(pair):
                im.paste(p.resize((p.width * K, p.height * K), Image.NEAREST), (x0 + j * (pair[0].width * K + 6), y0 + 16))
        path = Path(folder) / f"use-shapes-{n // per + 1}.png"
        im.save(path)
        paths.append(path)
    return paths


def main():
    shapes, notes, pictures = build()
    OUT.write_text(json.dumps(shapes, separators=(",", ":")) + "\n", encoding="utf-8")
    for n in notes:
        print(n)
    print("wrote", OUT.relative_to(ROOT), f"({sum(len(v) for v in shapes.values())} shapes in {len(shapes)} rooms)")
    if "--sheet" in sys.argv:
        folder = Path(sys.argv[sys.argv.index("--sheet") + 1])
        folder.mkdir(parents=True, exist_ok=True)
        for p in sheet(shapes, pictures, folder):
            print("sheet", p)


if __name__ == "__main__":
    main()
