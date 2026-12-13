"""His other clips cleaned: `walk/` from `tries/walk-3` (twelve frames, two even steps; the buttons and the buckle the generator put on
and took off again gone: his stand has none), `pickup/` from `tries/pickup-1` (the cap's gold left on his bald head, frame 15),
`chase/` the loop in `tries/chase-1` (10 to 16: 16 is 9 again) after its two first steps (1, 2)."""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
load = lambda n, i: Image.open(HERE / f"tries/{n}/{i}.png").convert("RGBA")
light = lambda p: p[3] and sum(p[:3]) > 430 and p[2] >= p[0] - 12
gold = lambda p: p[3] and p[0] > 150 and p[0] - p[2] > 60 and p[1] > 110
for d in ("walk", "pickup", "chase"):
    (HERE / d).mkdir(exist_ok=True)
for i in range(12):
    im = load("walk-3", i)
    px = im.load()
    for _ in range(2):
        for y in range(62, 81):
            for x in range(46, 62):
                if px[x, y][3] and not light(px[x, y]):
                    # (a button: one or two px of the shirt's front with the shirt on both sides)
                    l = px[x - 1, y]
                    r = px[x + 1, y] if light(px[x + 1, y]) else px[x + 2, y]
                    if light(l) and light(r):
                        px[x, y] = l
    for y in range(78, 85):
        for x in range(46, 62):
            if gold(px[x, y]):
                px[x, y] = (0x1C, 0x1D, 0x28, 255)
    im.save(HERE / f"walk/{i}.png")
for i in range(21):
    im = load("pickup-1", i)
    if i == 15:
        px = im.load()
        for y in range(48, 62):
            for x in range(38, 54):
                if gold(px[x, y]):
                    px[x, y] = (0x9C, 0x64, 0x4B, 255)
    im.save(HERE / f"pickup/{i}.png")
for k, i in enumerate((1, 2, 12, 13, 14, 15, 16, 10, 11)):
    load("chase-1", i).save(HERE / f"chase/{k}.png")
