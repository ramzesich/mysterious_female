"""Her two pictures for the ice cream machine's refill (the user, 2026-12-17: "Maybe, the can has to go inside the machine"), 64 x 96, her middle column 24, her soles on row 90, no can in
them (the game draws its own over her hands): `set_a` her standing with a load (`carry-stand`), `in_b` a rough of her with both arms raised before her, for edit_image_pro_flash."""
import json
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent; R = H.parents[3]; T = H / "tries"
h = json.load(open(R / "assets/sprites/her.json", encoding="utf8"))["anims"]; s = Image.open(R / "assets/sprites/her.png").convert("RGBA"); n = s.width // 84
def fr(k, i=0): f = h[k][i]; return s.crop((f % n * 84, f // n * 84, f % n * 84 + 84, f // n * 84 + 84))
def place(g): o = Image.new("RGBA", (64, 96)); o.alpha_composite(g.crop((18, 0, 82, 84)), (0, 7)); return o
a = place(fr("carry-stand")); a.save(T / "set_a.png")
b = place(fr("stand")); p = b.load(); INK, SK = (46, 34, 47, 255), (255, 205, 172, 255); d = ImageDraw.Draw(b)
for (x0, y0), (x1, y1), (x2, y2) in (((27, 55), (35, 49), (40, 36)), ((24, 56), (32, 51), (37, 38))):
    d.line((x0, y0, x1, y1, x2, y2), fill=INK, width=6); d.line((x0, y0, x1, y1, x2, y2), fill=SK, width=4); d.rectangle((x2 - 2, y2 - 3, x2 + 2, y2 + 2), fill=SK, outline=INK)
b.save(T / "in_b.png")
o = Image.new("RGB", (64 * 16 + 10, 96 * 8), (150, 190, 215))
for k, i in enumerate((a, b)): g = i.resize((512, 768), 0); o.paste(g, (k * 522, 0), g)
o.save(T / "look.png")
