"""End pose 2 (the user's pick, 2026-12-09: "2, but clean the bags' colors"): the two bags on the floor set to clean
ramps by rule. The grey bag (x 38-43, rows 50-61): its noisy right half one mid grey, its dark left edge and its foot
kept. The red bag (x 45-49, rows 50-61): its muddy purples and the grey streak down it (x 47) made reds: the side away
from the light a dark red, the rest its own red, its lit top right kept; its handle's purple pixels red. Then (the user: "Also, fix her glasses") her glasses' lens, 3 x 3 at
(48-50, 25-27), set as her stand's (41-43, 11-13): a dark red pixel and muddled greys in it, a purple lens with its
dark edge, its white highlight and its teal glint there; its frame's outline kept (the user's choice of this lens over
three frames round a pale lens). And a speck past her chest's outline taken out."""
from PIL import Image

e = Image.open("end-2.png").convert("RGBA")
px = e.load()
hexc = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
key = lambda x, y: "%02x%02x%02x" % px[x, y][:3]
OUTLINE = {"060506", "050203", "000000"}

# The grey bag: the right half's noise (x 42-43, rows 50-57) one mid grey.
for y in range(50, 58):
    for x in (42, 43):
        if key(x, y) not in OUTLINE:
            px[x, y] = hexc("818a9e")
# The red bag.
for y in range(50, 62):
    for x in range(45, 50):
        k = key(x, y)
        if k in OUTLINE or k in ("ea7b5f", "db5f54"):
            continue
        if y == 61:
            px[x, y] = hexc("79223f" if x < 48 else "a1304a")
        elif x == 45:
            px[x, y] = hexc("79223f")
        elif x in (46, 47):
            px[x, y] = hexc("a1304a")
        else:
            px[x, y] = hexc("c0424e")
# Its handle.
for x, y in ((46, 45), (47, 45)):
    px[x, y] = hexc("a1304a")
px[46, 46] = hexc("79223f")
# Her glasses: the stand's lens pattern (110b20 493f6a eefafd / 2d2146 493f6a 493f6a / 000005 493f6a 597a88), the
# glint moved up a row (the lens's last corner is the face's outline here).
LENS = {(48, 25): "110b20", (49, 25): "493f6a", (50, 25): "eefafd",
        (48, 26): "2d2146", (49, 26): "493f6a", (50, 26): "597a88",
        (48, 27): "000005", (49, 27): "493f6a"}
for (x, y), h in LENS.items():
    px[x, y] = hexc(h)
# A dark speck standing out past her chest's outline (the user circled it, 2026-12-09).
px[42, 31] = (0, 0, 0, 0)
e.save("end-2-clean.png")
