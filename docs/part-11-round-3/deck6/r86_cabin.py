"""Row 86: the scene in his cabin, his clips made on the cabin's own picture and cut out of it and
played in the approved cabin (`assets/source/ship/redeco/sleeper6/sleeper6-s5m.png`), the chosen clock on the nightstand
(`assets/source/things/tries/alarm-clock/f16.png`) ringing (shaken a px, its rings drawn by rule) and stopping by itself:
he comes in at the door awake and yawning (his walk home, mirrored), lies down (`lie-<n>`), sleeps; then gets up
(`up-<n>`) and sleepwalks out at the door. Her not drawn. The set's x is the room's, its floor row 88 the room's floor.
    python docs/part-11-round-3/deck6/r86_cabin.py  ->  r86-cabin-<n>.gif (3x), r86-cabin.png (frames, 3x)"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SW = ROOT / "assets/source/people/sleepwalker-raw/clips"
room = Image.open(ROOT / "assets/source/ship/redeco/sleeper6/sleeper6-s5m.png").convert("RGBA")
clock = (lambda c: c.crop(c.getbbox()))(Image.open(ROOT / "assets/source/things/tries/alarm-clock/f16.png").convert("RGBA"))
sys.path.insert(0, str(SW))
import cut as C  # noqa: E402

FLOOR, DOOR, DY = 128, 181, 40
STAND = 81          # (his 96 px frames: their lowest row, 82, 1 px under the floor line, as in the corridor: the user,
                    # "his ground level should match his in the corridor")


def drop(fr):
    """A bed clip's frame lowered 3 px where his feet are on the floor (its lowest row 86, as he stands in the set), not
    at all where he lies on the bed (65), eased between by how low he reaches: standing in the cabin as in the corridor."""
    low = fr.getbbox()[3] - 1
    return round(3 * max(0.0, min(1.0, (low - 65) / 21)))


def kind_cut(im):
    im = im.convert("RGBA"); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a < 128 or (g > 150 and g > r + 60 and g > b + 60) or (r > 150 and b > 150 and g < 130 and abs(r - b) < 90):
                px[x, y] = (0, 0, 0, 0)
    return C.cut(im)


def scene(fr=None, at=(0, 0), ring=False, t=0, note=None):
    im = room.copy()
    cx = 15 + (1 if ring and (t // 2) % 2 else -1 if ring else 0)
    im.alpha_composite(clock, (cx - clock.width // 2, FLOOR - 30 - clock.height))
    if ring:
        d = ImageDraw.Draw(im)
        for r in ((5, 8) if (t // 2) % 2 else (7, 10)):
            d.arc((15 - r, FLOOR - 37 - r, 15 + r, FLOOR - 37 + r), 200, 340, fill=(255, 220, 0))
    if fr is not None:
        im.alpha_composite(fr, at)
    if note:
        ImageDraw.Draw(im).text((70, 12), note, fill=(40, 40, 40))
    return im


home = [Image.open(SW / "raw/home-1" / f"{i}.png").convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT) for i in range(8)]
walk = [Image.open(SW / "raw/walk-1" / f"{i}.png").convert("RGBA") for i in range(8)]
for n in (1, 2):
    # (Made on the cabin's own picture and cut by what differs from it, `bed/roomcut.py`; getting up mended, `bed/upfix.py`.)
    lie = [Image.open(SW / f"rlie-{n}" / f"{i}.png").convert("RGBA") for i in range(13)]
    up = [Image.open(SW / f"rup-{n}-fix" / f"{i}.png").convert("RGBA") for i in range(13)]
    seq, t = [], 0
    for k in range(6):
        seq.append((scene(ring=True, t=t, note="she hits the clock: it rings"), 100)); t += 1
    x = DOOR + 4.0
    while x > 112:
        seq.append((scene(home[t % 8], (round(x) - 46, FLOOR - STAND), ring=t < 26, t=t, note="he comes in, yawning"), 100)); x -= 3.5; t += 1
    for i in range(1, 13):
        seq.append((scene(lie[i], (0, DY + drop(lie[i])), ring=t < 26, t=t, note="lies down"), 100)); t += 1
    for k in range(20):
        seq.append((scene(lie[12], (0, DY), note="asleep; she leaves: 5 s"), 100))
    for i in range(1, 13):
        seq.append((scene(up[i], (0, DY + drop(up[i])), note="up, asleep"), 100))
    x = 112.0
    k = 0
    while x < DOOR + 30:
        seq.append((scene(walk[k % 8], (round(x) - 51, FLOOR - STAND), note="sleepwalks out"), 70)); x += 2; k += 1
    big = [im.convert("RGB").resize((720, 432), Image.NEAREST) for im, _ in seq]
    big[0].save(HERE / f"r86-cabin-{n}.gif", save_all=True, append_images=big[1:], duration=[d for _, d in seq], loop=0)
    if n == 1:
        pick = [scene(lie[i], (0, DY + drop(lie[i]))) for i in (2, 4, 6, 8, 10, 12)] + [scene(up[i], (0, DY + drop(up[i]))) for i in (2, 4, 6, 8, 10, 12)]
sheet = Image.new("RGB", (6 * (130 * 3 + 4), 2 * (90 * 3 + 4)), (255, 255, 255))
for k, im in enumerate(pick):
    sheet.paste(im.crop((0, 50, 130, 140)).convert("RGB").resize((390, 270), Image.NEAREST), ((k % 6) * 394, (k // 6) * 274))
sheet.save(HERE / "r86-cabin.png")
print("ok")
