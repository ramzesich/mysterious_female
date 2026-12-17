"""The gym's generated pieces (11EQ) set in their places over the real shot, nothing in the game yet: gym-pieces.png. The crew door, its lamp and the clock in the middle of the panelled end."""
import random
import gym_looks as L
from gym_looks import *
SRC = R / "assets/source/gym/tries"; RX = 48                                          # the room's left edge in the picture
def fade(im, k=0.12): im = im.convert("RGBA"); r = im.convert("RGB"); r = Image.blend(r, Image.new("RGB", im.size, (233, 223, 204)), k); r.putalpha(im.split()[3]); return r
def scene(man_=True, her_at=None):
    w = Image.new("RGB", E.size); d = ImageDraw.Draw(w); room = Image.open(R / "assets/ship/gym/room.png"); import json as j; P_ = j.load(open(R / "assets/ship/gym/gym.json"))["panes"]
    for x, y, a, h in P_: view(w, RX + x, RX + x + a, 12 + y, 12 + y + h)
    w.paste(room, (RX, 12), room); o = E.copy(); shade(w, o)
    door = E.crop((67, 46, 98, FL)); m = mask(door, None, True); o.paste(door, (59, 46), m)
    for k, x in (("treadmill-lt", 4531), ("treadmill-lt", 4637), ("treadmill-lt", 4742), ("exercise-bike-lt", 4838), ("cross-trainer-lt", 5021), ("rowing-machine-lt", 5126), ("dumbbell-rack-lt", 5214)): at(o, piece(k), x)
    s = Image.open(SRC / "stack-s3.png").convert("RGBA"); at(o, fade(s.crop(s.getbbox())), 4927); at(o, piece("yoga-rack"), 5076)
    c = E.crop((270, 76, 302, 137)); o.paste(c, (270, 76), mask(c, None)); so = E0.crop((382, 124, 404, 136)); o.paste(so, (382, 124), pink(so))
    if man_: u = Image.open(SRC / "up-s3.png").convert("RGBA"); u = u.crop(u.getbbox()); at(o, u, X0 + CX, -1)
    at(o, purple, 4832); at(o, blue, 5131)
    if her_at: put(o, she("run", 2), her_at)
    r = random.Random(4)
    for x in range(48, 1008):
        for y in range(FL, FL + 4): b = (186, 154, 108) if y > FL else (206, 176, 128); t = r.randrange(-10, 11); o.putpixel((x, y), tuple(max(0, min(255, v + t)) for v in b) if (x - 48) % 48 else (150, 122, 88))
    return o
E0 = Image.open(H / "gym-empty.png").convert("RGB")
def pink(c): m = Image.new("L", c.size); m.putdata([255 if p[0] > 190 and p[0] - p[1] > 45 else 0 for p in c.getdata()]); return m
if __name__ == "__main__":
    o = scene(True, CX - 72); out = Image.new("RGB", (1944, 330 + 466), "white"); d = ImageDraw.Draw(out)
    d.text((6, 8), "11EQ, the generated pieces in their places", fill="black", font=F); out.paste(o.crop((40, 8, 1012, 150)).resize((1944, 284), 0), (0, 40))
    d.text((6, 338), "The door's end, closer", fill="black", font=F); d.text((990, 338), "The man's end, closer", fill="black", font=F)
    out.paste(o.crop((42, 8, 362, 150)).resize((960, 426), 0), (0, 370)); out.paste(o.crop((692, 8, 1012, 150)).resize((960, 426), 0), (984, 370)); out.save(H / "gym-pieces.png")
