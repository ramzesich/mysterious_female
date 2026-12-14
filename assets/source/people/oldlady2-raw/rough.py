"""The old lady (11S) reading on the ship's lounger, as a rough from her own standing picture: her body leant on the backrest, her legs along the
slats, a blue book in her hands. 96 x 72, the lounger's feet on the bottom row. The redraw starts from it (tries/jobs.txt)."""
import json
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent
R = H.parents[3]
W, HT, LX = 96, 72, 7
d = json.load(open(R / "assets/ship/ship.json", encoding="utf8"))["frames"]["sunlounger-long"]["frame"]
bed = Image.open(R / "assets/ship/ship.png").convert("RGBA").crop((d["x"], d["y"], d["x"] + d["w"], d["y"] + d["h"]))
she = Image.open(H / "tries/B-east.png").convert("RGBA")
she = she.crop(she.getbbox())                      # 24 x 60, facing right


def turned(part, pivot, deg, at):
    """`part` (a picture of her own size) turned `deg` counter-clockwise about `pivot`, the pivot set at `at` on the canvas."""
    big = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
    big.alpha_composite(part, (100 - pivot[0], 100 - pivot[1]))
    big = big.resize((800, 800), Image.NEAREST).rotate(deg, resample=Image.NEAREST, center=(400, 400)).resize((200, 200), Image.NEAREST)
    out = Image.new("RGBA", (W, HT), (0, 0, 0, 0))
    out.alpha_composite(big.crop((100 - at[0], 100 - at[1], 100 - at[0] + W, 100 - at[1] + HT)))
    return out


def rows(y0, y1):
    p = Image.new("RGBA", she.size, (0, 0, 0, 0))
    p.paste(she.crop((0, y0, she.width, y1)), (0, y0))
    return p


def compose():
    im = Image.new("RGBA", (W, HT), (0, 0, 0, 0))
    im.alpha_composite(bed, (LX, HT - bed.height))
    seat = HT - bed.height + 17                    # the slats' top
    hip = (LX + 33, seat - 5)
    im.alpha_composite(turned(rows(34, 60), (12, 34), 90, hip))
    im.alpha_composite(turned(rows(17, 40), (12, 36), 48, hip))
    im.alpha_composite(turned(rows(0, 19), (12, 19), 26, (hip[0] - 13, hip[1] - 13)))
    g = ImageDraw.Draw(im)
    sx, sy = hip[0] - 8, hip[1] - 9                # her arm, from the shoulder to the book over her lap
    for w, c in ((6, (20, 12, 20, 255)), (4, (238, 170, 125, 255))):
        g.line([(sx, sy), (sx + 8, sy + 5), (sx + 17, sy - 2)], fill=c, width=w, joint="curve")
    bx, by = sx + 16, sy - 13
    g.polygon([(bx, by + 1), (bx + 7, by - 1), (bx + 9, by + 12), (bx + 2, by + 14)], fill=(60, 90, 150, 255), outline=(20, 12, 20, 255))
    g.line([(bx + 1, by + 2), (bx + 3, by + 13)], fill=(240, 235, 220, 255))
    return im


if __name__ == "__main__":
    im = compose()
    im.save(H / "rough-read.png")
    s = Image.new("RGBA", (W * 8, HT * 8), (120, 170, 205, 255))
    s.alpha_composite(im.resize(s.size, Image.NEAREST))
    s.save(H / "tries/rough-read-8x.png")
