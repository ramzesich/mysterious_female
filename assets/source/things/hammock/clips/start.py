"""The hammock's clips, their pictures (2026-12-06; the user: DG with their touches, `../de/dg-by-hand.png`, read only,
never written): 160 x 96, the crop of the walkway's forward end that DG was made on (h_de_rough.py's CROP: the shot's x
50 to 210, y D7-90 to D7+6; the floor row 90, the recess's forward edge at x 30), the recess's wall turned green so she is
cut out by colour (her blouse is near the wall's grey).

- `set.png`: the place with the empty hammock as approved (CY), the wall green, the railing and the outer wall as the
  game draws them (from the renderer: h_tries.py's shots).
- `end.png`: DG by hand, its wall green (a flood of the wall's greys from the recess's open edges, so nothing inside her
  outline is taken), the outer wall the set's.
- `stand.png`: the set with her own standing frame (her built sheet's `stand`, facing aft) where she sits back into the
  canvas: her back over its lowest point, feet on the floor (her picture 1 px under it, `PLAYER.sink`).

    python assets/source/things/hammock/clips/start.py"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "docs" / "part-11-round-3" / "deck7"))
GREEN = (0, 200, 0)
CROP = (50, 50, 210, 146)
EDGE = 30                         # the recess's forward edge in the crop
FLOOR = 90                        # the walkway's floor row in the crop (D7)
TOL = 9


def her_stand():
    meta = json.load(open(ROOT / "assets/sprites/her.json"))
    sheet = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
    n, c, cols = meta["anims"]["stand"][0], meta["cell"], meta["cols"]
    return sheet.crop(((n % cols) * c, (n // cols) * c, (n % cols + 1) * c, (n // cols + 1) * c))


WALL = {(200, 205, 210), (199, 203, 209), (203, 208, 212), (194, 198, 203), (201, 206, 211)}   # the redraw's greys


def wall_green(img, seeds, keep=None):
    """The wall's greys reached from the seeds, turned green; never what `keep` (a mask) holds."""
    px = img.load()
    kp = keep.load() if keep is not None else None
    w, h = img.size
    near = lambda p: min(sum(abs(a - b) for a, b in zip(p, q)) for q in WALL) <= TOL  # noqa: E731
    seen, todo = set(), [s for s in seeds if near(px[s])]
    while todo:
        x, y = todo.pop()
        if (x, y) in seen or not (EDGE <= x < w and 0 <= y < h) or not near(px[x, y]) or (kp and kp[x, y]):
            continue
        seen.add((x, y))
        todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    for p in seen:
        px[p] = GREEN
    return len(seen)


def main():
    import h_cy as C
    import h_tries as H
    from playtest import D7
    bare, mag, _ = H.shots()
    # the set: green ground, the hammock and its strap, then what the game draws in front (the railing) and the outer wall
    hm = Image.open(C.PIC).convert("RGBA")
    px0 = C.EDGE - C.INSIDE - C.RINGS[0][0]
    py0 = (D7 - H.LOW) - hm.getchannel("A").getbbox()[3] - H.TOP
    full = Image.new("RGBA", bare.size, GREEN + (255,))
    full.alpha_composite(hm, (px0, py0))
    ax, ry = C.RINGS[1][0] + px0, C.RINGS[1][1] + py0
    ImageDraw.Draw(full).rectangle([ax, H.HANG - H.TOP, ax + 1, ry], fill=(74, 84, 98, 255))
    mp = mag.load()
    front = Image.new("L", bare.size, 0)
    for y in range(bare.height):
        for x in range(bare.width):
            if mp[x, y] != (255, 0, 255) or x < C.EDGE:
                front.putpixel((x, y), 255)
    full.paste(bare, (0, 0), front)
    st = full.crop(CROP).convert("RGB")
    st.save(HERE / "set.png")
    # the end: DG by hand, the wall green, the outer wall the set's
    end = Image.open(ROOT / "assets/source/things/hammock/de/dg-by-hand.png").convert("RGB")
    w, h = end.size
    # (seeds: the open edges, and every px outside the box she and the sagging canvas take, so the wall between the
    # railing's bars is reached too)
    seeds = [(x, y) for x in range(EDGE, w) for y in range(h) if not (35 <= x < 110 and 24 <= y < 74)]
    # (the canvas's pale stripes are near the wall's grey: kept is every px that was not the wall in the picture DG was
    # redrawn from, `../de/rough.png`, but where DG's own is plainly the wall's grey)
    # (the wall has bands of its own: every colour the rough shows where the set is green counts as the wall's)
    rough = Image.open(ROOT / "assets/source/things/hammock/de/rough.png").convert("RGB")
    keep = Image.new("L", end.size, 0)
    rp, ep, sp = rough.load(), end.load(), st.load()
    bp = bare.crop(CROP).convert("RGB").load()          # (not where the rough had her: only the place's own)
    WALL.update(rp[x, y] for y in range(h) for x in range(EDGE, w) if sp[x, y] == GREEN and rp[x, y] == bp[x, y])
    for y in range(h):
        for x in range(w):
            if sp[x, y] != GREEN and min(sum(abs(a - b) for a, b in zip(ep[x, y], q)) for q in WALL) > 4:
                keep.putpixel((x, y), 255)
    n = wall_green(end, [q for q in seeds if not keep.getpixel(q)], keep)
    rail = front.crop(CROP)
    end.paste(st, (0, 0), rail)                 # the railing and the outer wall exactly as the game draws them
    # what is left apart from her and the canvas (the redraw's stray marks on the wall): green
    epx, rpx = end.load(), rail.load()
    solid = lambda x, y: epx[x, y] != GREEN and not rpx[x, y]  # noqa: E731
    seen = set()
    for y0 in range(h):
        for x0 in range(w):
            if (x0, y0) in seen or not solid(x0, y0):
                continue
            comp, todo = [], [(x0, y0)]
            while todo:
                x, y = todo.pop()
                if (x, y) in seen or not (0 <= x < w and 0 <= y < h) or not solid(x, y):
                    continue
                seen.add((x, y)); comp.append((x, y))
                todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
            if len(comp) < 60:
                for q in comp:
                    epx[q] = GREEN
    end.save(HERE / "end.png")
    # the start: her stand facing aft (east, as her sheet is), her back over the canvas's lowest point
    f = her_stand()
    a = f.getchannel("A")
    back = min(x for x in range(f.width) for y in range(30, 55) if a.getpixel((x, y)))
    low_x = px0 + 70 - CROP[0]                     # the canvas's lowest point in the crop (cy.png's column ~70)
    s = st.convert("RGBA")
    # (her cell's top 85 px over the floor, as the game draws her: her origin is a px under her cell, `PLAYER.sink`;
    # the clips were generated from her 2 px lower, `stand-gen.png`, and that is absorbed in their first and last moves)
    s.alpha_composite(f, (low_x - back - 2, FLOOR - 85))
    s.paste(st, (0, 0), rail)                    # the railing in front of her again
    s.convert("RGB").save(HERE / "stand.png")
    print("wall px greened", n, "her cell left", low_x - back - 2)


if __name__ == "__main__":
    main()
