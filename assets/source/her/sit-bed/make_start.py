"""Her sit on cabin 8206's bed's edge at the ending (the user, 2026-12-05): the start picture, the game's own room
picture (assets/ship/cabin-8206.png) cut to 128 x 128 (its columns 112 to 239, rows 16 to 143) with her standing frame
(her sheet's frame 0, mirrored: facing left) where the scene has her (x 2704, feet on the mattress, y 960: the room's
column 206, row 96, her cell's top-left at the room's (164, 13)); and a green copy of the room (its lightness kept,
so the bed's shapes stay), for cutting her out by colour."""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
ROOT = HERE.parents[3]
CROP = (112, 16, 240, 144)
CELL_AT = (164, 13)


def her_frame():
    sheet = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
    return sheet.crop((0, 0, 84, 84)).transpose(Image.FLIP_LEFT_RIGHT)


def green(img):
    out = img.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            l = (r * 299 + g * 587 + b * 114) // 1000
            px[x, y] = (l * 30 // 255, 60 + l * 195 // 255, l * 30 // 255, 255)
    return out


if __name__ == "__main__":
    room = Image.open(ROOT / "assets/ship/cabin-8206.png").convert("RGBA")
    set_real = room.crop(CROP)
    set_green = green(set_real)
    her = her_frame()
    for name, s in (("set", set_real), ("set-green", set_green)):
        s.save(HERE / f"{name}.png")
        pic = Image.new("RGBA", (128, 128 + 84))
        pic.alpha_composite(s, (0, 84))
        pic.alpha_composite(her, (CELL_AT[0] - CROP[0], CELL_AT[1] - CROP[1] + 84))
        pic.crop((0, 84, 128, 212)).save(HERE / f"start{'-green' if 'green' in name else ''}.png")
    print("ok")
