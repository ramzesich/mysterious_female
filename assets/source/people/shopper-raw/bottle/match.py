"""The shopper's front with the bottle matched to her profile (row 23, 2026-12-06; the user's EQ: side F with front F
mirrored): front F mirrored (`front-f-mirror.png`) cut by three shirt rows (19, 22, 25: the rows most like the one under
them) to her profile's 59 px, and its hair's browns set to her profile's red browns by lightness, in the head's rows only
(the bottle's gold cap shares a hair colour). Into `front.png`. Her profile is **the user's own Paint edit of side F,
`side-by-hand.png` (magenta #FF00FF empty; never written by a tool)**, read into `side.png`.

    python assets/source/people/shopper-raw/bottle/match.py"""
from pathlib import Path

from PIL import Image

D = Path(__file__).resolve().parent
CUT = {19, 22, 25}
HEAD = 20                       # the rows over it are the head's (after the cut)
HAIR = {                        # front's hair browns -> the profile's, by lightness
    (0x33, 0x13, 0x0e): (0x4b, 0x1d, 0x28), (0x4f, 0x24, 0x1c): (0x54, 0x1e, 0x2c),
    (0x64, 0x2f, 0x22): (0x66, 0x1c, 0x30), (0x7d, 0x3e, 0x2a): (0x7d, 0x21, 0x32),
    (0x97, 0x4e, 0x32): (0x9a, 0x35, 0x31), (0xad, 0x5c, 0x35): (0xaf, 0x40, 0x2e),
    (0xc1, 0x6b, 0x38): (0xc0, 0x4f, 0x3c), (0xd6, 0x86, 0x46): (0xd2, 0x79, 0x38),
    (0xef, 0xa9, 0x50): (0xf7, 0xc2, 0x6a), (0xfa, 0xc0, 0x6e): (0xf7, 0xc2, 0x6a),
}


def main():
    im = Image.open(D / "front-f-mirror.png").convert("RGBA")
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    y2 = im.height - 1
    for y in range(im.height - 1, -1, -1):
        if y in CUT:
            continue
        out.paste(im.crop((0, y, im.width, y + 1)), (0, y2))
        y2 -= 1
    px = out.load()
    for y in range(HEAD):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a and (r, g, b) in HAIR:
                px[x, y] = HAIR[(r, g, b)] + (a,)
    out.save(D / "front.png")
    hand = Image.open(D / "side-by-hand.png").convert("RGBA")
    hand.putdata([(0, 0, 0, 0) if p[:3] == (255, 0, 255) else p for p in hand.get_flattened_data()])
    hand.save(D / "side.png")
    print(out.getbbox())


if __name__ == "__main__":
    main()
