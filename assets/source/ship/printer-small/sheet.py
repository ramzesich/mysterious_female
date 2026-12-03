"""The small printer's tries on the cafe's bare desk (2026-12-03): each try cut to what it draws and stood on the desk's
top, the game's old printer on the floor beside for its size; 6x. Into sheet.png."""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
desk = Image.open(HERE.parent / "cafe-desk-bare" / "frame_0.png").convert("RGBA")
old = Image.open(HERE / "tries" / "style-printer-24.png").convert("RGBA")
WALL = (222, 228, 229, 255)
cells = []
for i in range(1, 7):
    t = Image.open(HERE / "tries" / f"try{i}.png").convert("RGBA")
    t = t.crop(t.getbbox())
    c = Image.new("RGBA", (48, 48), WALL)
    c.alpha_composite(desk, (0, 0))
    c.alpha_composite(t, (24 - t.width // 2, 20 - t.height))
    cells.append((f"{i}: {t.width}x{t.height}", c))
c = Image.new("RGBA", (48, 48), WALL)
c.alpha_composite(old, (12, 48 - old.height))
cells.append(("old 24x24", c))
Z = 6
out = Image.new("RGB", (len(cells) * (48 * Z + 8), 48 * Z + 16), (255, 255, 255))
d = ImageDraw.Draw(out)
for k, (label, c) in enumerate(cells):
    out.paste(c.resize((48 * Z, 48 * Z), Image.NEAREST), (k * (48 * Z + 8), 16))
    d.text((k * (48 * Z + 8) + 2, 2), label, fill=(0, 0, 0))
out.save(HERE / "sheet.png")
