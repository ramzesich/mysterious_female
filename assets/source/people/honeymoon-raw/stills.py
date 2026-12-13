"""The inputs of the scene's key poses, each from the game's own frame at 1x on a 96 x 80 canvas, feet on row 76:
in-bride.png, in-groom.png (facing west, as they stand), in-her.png (facing east, from her built sheet)."""
import json
from pathlib import Path
from PIL import Image
from base import HERE, ROOT, facing_west


def on_canvas(im, mid=48):
    bb = im.getbbox()
    c, out = im.crop(bb), Image.new("RGBA", (96, 80))
    out.alpha_composite(c, (mid - c.width // 2, 77 - c.height))
    return out


if __name__ == "__main__":
    on_canvas(facing_west("bride")).save(HERE / "in-bride.png")
    on_canvas(facing_west("groom")).save(HERE / "in-groom.png")
    M = json.loads((ROOT / "assets/sprites/her.json").read_text(encoding="utf8"))
    sheet = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
    i, cols = M["anims"]["stand"], sheet.width // 84
    i = i[0] if isinstance(i, list) else i
    on_canvas(sheet.crop((i % cols * 84, i // cols * 84, i % cols * 84 + 84, i // cols * 84 + 84))).save(HERE / "in-her.png")
