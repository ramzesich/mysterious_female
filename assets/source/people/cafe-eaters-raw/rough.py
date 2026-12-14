"""The Garden Cafe's two eaters by Washie (deck 11, the tables at 164.2 and 166.8 m; the user's "Dessert and the dieter", 2026-12-14), at their own tables on green, back to
back: the first pair's big man and the Seven Seas' sitter in their chairs, for PixelLab to make into a boy and a man in gym clothes.
rough.png, 208 x 80: the floor on row 72, the tables' middles at x 40 and 165 (125 px apart, as in the game)."""
import json
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CUT = ROOT / "assets/source/ship/cafe-stalls/cut"
FLOOR, BOY, MAN = 72, 40, 165
people = json.load(open(ROOT / "assets/sprites/people.json", encoding="utf8"))
things = json.load(open(ROOT / "assets/ship/ship.json", encoding="utf8"))["frames"]
THINGS = Image.open(ROOT / "assets/ship/ship.png").convert("RGBA")


def sitter(who):
    f = people["people"][who]["stand"]
    r, c = divmod(f, people["cols"])
    sh = Image.open(ROOT / "assets/sprites" / people["sheets"][r // people["rows"]]).convert("RGBA")
    r %= people["rows"]
    return sh.crop((c * 80, r * 80, c * 80 + 80, r * 80 + 80))


def put(im, what, x, up=0):
    im.alpha_composite(what, (x - what.width // 2, FLOOR - up - what.height))


def scene(people_too=True, bowl=True):
    im = Image.new("RGBA", (208, 80), (0, 177, 64, 255))
    chair, table = Image.open(CUT / "chair.png"), Image.open(CUT / "table.png")
    for x in (BOY, MAN):
        put(im, chair, x - 26)
        put(im, chair.transpose(Image.FLIP_LEFT_RIGHT), x + 26)
    if people_too:
        boy = sitter("seas_green").transpose(Image.FLIP_LEFT_RIGHT)
        put(im, boy.resize((64, 64), Image.NEAREST), BOY + 19, 3)
        put(im, sitter("seas_burgundy"), MAN - 18)
    for x in (BOY, MAN):
        put(im, table, x)
    if bowl:
        f = things["fruit-bowl-green"]["frame"]
        put(im, THINGS.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"])), MAN + 2, table.height)
    return im


if __name__ == "__main__":
    scene().convert("RGB").save(HERE / "rough.png")
    scene(False).convert("RGB").save(HERE / "bare.png")
