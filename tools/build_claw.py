"""The Arcade's claw machine (deck 7; the user's play-test, 7, 2026-12-09): its close-up's pieces and its picture in the world,
from assets/source/arcade/claw/ (its README has the jobs), into assets/ship/claw/ with claw.json. All in their own colours.

- cabinet.png: the machine's front (cabinet.png there: real-2 widened, its drop box narrowed, its door under the box, its
  bottom band wall to wall), the claw's rail drawn along the glass's top, the joystick's knob and stick taken out (the game
  draws them, tilted as she steers) with the ledge and the glass put back from the column beside them;
- joystick.png (its knob and stick, the pivot at its foot), button.png (the red button, its box);
- pane.png: the drop box's front, laid over a car falling into it: its frame, its bottom band and its light streaks whole,
  its clear face at 40%;
- plush-<name>.png (the six, each whole: plushes.py), car.png (the car's close-up shrunk by majority colour), trolley.png,
  claw-open.png, claw-shut.png (the user's own Paint edit, claw-shut-by-hand.png, magenta empty: read, never written);
- world.png and world-full.png: the machine in the Arcade (small.py's world.png), washed 24% toward the room's night blue
  wall as the Arcade's other machines (tools/build_arcade.py), and in full colour for its pulse.

    python tools/build_claw.py"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SRC, OUT = ROOT / "assets/source/arcade/claw", ROOT / "assets/ship/claw"
WALL, WASH = np.array((0x1d, 0x1f, 0x3a)), 0.24
PLUSHES = ["bear", "dolphin", "duck", "bunny", "frog", "octopus"]
# Where things are in the cabinet's px (measured on cabinet.png).
LAY = dict(
    glass=[23, 19, 111, 72],            # the inside of the window: x0, y0, x1, y1 (end-exclusive); nothing of the claw outside it
    rail=25,                            # the claw's rail (two rows from here)
    floor=71, back=67,                  # the floor's front line (the front row's feet), its back line (the back row's)
    left=31, right=101,                 # the trolley's middle: its travel
    chute=99,                           # over the drop box's middle
    box=[88, 55, 111, 72],              # the drop box: x0, y0, x1, y1
    band=70,                            # its bottom band's last row: a car below it is gone down the chute
    car=52,                             # the car's middle where it lies at the start, on the front line
    # the heap: (name, left x, foot row), the back row first, drawn in this order
    heap=[["dolphin", 31, 67], ["frog", 52, 67], ["bear", 23, 71], ["duck", 39, 71], ["bunny", 56, 71], ["octopus", 70, 71]],
    joystick=[36, 70, 78],              # its cut's left x, top row; its pivot's row (the base, kept in the cabinet)
    button=[70, 74, 82, 80],            # the button's box: x0, y0, x1, y1
    door=[86, 93, 108, 116],            # the prize door's flap (its outline in): x0, y0, x1, y1; hinged at its top
    worldDoor=11,                       # the prize door's middle in the world's picture, px from its middle (small.py)
    ledge=[247, 229, 223],              # the ledge's colour (the pressed button's top row)
    trolley=[8, 2], claw=[8, 0],        # each picture's hanging point: the trolley's middle on the rail, the claw's hub top
)
# The joystick's own px in its box (row: x from, x to): the knob, its outline and its stick.
STICK = {70: (37, 39), 71: (36, 40), 72: (36, 40), 73: (36, 40), 74: (36, 40), 75: (37, 39), 76: (37, 39), 77: (36, 41)}
REFILL_X = 43                           # the column the ledge and the glass are taken from where the stick was


def wash(im, k):
    a = np.array(im).astype(float)
    a[..., :3] = np.round(a[..., :3] + (WALL - a[..., :3]) * k)
    return Image.fromarray(a.astype("uint8"))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cab = Image.open(SRC / "cabinet.png").convert("RGBA")
    # the joystick out of the cabinet
    stick = Image.new("RGBA", (6, 8), (0, 0, 0, 0))
    for y, (a, b) in STICK.items():
        for x in range(a, b + 1):
            stick.putpixel((x - LAY["joystick"][0], y - LAY["joystick"][1]), cab.getpixel((x, y)))
            cab.putpixel((x, y), cab.getpixel((REFILL_X, y)))
    stick.save(OUT / "joystick.png")
    bx0, by0, bx1, by1 = LAY["button"]
    cab.crop((bx0, by0, bx1, by1)).save(OUT / "button.png")
    d = ImageDraw.Draw(cab)
    d.line((24, LAY["rail"], 109, LAY["rail"]), fill=(70, 74, 88))
    d.line((24, LAY["rail"] + 1, 109, LAY["rail"] + 1), fill=(120, 126, 140))
    cab.save(OUT / "cabinet.png")
    # the drop box's front pane
    x0, y0, x1, y1 = LAY["box"]
    fill = {(185, 173, 219), (182, 170, 217), (178, 167, 213)}
    src = Image.open(SRC / "cabinet.png").convert("RGBA")
    pane = src.crop((x0, y0, x1, y1))
    for yy in range(pane.height):
        for xx in range(pane.width):
            p = pane.getpixel((xx, yy))
            if p[:3] in fill:
                pane.putpixel((xx, yy), p[:3] + (102,))
    pane.save(OUT / "pane.png")
    for n in PLUSHES:
        Image.open(SRC / f"plush-{n}.png").convert("RGBA").save(OUT / f"plush-{n}.png")
    car = Image.open(SRC / "car-small.png").convert("RGBA")
    car.crop(car.getbbox()).save(OUT / "car.png")
    crane = Image.open(SRC / "crane-s1-32.png").convert("RGBA")
    crane.crop((8, 8, 24, 13)).save(OUT / "trolley.png")
    crane.crop((8, 22, 24, 38)).save(OUT / "claw-open.png")
    shut = Image.open(SRC / "claw-shut-by-hand.png").convert("RGBA")
    shut.putdata([(0, 0, 0, 0) if p[:3] == (255, 0, 255) else p for p in shut.getdata()])
    shut.save(OUT / "claw-shut.png")
    world = Image.open(SRC / "world.png").convert("RGBA")
    world = world.crop(world.getbbox())
    world.save(OUT / "world-full.png")
    wash(world, WASH).save(OUT / "world.png")
    LAY["size"] = list(cab.size)
    LAY["world"] = list(world.size)
    (OUT / "claw.json").write_text(json.dumps(LAY), encoding="utf8")
    print("cabinet", cab.size, "world", world.size)


if __name__ == "__main__":
    main()
