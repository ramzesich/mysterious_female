"""Row 86: the sets for lying down and getting up made again on his cabin's own approved picture (the green set turned
his plaid grey and left green rims): the cabin's x 0 to 160, rows 40 to 136 (its floor on row 88, as the green set's),
with the clock on the nightstand; him at the bed's foot (`start`), lying (`lying-3` cut off its green, the near-greens of
its rim too), standing to go (`up-end`). Cut out again by what differs from `room.png`.
    python roomset.py  ->  room.png, r-start.png, r-lying.png, r-up-end.png"""
from pathlib import Path
from PIL import Image
import set as S

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
cab = Image.open(ROOT / "assets/source/ship/redeco/sleeper6/sleeper6-s5m.png").convert("RGBA")
clock = (lambda c: c.crop(c.getbbox()))(Image.open(ROOT / "assets/source/things/tries/alarm-clock/f16.png").convert("RGBA"))
cab.alpha_composite(clock, (15 - clock.width // 2, 128 - 30 - clock.height))
room = cab.crop((0, 40, 160, 136))


def clean(im):
    im = im.convert("RGBA"); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a < 128 or (g > 120 and g > r + 40 and g > b + 40) or (r > 140 and b > 140 and g < 140):
                px[x, y] = (0, 0, 0, 0)
    return im


if __name__ == "__main__":
    room.save(HERE / "room.png")
    a = room.copy(); a.alpha_composite(S.him()); a.save(HERE / "r-start.png")
    b = room.copy(); b.alpha_composite(clean(Image.open(HERE / "lying-3.png"))); b.save(HERE / "r-lying.png")
    c = room.copy()
    w = Image.open(S.RAW / "walk-1" / "0.png").convert("RGBA")
    c.alpha_composite(w, (S.AT - 51, S.FLOOR - 84)); c.save(HERE / "r-up-end.png")
    out = Image.new("RGBA", (160 * 3 * 3 + 8, 96 * 3))
    for k, im in enumerate((a, b, c)):
        out.paste(im.resize((480, 288), Image.NEAREST), (k * 484, 0))
    out.save(HERE / "roomset-zoom.png")
