"""The stylist and his client at the salon's forward mirror, facing forward (the user, 2026-12-15: the wrong colour; "Replace whatever she's reading now with a phone
which she scrolls endlessly"): the rough for PixelLab, 128 x 96 on green, the floor on row 88, her piece's middle at x 46, his at 87.5 (as approved on st-view.png),
in their own colours. pair.png"""
import json
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
GREEN = (0, 177, 64, 255)
P = json.load(open(ROOT / "assets/sprites/people.json", encoding="utf8"))


def cell(f):
    r, c = divmod(f, P["cols"]); sh = Image.open(ROOT / "assets/sprites" / P["sheets"][r // P["rows"]]).convert("RGBA"); r %= P["rows"]
    return sh.crop((c * 80, r * 80, c * 80 + 80, r * 80 + 80))


def lady():
    im = Image.open(ROOT / "assets/source/ship/salon-client-2/frame_0.png").convert("RGBA")
    im = im.crop(im.getbbox()); px = im.load()
    # (the chair's slits, where the table's dark seams show through it: filled)
    for x in range(im.width):
        if 1 <= x < 27 and not px[x, 34][3]:
            px[x, 34] = (49, 36, 44, 255)
    for y in range(23, 54):
        if not px[19, y][3] and px[18, y][3] and px[20, y][3]:
            px[19, y] = (49, 36, 44, 255)
    return im.transpose(Image.FLIP_LEFT_RIGHT)


def man():
    return cell(P["people"]["stylist"]["stand"]).transpose(Image.FLIP_LEFT_RIGHT)


if __name__ == "__main__":
    im = Image.new("RGBA", (128, 96), GREEN); l, m = lady(), man()
    im.alpha_composite(l, (46 - l.width // 2, 88 - l.height)); im.alpha_composite(m, (88 - 40, 88 - 79))
    im.convert("RGB").save(HERE / "pair.png"); im.resize((1280, 960), 0).convert("RGB").save(HERE / "now.png"); print(l.size, m.getbbox())
