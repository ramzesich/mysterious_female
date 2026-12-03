"""The set her start up a lone post is made on (2026-12-03, the user: the grip socks the same everywhere, ↑ and Space
at a post): the game's own picture round the sun cover's forward post (226 m, `base-226.png`, her hidden), turned green
as the balconies' sets are, 128 x 128, the post in its middle, the floor 120 rows down. Her socks stand 11 px forward of
the post (the start) and the balconies' perch figure (`assets/source/balconies/sets/perch.png`) on the floor, centred
on the post (the end). The clip is drawn for her forward of the post; aft of it, mirrored.
  python assets/source/her/post-climb/sets.py"""
import json, sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "assets/source/balconies"))
from sets import green

CELL, W, FLOOR_ROW = 84, 128, 120


def main():
    base = Image.open(HERE / "base-226.png").convert("RGB")
    info = json.loads((HERE / "base-226.json").read_text())
    vx, vy = info["view"]
    px, fy = info["post"] - vx, info["floor"] - vy                 # the post and the floor in the picture
    x0, y0 = round(px) - W // 2, fy - FLOOR_ROW
    ground = green(base.crop((x0, y0, x0 + W, y0 + W))).convert("RGBA")
    meta = json.loads((ROOT / "assets/sprites/her.json").read_text(encoding="utf8"))
    sheet = Image.open(ROOT / "assets/sprites/her-socks.png").convert("RGBA")
    n, cols = meta["anims"]["stand"][0], meta["cols"]
    stand = sheet.crop(((n % cols) * CELL, (n // cols) * CELL, (n % cols + 1) * CELL, (n // cols + 1) * CELL))
    start = ground.copy()
    start.alpha_composite(stand, (W // 2 - 11 - CELL // 2, FLOOR_ROW - CELL + 1))
    perch = Image.open(ROOT / "assets/source/balconies/sets/perch.png").convert("RGBA")
    end = ground.copy()
    end.alpha_composite(perch, (W // 2 - 11, FLOOR_ROW - perch.height + 1))
    (HERE / "sets").mkdir(exist_ok=True)
    ground.convert("RGB").save(HERE / "sets/ground.png")
    start.convert("RGB").save(HERE / "sets/start.png")
    end.convert("RGB").save(HERE / "sets/end.png")
    print("wrote the sets; post at column", W // 2, "floor row", FLOOR_ROW)


if __name__ == "__main__":
    main()
