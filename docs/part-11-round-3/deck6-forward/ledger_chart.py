"""One picture of every deck's inside floor (the Design session, 2026-12-02; reads only, writes a PNG outside the repo):
which floor the measure's walks cover, what stands in her way as built, what the plan still adds, and every stretch
that stays free of anything in her way once all of the plan is built.
Run from the repo:  python docs/part-11-round-3/deck6-forward/ledger_chart.py <out.png>"""
import json
import sys
import pathlib

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path.cwd()
sys.path.insert(0, str(ROOT / "tools"))
import check_corridors as C      # noqa: E402   (no --plan: the ship as built)
import ship_layout as L          # noqa: E402

OUT = pathlib.Path(sys.argv[1])
PLAN = json.loads((ROOT / "docs" / "part-11-round-3" / "whole-ship-plan.json").read_text(encoding="utf-8"))
# (Deck 6's things planned before 2026-12-02 are built or were replaced at its build: not drawn twice. Those `added`
# on 2026-12-02, its floor forward of the trunk, are planned.)
planned = [(q["deck"], q["body"][0] - q.get("pad", 0.0), q["body"][1] + q.get("pad", 0.0), q["id"])
           for q in PLAN if isinstance(q["deck"], int) and (q["deck"] != 6 or q.get("added"))]
planned.append((11, 185.0, 194.0, "Washie (plan-the-rest 7g: his floor)"))
# Floor the plan leaves bare and says why (plan-the-rest 7f, "Floor that stays bare, each for a hard reason"), and the
# mooring deck, which is the finale's own.
BARE = {8: [(21.4, 56.3)], 12: [(31.0, 44.0), (57.5, 74.0), (129.0, 137.0)], 7: [(0.5, 21.4)]}

PX = 5                      # px a metre
X0, TOP, ROW = 96, 92, 74
DECKS = [12, 11, 10, 9, 8, 7, 6, 5, 4]
W, H = X0 + 258 * PX + 36, TOP + len(DECKS) * ROW + 150
INK, MUTED, GRID = (33, 37, 41), (108, 117, 125), (222, 226, 230)
FLOOR, WALKED = (233, 236, 239), (73, 80, 87)
HIT, WAY, SCENE, PLANNED = (0, 114, 178), (86, 180, 233), (154, 160, 166), (230, 159, 0)
FREE = (213, 94, 0)


def font(size, bold=False):
    for name in (("segoeuib.ttf" if bold else "segoeui.ttf"), ("arialbd.ttf" if bold else "arial.ttf")):
        try:
            return ImageFont.truetype("C:/Windows/Fonts/" + name, size)
        except OSError:
            pass
    return ImageFont.load_default()


F_T, F_S, F_L, F_XS = font(22, True), font(14), font(13), font(11)
img = Image.new("RGB", (W, H), (255, 255, 255))
d = ImageDraw.Draw(img)
X = lambda m: X0 + round(m * PX)

d.text((X0, 16), "Deck by deck: the floor the plan's walks covered, and what stands in her way", font=F_T, fill=INK)
d.text((X0, 48), "Inside floor only, metres from the bow. Built as of main a045d669; planned = docs/part-11-round-3/whole-ship-plan.json.",
       font=F_S, fill=MUTED)

# The stairs' lobbies, behind everything; a faint line every 20 m.
bottom = TOP + len(DECKS) * ROW
for name, (a, b) in L.CORES.items():
    d.rectangle([X(a), TOP - 6, X(b), bottom], fill=(246, 247, 249))
    d.text((X((a + b) / 2), TOP - 20), "stairs", font=F_XS, fill=MUTED, anchor="ma")
for mm in range(20, 260, 20):
    d.line([X(mm), TOP - 6, X(mm), bottom], fill=GRID, width=1)
    d.text((X(mm), bottom + 6), f"{mm} m", font=F_XS, fill=MUTED, anchor="ma")

legs = {}
for name, state, ls, load in C.WALKS:
    for deck, a, b in ls:
        legs.setdefault(deck, []).append((min(a, b), max(a, b)))


def dashed(x0, x1, y, col):
    x = x0
    while x < x1:
        d.line([x, y, min(x + 4, x1), y], fill=col, width=2)
        x += 9


def hatch(x0, y0, x1, y1, col):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    for k in range(x0 - (y1 - y0), x1, 6):
        a, b = max(k, x0), min(k + (y1 - y0), x1)
        if b > a:
            d.line([a, y1 - (a - k), b, y1 - (b - k)], fill=col, width=1)
    d.rectangle([x0, y0, x1, y1], outline=col, width=1)


