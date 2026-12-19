"""Packs the ship's people (tools/cast.py) into one sheet, a grid of equal cells with each figure's feet on its
cell's bottom row, and assets/sprites/people.json naming each one's standing frame and clips. **The sheet is written
in parts** (the user, 2026-12-12: it was 7,760 of 8,192 px tall, the boot test's limit): `people-0.png`,
`people-1.png`, ..., each at most `ROWS` rows of `COLS` cells, cut from the one grid in order; the json lists them
(`sheets`). Frame numbers are the whole grid's, as before: the game lays the parts together into one texture
`people` (`BootScene`), and a tool reads the whole grid with `people_sheet()` below. Sources: assets/source/people/<name>/ (tools/fetch_people.py).
Every frame is converted to Resurrect 64 (tools/palettize.py).

    python tools/build_people.py
"""

import colorsys
import json
from pathlib import Path

from PIL import Image

from cast import CAST
from palettize import palettize

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "people"
CELL = 80
ROWS = 96                   # (a part's rows at the most, 7,680 px; the next frames go to the next part, 2026-12-12)
COLS = 36                   # (2026-12-02, deck 6's fill: 24 a row passed 8,192 px tall, the boot test's limit; 28 with the Viking; 32 with deck 7's seller, 2026-12-05; 36 with deck 8's steward and gent, 2026-12-10)
DEFAULT_FPS = 8
# Clips in which the figure leaves the floor (a jump, a hop, a leap, a run): kept where the
# generator drew each frame. Every other clip has its feet on the floor, and each of its frames is
# set on the floor by its own lowest row: PixelLab's frames drift 1 to 4 px up and down, and a
# dog sat, a lady stood, a kid idled in the air (the user, 2026-11-17: "not even placed properly on
# the floor"). By clip name, or (figure, clip).
OFF_THE_FLOOR = {"run", "jump", "shriek", "bounce", "step", "steps", "lunge", "kiss", "flap", "flap2",
                 # (The sleepwalker's clips as generated, on the stand's floor: approved so, his wake's start a hop.)
                 ("sleepwalker", "walk"), ("sleepwalker", "turn"), ("sleepwalker", "wake"), ("sleepwalker", "aside"),
                 ("sleepwalker", "doze"), ("sleepwalker", "home"), ("vrgirl", "win"),
                 "dance", "clap", "cheer", "bolt", "fleeing",
                 ("rival", "swat"), ("rival", "swing"),
                 # (The kid into his chair and asleep in it: his feet leave the floor as he leans back.)
                 ("kid_nap", "sit"), ("kid_nap", "sleep"),
                 # (The golfer's juggle at her dash: his startled hop, its height kept.)
                 ("golfer", "juggle"),
                 # (The birdwatcher's two happy bounces.)
                 ("birdwatcher", "joy"),
                 # (The kid at the kids' pool: his hop.)
                 ("poolkid_a", "joy"),
                 # (Deck 10's officer: his steps as generated, the far foot 2 px higher than the near one's.)
                 ("officer_10", "walk"), ("officer_10", "chase"), ("officer_10", "miss"),
                 # (The girl at hide-and-seek: her start at the dash, its hop kept.)
                 ("hidegirl", "start"),
                 # (The dog's owner with the dog running round her legs: her feet stay where she
                 # stands; the dog's paw a px lower in one frame is not the floor.)
                 ("dogowner", "wind"), ("dogowner", "unwind"),
                 # (The massage guest getting up off the table: lying on its top, then on the floor.)
                 ("massage_guest", "up"),
                 # (Her husband's far leg, alone: on his canvas, where his feet are.)
                 ("husband", "far")}


def lowest_row(img):
    box = img.getbbox()
    return (box[3] - 1) if box else img.height - 1


