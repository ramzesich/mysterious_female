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
- `flight-<up|down>-<back|front>.png`: a flight as it rises aft (`up`, from the even decks) or forward (`down`), its steps with
  their shadow on the wall behind her, its rail, posts and glass in front of her while she climbs. In their own colours, so that
  the stairs stand out from the wall (the user: "there's little contrast between the stairs and the background").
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
FOOT, RUN, RISE, EDGE = 172, 176, 144, 16        # the flight's picture: its foot's row, its run and rise, its foot's column
LEFT, WIDE = 16, 240                    # the flights' pictures: from this column of the hall, this wide (a flight runs 64 to 240)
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


def flight():
    """The flight's steps and its rail, apart, as RGBA arrays of the generated picture's size."""
    f = load("flight")
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    on = ~((g > r * 1.25) & (g > b * 1.25) & (g > 70))
    hsv = np.asarray(picture(f).convert("HSV")).astype(int)
    blue = (hsv[..., 0] > 140) & (hsv[..., 0] < 190) & (hsv[..., 1] > 90) & on
    c = f.copy()
    grey = f.mean(2, keepdims=True)
    c[blue] = ((grey * .62 + f * .38) * np.array((.78, .82, 1.02)) * .92)[blue]     # the photo's dark navy
    # The green's fringe off what it touched.
    limit = np.where(c[..., 0] > c[..., 2], c[..., 0] * .88, (c[..., 0] + c[..., 2]) / 2)
    green = on & (c[..., 1] > limit) & ((c[..., 1] > c[..., 0]) | ((c[..., 1] > c[..., 2] * 1.6) & (c[..., 1] > c[..., 0] * .97)))
    c[..., 1] = np.where(green, limit, c[..., 1])
    y, x = np.mgrid[0:f.shape[0], 0:f.shape[1]]
    step = FOOT - RISE * (np.clip(x, EDGE, EDGE + RUN) - EDGE) / RUN
    front = on & (y < step - 17)                        # the handrail
    for i in range(7):                                  # its posts, whole, their feet on the steps; nothing of the steps
        px = EDGE + round(RUN * i / 6)
        front |= on & (abs(x - px) <= 2) & (y < FOOT - RISE * i / 6 + 2) & (c[..., 2] < c[..., 0] * 1.12)
    on &= x >= EDGE - (y < step - 12)                   # (nothing of a step forward of its first post)
    cut = lambda sel: Image.fromarray(np.dstack([c, np.where(sel, 255, 0)]).clip(0, 255).astype("uint8"), "RGBA")
    return cut(on & ~front), cut(front)


def flights():
    steps, rail = flight()
    h = steps.height
    for name, up in (("up", True), ("down", False)):
        low, top = ((64, 240) if up else (240, 64))
        line = lambda x: FOOT - RISE * (x - low) / (top - low)
        at = ((64 if up else 64 - (steps.width - EDGE - RUN - EDGE)) - EDGE - LEFT, 0)
        turn = (lambda i: i) if up else (lambda i: i.transpose(Image.FLIP_LEFT_RIGHT))
        back = Image.new("RGBA", (WIDE, h))
        d = ImageDraw.Draw(back)
        for x in range(LEFT, LEFT + WIDE):              # its shadow on the wall, as far as the metal post
            if line(x) > FOOT or x > 240:
                continue
            a = round(line(x)) + 4
            d.line((x - LEFT, a, x - LEFT, min(FOOT, a + 22)), fill=(30, 16, 20, 62))
            d.line((x - LEFT, a, x - LEFT, min(FOOT, a + 14)), fill=(30, 16, 20, 134))
        back.paste((0, 0, 0, 0), (0, 0, WIDE, FOOT - 128))          # (none over the ceiling: the next deck's wall is there)
        back.alpha_composite(turn(steps), at)
        back.paste((0, 0, 0, 0), (0, 0, WIDE, FOOT - RISE))         # (nor a step over the floor it comes up to)
        front = Image.new("RGBA", (WIDE, h))
        ImageDraw.Draw(front).polygon([(low - LEFT, FOOT), (top - LEFT, FOOT - RISE), (top - LEFT, FOOT - RISE - 21), (low - LEFT, FOOT - 21)],
                                      fill=(196, 220, 226, 38))
        front.alpha_composite(turn(rail), at)
        back.save(OUT / f"flight-{name}-back.png")
        front.save(OUT / f"flight-{name}-front.png")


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
