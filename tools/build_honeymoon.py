"""The honeymooners' picture (deck 9, the user's walk of 2026-12-13; art and jobs: assets/source/people/honeymoon-raw/README.md)
into assets/ship/honeymoon/, played by src/world/honeymoon.js:

  couple.png   the two of them, cells of 112 x 80 (column 0 is 48 px forward of where the bride waits, feet on row 76), in
               their own colours: the clips one after another, their frames by name in honeymoon.json; the book they give is a
               magenta panel in the clip `book`, taken out here, its place per frame kept (`at`) for the game's own book
  her.png      Bumbusik with the camera, cells of 96 x 80, on her sheet's own colours (the camera's kept)
  door.png     their door from wide open (0) to ajar (4), washed as the corridor's doors; `edge`, the leaf's left edge in each

and the two of them waiting, as clips of theirs among the people (assets/source/people/bride/camera/, groom/wait/).
Run tools/build_people.py and tools/build_heads.py after it.

    python tools/build_honeymoon.py"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "assets/source/people/honeymoon-raw"
OUT = ROOT / "assets/ship/honeymoon"
W, H = 112, 80
BOOK = (10, 13)                 # the world's small book (assets: `book-4`)
EDGE = [29, 24, 18, 12, 8]      # (door_swing.py's)


def load(path):
    im = Image.open(RAW / f"{path}.png").convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][3] < 128:
                px[x, y] = (0, 0, 0, 0)
            elif px[x, y][3] < 255:
                px[x, y] = px[x, y][:3] + (255,)
    return im


def clip(name, frames):
    return [load(f"clips/{name}/{i:02d}") for i in frames]


def beside(im, groom):
    """The bride alone (her canvas's column 48 on the couple's) with the groom standing by."""
    out = Image.new("RGBA", (W, H))
    out.alpha_composite(groom.crop((0, 0, W - 36, H)), (36, 0))
    out.alpha_composite(im)
    return out


def far_arm(im, body):
    """The bride holding out the camera with her far arm: from her neck to her waist her own standing body (`body`, her near arm
    at her side) over the reaching one, which came out of the same shoulder (the user, of Bumbusik's, 2026-12-13)."""
    out = im.copy()
    for y in range(33, 58):
        for x in range(34, 62):
            c = body.getpixel((x, y))
            o = im.getpixel((x, y))
            if c[3] and not (x > 49 and o[3] and o[2] < 75):        # (her hair behind her the clip's own, a browner one)
                out.putpixel((x, y), c)
    return out


def strip(cells, cols, path):
    w, h = cells[0].size
    sheet = Image.new("RGBA", (cols * w, -(-len(cells) // cols) * h))
    for i, c in enumerate(cells):
        sheet.alpha_composite(c, (i % cols * w, i // cols * h))
    sheet.save(path)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {"cell": [W, H], "clips": {}, "at": [], "edge": EDGE}
    groom = load("in-groom")
    cells = []

    def add(name, frames):
        meta["clips"][name] = list(range(len(cells), len(cells) + len(frames)))
        cells.extend(frames)

    bride = load("in-bride")
    add("offer", [beside(far_arm(f, bride) if i > 1 else f, groom) for i, f in enumerate(clip("b1", range(9)))])
    add("offered", [far_arm(load("ends/p1a"), bride)])
    add("pose", [far_arm(f, bride) if i == 0 else f for i, f in enumerate(clip("p1", range(1, 17)))])
    add("held", clip("p2", range(8)))
    add("step", clip("p3", range(1, 17)))
    book = []
    for f in clip("p4", range(21)):
        px = f.load()
        mag = [(x, y) for y in range(H) for x in range(60) if px[x, y][3] and px[x, y][0] > 200 and px[x, y][2] > 200 and px[x, y][1] < 60]
        meta["at"].append([max(x for x, _ in mag) + 2 - BOOK[0], (min(y for _, y in mag) + max(y for _, y in mag) + 1 - BOOK[1]) // 2] if mag else None)
        for m in mag:
            px[m] = (0, 0, 0, 0)
        book.append(f)
    add("book", book)
    add("given", [load("ends/p3b")])
    add("up", clip("p5", range(1, 17)))
    add("carry", clip("p6", range(1, 17)))
    add("wave", clip("p7", range(9)))
    strip(cells, 12, OUT / "couple.png")

    # Bumbusik, each colour the nearest of her own sheet's but the camera's.
    sheet = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
    # (Of her standing picture only: the whole sheet's darks have greenish ones, which edged her hair.)
    own = [c for _, c in load("in-her").getcolors(999) if c[3]] + [(158, 69, 57, 255)]
    keep = set(own)
    cam = load("cam")
    near = {}

    def hers(im):
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                c = px[x, y]
                if c[3] and c not in keep:
                    near.setdefault(c, min(own, key=lambda o: sum((a - b) ** 2 for a, b in zip(o, c))))
                    px[x, y] = near[c]
        return im
    first = hers(load("in-her"))
    her, hm = [], {}
    # Her arm held out is her far one, her near one at her side (the user, 2026-12-13: "Bumbusik has a wrong arm on some of the
    # frames"; `her-hold`'s came out of her near sleeve, a third): the reach's fourth frame with its forearm a px longer; the
    # camera in that hand, where the bride's and the groom's have it (their feet, and so it, 1 px lower).
    reach = [hers(f) for f in clip("h1", range(4))]
    far = reach[3].copy()
    far.paste((0, 0, 0, 0), (59, 30, 96, 50))
    far.paste(reach[3].crop((58, 30, 95, 50)), (59, 30))
    hold = far.copy()
    hold.alpha_composite(cam, (62, 38))
    for x, y in ((62, 40), (63, 40), (62, 41), (63, 41), (62, 42), (63, 42)):       # (her fingers over its near end)
        hold.putpixel((x, y), far.getpixel((x, y)))

    def dressed(f, tie):
        """Her epaulette, and her tie where nothing is in front of it (`tie`: rows from 35), as her standing picture has
        them: the generator left them out with the camera in her hands."""
        f.paste(first.crop((46, 34, 50, 37)), (46, 34))
        for y, (x0, x1) in tie.items():
            f.paste(first.crop((x0, y, x1 + 1, y + 1)), (x0, y))
        return f
    open_ = {y: (51, 54) for y in range(36, 41)} | {35: (51, 53)}
    tie = {"eye": {0: open_, 1: {35: (51, 53), 36: (51, 53), 37: (51, 54), 38: (51, 54), 39: (51, 53)}, 2: {35: (51, 53), 36: (51, 52)}},
           "lower": {1: open_, 2: open_}}
    eyes, lows = [[dressed(hers(f), tie[n].get(i, {})) for i, f in enumerate(clip(c, rg))]
                  for n, c, rg in (("eye", "h2", range(1, 9)), ("lower", "h3", range(1, 4)))]
    for name, frames in (("reach", [*reach, far]), ("hold", [hold]), ("eye", eyes), ("lower", lows)):
        hm[name] = list(range(len(her), len(her) + len(frames)))
        her += frames
    strip(her, 9, OUT / "her.png")
    m = json.loads((ROOT / "assets/sprites/her.json").read_text(encoding="utf8"))
    i, cols = m["anims"]["stand"], sheet.width // 84
    i = i[0] if isinstance(i, list) else i
    cell = sheet.crop((i % cols * 84, i // cols * 84, i % cols * 84 + 84, i // cols * 84 + 84))
    # (Column 0 of her cells, px from her middle: where her standing frame lies on itself.)
    meta["her"] = {"cell": [96, 80], "clips": hm, "x": cell.getbbox()[0] - 42 - first.getbbox()[0]}

    strip([load(f"door-swing-{n}-bg") for n in range(5)], 5, OUT / "door.png")
    (OUT / "honeymoon.json").write_text(json.dumps(meta), encoding="utf8")

    # The two waiting, the camera in her hands: turned east on a 64 px canvas, placed as their standing pictures are. (His
    # old `idle` is another drawing of him: he changed as the scene began.)
    for who, name, raw, x in (("bride", "camera", "b0", 19), ("groom", "wait", "g0", 16)):
        d = ROOT / "assets/source/people" / who / name
        d.mkdir(parents=True, exist_ok=True)
        for i, f in enumerate(clip(raw, range(8))):
            f.transpose(Image.FLIP_LEFT_RIGHT).crop((x, 13, x + 64, 77)).save(d / f"{i}.png")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(cells)} of the couple, {len(her)} of her; her column 0 at {meta['her']['x']}; "
          f"the book at {meta['at'][12:]}")


if __name__ == "__main__":
    sys.exit(main())
