"""The stair and lift halls (three on each of decks 4 to 12: `CORES` in tools/ship_layout.py), redecorated from the user's photos of
the ship's own (`stairs_aft (1)`, `(2)`, `deck_8_elevators`: the forward lobby; 2026-12-17): taupe cloth panels with strips of
smoked mirror between them, a row of framed pictures, a wooden handrail and a light cove by the stairs; coral veneer, steel doors
in a champagne frame by the lift; open steps of dark navy carpet with a cream side.

From the generated pieces in `assets/source/halls/tries/` (its README has the jobs) into `assets/ship/halls/`:

- `hall.png`: the hall's back, 384 x 128 (the ceiling to the floor), the same in all twenty-seven; its stairs' side
  washed `WASH`, its lift's `LIFT_WASH`.
- `lift-frame.png`, `lift-leaf-l.png`, `lift-leaf-r.png`: the lift's frame and its two doors, washed as the
  wall round them.
- `lift-car.png`: the inside of its car behind the open doors, dark bronze (the user's LB3: "LB, but darker").
- `flight-<up|down>-<back|front|front-top>.png`: a flight as it rises aft (`up`, from the even decks) or forward (`down`), its
  steps with their shadow on the wall behind her, its rail, posts and glass in front of her while she climbs (`front-top`: up to
  deck 12, where no flight goes on, the rail over that floor too). By rule, one step over and over (the user, 2026-12-17: the
  generated flight's steps were no two alike, "garbled"; their A, open steps as on the ship). In their own colours, so that the
  stairs stand out from the wall (the user: "there's little contrast between the stairs and the background").
- `art.png` + `art.json`: the pictures, an atlas, washed with the wall they hang on, no more (the user's P0);
  `halls.json`: what hangs in each hall, `[frame, left, top]` on each of its five panels, px from its top left corner. No
  picture twice in a staircase; three kinds, one after the other from deck to deck, as the landings change on the ship.

    python tools/build_halls.py

(And after it tools/build_carpenter.py: deck 11's carpenter's panel is cut from this wall.)"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "halls" / "tries"
OUT = ROOT / "assets" / "ship" / "halls"
W, H = 384, 128
# The stairs' side and the lift's, from its metal post on, each its own (the user, of 12, 20 and 35%: "do the 35%, but not the
# background around the elevators"), toward a pale taupe, the wall's own light.
WASH, LIFT_WASH, TOWARD, POST = 0.35, 0.12, (201, 178, 156), 241
PANELS, PANEL = (11, 57, 103, 149, 195), 38
LIFT = 240                              # where the lift's picture starts, its post over the wall's
# The generated cloth came darker and greyer and the veneer redder than the flat drawing the user chose: each brought back.
CLOTH, VENEER = ((149.4, 120.7, 95.5), (163.5, 131.5, 106.8)), ((180.9, 59.7, 27.0), (185.3, 81.6, 47.6))
LEFT, WIDE, TALL = 16, 240, 184         # the flights' pictures: from this column of the hall, this wide and tall (a flight runs 64 to 240)
FOOT, LOW, RUN, RISE = 172, 48, 176, 144        # in them: the foot's row and column (`up`), the run and the rise
STEPS, ALONG, UP, SLAB = 16, 11, 9, 4   # whole px a step; a step's thickness (the user's A, "a tiny bit thinner", of 5, 4 and 3)
POSTS = (0, 3, 6, 9, 12, 16)            # on these steps, the first and the last on the two floors
hexes = lambda s: tuple(tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in s.split())
CARPET, CREAM, SEAM = hexes("56689e 2d345c 181626"), hexes("faf3e0 ece2c8 dccfb2 beac8e"), hexes("4a3430")[0]     # (the photos': dark navy, cream)
WOOD, BRASS = hexes("e79346 f7dda4 cd6e2e 97401d 89331a 611e11"), hexes("d19a32 f5d166 844719 e5b346 a06523")
CORES = ("forward", "midship", "aft")
# The sheets: (kind, frames' height, width, rows), eight a row.
SHEET = ((0, 30, 28, 2), (1, 50, 26, 2), (2, 30, 28, 2))
FRAMES = {"forward": ((216, 203, 176), (70, 60, 60), (216, 203, 176)), "midship": ((185, 174, 152), (84, 74, 64), (185, 174, 152)),
          "aft": ((165, 154, 136), (143, 134, 117), (207, 195, 168))}            # each kind's
MIDDLE = {30: 69, 50: 72}               # px over the floor of a picture's middle, by its height (clear of a card reader's top)


def load(name):
    return np.asarray(Image.open(SRC / f"{name}-s3.png").convert("RGB")).astype(float)


def picture(a):
    return Image.fromarray(np.round(a).clip(0, 255).astype("uint8"))


def tone(a, was, to):
    """One colour brought to another by each channel's curve, black and white held."""
    return 255 * (a / 255) ** (np.log(np.array(to) / 255) / np.log(np.array(was) / 255))


def washed(a, k=WASH):
    return a + (np.array(TOWARD) - a) * k


