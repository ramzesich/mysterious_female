"""Row 86: the set for his lying down on his bed (and getting up): his cabin's bed (`sleeper6`: its headboard x 30 to 36,
its base and bare mattress x 37 to 96, the mattress's top 26 px over the floor) as one flat magenta shape at its place on
green, 160 x 96, the floor on row 88 (the cabin's x kept: the canvas's x is the room's); him by its foot facing it (his
walk home's first frame, mirrored), his body's middle at x 112. Cut out again by `cut.py`.
    python set.py  ->  set.png, set-zoom.png (and him alone: start.png)"""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
RAW = HERE.parent / "raw"
W, H, FLOOR = 160, 96, 88
GREEN, BED = (0, 255, 0, 255), (255, 0, 255, 255)
BODY = 46          # (his body's middle in his 96 px canvas, mirrored: 96 - 50)
AT = 112


def bed(d):
    d.rectangle((30, FLOOR - 50, 36, FLOOR - 1), fill=BED)
    d.rectangle((37, FLOOR - 26, 96, FLOOR - 1), fill=BED)


def him():
    f = Image.open(RAW / "home-1" / "0.png").convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT)
    out = Image.new("RGBA", (W, H))
    out.alpha_composite(f, (AT - BODY, FLOOR - 84))
    return out


if __name__ == "__main__":
    im = Image.new("RGBA", (W, H), GREEN)
    bed(ImageDraw.Draw(im))
    im.alpha_composite(him())
    im.save(HERE / "set.png")
    him().save(HERE / "start.png")
    im.resize((W * 4, H * 4), Image.NEAREST).save(HERE / "set-zoom.png")
