"""Row H, DE's rough (2026-12-06; the user: DC, her head at the forward end; DE, half sitting, back propped in the
forward end's curve, knees up, the book against them): the place with the hammock as approved (h_cy.py), her own reading
frame from the cabin bed (`assets/source/her/reading/bed/16.png`, she sitting up with a book) turned to face aft, her seat
in the canvas's lowest point, the walkway's railing over her as over the hammock. A crop of 160 x 96 round the hammock for
the redraw. Into assets/source/things/hammock/de/rough.png (1x) and docs/part-11-round-3/deck7/h-de-rough.png (4x).

    python docs/part-11-round-3/deck7/h_de_rough.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image, ImageOps  # noqa: E402

import h_cy as C  # noqa: E402
import h_tries as H  # noqa: E402
from playtest import D7  # noqa: E402

OUT = ROOT / "assets" / "source" / "things" / "hammock" / "de"
CROP = (50, 50, 210, 146)          # in the shot (x 4778..4938, y D7-90..D7+6)


def main():
    bare, mag, her = H.shots()
    hm = Image.open(C.PIC).convert("RGBA")
    px = C.EDGE - C.INSIDE - C.RINGS[0][0]
    py = (D7 - H.LOW) - hm.getchannel("A").getbbox()[3] - H.TOP
    # she: the bed's frame, turned, her seat (her lowest skirt row's back end) on the sag's lowest point
    f = ImageOps.mirror(Image.open(ROOT / "assets/source/her/reading/bed/16.png").convert("RGBA"))
    fb = f.getchannel("A").getbbox()
    f = f.crop(fb)
    seat_x, seat_y = px + 70, (D7 - H.LOW - 3) - H.TOP          # the canvas's lowest point, a few px into it
    t = bare.copy()
    lay = Image.new("RGBA", t.size, (0, 0, 0, 0))
    lay.alpha_composite(hm, (px, py))
    lay.alpha_composite(f, (seat_x - 12, seat_y - f.height))
    # strap
    from PIL import ImageDraw
    d = ImageDraw.Draw(lay)
    ax, ry = C.RINGS[1][0] + px, C.RINGS[1][1] + py
    t.alpha_composite(lay)
    ImageDraw.Draw(t).rectangle([ax, H.HANG - H.TOP, ax + 1, ry], fill=(74, 84, 98, 255))
    mp = mag.load()
    front = Image.new("L", t.size, 0)
    for y in range(t.height):
        for x in range(t.width):
            if mp[x, y] != (255, 0, 255) or x < C.EDGE:
                front.putpixel((x, y), 255)
    t.paste(bare, (0, 0), front)
    OUT.mkdir(parents=True, exist_ok=True)
    r = t.crop(CROP).convert("RGB")
    r.save(OUT / "rough.png")
    r.resize((r.width * 4, r.height * 4), Image.NEAREST).save(Path(__file__).resolve().parent / "h-de-rough.png")
    print(r.size, "her box", fb)


if __name__ == "__main__":
    main()
