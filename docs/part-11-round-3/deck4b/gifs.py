"""Deck 4's fill, the preview's GIFs: each new person's clips over the strip of their own spot, at the game's pixels and
3x, 100 ms a frame, each frame stood on the floor as its cell has it (the clip's own bob kept: the frames' common floor
is the lowest row of all of them)."""
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
T = ROOT / "assets/source/people/tries-deck4"
W = Path(r"C:/Users/ramze/AppData/Local/Temp/deck4/bumbusik-playtest/walk")
OUT = Path(__file__).parent / "gifs"
OUT.mkdir(exist_ok=True)
FLOOR = 162          # a strip's floor line


def frames(folder, k=1, flip=False):
    fs = sorted(folder.glob("*.png"), key=lambda p: int(p.stem))
    ims = [Image.open(f).convert("RGBA") for f in fs]
    low = max(im.getbbox()[3] for im in ims)
    out = []
    for im in ims:
        if k != 1:
            im = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST)
        if flip:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        out.append((im, round(low * k)))
    return out


def gif(name, strip, m0, m1, parts, z=3):
    """parts: [(frames, metre of the cell's middle, loops)] played one after another."""
    s = Image.open(W / f"{strip}.png").convert("RGBA")
    a = float(strip.split("@")[0]) if "@" in strip else None
    X = lambda m: round((m - M0[strip]) * 48)
    bg = s.crop((X(m0), 20, X(m1), 172))
    seq = []
    for fr, m, loops in parts:
        for _ in range(loops):
            for im, low in fr:
                f = bg.copy()
                f.alpha_composite(im, (X(m) - X(m0) - im.width // 2, FLOOR - 20 - low))
                seq.append(f.resize((f.width * z, f.height * z), Image.NEAREST).convert("P", palette=Image.ADAPTIVE))
    seq[0].save(OUT / f"{name}.gif", save_all=True, append_images=seq[1:], duration=100, loop=0)
    print(OUT / f"{name}.gif", len(seq))


M0 = {"pv-42": 20, "pv-49": 80, "pv-43-44b": 133, "pv-45-46b": 170, "pv-47-48": 203}
gif("42-tourist", "pv-42", 23.3, 29, [(frames(T / "tourist/walk-map"), 26.3, 3), (frames(T / "tourist/show"), 26.3, 1)])
gif("49-minibar", "pv-49", 83.5, 89, [(frames(T / "minibar/walk"), 86.3, 4)])
gif("45-towels", "pv-45-46b", 174.5, 180.5, [(frames(T / "towel_steward/walk-mended"), 177.4, 4)])
gif("44-boy-throw", "pv-43-44b", 150.5, 156.5, [(frames(T / "pj_boy/throw-raw", 0.72), 151.6, 1), (frames(T / "pj_boy/cheer", 0.72), 151.6, 1)])
gif("44-girl-duck", "pv-43-44b", 150.5, 156.5, [(frames(T / "pj_girl/duck", 0.72, True), 155.6, 1), (frames(T / "pj_girl/cheer", 0.72, True), 155.6, 1)])


# The kids as the game would show them: in their doorways, cut to the opening (People.doorway: 14 px each side of the
# door's middle, 72 px up), the room dark behind them.
def in_door(fr, flip=False):
    ship = Image.open(ROOT / "assets/ship/ship.png").convert("RGBA")
    door = ship.crop((0, 200, 34, 274))
    for y in range(4, 74):
        for x in range(3, 31):
            door.putpixel((x, y), (0x2E, 0x22, 0x2F, 255))
    out = []
    for im, low in fr:
        d = door.copy()
        # the frame's middle column stood at the door's middle; the frame's floor row on the door's foot
        cell = Image.new("RGBA", (34, 74))
        cell.alpha_composite(im, (17 - im.width // 2, 74 - low))
        mask = Image.new("L", (34, 74), 0)
        mask.paste(255, (3, 2, 31, 74))
        d.paste(cell, (0, 0), Image.composite(cell, Image.new("RGBA", (34, 74)), mask).split()[3])
        out.append((d, 74))
    return out


gif("44-pillow-fight", "pv-43-44b", 150.5, 156.7,
    [(in_door(frames(T / "pj_boy/throw-raw", 0.72)), 151.6, 1), (in_door(frames(T / "pj_girl/duck", 0.72, True)), 155.6, 1),
     (in_door(frames(T / "pj_girl/throw-raw", 0.72, True)), 155.6, 1), (in_door(frames(T / "pj_boy/cheer", 0.72)), 151.6, 1)])
