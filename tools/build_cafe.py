"""The Garden Cafe's buffet, deck 11 (the user, 2026-12-14: 11AN and what followed; docs/part-11-round-3-log.md, "2 and 3, the buffet"), to assets/ship/cafe/:

- `wall.png`, `lit.png`: the serving wall behind the stalls, grey-green glazed tiles by their own repeat with the windows' pale frame at each end, and the lit strip
  under its ceiling (from assets/source/ship/cafe-stalls/cut/tiles.png), washed 12%; laid by the ship scene's `drawCafeWall`;
- `diners.png`: the four diners' loops (88 x 80 cells, a row each: `DINERS`), washed 12% (the user: 20%, the cafe's props' own, was "too strong"), over their tables
  (`Diner` in src/world/buffet.js);
- `washie.png`: Washie's clips, 96 x 96 cells, a row each, in his own colours; `cafe.json` has every clip's row and length, the diners' schedules, his palm in each
  frame of `wash` (src/world/washie.js).
And the pieces of the room into assets/source/ship/<piece>/frame_0.png for tools/build_ship_art.py, her two clips into assets/source/her/ for tools/build_sprites.py.
Run before tools/build_ship_art.py, tools/build_sprites.py (then tools/build_balconies.py, tools/build_heads.py).    python tools/build_cafe.py"""
import json
import shutil
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SHIP, PEOPLE, HER, OUT = (ROOT / p for p in ("assets/source/ship", "assets/source/people", "assets/source/her", "assets/ship/cafe"))
CUT = SHIP / "cafe-stalls" / "cut"
PIECES = {"cafe-stall-salad": "salad", "cafe-stall-pasta": "pasta", "cafe-stall-bakery": "bakery", "cafe-stall-desserts": "desserts",
          "cafe-stall-juices": "juices", "cafe-trays": "trays", "cafe-screen": "screen", "cafe-chair-side": "chair", "cafe-table-side": "table"}
WALL_W, WALL_H = 622, 128
CORRIDOR = (0xE9, 0xDF, 0xCC)                                  # (what the ship's washed pieces fade toward: tools/build_ship_art.py)
# His palm on the tangerine in each frame of `wash` ([px across, rows down] in the 96 px cell; he faces right in it).
PALM = {2: (62, 53), 3: (62, 51), 4: (62, 51), 10: (62, 51), 11: (59, 50), 12: (54, 47), 13: (57, 52), 14: (53, 47), 15: (55, 51), 16: (56, 53), 17: (53, 48),
        18: (52, 47), 19: (55, 51), 20: (61, 50)}
# The diners' loops: [frame, ms]: he digs in, bites, chews five times; she stares, looks down at her leaf, sighs, up again.
MAN = [[0, 260], [1, 100], [2, 90], [3, 140], [4, 100], [5, 120], [6, 110], [7, 110], [8, 110], [9, 120]] + [[14, 130], [13, 130]] * 5
LADY = [[0, 900], [1, 120], [2, 120], [3, 130], [4, 130], [5, 500], [6, 500], [8, 130], [9, 130], [10, 130], [11, 130], [12, 130], [13, 130], [14, 150], [15, 150],
        [0, 1000]]
# By Washie's door (the user's "Dessert and the dieter"): the boy reaches up, scoops, eats, grins, his legs swinging; the dieter looks at his one banana, nibbles, chews, sighs.
BOY = [[0, 240]] + [[i, 120] for i in [*range(1, 16), 12, 13, 14, 15]]
DIETER = [[0, 1300], [1, 140], [2, 160], [3, 240], [4, 240], [5, 140]] + [[7, 180], [8, 180], [9, 180], [8, 180]] * 2 + [[10, 300], [11, 180], [12, 260], [13, 700],
                                                                                                                          [14, 300], [15, 200]]
# Who, their strip (assets/source/people/), their loop: a row each, in this order.
DINERS = {"man": ("cafe-diners-raw/clips/man.png", MAN), "lady": ("cafe-diners-raw/clips/lady.png", LADY),
          "boy": ("cafe-eaters-raw/clips/boy.png", BOY), "dieter": ("cafe-eaters-raw/clips/man.png", DIETER)}
DINERS_WASH = 0.12


def washed(im, k):
    im = im.convert("RGBA")
    out = Image.blend(im.convert("RGB"), Image.new("RGB", im.size, CORRIDOR), k).convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def wall():
    t = Image.open(CUT / "tiles.png").convert("RGB")
    out = Image.new("RGB", (WALL_W, WALL_H))
    body, top = t.crop((2, 18, 86, 68)), t.crop((0, 0, 72, 8))
    for y in range(8, WALL_H, 50):
        for x in range(0, WALL_W, 84):
            out.paste(body, (x, y))
    for x in range(0, WALL_W, 72):
        out.paste(top, (x, 0))
    d = ImageDraw.Draw(out)
    for x, edge in ((0, 4), (WALL_W - 5, 0)):                  # (the windows' own pale frame at each end)
        d.rectangle([x, 0, x + 4, WALL_H], fill=(228, 232, 236))
        d.line([x + edge, 0, x + edge, WALL_H], fill=(155, 171, 178))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for piece, name in PIECES.items():
        (SHIP / piece).mkdir(exist_ok=True)
        shutil.copyfile(CUT / f"{name}.png", SHIP / piece / "frame_0.png")
    w = washed(wall(), 0.12)
    w.save(OUT / "wall.png")
    w.crop((5, 0, WALL_W - 5, 9)).save(OUT / "lit.png")
    rows = [Image.open(PEOPLE / f).convert("RGBA") for f, _ in DINERS.values()]
    sheet = Image.new("RGBA", (rows[0].width, 80 * len(rows)))
    for r, im in enumerate(rows):
        sheet.paste(washed(im, DINERS_WASH), (0, r * 80))
    sheet.save(OUT / "diners.png")
    clips = {n: Image.open(PEOPLE / "washie-raw/clips" / f"{n}.png").convert("RGBA") for n in ("sing", "squirt", "wiggle", "wash")}
    cols = max(c.width for c in clips.values()) // 96
    sheet = Image.new("RGBA", (cols * 96, 96 * len(clips)))
    meta = {}
    for r, (n, im) in enumerate(clips.items()):
        sheet.paste(im, (0, r * 96))
        meta[n] = [r * cols + i for i in range(im.width // 96)]
    sheet.save(OUT / "washie.png")
    for clip, src in (("wash-hands", "her-rub"), ("washie-wiggle", "her-wiggle")):
        im = Image.open(PEOPLE / "washie-raw/clips" / f"{src}.png").convert("RGBA")
        (HER / clip).mkdir(exist_ok=True)
        for i in range(im.width // 96):
            im.crop((i * 96, 0, i * 96 + 96, 96)).save(HER / clip / f"{i}.png")
    json.dump({"washie": meta, "palm": {str(k): v for k, v in PALM.items()}, "diners": {"cols": rows[0].width // 88, "rows": list(DINERS), **{n: loop for n, (_, loop) in DINERS.items()}}},
              open(OUT / "cafe.json", "w", encoding="utf8"), separators=(",", ":"))
    print("cafe:", sheet.size, {k: len(v) for k, v in meta.items()})


if __name__ == "__main__":
    main()
