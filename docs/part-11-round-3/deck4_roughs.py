"""Deck 4's fill, proposed (the user, 2026-11-29: "Deck 4 still feels very much empty, both directions ... propose a
well-thought plan to fill the deck 4 with variety of engaging obstacles"): each proposed thing as a flat shape of its
size at its place on the deck's own picture, before any art (docs/fill-method.md, part 3). Needs the raw strips of

    python tools/walk.py strip 4 20 110 --name d4-a
    python tools/walk.py strip 4 108 200 --name d4-b
    python tools/walk.py strip 4 192 254 --name d4-c

(in the test folder). Run from the repo's root:   python docs/part-11-round-3/deck4_roughs.py
Into docs/part-11-round-3/deck4-roughs-forward.png, -service.png, -crew.png."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import walk  # noqa: E402

HERE = Path(__file__).resolve().parent
FLOOR = walk.TOP
BOX, SPAN, NOTE, WET, LAMP = (255, 0, 200), (255, 150, 0), (255, 255, 0), (60, 150, 255), (60, 220, 90)


def plate(d, at, text):
    """A label on a dark plate (yellow on the pale walls does not read)."""
    box = d.textbbox(at, text)
    d.rectangle((box[0] - 2, box[1] - 1, box[2] + 2, box[3] + 1), fill=(20, 20, 28))
    d.text(at, text, fill=NOTE)


def figure(d, x, tall=59, wide=16):
    d.rectangle((x - wide / 2, FLOOR - tall, x + wide / 2, FLOOR - 1), outline=BOX, width=2)
    d.ellipse((x - 7, FLOOR - tall, x + 7, FLOOR - tall + 16), outline=BOX, width=2)


def rough(d, m0, kind, m, w=0, h=0, label="", span=None, up=None, **k):
    x = (m - m0) * 48
    if span:
        a, b = [(v - m0) * 48 for v in span]
        d.line((a, FLOOR + 6, b, FLOOR + 6), fill=SPAN, width=2)
        d.line((a, FLOOR + 2, a, FLOOR + 10), fill=SPAN, width=2)
        d.line((b, FLOOR + 2, b, FLOOR + 10), fill=SPAN, width=2)
    top = h or 59
    if kind == "box":
        d.rectangle((x - w / 2, FLOOR - h, x + w / 2, FLOOR - 1), outline=BOX, width=2)
    elif kind == "person":
        figure(d, x)
        if k.get("pile"):                           # (what he carries, over his head)
            d.rectangle((x + 2, FLOOR - 59 - k["pile"], x + 16, FLOOR - 30), outline=BOX, width=2)
            top = 59 + k["pile"]
    elif kind == "rail":                            # a rail of hanging clothes: its bar, its legs, the clothes
        d.rectangle((x - w / 2, FLOOR - h, x + w / 2, FLOOR - h + 2), fill=BOX)
        d.line((x - w / 2, FLOOR - h, x - w / 2, FLOOR - 1), fill=BOX, width=2)
        d.line((x + w / 2, FLOOR - h, x + w / 2, FLOOR - 1), fill=BOX, width=2)
        for i in range(int(x - w / 2) + 5, int(x + w / 2) - 3, 6):
            d.rectangle((i, FLOOR - h + 5, i + 4, FLOOR - 14), outline=BOX)
    elif kind == "lob":                             # two kids in their doorways and the pillow's way between them
        a, b = [(v - m0) * 48 for v in k["doors"]]
        for q in (a, b):
            figure(d, q, tall=41, wide=13)
        pts = []
        for i in range(25):
            t = i / 24
            pts.append((a + (b - a) * t, FLOOR - (30 * (1 - t) + 4 * k["peak"] * t * (1 - t) * 0.72)))
        d.line(pts, fill=BOX, width=2)
        d.rectangle((pts[12][0] - 8, pts[12][1] - 5, pts[12][0] + 8, pts[12][1] + 5), outline=BOX, width=2)
        top = k["peak"] + 8
    elif kind == "leak":                            # the water's column from the ceiling, the man at his valve
        d.rectangle((x - w / 2, FLOOR - 127, x + w / 2, FLOOR - 1), outline=WET, width=2)
        for i in range(int(x - w / 2) + 4, int(x + w / 2), 7):
            d.line((i, FLOOR - 124, i, FLOOR - 3), fill=WET)
        figure(d, (k["man"] - m0) * 48)
        top = 127
    elif kind == "door":                            # the door's own frame, and its leaf swung flat against the wall
        d.rectangle((x - 17, FLOOR - 75, x + 17, FLOOR - 1), outline=BOX, width=2)
        s = k.get("side", 1)
        d.rectangle((x + s * 17, FLOOR - 73, x + s * 49, FLOOR - 1), outline=BOX)
        top = 75
    elif kind == "sleeper":                         # his chair by the wall, he on it, his legs out along the floor
        d.rectangle((x - 26, FLOOR - 26, x - 12, FLOOR - 1), outline=BOX)
        d.rectangle((x - 24, FLOOR - 48, x - 12, FLOOR - 14), outline=BOX, width=2)
        d.ellipse((x - 26, FLOOR - 62, x - 12, FLOOR - 48), outline=BOX, width=2)
        d.rectangle((x - 12, FLOOR - 12, x + 14, FLOOR - 1), outline=BOX, width=2)
        top = 62
    elif kind == "lamp":                            # a checkpoint's lamp over a trunk's own door
        d.ellipse((x - 5, FLOOR - up - 5, x + 5, FLOOR - up + 5), fill=LAMP, outline=(20, 20, 28))
        top = up + 6
    if label:
        plate(d, (x - 6 + k.get("lx", 0), FLOOR - top - 16), label)


def sheet(raw_name, m0, crop, things, out, label):
    raw = Image.open(walk.OUT / raw_name).convert("RGB")
    d = ImageDraw.Draw(raw)
    for t in things:
        rough(d, m0, t[0], t[1], **t[2])
    a, b = [int((v - m0) * 48) for v in crop]
    rows = walk.rows_of(raw.crop((a, 0, b, raw.height)), crop[0], label=label)
    rows = rows.resize((rows.width * 2, rows.height * 2), Image.NEAREST)      # (twice the game's px: to be read in the chat)
    rows.save(HERE / out)
    print(HERE / out, rows.size)


FORWARD = [
    # (Short of the luggage's own hop: its span reaches 28.9 m, where she comes down.)
    ("person", 25.9, dict(label="42 he paces with his map", span=(24.1, 27.6))),
]
SERVICE = [
    ("lamp", 125.2, dict(up=84, label="a lamp", lx=-8)),
    ("rail", 137.5, dict(w=46, h=64, label="43 pressed uniforms", span=(136.7, 138.3))),
    ("lob", 153.5, dict(doors=(151.5, 155.5), peak=78, label="44 a pillow, door to door", span=(151.0, 156.0), lx=-40)),
    ("person", 176.4, dict(label="45 towels to his eyebrows", span=(172.4, 180.4), pile=14, lx=-30)),
    ("leak", 188.3, dict(w=48, man=189.5, label="46 a pipe under test", span=(185.8, 190.8), lx=-30)),
]
CREW = [
    ("door", 207.7, dict(label="47 late for his watch", span=(207.7, 210.7), side=1, lx=-20)),
    ("sleeper", 213.9, dict(label="48 off watch", span=(212.8, 215.0), lx=-20)),
    ("lamp", 240.2, dict(up=84, label="a lamp", lx=-8)),
]
sheet("d4-a-strip.png", 20, (20, 50), FORWARD, "deck4-roughs-forward.png",
      "deck 4, 20 to 50 m: the tourist's beat (42), as a flat shape at its size")
sheet("d4-b-strip.png", 108, (110, 200), SERVICE, "deck4-roughs-service.png",
      "deck 4, 110 to 200 m: the proposed things as flat shapes at their size (43 to 46), a lamp over the trunk's door")
sheet("d4-c-strip.png", 192, (194, 254), CREW, "deck4-roughs-crew.png",
      "deck 4, 194 to 254 m: the proposed things as flat shapes at their size (47, 48), a lamp over the trunk's door")
