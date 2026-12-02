"""Deck 6's dress rack in the gift shop (the user's D8, 2026-12-02: "add to it the same slowing-down logic as those two
racks on deck 4"; its wash kept as it was, 20%, their choice of three drawn in the game) cut in two by its shape, as deck
4's garment rail is (`rail_cut.py` in ../deck4/), for the game to sway the dresses as she wades through while the rack
stands (`GarmentRail` in src/world/movers.js, its `look`): `shop-rack.png` the bar, the posts, the base and the wheels,
`shop-rack-clothes.png` the dresses and their hangers inside the frame (columns 5 to 52, rows 4 to 39, the frame's two
inner corners at row 4 left with it), both on the picture's 58 x 48 canvas. `shop-rack-w20.png` is the map's piece as it
stood (`dress-rack-w20` of the ship's atlas: tools/build_ship_art.py's `dress-rack`, washed 20% toward deck 6's wall)."""
from pathlib import Path
from PIL import Image
H = Path(__file__).parent
im = Image.open(H / "shop-rack-w20.png").convert("RGBA")
rail, clothes = Image.new("RGBA", im.size), Image.new("RGBA", im.size)
px, rp, cp = im.load(), rail.load(), clothes.load()
for y in range(im.height):
    for x in range(im.width):
        if not px[x, y][3]:
            continue
        if 4 <= y <= 39 and 5 <= x <= 52 and (x, y) not in ((5, 4), (52, 4)):
            cp[x, y] = px[x, y]
        else:
            rp[x, y] = px[x, y]
rail.save(H.parent.parent / "shop-rack.png")
clothes.save(H.parent.parent / "shop-rack-clothes.png")
print("rail", rail.getbbox(), "clothes", clothes.getbbox())
