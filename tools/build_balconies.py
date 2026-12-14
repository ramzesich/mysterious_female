"""The balconies' art (decks 8 to 10, region 7; the remake of 2026-11-25, docs/balconies-remake-log.md), from
assets/source/balconies/ and assets/sprites/her.png into assets/ship/balconies/ and assets/sprites/:

  assets/ship/balconies/unit.png       a balcony's recess over its rail: the back wall, the cabin's sliding glass door shut
  assets/ship/balconies/unit-ajar.png  the same with the door slid open on the lit cabin, a sheer curtain in the doorway,
                                       down to its threshold (seen through the rail's glass)
  assets/ship/balconies/washing.png    a clothes line between two poles that stand on the floor (and washing-2 to -7, other laundry)
  assets/ship/balconies/moves.png      her three moves' frames (the mount onto the rail, the swing onto the partition's
                                       fin, the climb from perch to perch, the crossing round a partition), one cell each;
                                       and her grip on a lone post before the same climb (`post`)
  assets/ship/balconies/balconies.json the cells, each frame's place from the partition's middle and the balcony's floor
  assets/sprites/her-socks.png         her whole sheet in the grip socks, by rule: the same cells as her.png

python tools/build_balconies.py        (after tools/build_sprites.py whenever her sheet changes)
"""
import json
import sys
from collections import deque
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import palettize as PZ

SRC = ROOT / "assets/source/balconies"
OUT = ROOT / "assets/ship/balconies"
RAIL = 32                      # the rail's top over a balcony's floor (BALCONY_RAIL_H in tools/build_ship_map.py)
UNIT_X, UNIT_W, UNIT_H = 6, 119, 116 - RAIL      # the recess beside its partition, from the ceiling's edge to the rail
# (The ajar door down to its threshold, the sill's top 8 px over the floor, so that it shows through the rail's glass the
# game draws in front of it (the user, 2026-12-10: "the door has to reach the floor"); cut at the rail it stood on the
# ship's side's solid pale blue. The shut door is still cut at the rail.)
AJAR_H = 116 - 8
# The clips, in the order they are packed: (name, the try's folder, its frames).
CLIPS = [("mount", "mount-2m", range(0, 9)), ("swing", "swing-1", range(1, 5)), ("climb", "climb-1", range(0, 25)),
         ("along", "along-4", range(0, 13)),
         # Up a lone post (the sun cover's two; 2026-12-03, the user: the socks the same everywhere): her
         # step in and her grip on the post, from her stand to the climb's first frame on the floor
         # (`assets/source/her/post-climb/`, made on its own set: the post at column 64, the floor at row 120). Last, so
         # that no frame before it is renumbered.
         ("post", ROOT / "assets/source/her/post-climb/tries/start-1", range(1, 9))]
POST_SET = (64, 120)           # the post's column and the floor's row in the post's set
ROW = 16                       # cells in a row of the sheet

# --- The grip socks on her feet, by rule ------------------------------------------------------------------------------
NAVY, LIT, GREY = (0x32, 0x33, 0x53), (0x48, 0x4a, 0x77), (0x62, 0x55, 0x65)      # a shoe's colours
DARK = (0x2e, 0x22, 0x2f)
DARKS = {(0x45, 0x29, 0x3f), (0x3e, 0x35, 0x46), (0x6b, 0x3e, 0x75), (0x6e, 0x27, 0x27), (0x7a, 0x30, 0x45)}
WHITES = {(0xff, 0xff, 0xff), (0x9b, 0xab, 0xb2), (0xc7, 0xdc, 0xd0), (0x7f, 0x70, 0x8a)}
SKIN = {(0xfd, 0xcb, 0xb0), (0xfc, 0xa7, 0x90), (0xf6, 0x81, 0x81), (0xe8, 0x3b, 0x3b)}
PINK, SHADE, RIM, CUFF, DOT = (0xed, 0x80, 0x99), (0xcf, 0x65, 0x7f), (0xa2, 0x4b, 0x6f), (0xf9, 0xb4, 0xc4), (0xf4, 0xf4, 0xf4)
FOUR = ((1, 0), (-1, 0), (0, 1), (0, -1))
EIGHT = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]


