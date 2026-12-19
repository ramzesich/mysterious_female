"""The engineer's pictures for his clips with her coffee, his book and his point at the ladder (the user, 2026-12-19: "The coffee handoff animation should be done properly"): the game's own frames on one green, 96 x 84, his middle at column 44, the floor row 82,
she 32 px before him with the cup on its saucer as she carries it: set-coffee.png; he alone: set-him.png."""
import json
from pathlib import Path
from PIL import Image, ImageOps
H = Path(__file__).resolve().parent; R = H.parents[3]; G = (0, 200, 60); MID, FOOT, STAND = 44, 82, 32
def cellof(sheet, cols, cell, f):
    return sheet.crop((f % cols * cell, f // cols * cell, f % cols * cell + cell, f // cols * cell + cell))
def him(f=0):
    return Image.open(H.parent / f"engineer/idle/{f}.png").convert("RGBA")
if __name__ == "__main__":
    q = json.loads((R / "assets/sprites/her.json").read_text()); her = ImageOps.mirror(cellof(Image.open(R / "assets/sprites/her.png").convert("RGBA"), q["cols"], q["cell"], q["anims"]["carry-stand"][0]))
    t = json.loads((R / "assets/sprites/things.json").read_text())["frames"]; t = (t if isinstance(t, dict) else {x["filename"]: x for x in t})["coffee-saucer"]["frame"]
    cup = ImageOps.mirror(Image.open(R / "assets/sprites/things.png").convert("RGBA").crop((t["x"], t["y"], t["x"] + t["w"], t["y"] + t["h"])))
    o = Image.new("RGBA", (96, 84), (*G, 255)); h = him(); b = h.getbbox(); o.alpha_composite(h, (MID - 32, FOOT - b[3])); o.convert("RGB").save(H / "set-him.png")
    p = Image.new("RGBA", (140, 84), (0, 0, 0, 0)); p.alpha_composite(her, (MID + STAND - 42, FOOT - 84 + 1)); p.alpha_composite(cup, (MID + STAND - 22, FOOT - 31 - 9)); o.alpha_composite(p.crop((0, 0, 96, 84))); o.convert("RGB").save(H / "set-coffee.png")