def back():
    wall, lift = load("wall"), load("lift")
    soft = tone(wall, *CLOTH)
    for x in PANELS:
        wall[10:121, x:x + PANEL] = soft[10:121, x:x + PANEL]
    red = (lift[..., 0] > lift[..., 1] * 1.75) & (lift[..., 0] > 110)
    red[:9] = red[120:] = False
    red[:, :9] = False
    red[34:, 27:71] = False
    lift[red] = tone(lift, *VENEER)[red]
    # The lift's frame a px forward (its doors' join on the lift's own middle) and its lintel 2 px down (its doors 74 tall).
    frame = lift[35:128, 27:71].copy()
    lift[35:128, 70] = lift[35:128, 73]
    lift[35:54, 71:73] = lift[35:54, 73:74]
    lift[32:37, 26:70] = lift[27:32, 26:70]
    lift[37:54, 26:70] = frame[:17]
    lift[54:128, 26:70] = frame[19:]
    out = np.zeros((H, W, 3))
    out[:, :LIFT + 8] = wall[:, :LIFT + 8]
    out[:, LIFT:] = lift
    out[:10, 238:] = out[:10, [236 - i % 226 for i in range(W - 238)]]      # (the cove one line all along)
    return out


def car():
    """The car's back wall, the middle one of the generated three, its bronze and the plate at its foot darkened; its ceiling's
    light and its brass rail as they came."""
    a = load("cars")[7:81, 54:90].copy()
    dark = np.ones(a.shape[:2], bool)
    dark[:4] = dark[43:46] = False
    for x in (4, 28):                                   # (the rail's brackets)
        dark[45:48, x:x + 4] = a[45:48, x:x + 4, 0] < a[45:48, x:x + 4, 2] * 1.9
    a[dark] = (a * np.array((.50, .48, .45)))[dark]
    return washed(a, LIFT_WASH)


def line(x):
    """The row of the line she climbs at a column of the `up` picture, on whole px: 9 up for every 11 along."""
    return FOOT - ((x - LOW) * UP) // ALONG


def step(i):
    """A step's first column and its top's row: its middle on the line she climbs."""
    return LOW + ALONG * i - 5, FOOT - UP * i


def steps():
    """The flight's steps on the wall, as it rises aft: their shadow, the cream beam, each step's bracket on it, the carpeted slabs.
    Each step is the same picture (the user, 2026-12-17: the generated flight's, no two alike and 9.8 px along, "started to look garbled")."""
    shade, im = Image.new("RGBA", (WIDE, TALL)), Image.new("RGBA", (WIDE, TALL))
    d = ImageDraw.Draw(shade)
    for x in range(LOW + 8, 241 - LEFT):            # as far as the metal post
        y = line(x) + SLAB + 10
        if y < FOOT:
            d.line((x, y, x, min(FOOT - 1, y + 9)), fill=(40, 22, 24, 84))
    shade.paste((0, 0, 0, 0), (0, 0, WIDE, FOOT - H))               # (none over the ceiling: the next deck's wall is there)
    d = ImageDraw.Draw(im)
    for i in range(1, STEPS):
        x, y = step(i)
        d.rectangle((x + 5, y + SLAB, x + 9, y + SLAB + 4), fill=CREAM[1])
        d.line((x + 4, y + SLAB, x + 4, y + SLAB + 4), fill=SEAM)
        d.line((x + 9, y + SLAB, x + 9, y + SLAB + 4), fill=CREAM[2])
        d.line((x + 5, y + SLAB, x + 9, y + SLAB), fill=CREAM[3])
    for x in range(LOW + 1, LOW + RUN + 1):
        y = line(x) + SLAB + 3
        for j, c in enumerate((CREAM[0], CREAM[0], CREAM[1], CREAM[1], CREAM[2], CREAM[3], SEAM)):
            d.point((x, y + j), fill=c)
        if not im.getpixel((x, y - 1))[3]:
            d.point((x, y - 1), fill=SEAM)
    for i in range(1, STEPS):
        x, y = step(i)
        d.rectangle((x - 2, y, x + ALONG, y + SLAB - 1), fill=CARPET[1])
        d.line((x - 2, y, x + ALONG, y), fill=CARPET[0])
        d.line((x - 2, y + SLAB - 1, x + ALONG, y + SLAB - 1), fill=CARPET[2])
        d.line((x - 2, y + 1, x - 2, y + SLAB - 1), fill=CARPET[2])
    shade.alpha_composite(im)
    shade.paste((0, 0, 0, 0), (0, FOOT, WIDE, TALL))
    shade.paste((0, 0, 0, 0), (0, 0, WIDE, FOOT - RISE))            # (nor a step over the floor it comes up to)
    return shade


