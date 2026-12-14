"""The cafe's two diners at its own tables, on green: the Seven Seas' sitters (the approved size) in the new chairs, for PixelLab to make into others.
rough.png, 208 x 80: the floor on row 72, the tables' middles at x 44 and 164 (in the game 8256 and 8381, 125 px apart: here 120)."""
import json
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CUT = ROOT / "assets/source/ship/cafe-stalls/cut"
FLOOR, MAN, LADY = 72, 44, 164
people = json.load(open(ROOT / "assets/sprites/people.json", encoding="utf8"))


def sitter(who):
    f = people["people"][who]["stand"]
    r, c = divmod(f, people["cols"])
    sh = Image.open(ROOT / "assets/sprites" / people["sheets"][r // people["rows"]]).convert("RGBA")
    r %= people["rows"]
    return sh.crop((c * 80, r * 80, c * 80 + 80, r * 80 + 80))


def put(im, what, x):
    im.alpha_composite(what, (x - what.width // 2, FLOOR - what.height))


def scene(people_too=True):
    im = Image.new("RGBA", (208, 80), (0, 177, 64, 255))
    chair, table = Image.open(CUT / "chair.png"), Image.open(CUT / "table.png")
    for x in (MAN, LADY):
        put(im, chair, x - 26)
        put(im, chair.transpose(Image.FLIP_LEFT_RIGHT), x + 26)
    if people_too:
        put(im, sitter("seas_burgundy"), MAN - 18)
        put(im, sitter("seas_green").transpose(Image.FLIP_LEFT_RIGHT), LADY + 18)
    for x in (MAN, LADY):
        put(im, table, x)
    return im


if __name__ == "__main__":
    scene().convert("RGB").save(HERE / "rough.png")
    scene(False).convert("RGB").save(HERE / "bare.png")
