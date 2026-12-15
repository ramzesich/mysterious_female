"""The spa's bamboo with its container flat (the user, 2026-12-15: "has a 3D container, which fits poorly" ... "I like the plant though"): every pixel of
the bamboo over the container kept, the container straight on by rule, as the furniture is: bamboo-now.png to tries/planter-pale.png, planter-sage.png"""
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
INK = (46, 34, 47, 255); TOP, X0, X1 = 45, 4, 35            # (the rim's outline row; the box's outline columns, the stalks between)
LOOKS = {"pale": ((238, 234, 224), (205, 200, 192), (199, 220, 208), (222, 236, 228), (160, 178, 178)),
         "sage": ((238, 234, 224), (205, 200, 192), (124, 168, 146), (146, 188, 166), (92, 132, 114))}
src = Image.open(HERE / "bamboo-now.png").convert("RGBA")
for name, (rim, rim2, body, light, dark) in LOOKS.items():
    im = src.copy(); im.paste((0, 0, 0, 0), (0, TOP, im.width, im.height)); px = im.load()
    for y in (43, 44):                                       # the old container's far rim, off; the stalks' own columns down to the new rim
        for x in range(im.width): px[x, y] = src.getpixel((x, 42)) if 8 <= x <= 32 else (0, 0, 0, 0)
    d = ImageDraw.Draw(im)
    d.rectangle((X0 + 1, TOP + 4, X1 - 1, 59), fill=body + (255,), outline=INK)
    d.line((X0 + 2, TOP + 5, X1 - 2, TOP + 5), fill=dark + (255,)); d.line((X0 + 2, TOP + 6, X0 + 2, 58), fill=light + (255,)); d.line((X1 - 2, TOP + 6, X1 - 2, 58), fill=dark + (255,))
    d.rectangle((X0 - 1, TOP, X1 + 1, TOP + 4), fill=rim + (255,), outline=INK); d.line((X0, TOP + 3, X1, TOP + 3), fill=rim2 + (255,))
    im.save(HERE / f"tries/planter-{name}.png")