def rail(over):
    """Its wooden rail, brass posts and glass, in the generated flight's own colours. `over`: what comes up over the floor it climbs to
    too, only where no other flight starts there: it stood across the next one's first steps."""
    im = Image.new("RGBA", (WIDE, TALL))
    d = ImageDraw.Draw(im)
    for x in range(LOW, LOW + RUN):
        d.line((x, line(x) - 21, x, line(x) - 4), fill=(196, 220, 226, 38))
    for i in POSTS:
        x, y = LOW + ALONG * i, FOOT - UP * i
        for k, c in enumerate(BRASS[:3]):
            d.line((x - 1 + k, y - 23, x - 1 + k, y - 1), fill=c)
        d.line((x - 2, y - 2, x + 2, y - 2), fill=BRASS[3])
        d.line((x - 2, y - 1, x + 2, y - 1), fill=BRASS[4])
        d.point((x - 1, y - 2), fill=WOOD[1])
    for x in range(LOW - 2, LOW + RUN + 3):
        for j, c in enumerate(WOOD):
            d.point((x, line(x) - 27 + j), fill=c)
    for x, y in ((LOW - 3, FOOT - 26), (LOW + RUN + 1, FOOT - RISE - 28)):      # its two ends, round
        d.rectangle((x, y + 1, x + 2, y + 5), fill=WOOD[2])
        d.point((x + 1, y), fill=WOOD[0])
        d.line((x, y + 1, x + 1, y + 1), fill=WOOD[1])
        d.line((x, y + 6, x + 2, y + 6), fill=WOOD[5])
    if not over:
        im.paste((0, 0, 0, 0), (0, 0, WIDE, FOOT - RISE))
    return im


def flights():
    for part, im in (("back", steps()), ("front", rail(False)), ("front-top", rail(True))):
        im.save(OUT / f"flight-up-{part}.png")
        turned = Image.new("RGBA", im.size)                 # (the same, turned about the middle between its foot and its top)
        turned.paste(im.transpose(Image.FLIP_LEFT_RIGHT), (2 * LOW + RUN - WIDE + 1, 0))
        turned.save(OUT / f"flight-down-{part}.png")


def framed(a, colour):
    """A painting in a frame 2 px wide: lit along its top, dark along its foot, a thin dark line inside."""
    h, w = a.shape[:2]
    c = np.array(colour, float)
    out = np.empty((h + 4, w + 4, 3))
    out[:] = c
    out[0], out[-1] = c + (255 - c) * .3, c * .66
    out[1:-1, 1:-1] = c * .74
    out[2:-2, 2:-2] = a
    return out


def art():
    """The pictures, a frame each in one sheet; what hangs in each hall. (The generated sheets' own frames wander by a px and
    are nicked: only the paintings are kept, each in a clean frame of its sheet's colour.)"""
    slots, y = [], 3
    for kind, ph, pw, rows in SHEET:
        for _ in range(rows):
            slots += [(kind, 2 + i * 32 + (28 - pw) // 2, y, pw, ph) for i in range(8)]
            y += ph + 3
    halls, frames, hung = {}, {}, []
    for s, core in enumerate(CORES):
        sheet = load(f"art_{core}")
        for deck in range(4, 13):
            kind = (deck + s) % 3
            mine = [q for q in slots if q[0] == kind]
            row = halls[f"{core}-{deck}"] = []
            for k, px in enumerate(PANELS):
                _, x, top, pw, ph = mine[(deck - 4) // 3 * 5 + k]
                p = framed(sheet[top + 3:top + ph - 4, x + 3:x + pw - 3], FRAMES[core][kind])
                h, w = p.shape[:2]
                name = f"{core}-{deck}-{k}"
                n = len(hung)
                frames[name] = {"frame": {"x": n % 24 * 32 + 1, "y": n // 24 * 52 + 1, "w": w, "h": h}}
                hung.append(p)
                row.append([name, px + (PANEL - w) // 2, H - MIDDLE[ph] - h // 2])
    size = (24 * 32, math.ceil(len(hung) / 24) * 52)
    out = Image.new("RGBA", size)
    for p, f in zip(hung, frames.values()):
        out.paste(picture(washed(p)), (f["frame"]["x"], f["frame"]["y"]))
    out.save(OUT / "art.png")
    (OUT / "art.json").write_text(json.dumps({"frames": frames, "meta": {"size": {"w": size[0], "h": size[1]}}}, separators=(",", ":")) + "\n", encoding="utf8")
    return halls


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    hall = back()
    hall = np.hstack([washed(hall[:, :POST]), washed(hall[:, POST:], LIFT_WASH)])
    left = LIFT + 26
    door = (left + 4, H - 74, left + 40, H)            # the doorway, 36 x 74
    frame = picture(hall).convert("RGBA").crop((left, 37, left + 44, H))
    frame.paste((0, 0, 0, 0), (4, door[1] - 37, 40, H - 37))
    frame.save(OUT / "lift-frame.png")
    whole = picture(hall)
    whole.crop((door[0], door[1], door[0] + 18, H)).save(OUT / "lift-leaf-l.png")
    whole.crop((door[0] + 18, door[1], door[2], H)).save(OUT / "lift-leaf-r.png")
    whole.save(OUT / "hall.png")
    picture(car()).save(OUT / "lift-car.png")
    flights()
    (OUT / "halls.json").write_text(json.dumps({"height": H, "panels": [[x, PANEL] for x in PANELS], "halls": art()}, separators=(",", ":")) + "\n", encoding="utf8")
    print("the stair and lift halls:", ", ".join(sorted(p.name for p in OUT.iterdir())))


if __name__ == "__main__":
    main()
