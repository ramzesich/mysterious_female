"""Try 6 without its grey tray (the user, 2026-12-06: "Try 6, but why two trays? Let's remove the grey one"): the tray's
two rows under the saucer and its ends either side of the saucer's foot taken out, pixel for pixel; the saucer's own
navy outline closes it underneath. Writes t6-saucer.png."""
from PIL import Image

im = Image.open("t6-24-s4.png").convert("RGBA")
px = im.load()
GONE = [(4, 11), (18, 11), (19, 11), (4, 12), (5, 12), (17, 12), (18, 12), (19, 12)]
for x, y in GONE:
    px[x, y] = (0, 0, 0, 0)
for y in (13, 14):
    for x in range(im.width):
        px[x, y] = (0, 0, 0, 0)
im.save("t6-saucer.png")
print(im.getbbox())
