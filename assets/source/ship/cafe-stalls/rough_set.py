"""The cafe's chair and table in strict side view, drawn flat at the game's size (the user, 2026-12-14: "the chairs and the tables have to be in
profile"; after the photo of the room inside: blue cloth, an oak rail along the back's top, oak legs, a pale seat; an oak top on a dark column with
a round red base). The seat's top 15 px up, as La Cucina's chair's (the diners' own height). gen/set-rough.png, 96 x 48."""
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
INK, OAK, OAK_L, OAK_D = (62, 53, 70), (200, 144, 92), (226, 178, 124), (152, 100, 62)
BLUE, BLUE_L, BLUE_D, PALE = (122, 172, 204), (156, 200, 224), (88, 132, 168), (212, 224, 224)
im = Image.new("RGB", (96, 48), (196, 120, 196))
d = ImageDraw.Draw(im)
F = 43                                       # the floor's row
x = 8
# The chair, facing right: its back a raked slab, its seat's pad, two legs.
for r in range(20):
    a = x + 1 + (r + 4) // 8
    d.line([a, F - 33 + r, a + 4, F - 33 + r], fill=BLUE)
    d.point((a, F - 33 + r), fill=INK)
    d.point((a + 4, F - 33 + r), fill=INK)
    d.point((a + 1, F - 33 + r), fill=BLUE_L)
d.rectangle([x, F - 35, x + 5, F - 32], fill=OAK, outline=INK)
d.rectangle([x + 3, F - 16, x + 21, F - 11], fill=PALE, outline=INK)
d.line([x + 4, F - 12, x + 20, F - 12], fill=BLUE_D)
d.rectangle([x + 3, F - 10, x + 20, F - 9], fill=OAK_D)
d.polygon([(x + 3, F - 10), (x + 6, F - 10), (x + 4, F - 1), (x + 1, F - 1)], fill=OAK, outline=INK)
d.polygon([(x + 17, F - 10), (x + 20, F - 10), (x + 20, F - 1), (x + 18, F - 1)], fill=OAK, outline=INK)
# The table: its top edge on, its column, its base.
t = 46
d.rectangle([t, F - 27, t + 39, F - 23], fill=OAK, outline=INK)
d.line([t + 1, F - 26, t + 38, F - 26], fill=OAK_L)
d.rectangle([t + 17, F - 22, t + 22, F - 4], fill=(84, 78, 96), outline=INK)
d.line([t + 18, F - 22, t + 18, F - 5], fill=(128, 124, 144))
d.polygon([(t + 12, F - 4), (t + 27, F - 4), (t + 30, F - 1), (t + 9, F - 1)], fill=(150, 48, 52), outline=INK)
im.save(HERE / "gen" / "set-rough.png")
