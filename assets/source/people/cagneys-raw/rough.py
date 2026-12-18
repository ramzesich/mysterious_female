"""Cagney's couple in their booth (deck 12; the user, 2026-12-18: "These two has to be regenerated and receive proper animation loops": the same two, at dinner; nothing reaches them): the rough PixelLab redraws.
The game's own booth and table, full colours, the two at the size of grown-ups beside her, his steak before him. On green, 128 x 96, the floor its row 88, room px = x + 355: rough.png"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parents[3]
from PIL import Image, ImageDraw, ImageOps
GREEN, FLOOR, P = (0, 200, 60, 255), 88, R / "assets/source/people"
F = json.load(open(R / "assets/ship/ship.json"))["frames"]; A = Image.open(R / "assets/ship/ship.png").convert("RGBA")
def piece(n): f = F[n]["frame"]; return A.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))
def person(name, k=0.87):
    im = Image.open(P / name / "stand.png").convert("RGBA"); im = im.crop(im.getbbox()); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    im.putalpha(im.getchannel("A").point(lambda v: 255 if v > 120 else 0)); return im
def rough():
    c = Image.new("RGBA", (128, 96), GREEN); d = ImageDraw.Draw(c); booth, table = piece("steak-booth"), piece("table-dinner")
    c.alpha_composite(booth, (10, FLOOR + 2 - booth.height)); c.alpha_composite(ImageOps.mirror(booth), (118 - booth.width, FLOOR + 2 - booth.height)); d.rectangle((0, FLOOR, 127, 95), fill=GREEN)
    her, him = person("cagneys_pearl"), ImageOps.mirror(person("cagneys_tweed")); c.alpha_composite(her, (21, FLOOR - her.height)); c.alpha_composite(him, (107 - him.width, FLOOR - him.height)); 
    # (The table by rule: the game's own was knee-high, 17 px; 24 here, and wide enough for his plate.)
    t = FLOOR - 24; d.rectangle((62, t + 10, 66, FLOOR - 3), fill=(52, 40, 46, 255)); d.rectangle((56, FLOOR - 3, 72, FLOOR - 1), fill=(52, 40, 46, 255))
    d.rectangle((46, t, 82, t + 12), fill=(236, 232, 224, 255)); d.rectangle((46, t, 82, t + 1), fill=(255, 252, 244, 255)); [d.line((x, t + 3, x, t + 12), fill=(200, 194, 190, 255)) for x in range(50, 82, 6)]
    d.rectangle((62, t - 8, 64, t - 1), fill=(250, 244, 230, 255)); d.rectangle((63, t - 11, 63, t - 9), fill=(255, 190, 70, 255)); d.rectangle((60, t - 1, 66, t - 1), fill=(206, 162, 72, 255))
    d.rectangle((68, t - 1, 81, t - 1), fill=(214, 222, 230, 255)); d.rectangle((70, t - 4, 78, t - 2), fill=(112, 58, 36, 255)); d.rectangle((71, t - 4, 76, t - 4), fill=(168, 92, 54, 255))
    d.line((77, t - 5, 83, t - 9), fill=(226, 232, 238, 255)); d.line((79, t - 3, 84, t - 5), fill=(226, 232, 238, 255)); return c
if __name__ == "__main__": im = rough(); im.save(HERE / "rough.png"); im.resize((1024, 768), 0).save(HERE / "tries/rough-big.png")
