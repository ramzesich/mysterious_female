"""The Great Outdoors' reader (deck 11, the table at 237 m; plan-the-rest row 71, 2026-12-15) in the terrace's own patio chair on green: her husband's
approved sit at the same kind of table, for PixelLab to make into her.
rough.png, 112 x 80: the floor on row 72, the table's middle at x 72, the chair's at 52 (as `around()` sets them in tools/build_ship_map.py)."""
import json
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FLOOR, TABLE, CHAIR = 72, 72, 52
people = json.load(open(ROOT / "assets/sprites/people.json", encoding="utf8"))


def cell(f):
    r, c = divmod(f, people["cols"])
    sh = Image.open(ROOT / "assets/sprites" / people["sheets"][r // people["rows"]]).convert("RGBA")
    r %= people["rows"]
    return sh.crop((c * 80, r * 80, c * 80 + 80, r * 80 + 80))


def piece(n):
    im = Image.open(ROOT / f"assets/source/ship/{n}/frame_0.png").convert("RGBA")
    return im.crop(im.getbbox())   # (trimmed, as the atlas has them)


def trousers(im):
    """His checked pyjamas plain white, or the checks stay at her thigh under the chair's arm."""
    px = im.load()
    for y in range(44, 80):
        for x in range(80):
            r, g, b, a = px[x, y]
            if a and b >= r - 4 and max(r, g, b) > 55:
                px[x, y] = (236, 230, 220, 255) if r + g + b > 300 else (203, 196, 190, 255)
    return im


def put(im, what, x):
    im.alpha_composite(what, (x - what.width // 2, FLOOR - what.height))


def scene(him=True, table=True, w=112, arm=False):
    im = Image.new("RGBA", (w, 80), (0, 177, 64, 255))
    h = people["people"]["husband"]
    if him:
        put(im, trousers(cell(h["anims"]["far"][0])), CHAIR + 7)
    put(im, piece("patio-chair"), CHAIR)
    if table:
        put(im, piece("patio-table"), TABLE)
    if him:
        put(im, trousers(cell(h["anims"]["idle"][0])), CHAIR + 7)
        put(im, piece("patio-chair-arm"), CHAIR + 3)
    elif arm:
        put(im, piece("patio-chair-arm"), CHAIR + 3)
    return im


if __name__ == "__main__":
    scene().convert("RGB").save(HERE / "rough.png")
    scene(False).convert("RGB").save(HERE / "bare.png")
    scene(False, arm=True).convert("RGB").save(HERE / "bare-arm.png")
