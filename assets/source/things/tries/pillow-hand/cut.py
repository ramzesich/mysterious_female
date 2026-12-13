"""The arm that takes the pillows in at a cabin door: out of `raw-grip-1.png` by its map (what the mask cut off mended: the sleeve's
lower outline, its length back to the frame), into `../../pillow-hand.png`. One picture for reaching and holding: open like a
pincer, it closes on the pillows as they come between. W sleeve, w its shade, s skin, # outline."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
X0, Y0 = 22, 44
MAP = ["..................####.",
       ".................#ssss#",
       "..........####..#sss#..",
       "###########WW###sss#...",
       "WWWWWWWWWW#WW#sssss#...",
       "WWWWWWWWWW#WW#sssss#...",
       "WWWWWWWWWW#WW#sssssss#.",
       "WWWWWWWWww#Ww###s##sss#",
       "wwwwwwwwww#ww#..###.###",
       "##############........."]
raw = Image.open(HERE / "raw-grip-1.png").convert("RGB")
INK, W, G, S = (46, 34, 47), (255, 255, 255), (199, 220, 208), (253, 203, 176)
im = Image.new("RGBA", (23, 10), (0, 0, 0, 0))
for y, row in enumerate(MAP):
    for x, c in enumerate(row):
        if c == ".": continue
        q = raw.getpixel((X0 + x, Y0 + y)); skin = q[0] > 150 and q[0] - q[2] > 35
        im.putpixel((x, y), ({"#": INK, "W": W, "w": G}.get(c) or (q if skin else S)) + (255,))
im.save(HERE.parents[1] / "pillow-hand.png")
