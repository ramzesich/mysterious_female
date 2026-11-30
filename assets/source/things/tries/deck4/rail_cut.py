"""43's garment rail (approved in the preview, 2026-11-30) cut in two by its shape, for the game to sway the clothes as she
wades through while the rail stands (`GarmentRail` in src/world/movers.js): `garment-rail.png` the posts, the bar and the
wheels (columns 3 to 9 and 53 to 60, rows 7 to 10 across), `garment-rail-clothes.png` the uniforms in their covers and
their hangers (columns 8 to 54, rows 11 to 49), both on the try's 64 x 80 canvas, cut to its box (3, 7)-(60, 66)."""
from pathlib import Path
from PIL import Image
H = Path(__file__).parent
im = Image.open(H / "garment-rail.png").convert("RGBA")
box = (3, 7, 61, 67)
rail, clothes = Image.new("RGBA", im.size), Image.new("RGBA", im.size)
px, rp, cp = im.load(), rail.load(), clothes.load()
for y in range(im.height):
    for x in range(im.width):
        if not px[x, y][3]:
            continue
        if 11 <= y <= 49 and 8 <= x <= 54:
            cp[x, y] = px[x, y]
        else:
            rp[x, y] = px[x, y]
rail.crop(box).save(H.parent.parent / "garment-rail.png")
clothes.crop(box).save(H.parent.parent / "garment-rail-clothes.png")
print(rail.crop(box).size)
