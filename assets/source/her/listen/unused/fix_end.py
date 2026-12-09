"""end-1.png (the edit, job 1641f7f2) put on her stand's own colours -> end-1-fixed.png: every pixel to the nearest colour
of stand-84.png; the skirt (its rows, inside its outline) back to her navy, where the edit had made it near-black."""
from PIL import Image
st = Image.open("stand-84.png").convert("RGBA"); im = Image.open("end-1.png").convert("RGBA")
pal = sorted({p[:3] for p in st.get_flattened_data() if p[3] > 0})
def near(c): return min(pal, key=lambda q: sum((a - b) ** 2 for a, b in zip(c, q)))
out = Image.new("RGBA", im.size)
W, H = im.size
A = lambda x, y: 0 <= x < W and 0 <= y < H and im.getpixel((x, y))[3] > 128
for y in range(H):
    for x in range(W):
        r, g, b, a = im.getpixel((x, y))
        if a <= 128: continue
        c = near((r, g, b))
        inside = all(A(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if 51 <= y <= 72 and inside and sum(c) < 200 and x >= 33: c = (0x32, 0x33, 0x53)
        out.putpixel((x, y), c + (255,))
out.save("end-1-fixed.png")
