"""The chute box made narrower (the user, 2026-12-09: "the drop box narrower"): its left edge moved from x 76 to 88 in
tries/wide-1.png, the glass behind where it stood copied from the 12 columns left of it (the back floor's line runs on),
its left edge's own columns laid at the new place; the prize door (door.png) under it; its light bottom band (rows 69-70) run
across its whole bottom, wall to wall (the user, 2026-12-09: "widen this hole ... to cover the bottom of the drop box"). -> cabinet.png"""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
im = Image.open(HERE / "tries" / "wide-1.png").convert("RGBA")
OLD, NEW, TOP, BOT = 76, 88, 55, 71            # the box's left edge, where it goes, its rows
edge = im.crop((OLD, TOP, OLD + 4, BOT + 1))
glass = im.crop((OLD - (NEW - OLD), TOP, OLD, BOT + 1))
im.paste(glass, (OLD, TOP))
im.paste(edge, (NEW, TOP))
door = Image.open(HERE / "door.png").convert("RGBA")
im.alpha_composite(door, (84, 87))
BAND = (214, 204, 236, 255)
for y in (69, 70):
    for x in range(90, 108):
        if im.getpixel((x, y))[:3] != (200, 190, 229):
            im.putpixel((x, y), BAND)
im.save(HERE / "cabinet.png")
im.crop((60, 48, 116, 76)).resize((56 * 12, 28 * 12), Image.NEAREST).save(Path("C:/Users/ramze/AppData/Local/Temp/collect/chute2-x12.png"))
