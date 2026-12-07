"""The glasses' smash (row 32): try A's frames 2 to 6 (its last two lay the shards out as a dashed line: the sixth is the
rest, its two drops still in the air taken out), the drink set to the glass's own red (red/0..4.png) or
green (green/0..4.png, the same clip), the shards' black outlines taken off (they read as pebbles), the shards pale
glass.

    python assets/source/people/magnums-raw/smash/cut.py"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
DRINK = {"red": ((204, 33, 60), (179, 20, 50)), "green": ((129, 193, 104), (98, 160, 80))}


def main():
    for name, (main_, dark) in DRINK.items():
        out = HERE / name
        out.mkdir(exist_ok=True)
        for k in range(5):
            im = Image.open(HERE / f"try-a/{k + 2}.png").convert("RGBA")
            px = im.load()
            for y in range(im.height):
                for x in range(im.width):
                    r, g, b, a = px[x, y]
                    if a < 128:
                        px[x, y] = (0, 0, 0, 0)
                    elif r > 110 and r > g + 60 and k == 4 and y < 30:
                        px[x, y] = (0, 0, 0, 0)
                    elif r > 110 and r > g + 60:
                        px[x, y] = (main_ if r > 190 else dark) + (255,)
                    elif r + g + b < 150:
                        px[x, y] = (0, 0, 0, 0)
                    else:
                        px[x, y] = ((236, 242, 245) if r + g + b > 560 else (174, 190, 204)) + (255,)
            im.save(out / f"{k}.png")


if __name__ == "__main__":
    main()