def shrunk(img, scale, canvas=False, palette=True):
    """A figure drawn too big next to the others, smaller: box-resampled, hard-edged, on the palette again.
    `canvas`: the whole canvas shrunk about its middle column and its bottom row, so that every frame of a clip on it
    moves the same (by its outline's middle, a thing beside the figure (a pillow at its toes) moved the figure)."""
    box = img.getbbox()
    if not box:
        return img
    if canvas:
        box = (0, 0, img.width, img.height)
    part = img.crop(box)
    small = part.resize((max(1, round(part.width * scale)), max(1, round(part.height * scale))), Image.BOX)
    px = small.load()
    for y in range(small.height):
        for x in range(small.width):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 255 if a >= 128 else 0)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    # Its feet stay on the row they stood on, its middle where it was.
    out.alpha_composite(palettize(small) if palette else small, ((box[0] + box[2] - small.width) // 2, box[3] - small.height))
    return out


WALL = (0xE9, 0xDF, 0xCC)     # as tools/build_ship_art.py's


def washed(img, k):
    out = img.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a:
                px[x, y] = (*(round(c + (w - c) * k) for c, w in zip((r, g, b), WALL)), a)
    return out


def kept(done, raw, colours):
    """`done` (on the palette) with the pixels of `raw` whose colour is one of `colours` put back."""
    out, px, rp = done.copy(), None, raw.load()
    px = out.load()
    for y in range(raw.height):
        for x in range(raw.width):
            r, g, b, a = rp[x, y]
            if a and (r, g, b) in colours:
                px[x, y] = (r, g, b, a)
    return out


# --- The kid's water pistol, light green with blue lines (the user, 2026-11-24: it was golden orange, "hard to
# distinguish from his ice cream") ---------------------------------------------------------------------------------
# Found in each of his source frames by its colour and repainted there, before the frame is made smaller and put on
# the palette (a cast's `"repaint": "pistol"`): the strong yellows and oranges below his cap that hang together, with
# the darkest shade and the pale lights joined to them. Not his skin (paler), not his shirt's stripes (pale and thin),
# not his cap (redder, higher), not the cone of his eating clip (in front of him: the pistol is tucked in at his back
# there). Its handle's tip stays orange, as a toy's does. Looked at in all 41 frames.
H0, H1, SAT, VAL, MIN = 17, 64, 0.66, 0.45, 12     # its hues from, to; at least this saturated, this light; a part's least size
DEEP = 6                         # its darkest shade: hue from here up to H0 (his cap's red is below, and never joined to it)
PALE = (33, 66, 0.28, 0.85)      # its lights: hue from, to; at least this saturated, this light


def hsv(c):
    hh, s, v = colorsys.rgb_to_hsv(c[0] / 255, c[1] / 255, c[2] / 255)
    return hh * 360, s, v


def pistol(im, clip):
    """The pixels of the kid's water pistol in one of his source frames."""
    p = im.load()
    w, hgt = im.size
    m, pale, deep = set(), set(), set()
    box = im.getbbox()
    low = box[1] + (box[3] - box[1]) * 0.36          # (nothing of it is as high as his cap)
    for y in range(hgt):
        for x in range(w):
            c = p[x, y]
            if c[3] < 128:
                continue
            hh, s, v = hsv(c)
            if H0 <= hh <= H1 and s >= SAT and v >= VAL:
                m.add((x, y))
            elif DEEP <= hh < H0 and s >= SAT and v >= VAL and y > low:
                deep.add((x, y))
            elif PALE[0] <= hh <= PALE[1] and s >= PALE[2] and v >= PALE[3]:
                pale.add((x, y))
    seen, gun = set(), set()
    for s0 in m:
        if s0 in seen:
            continue
        comp, todo = [], [s0]
        seen.add(s0)
        while todo:
            x, y = todo.pop()
            comp.append((x, y))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    q = (x + dx, y + dy)
                    if q in m and q not in seen:
                        seen.add(q)
                        todo.append(q)
        if len(comp) < (4 if clip == "eat" else MIN):
            continue
        if clip == "eat":
            # (His cone is in front of him, by his mouth; the pistol is tucked in at his back.)
            cx = sum(x for x, _ in comp) / len(comp)
            bb = im.getbbox()
            if cx > (bb[0] + bb[2]) / 2 - 1:
                continue
        gun.update(comp)
    for _ in range(3):
        gun |= {q for q in deep if q not in gun and any((q[0] + dx, q[1] + dy) in gun for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    # its lights: pale yellow joined to it (a shirt's pale stripe is taken only where it touches the pistol)
    for _ in range(2):
        gun |= {q for q in pale if q not in gun and sum((q[0] + dx, q[1] + dy) in gun for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) >= 2}
    return gun


def turn(c):
    """Its yellows to light green; its oranges, the shade along it and its lines, to blue."""
    hh, s, v = hsv(c)
    if hh >= 33:
        nh, ns, nv = 100, min(0.52, s * 0.62), v
    elif hh >= 17:
        nh, ns, nv = 207, 0.6, min(1.0, v * 1.02)
    else:
        nh, ns, nv = 222, 0.62, min(1.0, v * 1.0)
    r, g, b = colorsys.hsv_to_rgb(nh / 360, ns, nv)
    return (round(r * 255), round(g * 255), round(b * 255), c[3])


def repainted(im, clip):
    out = im.copy()
    p = out.load()
    for (x, y) in pistol(im, clip):
        p[x, y] = turn(p[x, y])
    return out


def cell_of(img, feet, flip):
    """The frame in a cell: centred as its canvas is, the row `feet` on the cell's bottom row."""
    if flip:
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    frame = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
    x, y = (CELL - img.width) // 2, CELL - 1 - feet
    left, top = max(0, -x), max(0, -y)
    right, bottom = min(img.width, CELL - x), min(img.height, CELL - y)
    if right > left and bottom > top:
        frame.alpha_composite(img.crop((left, top, right, bottom)), (x + left, y + top))
    return frame


def lowered(cell, spec):
    """`cell` with the thing at its figure's toes `down` px lower (a cast's `"lower"`: Splash Academy's pillow, which lay over
    the floor; the user, 2026-12-07): what is right of column `x` from row `y` down; with a fourth number its top row
    drawn again where a hand is on it. Specks off the figure and off it are taken out."""
    x0, y0, down = spec[:3]
    out = cell.copy()
    part = cell.crop((x0, y0, CELL, CELL - down))
    # (The row over the part stays under a hand: only empty px are left behind it.)
    out.paste((0, 0, 0, 0), (x0, y0, CELL, CELL))
    out.alpha_composite(part, (x0, y0 + down))
    if len(spec) > 3:
        for k in range(down):
            out.alpha_composite(cell.crop((x0, y0, CELL, y0 + 1)), (x0, y0 + k))
    for y in range(1, CELL - 1):
        for x in range(1, CELL - 1):
            if out.getpixel((x, y))[3] and sum(1 for dx in (-1, 0, 1) for dy in (-1, 0, 1) if out.getpixel((x + dx, y + dy))[3]) == 1:
                out.putpixel((x, y), (0, 0, 0, 0))
    return out


def build():
    cells, meta = [], {"cell": CELL, "cols": COLS, "rows": ROWS, "sheets": [], "people": {}}
    for name, (_cid, clips, opts) in CAST.items():
        src = SRC / name
        if not (src / "stand.png").exists():
            print("  (not fetched yet:", name + ")")
            continue
        flip = opts.get("flip", False)
        scale = opts.get("scale")
        # (`canvas`: shrunk whole, every frame alike: Splash Academy's kids, 2026-11-27.)
        whole = opts.get("canvas", False)
        load = (lambda path: shrunk(palettize(Image.open(path).convert("RGBA")), scale, whole)) if scale else (lambda path: palettize(Image.open(path)))
        if opts.get("repaint") == "pistol":
            plain_load = load
            raw_load = (lambda path: shrunk(palettize(repainted(Image.open(path).convert("RGBA"), path.parent.name if path.parent != src else "")), scale)) if scale                 else (lambda path: palettize(repainted(Image.open(path).convert("RGBA"), path.parent.name if path.parent != src else "")))
            load = lambda path, src=src, raw_load=raw_load: raw_load(path)
        if opts.get("own_colours"):
            # (All of a figure kept in its own colours: her husband, whose hair went olive, skin pink and eye red on
            # the palette, 2026-11-22.)
            load = lambda path: Image.open(path).convert("RGBA")
            if scale:
                # (Shrunk in its own colours too: deck 8's conga kids, 2026-12-09.)
                load = lambda path: shrunk(Image.open(path).convert("RGBA"), scale, whole, palette=False)
        if opts.get("wash"):
            # (Washed toward the corridor wall as the ship's background pieces are, `wash` of the way: the
            # theatre's audience, as lightly as the theatre's own pieces, `-lt`.)
            plain, k = load, opts["wash"]
            load = lambda path, plain=plain, k=k: washed(plain(path), k)
        stand = load(src / "stand.png")
        feet = lowest_row(stand)
        entry = {"stand": len(cells), "anims": {}, "fps": {}}
        cells.append(cell_of(stand, feet, flip))
        for turned in ("front", "back"):
            if (src / f"{turned}.png").exists():
                pic = load(src / f"{turned}.png")
                entry[turned] = len(cells)
                cells.append(cell_of(pic, lowest_row(pic), False))
        for clip_dir in sorted(p for p in src.iterdir() if p.is_dir()):
            n = len(list(clip_dir.glob("*.png")))
            frames = [load(clip_dir / f"{i}.png") for i in range(n)]
            # ("own": {clip: [colours]}: a thing in the clip kept in its own colours, not the palette's, as the
            # world's own picture of it is: the sushi chef's tin of sardines.)
            # ("all": the whole clip in its own colours, the bride waiting with her camera, one picture with her scene's.)
            own = opts.get("own", {}).get(clip_dir.name, [])
            if own == "all":
                frames, own = [Image.open(clip_dir / f"{i}.png").convert("RGBA") for i in range(n)], []
            own = {tuple(bytes.fromhex(c)) for c in own}
            if own:
                frames = [kept(f, Image.open(clip_dir / f"{i}.png").convert("RGBA"), own) for i, f in enumerate(frames)]
            if not frames:
                continue
            # On the standing pose's canvas the feet stay where they stand; on another canvas the
            # clip's own lowest row is the floor.
            base = feet if frames[0].size == stand.size else max(lowest_row(f) for f in frames)
            entry["anims"][clip_dir.name] = list(range(len(cells), len(cells) + n))
            entry["fps"][clip_dir.name] = clips.get(clip_dir.name, DEFAULT_FPS)
            down = clip_dir.name not in OFF_THE_FLOOR and (name, clip_dir.name) not in OFF_THE_FLOOR
            made = [cell_of(f, lowest_row(f) if down else base, flip) for f in frames]
            for i, spec in opts.get("lower", {}).get(clip_dir.name, {}).items():
                made[i] = lowered(made[i], spec)
            cells += made
        # ("cut": {name: (clip, [frames])}: a loop made of some of a clip's frames, e.g. the frames
        # where a book is already in his hands.)
        for new, (clip, picks) in opts.get("cut", {}).items():
            entry["anims"][new] = [entry["anims"][clip][i] for i in picks]
            entry["fps"][new] = clips.get(new, DEFAULT_FPS)
        meta["people"][name] = entry
    out = ROOT / "assets" / "sprites"
    per = COLS * ROWS
    for old in out.glob("people*.png"):
        old.unlink()                        # (a part left from a bigger build, or the one sheet of before)
    for n in range((len(cells) + per - 1) // per):
        part = cells[n * per:(n + 1) * per]
        rows = (len(part) + COLS - 1) // COLS
        sheet = Image.new("RGBA", (COLS * CELL, rows * CELL), (0, 0, 0, 0))
        for i, frame in enumerate(part):
            sheet.alpha_composite(frame, ((i % COLS) * CELL, (i // COLS) * CELL))
        sheet.save(out / f"people-{n}.png")
        meta["sheets"].append(f"people-{n}.png")
    (out / "people.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(f"wrote assets/sprites/{', '.join(meta['sheets'])}  ({len(cells)} frames of {CELL}x{CELL}, "
          f"{len(meta['people'])} people; a part holds {per})")


def people_sheet():
    """The whole grid of the built parts as one picture (frame n at row n // cols, column n % cols), for the tools
    that read people's frames from the built sheet."""
    out = ROOT / "assets" / "sprites"
    meta = json.loads((out / "people.json").read_text(encoding="utf-8"))
    parts = [Image.open(out / f).convert("RGBA") for f in meta["sheets"]]
    whole = Image.new("RGBA", (meta["cols"] * meta["cell"], sum(p.height for p in parts)), (0, 0, 0, 0))
    y = 0
    for part in parts:
        whole.alpha_composite(part, (0, y))
        y += part.height
    return whole


if __name__ == "__main__":
    build()
