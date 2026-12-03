"""Rows 85 and 86: the sleepwalker's cabin (deck 6, his door ajar at 60.9 m), drawn flat by tools/draw_rooms.py's own
cabin helpers, for PixelLab to redraw in place as the nine guest cabins were (the user's choice: "New, same style").
An inside cabin, 240 px wide (no balcony), its door at x 181 (on the right: so the room reaches forward, 57.1 to 62.1 m,
clear of the cafe's glass door at 63.96 m): his bed head to the left wall, stripped (his duvet is over his head, his
two pillows on the corridor's floor), a nightstand by its head for the alarm clock (the game's own picture of the
clock, to come, stands on it); a desk and its stool, a picture, a wall lamp over the bed; the wardrobe right of the door.
    python flat.py   ->  sleeper6-flat.png (palettized and washed as Room.save does), flat-zoom.png (3x)
"""
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "tools"))
import draw_rooms as DR  # noqa: E402

W, DOOR = 240, 181
NIGHTSTAND = (6, 24, 30)       # x0, x1, its top over the floor


def draw():
    R = DR.cabin_room(W, (44, 124, 204))
    r, box, F = R.r, R.box, DR.FLOOR
    DR.cabin_door(R, DOOR)
    DR.bed(R, 30, 96, head=-1, made=False)
    x0, x1, up = NIGHTSTAND
    box(x0, F - up, x1, F - 1, DR.CAB_WOOD, DR.CAB_WOOD_DARK)              # the nightstand
    r(x0 + 2, F - up + 2, x1 - 2, F - up + 3, DR.CAB_WOOD_LIGHT)
    box(x0 + 4, F - up + 8, x1 - 4, F - up + 14, DR.CAB_WOOD, DR.CAB_WOOD_DARK)   # its drawer
    r(x0 + 8, F - up + 11, x1 - 8, F - up + 11, DR.CAB_WOOD_LIGHT)
    DR.wall_lamp(R, 44, F - 74)
    DR.desk(R, 112, 160)
    DR.picture(R, 118, 36, 32, 22, (DR.BLUE_LIGHT, DR.GREEN, DR.WHITE))
    DR.wardrobe(R, 204, 234)
    return R


if __name__ == "__main__":
    R = draw()
    DR.OUT = HERE
    R.save("sleeper6-flat")
    im = Image.open(HERE / "sleeper6-flat.png")
    im.resize((im.width * 3, im.height * 3), Image.NEAREST).save(HERE / "flat-zoom.png")
    print(im.size)