def blocks(pts, k):
    """Of these px, those in some k x k square of them: what is at least that thick."""
    out = set()
    for x, y in pts:
        sq = [(x + a, y + b) for a in range(k) for b in range(k)]
        if all(p in pts for p in sq):
            out.update(sq)
    return out


def lumps(pts):
    """These px in their joined pieces."""
    left, out = set(pts), []
    while left:
        s = left.pop()
        comp, q = {s}, deque([s])
        while q:
            x, y = q.popleft()
            for a, b in EIGHT:
                p = (x + a, y + b)
                if p in left:
                    left.remove(p)
                    comp.add(p)
                    q.append(p)
        out.append(comp)
    return out


def shoes(P, run=False, joined=False):
    """Her shoes in one picture (`P`: each px's colour), each a set of px: the small navy pieces by a leg's end, her lowest
    rows only (higher for a foot kicked up in her run). `joined`: a frame whose kicked foot is drawn touching her skirt."""
    xs, ys = [x for x, _ in P], [y for _, y in P]
    bot, tall, wide = max(ys), max(ys) - min(ys), max(xs) - min(xs)
    up, lying = tall >= 44, wide > tall * 1.25
    top = bot - 28 if run else min(ys) if lying else bot - (14 if up else 9)       # no shoe starts over this row
    # (Her epaulettes are the shoes' lit navy: that one counts in her lowest rows only.)
    navy = {p for p, c in P.items() if c in (NAVY, GREY) or (c == LIT and p[1] >= bot - 8)}
    skirt = blocks(navy, 6)
    found = []
    for c in lumps(navy):
        if len(c) > 40:
            if not joined:
                continue
            away = {p: min(abs(p[0] - a) + abs(p[1] - b) for a, b in skirt) for p in c}
            far = {p for p in c if all(abs(p[0] - a) > 1 or abs(p[1] - b) > 1 for a, b in skirt)}
            found += [q for q in lumps(far) if 6 <= len(q) <= 30 and min(away[p] for p in q) >= 2 and max(away[p] for p in q) >= 7]
            continue
        if min(y for _, y in c) < top or len(c) > (40 if up else 30):
            continue
        cols = {P[p] for p in c}
        if cols == {GREY} or (not up and NAVY not in cols):
            continue
        if any(P.get((x + a, y + b)) in SKIN for x, y in c for a in range(-3, 4) for b in range(-3, 4)):
            found.append(c)
    # The shoe's own dark parts: a dark piece two px thick that joins it, in her lowest rows.
    thick = blocks(navy - skirt | {p for p, c in P.items() if (c == DARK and p not in skirt) or (c in DARKS and p[1] >= bot - 5)}, 2)
    out = []
    for c in found:
        S, first = set(c), min(y for _, y in c)
        for _ in range(4 if tall >= 36 else 0):
            S |= {p for x, y in S for p in ((x + a, y + b) for a, b in EIGHT)
                  if p in thick and (P[p] == DARK or P[p] in DARKS) and p[1] >= max(first - 1, bot - 6)}
        first = min(y for _, y in S)
        S |= {p for x, y in S for p in ((x + a, y + b) for a, b in EIGHT)
              if p in P and (P[p] == DARK or (P[p] in DARKS | WHITES and p[1] >= first))}      # its outline, its glints
        out.append(S)
    return out