for r, deck in enumerate(DECKS):
    y = TOP + r * ROW
    ext = L.EXTENT[deck]
    d.text((X0 - 12, y + 26), f"Deck {deck}", font=F_L, fill=INK, anchor="rm")
    # the floor
    d.rectangle([X(ext[0]), y + 18, X(ext[1]), y + 36], fill=FLOOR)
    # the walks: a solid strip where a walk covers the floor, a dashed line where none does
    dashed(X(ext[0]), X(ext[1]), y + 11, WALKED)
    for a, b in legs.get(deck, []):
        a, b = max(a, ext[0]), min(b, ext[1])
        if b > a:
            d.rectangle([X(a), y + 9, X(b), y + 13], fill=WALKED)
    for a, b in BARE.get(deck, []):
        hatch(X(a), y + 19, X(b), y + 35, SCENE)
    # what stands there
    built = sorted((t for t in C.things if t.deck == deck), key=lambda t: (-(t.span[1] - t.span[0])))
    for t in built:
        a, b = max(t.span[0], ext[0]), min(t.span[1], ext[1])
        if b <= a:
            continue
        col = {"H": HIT, "S": WAY, "X": SCENE}[t.cls]
        x0_, x1_ = X(a), max(X(b), X(a) + 3)
        if b - a > 8:           # a mover's whole lane: one thing somewhere inside it
            d.rectangle([x0_, y + 19, x1_, y + 35], outline=col, width=2)
        else:
            d.rectangle([x0_, y + 19, x1_, y + 35], fill=col)
    for dk, a, b, i in planned:
        if dk != deck:
            continue
        x0_, x1_ = X(a), max(X(b), X(a) + 4)
        d.rectangle([x0_, y + 19, x1_, y + 35], fill=(253, 240, 212), outline=PLANNED, width=2)
    # free of anything in her way, with all of the plan built
    spans = sorted([t.span for t in C.things if t.deck == deck] + [(a, b) for dk, a, b, i in planned if dk == deck]
                   + BARE.get(deck, []))
    cur, free = ext[0], []
    for a, b in spans:
        a, b = max(a, ext[0]), min(b, ext[1])
        if b <= a:
            continue
        if a - cur > 16:
            free.append((cur, a))
        cur = max(cur, b)
    if ext[1] - cur > 16:
        free.append((cur, ext[1]))
    for a, b in free:
        d.line([X(a) + 1, y + 44, X(b) - 1, y + 44], fill=FREE, width=2)
        d.line([X(a) + 1, y + 40, X(a) + 1, y + 48], fill=FREE, width=2)
        d.line([X(b) - 1, y + 40, X(b) - 1, y + 48], fill=FREE, width=2)
        d.text((X((a + b) / 2), y + 46), f"{b - a:.0f} m", font=F_XS, fill=INK, anchor="ma")

# Deck 6 and 7: where she comes onto the deck by the story's way.
for deck, m, text, side in ((6, 125.2, "the trunk: she arrives here", 1), (6, 120.1, "fog machine", -1),
                            (7, 118.2, "the trunk up to deck 9", -1), (7, 199.0, "she comes up here", 1),
                            (5, 79.0, "she comes up here", 1), (6, 42.0, "the robot's lane: a ride, never a hit", 0)):
    y = TOP + DECKS.index(deck) * ROW
    if side:
        d.line([X(m), y - 2, X(m), y + 17], fill=INK, width=1)
    d.text((X(m) + 4 * side, y - 8), text, font=F_XS, fill=INK, anchor={1: "la", -1: "ra", 0: "ma"}[side])

# The legend.
ly = bottom + 34
items = [
    ("strip", WALKED, "floor in one of the plan's walks"),
    ("dash", WALKED, "floor in no walk"),
    ("fill", HIT, "built: can hit her"),
    ("fill", WAY, "built: in her way, no hit"),
    ("lane", HIT, "a mover's whole lane (one thing in it)"),
    ("fill", SCENE, "a near-catch's floor"),
    ("plan", PLANNED, "planned, not built"),
    ("bare", SCENE, "left bare by the plan, its reason named"),
    ("free", FREE, "over 16 m with nothing in her way, nothing planned and no reason given"),
]
x = X0
for n, (kind, col, text) in enumerate(items):
    if n in (4, 8):
        x, ly = X0, ly + 28
    if kind == "strip":
        d.rectangle([x, ly + 6, x + 26, ly + 10], fill=col)
    elif kind == "dash":
        dashed(x, x + 26, ly + 8, col)
    elif kind == "fill":
        d.rectangle([x, ly, x + 26, ly + 16], fill=col)
    elif kind == "lane":
        d.rectangle([x, ly, x + 26, ly + 16], outline=col, width=2)
    elif kind == "plan":
        d.rectangle([x, ly, x + 26, ly + 16], fill=(253, 240, 212), outline=col, width=2)
    elif kind == "bare":
        hatch(x, ly, x + 26, ly + 16, col)
    else:
        d.line([x, ly + 8, x + 26, ly + 8], fill=col, width=2)
        d.line([x, ly + 4, x, ly + 12], fill=col, width=2)
        d.line([x + 26, ly + 4, x + 26, ly + 12], fill=col, width=2)
    d.text((x + 34, ly + 8), text, font=F_L, fill=INK, anchor="lm")
    x += 34 + d.textlength(text, font=F_L) + 28

OUT.parent.mkdir(parents=True, exist_ok=True)
img.save(OUT)
print(OUT, img.size)
