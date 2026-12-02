"""The theatre's audience made more diverse (the user, 2026-12-02: "we will need more diversity. Meaning, adding more
seaters and also shuffling them better"; "A broad mix"): eight new sitters (assets/source/people/audience-seated/new-11 to
new-18) with the ten approved, eighteen; dealt like a shuffled deck, each seated once before anyone repeats, and about 70%
of the free seats filled (was 55%, ten people, only no one beside their own double). Composed offline over the game's own
picture of the deck 6 theatre's seats (deck6-noeaters-strip.png), each seat first cleared to the empty seat as the game
draws it. Into docs/part-11-round-3/deck6/theatre-audience-before.png, -after.png.
    python docs/part-11-round-3/theatre_audience_preview.py"""
import random
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import deck6_preview as V  # noqa: E402

AUD = ROOT / "assets/source/people/audience-seated"
SEAT = Image.open(ROOT / "assets/source/ship/theatre-seat-side/frame_0.png").convert("RGBA")
FAR, NEAR = SEAT.copy(), SEAT.copy()
FAR.paste((0, 0, 0, 0), (0, 60, SEAT.width, SEAT.height))
NEAR.paste((0, 0, 0, 0), (0, 0, SEAT.width, 60))
NAMED = (212.29, 213.25, 226.54, 233.2)        # (the named sitters, people of their own; 233.2: the second popcorn guest)


def seated(p):
    c = FAR.copy()
    c.alpha_composite(Image.open(p).convert("RGBA"))
    c.alpha_composite(NEAR)
    return c


PEOPLE = [seated(AUD / f"new-{k}.png") for k in range(1, 19)]


# (The theatre's light on its pieces, measured on the game's own empty seat at 227.5 m against its picture: each channel
# that much lighter, its 6% wash; the seat's canvas at (x - 40, floor - 80), its red shape lined up with the game's.)
LIGHT = (1.044, 1.259, 1.181)


def lit(im):
    a = im.copy()
    px = a.load()
    for y in range(a.height):
        for x in range(a.width):
            r, g, b, al = px[x, y]
            if al:
                px[x, y] = (min(255, int(r * LIGHT[0])), min(255, int(g * LIGHT[1])), min(255, int(b * LIGHT[2])), al)
    return a


def deal(n_seats, fill=0.70, rng=random.Random(2026)):
    """A seat's sitter: None (empty) or an index of PEOPLE, dealt from a shuffled deck, each once before any repeats; a
    new deck never starts with the last one's end."""
    deck, last, out = [], None, []
    for _ in range(n_seats):
        if rng.random() >= fill:
            out.append(None)
            continue
        if not deck:
            deck = list(range(len(PEOPLE)))
            rng.shuffle(deck)
            if deck[0] == last:
                deck.append(deck.pop(0))
        last = deck.pop(0)
        out.append(last)
    return out


def main():
    strip = V.strip("deck6-noeaters-strip.png")
    seats = [206.6 + k * 0.95 for k in range(int((238.4 - 206.6) / 0.95) + 1)]
    seats = [m for m in seats if all(abs(m - s) > 0.3 for s in NAMED)]
    after = strip.copy()
    # the wall behind a seat, from an empty seat at 227.5 m (as in the popcorn guest's preview)
    a = int(round(V.px(227.5, 117))) - 26
    wall = strip.crop((a, V.FLOOR - 64, a + 52, V.FLOOR + 3))
    for m, who in zip(seats, deal(len(seats))):
        x = int(round(V.px(m, 117)))
        after.paste(wall, (x - 26, V.FLOOR - 64))
        pic = PEOPLE[who] if who is not None else SEAT
        after.alpha_composite(lit(pic), (x - 40, V.FLOOR - 80))
    for img, name in ((strip, "theatre-audience-before.png"), (after, "theatre-audience-after.png")):
        rows = V.walk.rows_of(img.convert("RGB").crop((int(V.px(206, 117)), 0, int(V.px(239, 117)), img.height)), 206,
                              label=name[:-4])
        rows.resize((rows.width * 2, rows.height * 2), Image.NEAREST).save(V.OUT / name)
        print(V.OUT / name)


if __name__ == "__main__":
    main()
