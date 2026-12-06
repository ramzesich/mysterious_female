"""Row 93's lamp made better at its own size (the user: "the lamp has to look better (having the same dimensions)"):
of two redraws of it on its ceiling and wall (`edit_image_pro_flash` of edit-src.png, seeds 1 and 2) and a fresh one
(20 x 16), edit 2 kept its 17 px width; it came 11 rows tall where the lamp is 13, so two rows of its plain housing (its
row 12, brushed steel streaks running straight down) are repeated. Cut by its shape (what differs from the wall); placed
where the lamp was (x 42..58, rows 8..20 of the still's frame) into ../ladder/lamp-better.png."""
from PIL import Image

e = Image.open("edit2.png").convert("RGBA")
wall = e.getpixel((1, 30))[:3]
rows = list(range(8, 13)) + [12, 12] + list(range(13, 19))
out = Image.new("RGBA", (17, len(rows)), (0, 0, 0, 0))
for j, y in enumerate(rows):
    for i, x in enumerate(range(7, 24)):
        c = e.getpixel((x, y))
        if max(abs(a - b) for a, b in zip(c[:3], wall)) > 12:
            out.putpixel((i, j), (c[0], c[1], c[2], 255))
full = Image.new("RGBA", (88, 136), (0, 0, 0, 0))
full.alpha_composite(out, (42, 8))
full.save("../ladder/lamp-better.png")
print(out.size, full.getbbox())