def socked(cell, run=False, joined=False):
    """One picture of her in her shoes, in the grip socks instead (made again 2026-12-07, the user: "Her socks are damaged":
    bits of shoe were left, her skirt was tinted, and the soles' white dots, set in the outline, left it ragged). The sock
    pink, its whole outline a deeper pink, the white nubs inside it along the sole, the ankle over it a lighter cuff."""
    px = cell.load()
    P = {(x, y): px[x, y][:3] for y in range(cell.height) for x in range(cell.width) if px[x, y][3]}
    out = cell.copy()
    o = out.load()
    S = set().union(*shoes(P, run, joined)) if P else set()

    def edge(p):
        return any((p[0] + a, p[1] + b) not in P for a, b in FOUR)

    solid = blocks({p for p in S if P[p] == DARK}, 2)
    col = {}
    for p in S:
        line = P[p] == DARK and (p not in solid or any((p[0] + a, p[1] + b) not in S for a, b in FOUR))
        col[p] = RIM if edge(p) or line else SHADE if P[p] in DARKS or P[p] in (DARK, NAVY) else PINK
    for x, y in [p for p in S if p[0] % 2 == 0 and col[p] != RIM]:
        if col.get((x, y + 1)) == RIM and (x, y + 2) not in P:
            col[x, y] = DOT
    for p, c in col.items():
        o[p] = c + (255,)
    for x, y in S:
        if P[x, y] == DARK and edge((x, y)):
            continue
        for a, b in ((0, -1), (0, -2), (1, -1), (-1, -1), (1, 0), (-1, 0)):
            p = (x + a, y + b)
            if p in P and p not in S and P[p] in SKIN:
                o[p] = CUFF + (255,)
    return out


def feet_band(im, rows=6):
    """A generated frame whose socks came out dark (the crossing's clip): her feet are the lowest `rows` rows of her;
    what is not skin there is the sock, pink by its lightness, its lowest pixels dotted white. And a foot raised higher,
    which came plum and black (2026-12-07): the small dark pieces in the rows over those."""
    bb = im.getbbox()
    if not bb:
        return im
    out = im.copy()
    px, o = im.load(), out.load()
    for y in range(bb[3] - rows, bb[3]):
        for x in range(bb[0], bb[2]):
            r, g, b, a = px[x, y]
            if not a or (r, g, b) in SKIN:
                continue
            lum = (r * 3 + g * 6 + b) // 10
            under = y + 1 >= im.height or px[x, y + 1][3] == 0
            o[x, y] = ((DOT if x % 2 == 0 else RIM) if under else SHADE if lum < 70 else PINK) + (255,)
    PLUM = {(0x83, 0x1c, 0x5d): SHADE, RIM: PINK, (0x75, 0x3c, 0x54): RIM, (0x7a, 0x30, 0x45): RIM, (0x45, 0x29, 0x3f): RIM,
            (0x31, 0x36, 0x38): RIM, DARK: RIM, NAVY: RIM}
    for c in lumps({(x, y) for y in range(bb[3] - 14, bb[3]) for x in range(bb[0], bb[2]) if px[x, y][3] and px[x, y][:3] in PLUM}):
        cols = {px[p][:3] for p in c}
        if len(c) <= 25 and cols & {(0x83, 0x1c, 0x5d), (0x7a, 0x30, 0x45), RIM} and min(y for _, y in c) >= bb[3] - 12:
            for p in c:
                if p[1] < bb[3] - rows:
                    o[p] = PLUM[px[p][:3]] + (255,)
    return out


