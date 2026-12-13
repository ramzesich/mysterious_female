"""The two honeymooners as the game has them (the people's sheet, 1x), facing the camera's side (west), side by side on a
96 x 80 canvas, their feet on its row 76: what the poses for the picture are edits of (base.png)."""
import json
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
D = json.loads((ROOT / "assets/sprites/people.json").read_text(encoding="utf8"))
C, COLS, ROWS = D["cell"], D["cols"], D["rows"]


def cell(i):
    part, j = divmod(i, COLS * ROWS)
    sheet = Image.open(ROOT / "assets/sprites" / f"people-{part}.png").convert("RGBA")
    return sheet.crop((j % COLS * C, j // COLS * C, j % COLS * C + C, j // COLS * C + C))


def facing_west(who, i=None):
    im = cell(D["people"][who]["stand"] if i is None else i)
    return im.transpose(Image.FLIP_LEFT_RIGHT)


if __name__ == "__main__":
    out = Image.new("RGBA", (96, 80))
    for who, mid in (("groom", 58), ("bride", 38)):
        im = facing_west(who)
        out.alpha_composite(im.crop(im.getbbox()), (mid - im.getbbox()[2] // 2 + im.getbbox()[0] // 2, 77 - (im.getbbox()[3] - im.getbbox()[1])))
        print(who, im.getbbox())
    out.save(HERE / "base.png")
    out.resize((768, 640), 0).save(HERE / "base-8x.png")
