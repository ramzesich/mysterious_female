"""Deck 10's officer who tosses his cap (10AT; the user, 2026-12-13, every picture and clip approved: README.md): his approved clips
into his people folder `../officer_10/`, and his cap, which the game moves by itself, into `assets/ship/officer-cap.png` with
`officer-cap.json`.

    python assets/source/people/officer_10-raw/setup.py      then tools/build_people.py, tools/build_heads.py

(clean.py, clean_toss.py, clean_clips.py and cap_wheel.py are run first when their sources change.) Every frame on a canvas 96 wide, his
middle on its column 48, his feet's last row 108. In the toss and the miss the cap is cut out of every frame where it is off his
hand and his head (a people's cell is 80 px; it flies 107 over his feet) and kept, a cell each, with where its middle was from
his middle and over his feet: there the game draws it."""
import json
import shutil
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
DST = HERE.parent / "officer_10"
CELL = 29
CLIPS = {
    "walk": ("walk", range(0, 12)),
    "off": ("tries/takeoff-1", range(1, 9)),             # the cap off his head, to his waist
    "toss": ("toss", range(1, 17)),                      # up, over, and onto his head
    "miss": ("tries/miss-2", range(1, 10)),              # up, and past his hands
    "chase": ("chase", range(0, 9)),                     # two steps into it, then the loop of seven
    "pickup": ("pickup", range(0, 21)),
    "salute": ("tries/salute-2", (1, 3, 4)),             # (2, his arm straight out in front, is never used)
    "flip": ("tries/flip-1", range(1, 5)),               # the cap over, a bowl
    "dig": ("tries/take-1", (1, 2, 3, 4, 5, 8, 9, 10, 11, 12)),
    "bite": ("tries/bite-1", range(0, 8)),
}
FLYING = {"toss": range(3, 14), "miss": range(2, 10)}    # (the clip's own frames whose cap is the game's)


def pieces(im):
    """The picture's parts, the biggest first: lists of px that touch, corners too."""
    px, left, out = im.load(), set(), []
    left = {(x, y) for x in range(im.width) for y in range(im.height) if px[x, y][3]}
    while left:
        todo, part = [left.pop()], []
        while todo:
            x, y = todo.pop()
            part.append((x, y))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if (x + dx, y + dy) in left:
                        left.remove((x + dx, y + dy))
                        todo.append((x + dx, y + dy))
        out.append(part)
    return sorted(out, key=len, reverse=True)


def main():
    if DST.exists():
        shutil.rmtree(DST)
    DST.mkdir()
    caps, data = [], {"cell": CELL, "wheel": [], "toss": {}, "miss": {}}

    def cap_cell(im):
        c = Image.new("RGBA", (CELL, CELL))
        c.paste(im, ((CELL - im.width) // 2, (CELL - im.height) // 2))
        caps.append(c)
        return len(caps) - 1

    for n in range(16):
        caps.append(Image.open(HERE / f"wheel/{n}.png").convert("RGBA"))
        b = caps[-1].getbbox()
        data["wheel"].append(b[3] - CELL / 2)            # (how far its lowest px is under its middle)
    frame = lambda src: Image.open(HERE / f"{src}.png").convert("RGBA").crop((0, 0, 96, 112))
    frame("tries/on").save(DST / "stand.png")
    back = Image.new("RGBA", (96, 112))
    back.paste(Image.open(HERE / "tries/back-1.png").convert("RGBA"), (8, 30))
    back.save(DST / "back.png")
    for clip, (src, picks) in CLIPS.items():
        (DST / clip).mkdir()
        for i, k in enumerate(picks):
            im = frame(f"{src}/{k}")
            parts = pieces(im)
            man = Image.new("RGBA", im.size)
            for part in parts:
                whole = len(part) > 30
                if part is parts[0] or (whole and k not in FLYING.get(clip, ())):
                    for at in part:
                        man.putpixel(at, im.getpixel(at))
                elif whole:
                    x0, x1 = min(x for x, _ in part), max(x for x, _ in part) + 1
                    y0, y1 = min(y for _, y in part), max(y for _, y in part) + 1
                    c = Image.new("RGBA", (x1 - x0, y1 - y0))
                    for x, y in part:
                        c.putpixel((x - x0, y - y0), im.getpixel((x, y)))
                    n = cap_cell(c)
                    # (its cell's middle, from his middle and over his feet)
                    data[clip][i] = [n, x0 - (CELL - c.width) // 2 + CELL / 2 - 48, 109 - (y0 - (CELL - c.height) // 2 + CELL / 2)]
            # (Only his far foot down, it is 2 px higher than the near one's floor, and hovered over the carpet's edge: a px down.)
            if clip in ("walk", "chase") and man.getbbox()[3] == 107:
                low = Image.new("RGBA", man.size)
                low.paste(man, (0, 1))
                man = low
            man.save(DST / clip / f"{i}.png")
    bent = frame("tries/bent")
    bent.save(DST / "miss" / f"{len(CLIPS['miss'][1])}.png")     # (stooped, looking after it: the miss's last)
    # Tipping over onto its brim: the toss's own, and lying as he picks it up.
    data["tip"] = [data["toss"][k - 1][0] for k in (9, 10, 11)]
    lying = Image.open(HERE / "tries/cap-lying.png").convert("RGBA")
    data["lying"] = cap_cell(lying.crop(lying.getbbox()))
    data["low"] = [c.getbbox()[3] - CELL / 2 for c in caps]
    sheet = Image.new("RGBA", (CELL * 12, CELL * ((len(caps) + 11) // 12)))
    for n, c in enumerate(caps):
        sheet.paste(c, (n % 12 * CELL, n // 12 * CELL))
    out = ROOT / "assets" / "ship"
    sheet.save(out / "officer-cap.png")
    (out / "officer-cap.json").write_text(json.dumps(data), encoding="utf-8")
    print("wrote", DST, "and", len(caps), "caps;", {k: sorted(v) for k, v in data.items() if k in FLYING})


if __name__ == "__main__":
    main()