def her_socks():
    cell = 84
    sh = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
    run = json.loads((ROOT / "assets/sprites/her.json").read_text(encoding="utf8"))["frames"]["run"]
    out = sh.copy()
    n = 0
    for i in range((sh.width // cell) * (sh.height // cell)):
        cx, cy = i % (sh.width // cell) * cell, i // (sh.width // cell) * cell
        c = sh.crop((cx, cy, cx + cell, cy + cell))
        if c.getbbox():
            s = socked(c, run=run <= i < run + 8, joined=i == run + 3)
            n += s.tobytes() != c.tobytes()
            out.paste(s, (cx, cy))
    out.save(ROOT / "assets/sprites/her-socks.png")
    return n


# --- The pieces -------------------------------------------------------------------------------------------------------
def crisp(im, n):
    return im.convert("RGB").quantize(n, dither=Image.Dither.NONE).convert("RGBA")


def pieces():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, src, n, h in (("unit", "unit-2", 20, UNIT_H), ("unit-ajar", "unit-ajar-1", 28, AJAR_H),
                            # (The guest of deck 10 aft's own, shut and open: 10BG, the user, 2026-12-14; tries/clean_shut.py.)
                            ("guest-shut", "unit-shut-2-clean", 28, AJAR_H), ("guest-open", "unit-open-1-clean", 28, AJAR_H)):
        im = crisp(Image.open(SRC / "tries" / f"{src}.png"), n)
        im.crop((UNIT_X, 0, UNIT_X + UNIT_W, h)).save(OUT / f"{name}.png")
    w = Image.open(SRC / "tries/washing-1.png").convert("RGBA")
    bb = w.getbbox()
    w.crop(bb).save(OUT / "washing.png")
    # (Each line its own laundry, the user, 2026-12-10: "each line having different laundry"; "All of them, except 6": the
    # approved picture inpainted under its line, cleaned by tries/clean_washing.py, cut by the same box: washing-2 to -6; washing-7, a family's beach day,
    # 10AR, the user, 2026-12-13, from the eighth.)
    for n, v in ((2, 1), (3, 2), (4, 3), (5, 4), (6, 5), (7, 8)):
        Image.open(SRC / f"tries/washing-v{v}-clean.png").convert("RGBA").crop(bb).save(OUT / f"washing-{n}.png")
    return dict(x=UNIT_X, w=UNIT_W, h=UNIT_H, washing=[bb[2] - bb[0], bb[3] - bb[1]])


# --- Her moves --------------------------------------------------------------------------------------------------------
def moves():
    box = json.loads((SRC / "sets/boxes.json").read_text())
    part, floor = box["part"], box["f9"]
    frames = []
    for name, folder, ids in CLIPS:
        x0, y0 = box["along" if name == "along" else "up"][:2]
        if name == "post":
            x0, y0 = part - POST_SET[0], floor - POST_SET[1]
        for k, i in enumerate(ids):
            c = Image.open((folder if isinstance(folder, Path) else SRC / "tries" / folder) / f"cut-{i:02d}.png").convert("RGBA")
            c = PZ.blouse_grey(PZ.palettize(c)).convert("RGBA")
            if name == "along":
                c = feet_band(c)
            bb = c.getbbox()
            frames.append((name, c.crop(bb), bb[0] + x0 - part, bb[1] + y0 - floor))
    cw, ch = max(f[1].width for f in frames) + 2, max(f[1].height for f in frames) + 2
    rows = (len(frames) + ROW - 1) // ROW
    sheet = Image.new("RGBA", (ROW * cw, rows * ch), (0, 0, 0, 0))
    clips = {}
    for n, (name, im, ox, oy) in enumerate(frames):
        sheet.paste(im, ((n % ROW) * cw + 1, (n // ROW) * ch + 1))
        c = clips.setdefault(name, dict(first=n, at=[]))
        # (where the cell's corner stands: px aft of the partition's middle, px down from the balcony's floor; and how
        # far her lowest row is over that floor, for the layering's rule)
        c["at"].append([ox - 1, oy - 1, -(oy + im.height)])
    sheet.save(OUT / "moves.png")
    return dict(cell=[cw, ch], row=ROW, count=len(frames), clips=clips)


def main():
    meta = dict(rail=RAIL, unit=pieces(), moves=moves())
    (OUT / "balconies.json").write_text(json.dumps(meta, separators=(",", ":")))
    n = her_socks()
    print("wrote", OUT, "cell", meta["moves"]["cell"], {k: len(v["at"]) for k, v in meta["moves"]["clips"].items()}, "; her socks on", n, "frames")


if __name__ == "__main__":
    main()
    import epaulettes                      # (her navy epaulettes: tools/epaulettes.py)
    epaulettes.scenes("assets/ship/balconies/moves.png")
