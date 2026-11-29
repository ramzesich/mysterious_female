"""Step 3's plan, roughed (docs/fill-method.md, part 3): each proposed thing as a flat shape of its size at its place on
the walk's strip, before any art. Needs the raw strips of `python tools/walk.py strip 5 132 250` and `strip 4 56 200`
(in the test folder). Run from the repo's root:   python docs/part-11-round-3/step3_roughs.py
Into docs/part-11-round-3/step3-roughs-deck5.png and step3-roughs-deck4.png."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import walk  # noqa: E402

HERE = Path(__file__).resolve().parent
FLOOR = walk.TOP
BOX, SPAN, NOTE = (255, 0, 200), (255, 150, 0), (255, 255, 0)


def rough(d, m0, kind, m, w=0, h=0, label="", span=None):
    x = (m - m0) * 48
    if span:
        a, b = [(v - m0) * 48 for v in span]
        d.line((a, FLOOR + 6, b, FLOOR + 6), fill=SPAN, width=2)
        d.line((a, FLOOR + 2, a, FLOOR + 10), fill=SPAN, width=2)
        d.line((b, FLOOR + 2, b, FLOOR + 10), fill=SPAN, width=2)
    if kind == "box":
        d.rectangle((x - w / 2, FLOOR - h, x + w / 2, FLOOR - 1), outline=BOX, width=2)
    elif kind == "person":
        d.rectangle((x - 8, FLOOR - 59, x + 8, FLOOR - 1), outline=BOX, width=2)
        d.ellipse((x - 7, FLOOR - 59, x + 7, FLOOR - 43), outline=BOX, width=2)
    elif kind == "flat":
        d.rectangle((x - w / 2, FLOOR - 2, x + w / 2, FLOOR + 1), fill=BOX)
    if label:
        # (On a dark plate: yellow on the pale walls did not read.)
        at = (x - 6, FLOOR - (h or 59) - 16 if kind != "flat" else FLOOR - 20)
        box = d.textbbox(at, label)
        d.rectangle((box[0] - 2, box[1] - 1, box[2] + 2, box[3] + 1), fill=(20, 20, 28))
        d.text(at, label, fill=NOTE)


def sheet(raw_name, m0, crop, things, out, label):
    raw = Image.open(walk.OUT / raw_name).convert("RGB")
    d = ImageDraw.Draw(raw)
    for t in things:
        rough(d, m0, *t[:2], **t[2])
    a, b = [int((v - m0) * 48) for v in crop]
    rows = walk.rows_of(raw.crop((a, 0, b, raw.height)), crop[0], label=label)
    rows.save(HERE / out)
    print(HERE / out, rows.size)


DECK5 = [
    ("person", 136.6, dict(label="35 he paces", span=(135.2, 138.6))),
    ("person", 139.6, dict(label="35 she books")),
    ("box", 162.0, dict(w=16, h=6, label="36 a bottle rolls", span=(160.6, 163.4))),
    ("flat", 177.3, dict(w=30, label="37 the swan's puddle")),
    # (At 195.2 m, under the lobby's picture: at 197.4 it stood 1.6 m from the head of the flight down to deck 4.)
    ("box", 195.2, dict(w=28, h=20, label="38 linen on a dolly")),
    ("person", 207.0, dict(label="39 the host's beat", span=(203.4, 210.5))),
]
DECK4 = [
    ("box", 84.6, dict(w=26, h=20, label="40 water crates")),
    # (By the forward lift, waiting for the porter. Two people "just aboard" were tried in the gangway's hall first: no
    # wall is free there, they stood on the extinguisher and against the checkpoint's door.)
    ("box", 78.3, dict(w=30, h=14, label="41 bags for the porter")),
    ("box", 145.9, dict(w=20, h=20, label="D2 a basket to step up by")),
]
sheet("deck5-132-250-strip.png", 132, (132, 222), DECK5, "step3-roughs-deck5.png", "deck 5, 132 to 222 m: the proposed things as flat shapes at their size (35 to 39)")
sheet("deck4-56-200-strip.png", 56, (56, 116), DECK4, "step3-roughs-deck4.png", "deck 4, 56 to 116 m: the proposed things as flat shapes at their size (40, 41)")
sheet("deck4-56-200-strip.png", 56, (134, 164), DECK4, "step3-roughs-deck4-cart.png", "deck 4, 134 to 164 m: the laundry cart the lunch cannot pass (144.9 m), and the basket of choice D2")
