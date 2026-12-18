"""The corridors, from the data alone (no browser): **the measure** of what stands in her way
(docs/plan-the-rest.md §7f, the third round's three rules; docs/fill-method.md, step 1).

    python tools/check_corridors.py              the table of the walks, every NEW fault (it must list none) and every
                                                 new note
    python tools/check_corridors.py --walks      each walk in the order she walks it: every thing, its span, the gap
    python tools/check_corridors.py --walks 5 6  ... only the legs on these decks
    python tools/check_corridors.py --built      what was built before 2026-11-29 too (tools/corridors-built.json)
    python tools/check_corridors.py --free       per deck, the floor of 4 m or more clear of every span and place
    python tools/check_corridors.py --plan F     with the things of F, not built yet, measured as if they were (a
                                                 walk's preview): a JSON list of {deck, id, cls (H or S), kind, what,
                                                 body: [m, m], pad, ride, read, after, until}; they show as new
    python tools/check_corridors.py --decks      as before 2026-11-29: per deck, the longest walk with nothing to
                                                 do and the longest without a reward (`--all`: every such stretch)

**A thing's span** is the floor it takes: its body or its lane, the floor where its tell reaches her, and the
floor its gag runs over while she is on the screen, by its kind (the long `if` below, each line with where its
number comes from).

**Two faults** (a thing breaks another's sequence; exit code 1):

    ride   someone walking, a line, or a thing taller than a tray within 5.5 m of a lot of trays or a vacuum:
           her ride on a tray or on the vacuum leaves the screen, through whatever stands there
    scene  a thing on a near-catch's floor, from its line to his way out

**Three notes** (closeness; never a fault). The user, 2026-11-29, shown the 62 such spots built on the ship (a
vacuum at a trunk's door, a sprinkler by a door that flies open, the gulls with the kid's water pistol): "All
these examples that you found are actually good examples for the places where the gameplay feels engaging and
not empty". So closeness is a choice, said in each walk's preview, not something to keep clear of:

    pair   two spans over the same floor at the same time
    read   another thing's span within 3 m of a flare, where her coming is read
    near   a span within 1.5 m of a door across the deck or of a place she stands still (an E, a close-up, a
           stairs' foot or head, a lift), or within 2 m of a door she steps out of (a checkpoint, a trunk)

Things never there at the same time (one's `until` is the other's `after`) are neither. What was built before
2026-11-29 is kept in `tools/corridors-built.json` and not listed again (`--built` lists it; `--write-built`
writes it, once, on purpose).

**The walks** are the main way in the order she walks it for regions 1 to 3 (each leg from its metre to its
metre, in the story's state at that moment), and the later regions' stretches either way, every thing listed
whenever it is there. A gap is floor walked with nothing in her way; over 26 m it is marked empty (rule 1: a
breath is 14 to 26 m).

**Outside** (plan-the-rest §7f, the fill for the whole ship, step 1; 2026-11-30) a deck's floor out in the open is a
place of its own, `6 out` (the promenade), `7 out` (the boat walkway), `8 out` to `10 out` (the balcony rows): what
stands there (the jogger, the drill's boat, the balconies' gulls, washing lines and occupied balconies) is measured
against what is there and nothing inside. The balconies' gusts blow along the whole rows and are not a thing in a
place. Champs (deck 12) and the atriums of decks 8 to 10 have walks of their own.
"""
import collections
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import ship_layout as L  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

w = json.loads((ROOT / "maps" / "world.json").read_text(encoding="utf-8"))
m = json.loads((ROOT / "maps" / "ship.json").read_text(encoding="utf-8"))
BUILT_FILE = ROOT / "tools" / "corridors-built.json"


def metres(x):
    return round((x - 480) / 48, 2)


def deck_of(y):
    return round(12 - (y - 416) / 144)


def area(e):
    """Where a thing of the data is: its deck inside; `<deck> out` on the outside route (the deck whose floor is under it:
    a lamp's gull hangs 90 px over the promenade); None in a room."""
    route = e.get("route", "inside")
    y = e.get("floor", e.get("y"))
    if y is None:
        return None
    if route == "inside":
        return deck_of(y)
    if route == "promenade":
        return f"{12 - -(-(y - 416) // 144)} out"
    return None


def objects(kind):
    for layer in m["layers"]:
        if layer["type"] != "objectgroup":
            continue
        for o in layer["objects"]:
            if (o.get("type") or o.get("class")) == kind:
                yield o, {p["name"]: p["value"] for p in o.get("properties", [])}


# --- The things in her way ------------------------------------------------------------------------------------
# cls: H can hit her (her gag and her checkpoint), S stands or moves in her way with no hit, X a scene's own floor.
# body: what is drawn or where it moves (m); span: the floor it takes; ride, read: the two wider zones above.
Thing = collections.namedtuple("Thing", "deck id cls kind what body span ride read after until")

FAULTS = {"ride", "scene"}      # the rest of what `faults()` finds are notes (the docstring)
RIDE = 5.5          # her ride on a tray or a vacuum leaves the screen (`GAGS.tray`, `GAGS.vacuum`)
BLOCKS_A_RIDE = {"solid", "walker", "queue", "push", "stack", "low", "rounds"}
# A near-catch's floor, from its line to his way out (m): `PASS`, `QUIET`, `STAGE` in src/config.js, with 2 m
# before the line; the others by a default of 2.5 m each side.
SCENES = {"bb1": (244.1, 250.6), "bb2": (189.7, 195.0), "bb3": (244.1, 250.7)}
# Pairs made together, each with its reason: never a fault.
TOGETHER = {
    frozenset(("haz_vacuum_9", "haz_towels_9")): "deck 9: the vacuum darts out by the towel stack (made as a pair)",
    frozenset(("haz_flare_a", "haz_flare_b")): "Teppanyaki's two flares, out of step (made as a pair)",
    frozenset(("haz_balls_a", "haz_balls_b")): "the court's two players (made as a pair)",
    # (2026-11-30, deck 4's fill: 47 made over after the measure had 48 clear 5.5 m each way; ridden forward the board's
    # ride now ends where it meets her, `Hurry.inPath`, as at a door across the deck. Said to the user at the play stop.)
    frozenset(("haz_hurry_4", "haz_board_ride_4")): "deck 4: the skateboard's ride forward ends at the housekeeper (Hurry.inPath)",
}

things = []


def add(deck, tid, cls, kind, what, body, pad=0.0, ride=None, read=None, e=None, span=None):
    a, b = min(body), max(body)
    span = span or (a - pad, b + pad)
    after, until = ((e or {}).get("after") or ""), ((e or {}).get("until") or "")
    things.append(Thing(deck, tid, cls, kind, what, (round(a, 2), round(b, 2)), (round(span[0], 2), round(span[1], 2)),
                        ride and (span[0] - ride, span[1] + ride), read and (a - read, b + read), after, until))


POPCORN = json.loads((ROOT / "assets" / "ship" / "popcorn.json").read_text(encoding="utf-8"))["span"]
for e in w["ents"]:
    if "x" not in e or area(e) is None:
        continue
    d, k, x, i = area(e), e["kind"], metres(e["x"]), e["id"]
    lane = (metres(e["x0"]), metres(e["x1"])) if isinstance(e.get("x0"), (int, float)) and isinstance(e.get("x1"), (int, float)) else (x, x)
    if k == "solid":            # her jump leaves the floor and comes down 1.1 m each side (measured: 103 px long)
        add(d, i, "S", "solid", f"a standing thing to hop ({e.get('frame')})", (x - 0.3, x + 0.3), span=(x - 1.1, x + 1.1), e=e)
    elif k == "dolly":          # (row 31: a cart she hops onto and rides to the shop's door at either end)
        lo, hi = metres(e["x0"]) + 1.5, metres(e["x1"]) - 1.5
        add(d, i, "S", "solid", f"a cart she rides when hopped onto ({e.get('frame')})", (lo - 0.33, hi + 0.33), span=(lo - 1.1, hi + 1.1), e=e)
    elif k == "trays":
        add(d, i, "H", "trays", "a skateboard (a ride)" if e.get("base") else "a lot of plates or trays", lane, ride=RIDE, e=e)
    # Deck 4's fill (part 11's third round, step 3b): the rail of uniforms, a wade; the pillow fight between two doorways;
    # the electrician's discharge (she sits where it shocks her); the housekeeper's run (she bounces, spins or is shoved).
    elif k == "wade":
        add(d, i, "S", "pit", "racks of uniforms (a wade)", (metres(min(e["xs"])) - 0.6, metres(max(e["xs"])) + 0.6), e=e)
    elif k == "siege":
        add(d, i, "H", "siege", "the pillow fight", (metres(min(e["xs"])), metres(max(e["xs"]))), 0.5, e=e)
    elif k == "sparker":
        add(d, i, "H", "sprinkler", "the electrician's discharge", (metres(e["z0"]), metres(e["z1"])), 1.0, e=e)
    elif k == "towelwar":       # (deck 11's two ladies: 72 px either side of the middle, `TOWELWAR.half`)
        add(d, i, "H", "queue", "two ladies at their towel (bounced off either, sprung over off the towel)", (x - 1.5, x + 1.5), 0.5, e=e)
    elif k == "tarp":           # the walkway's tarp (row 78 made over): its flap's reach to the stack; the gag ends 0.4 m forward
        add(d, i, "H", "sprinkler", "the tarp's flap", (metres(e["left"]), metres(e["x"])), 0.5, e=e)
    elif k == "hurry":
        add(d, i, "H", "walker", "the housekeeper in a hurry", (metres(e["a"]), metres(e["b"])), 0.5, e=e)
    elif k == "darter":         # its reach and its dart either way (`DARTERS`)
        r = (e["reach"] + e["dart"]) / 48
        add(d, i, "H", "darter", "a vacuum that darts out", (x - r, x + r), ride=RIDE, e=e)
    elif k == "roller":         # her ride or her fall ends inside 0.5 m of its lane (`ROLLERS`)
        add(d, i, "H", "roller", f"a thing that rolls ({e.get('thing') or 'suitcase'})", lane, 0.5, e=e)
    elif k == "spill":          # she slides 0.3 s (`MISHAP_SCENES` 1)
        add(d, i, "H", "slip", "chips on the floor", (x - e["half"] / 48, x + e["half"] / 48), 0.5, e=e)
    elif k == "popcorn":
        add(d, i, "H", "slip", "popcorn tipped on the floor", (x + POPCORN[0] / 48, x + POPCORN[1] / 48), 0.5, e=e)
    elif k == "wet":
        add(d, i, "H", "slip", "the wet patch", lane, 0.5, e=e)
    elif k == "blender":        # (Los Lobos' blender: the floor in front of the bar its drink comes down on, `BLENDER.zone`)
        add(d, i, "H", "puff", "Los Lobos' blender", (x + 22 / 48, x + 122 / 48), 0.5, e=e)
    elif k == "perfume":        # (row 23: the shopper's cloud round her, 28 px each way; she coughs where it caught her)
        add(d, i, "H", "puff", "the perfume tester's cloud", (x - 0.6, x + 0.6), 0.5, e=e)
    elif k == "sprinkler":      # its rain, and 2 m the way she came: she squelches back 60 px (`GAGS.sprinkler`)
        add(d, i, "H", "sprinkler", "a sprinkler", (x - e["half"] / 48, x + e["half"] / 48), 2.0, e=e)
    elif k == "stack":          # its wobble's reach, its heap (`TOWELS`)
        add(d, i, "H", "stack", "a towel stack", (x - 0.3, x + 0.3), span=(x - 2.1, x + 2.1), e=e)
    elif k == "swingdoor":      # it opens on her coming from aft, `reach` away
        add(d, i, "H", "swingdoor", "a door that flies open", (x, x + e["reach"] / 48), e=e)
    elif k == "queue" and e.get("bounce"):      # passengers who bounce her (the user, 2026-11-28): she sits 0.5 m beyond at the most
        add(d, i, "H", "queue", "passengers who bounce her" + (" (strolling)" if e.get("roam") else " (standing)"), lane, 0.5, e=e)
    elif k == "queue":
        add(d, i, "S", "queue", "people who hold her back" + (" (roaming)" if e.get("roam") else " (a line)"), lane, e=e)
    elif k == "mop":            # the cleaner's wet floor: as a slip
        add(d, i, "H", "slip", "the cleaner's wet floor", lane, 0.5, e=e)
    elif k in ("rounds", "skimmer"):
        add(d, i, "H", "rounds", f"someone on a round ({e.get('who')})", lane, 0.5, e=e)
    elif k == "breakfast":
        add(d, i, "H", "rounds", "the breakfast round", (metres(min(e["doors"])), metres(max(e["doors"]))), 0.5, e=e)
    elif k == "dog":
        add(d, i, "H", "dog", "the dog on its lead", (x - e["reach"] / 48, x + e["reach"] / 48), e=e)
    elif k == "painting":
        add(d, i, "H", "walker", "the painting carried across", lane, 0.5, e=e)
    elif k == "light":          # (there once its flag is set: the stage's lamp after near-catch 3)
        add(d, i, "H", "light", "a swinging lamp", (x - e["amp"] / 48, x + e["amp"] / 48), 0.5,
            e={"after": "flag:" + e["flag"]} if e.get("flag") else e)
    elif k == "foodgull":
        add(d, i, "H", "gull", "gulls that dive at food (only with food in her hands)", lane, e=e)
    elif k in ("balloons", "robot", "low"):
        add(d, i, "S", k, {"balloons": "balloons on the floor", "robot": "the delivery robot (a ride)", "low": "a fort to crawl through"}[k], lane, e=e)
    elif k == "push":
        add(d, i, "S", "push", "a cart to push", (metres(e["min"]), metres(e["max"])), e=e)
    elif k == "breakable" and not e.get("hang"):
        add(d, i, "S", "solid", "a thing to break", (x - 0.4, x + 0.4), e=e)
    elif k == "cat":
        add(d, i, "X", "scene", "a near-catch's floor", SCENES.get(i, (x - 2.5, x + 2.5)), e={"until": "flag:" + i})
    elif k == "person" and e.get("touch"):
        wk = e.get("walk")
        if wk:                  # bounced off him, she sits 0.5 m beyond his round at the most (10f)
            add(d, i, "H", "walker", f"someone walking who bounces her ({e['who']})", (metres(wk["a"]), metres(wk["b"])), 0.5, e=e)
        else:
            add(d, i, "H", "person", f"someone standing who starts her ({e['who']})", (x - 0.2, x + 0.2), 0.5, e=e)
for o, p in objects("vacuum"):
    add(deck_of(o["y"]), o.get("name", "vacuum"), "H", "vacuum", "a vacuum on its round", (metres(p["minX"]), metres(p["maxX"])), ride=RIDE)
# What the data keeps outside `ents` (src/world/topdeck.js, bow.js, lido.js, story.js).
T, B, Li = w["topdeck"], w["bow"], w["lido"]
for f in T["flares"]:           # she jumps back 44 px (`GAGS.flare`); her coming is read 3 m each side (`FLARE`)
    x = metres(f["x"])
    add(deck_of(f["y"]), f["id"], "H", "flare", "a flare", (x - f["half"] / 48, x + f["half"] / 48), 1.0, read=3.0)
for f in T["balls"]:
    x = metres(f["x"])
    add(deck_of(f["y"]), f["id"], "H", "ball", "the court's ball", (min(x, x + f["dir"] * f["reach"] / 48), max(x, x + f["dir"] * f["reach"] / 48)), 0.5)
q = T["shuffle"]             # (54, 2026-12-17: the disc's whole way, from one cue to the other, `SHUFFLE`)
add(deck_of(q["y"]), "shuffleboard", "H", "ball", "the shuffleboard's disc", (metres(q["a"]) + 33 / 48, metres(q["b"]) - 39 / 48), 0.5)
x = metres(T["lady"]["x"])
add(12, "lady_sunbed", "S", "solid", "the old lady on her lounger (a wall until the horn)", (x - T["lady"]["half"] / 48, x + T["lady"]["half"] / 48), e={"until": "flag:horn"})
s = B["steam"]
add(deck_of(s["y"]), s["id"], "H", "puff", "the sauna's steam", (metres(s["x0"]), metres(s["x1"])), 1.0)
add(deck_of(B["siege"]["y"]), "haz_siege", "H", "siege", "the pillow siege", (metres(B["siege"]["x"]) - 1.5, metres(B["siege"]["x"]) + 1.5), e={"until": "flag:catch"})
add(deck_of(B["tag"]["y"]), "haz_tag", "H", "walker", "the kids' game of tag", (metres(B["tag"]["x0"]), metres(B["tag"]["x1"])), 0.5, e={"until": "flag:catch"})
add(deck_of(B["pit"]["y"]), "haz_ballpit", "S", "pit", "the ball pit (a wade)", (metres(B["pit"]["x0"]), metres(B["pit"]["x1"])))
add(deck_of(Li["y"]), "kid_jet", "H", "jet", "the kid's water pistol", (metres(Li["kidA"]), metres(Li["kidB"])), e={"after": "flag:bb5", "until": "flag:kid_fed"})
# Outside (the docstring): the drill's boat comes down over her (`DRILL`; the rescue boat's picture 252 px, she crawls
# out from under it, 15); a gull on a balcony's rail dives at her within 2.6 m (`PerchGull`); a washing line is hopped;
# an occupied balcony sends her back to her own (24).
OUT = lambda y: f"{12 - -(-(y - 416) // 144)} out"
if w.get("drill"):
    D_ = w["drill"]
    cx = metres(D_["x"] + 126)
    add(OUT(D_["y"]), "haz_drill", "H", "drill", "the boat drill (its boat comes down)", (cx - 126 / 48, cx + 126 / 48), 1.0)
BALC = w.get("balcony") or {}
for g in BALC.get("perch", []):
    x = metres(g["x"])
    add(OUT(g["floor"]), g["id"], "H", "gull", "a gull on a rail outside (it dives at her)", (x - 2.6, x + 2.6))
for l in BALC.get("lines", []):
    x = metres(l["x"])
    add(OUT(l["y"]), l["id"], "S", "solid", "a washing line to hop", (x - 0.3, x + 0.3), span=(x - 1.1, x + 1.1))
for o in BALC.get("occupied", []):
    add(OUT(o["y"]), o["id"], "H", "occupied", "an occupied balcony (she goes back)", (metres(o["x0"]), metres(o["x1"])))
for n, f in enumerate(w.get("flashes") or [w["flash"]]):      # (every flash: the studio's first)
    if f.get("show"):
        continue                                               # (only to be seen: nothing for her on the floor)
    add(deck_of(f["y"]), "flash" if not n else f"flash_{deck_of(f['y'])}", "S", "flash", "a photographer's flash (she poses)",
        (metres(f["x0"]), metres(f["x1"])), 0.5, e={"after": f.get("after", ""), "until": f.get("until", "")})

# What is planned and not built yet (`--plan`): measured with the rest.
if "--plan" in sys.argv:
    for q in json.loads(pathlib.Path(sys.argv[sys.argv.index("--plan") + 1]).read_text(encoding="utf-8")):
        add(q["deck"], q["id"], q.get("cls", "H"), q.get("kind", "planned"), q.get("what", ""), q["body"], q.get("pad", 0.0),
            ride=q.get("ride"), read=q.get("read"), e={"after": q.get("after", ""), "until": q.get("until", "")})

# --- The places she stands still, and the doors across the decks ------------------------------------------------
Place = collections.namedtuple("Place", "deck m clear id what after")
BLOCKS = json.loads(next(objects("progression"))[1].get("blocks", "{}"))
places = []


def lifted(lock):
    """When a way's lock is lifted, as a condition ('' always open): a block's own `lift`."""
    if lock and lock.startswith("block:"):
        return (BLOCKS.get(lock.split(":")[1]) or {}).get("lift", "")
    return ""


for o, p in objects("bulkhead"):
    places.append(Place(deck_of(o["y"]), metres(o["x"]), 1.5, o["name"], "a door across the deck", ""))
for o, p in objects("stairs"):
    (fx, fy), (hx, hy) = [(o["x"] + q["x"], o["y"] + q["y"]) for q in o["polyline"]]
    places.append(Place(deck_of(fy), metres(fx), 1.5, o["name"] + ":foot", "a stairs' foot", lifted(p.get("lock"))))
    places.append(Place(deck_of(hy), metres(hx), 1.5, o["name"] + ":head", "a stairs' head", lifted(p.get("lock"))))
for o, p in objects("lift"):
    for d in str(p.get("decks", "")).split(","):
        if d:
            places.append(Place(int(d), metres(o["x"]), 1.5, f"{o['name']}:{d}", "a lift", ""))
for o, p in objects("trunk"):
    for fl in str(p.get("floors", "")).split(","):
        if fl:
            places.append(Place(deck_of(int(fl)), metres(o["x"]), 2.0, f"{o['name']}:{deck_of(int(fl))}", "a trunk's door (she steps out of it)", ""))
for r in w["rooms"]:
    for door in r["doors"]:
        if door.get("outRoute", "inside") == "inside":
            cp = bool(r.get("checkpoint"))
            places.append(Place(deck_of(door["outY"]), metres(door["outX"]), 2.0 if cp else 1.5, "room:" + r["id"],
                                "a room's door, a checkpoint" if cp else "a room's door", ""))
E_KINDS = {"hammock": "the walkway's hammock (she reads there)", "quirk": "something E acts on", "source": "a thing to take up", "delivery": "a delivery's door", "picture": "a photo's slot",
           "jackpot": "the jackpot machine", "shelf": "the Library's shelf", "lookout": "a look-out", "porthole": "a porthole",
           "opendoor": "a door to open", "knitter": "the knitter", "deskflags": "the desk's flags", "item": "a thing to find (its close-up)"}
for e in w["ents"]:
    if "x" not in e or "y" not in e or area(e) is None:
        continue
    d, x = area(e), metres(e["x"])
    if e["kind"] == "checkpoint":
        places.append(Place(d, x, 2.0, e["id"], "a checkpoint (she steps out of it)", ""))
    elif e["kind"] in E_KINDS:
        places.append(Place(d, x, 1.5, e["id"], E_KINDS[e["kind"]], e.get("after") or ""))
    elif e["kind"] == "person" and e.get("bubble"):
        places.append(Place(d, x, 1.5, e["id"], f"someone with a wish ({e['who']})", e.get("after") or ""))
for c in w["library"]["chairs"]:
    places.append(Place(6, metres(c["x"]), 1.5, f"chair:{metres(c['x'])}", "a reading chair", ""))


# --- The faults ---------------------------------------------------------------------------------------------------
def region_n(c):
    return int(c.split(":")[1]) if c.startswith("region:") else None


def never_together(a_until, b_after):
    """Whether what goes at `a_until` is gone before what comes at `b_after` is there."""
    if not a_until or not b_after:
        return False
    if a_until == b_after:
        return True
    ra, rb = region_n(a_until), region_n(b_after)
    return ra is not None and rb is not None and rb >= ra


def together(a, b):
    return not (never_together(a.until, b.after) or never_together(b.until, a.after))


def overlap(p, q):
    return min(p[1], q[1]) - max(p[0], q[0])


def faults():
    out = []            # (key, deck, text)
    by_deck = collections.defaultdict(list)
    for t in things:
        by_deck[t.deck].append(t)
    for deck, ts in sorted(by_deck.items(), key=lambda kv: str(kv[0])):
        ts.sort(key=lambda t: t.span)
        for i, a in enumerate(ts):
            for b in ts[i + 1:]:
                if not together(a, b) or frozenset((a.id, b.id)) in TOGETHER:
                    continue
                o = overlap(a.span, b.span)
                if o > 0.05 and "X" not in (a.cls, b.cls):
                    out.append((f"pair:{a.id}|{b.id}", deck, f"pair  {a.id} [{a.span[0]:.1f}-{a.span[1]:.1f}] and {b.id} [{b.span[0]:.1f}-{b.span[1]:.1f}] share {o:.1f} m of floor"))
                elif o > 0.05:
                    s, t = (a, b) if a.cls == "X" else (b, a)
                    out.append((f"scene:{s.id}|{t.id}", deck, f"scene {t.id} [{t.span[0]:.1f}-{t.span[1]:.1f}] on {s.id}'s floor [{s.span[0]:.1f}-{s.span[1]:.1f}]"))
                for s, t in ((a, b), (b, a)):
                    if s.ride and t.kind in BLOCKS_A_RIDE and overlap(s.ride, t.body) > 0.05 and overlap(s.span, t.span) <= 0.05:
                        out.append((f"ride:{s.id}|{t.id}", deck, f"ride  {t.id} ({t.kind}, {t.body[0]:.1f}-{t.body[1]:.1f}) within {RIDE} m of {s.id} [{s.span[0]:.1f}-{s.span[1]:.1f}]"))
                    if s.read and overlap(s.read, t.span) > 0.05 and overlap(s.span, t.span) <= 0.05 and t.cls != "X":
                        out.append((f"read:{s.id}|{t.id}", deck, f"read  {t.id} [{t.span[0]:.1f}-{t.span[1]:.1f}] within 3 m of the flare {s.id} ({s.body[0]:.1f}-{s.body[1]:.1f})"))
        for t in ts:
            if t.cls == "X":
                continue
            for pl in places:
                if pl.deck != deck or pl.id == t.id or overlap(t.span, (pl.m - pl.clear, pl.m + pl.clear)) <= 0.05:
                    continue
                if never_together(t.until, pl.after):
                    continue
                out.append((f"near:{t.id}|{pl.id}", deck, f"near  {t.id} [{t.span[0]:.1f}-{t.span[1]:.1f}] within {pl.clear} m of {pl.what} ({pl.id}, {pl.m:.1f} m)"))
    return out


# --- The walks ----------------------------------------------------------------------------------------------------
def room_door(rid):
    return metres(next(r for r in w["rooms"] if r["id"] == rid)["doors"][0]["outX"])


SM = room_door("smcabin")
# (name, the story's state at that moment or None for "whenever", the legs (deck, from, to) in her order, her load)
WALKS = [
    ("Region 1: her door to near-catch 1, by deck 5", (1, ()), [(3, 90.0, 95.6), (4, 95.6, 75.3), (5, 79.0, 250.6)], ""),
    ("Region 1: back with the lunch to the gangway", (1, ("bb1",)), [(5, 249.4, 79.0), (4, 75.3, 66.2)], "the lunch"),
    # (Its two other ways down, all three flights being open: the user, 2026-11-29, "Deck 4, when I come back with the
    # lunch, is also very empty"; "at least two ways should still be manageable".)
    ("Region 1: back with the lunch, down the midship stairs", (1, ("bb1",)), [(5, 249.4, 107.0), (4, 103.3, 66.2)], "the lunch"),
    ("Region 1: back with the lunch, down the aft stairs", (1, ("bb1",)), [(5, 249.4, 199.0), (4, 195.3, 66.2)], "the lunch"),
    ("Region 1 to 2: the gangway to the midships trunk", (2, ("bb1", "lunch")), [(4, 66.2, 125.2)], ""),
    ("Region 2: deck 6 from the trunk to near-catch 2", (2, ("bb1", "lunch")), [(6, 125.2, 195.0)], ""),
    ("Region 3: the theatre to near-catch 3", (3, ("bb1", "lunch", "bb2")), [(6, 195.0, 250.7)], ""),
    ("Region 3: his pills, deck 4 aft and up by the aft stairs", (3, ("bb1", "lunch", "bb2", "bb3")), [(4, 240.2, SM), (4, SM, 195.3), (6, 195.3, 249.0)], "the pills (from his cabin on)"),
    # (Deck 4 end to end, everything open: part 11's third round, step 3b, "the deck 4 walk end to end".)
    ("Deck 4 end to end (by region 3)", (3, ("bb1", "lunch", "bb2", "bb3")), [(4, 23.3, 251.3)], ""),
    ("Region 3: deck 7 forward to Magnum's trunk", (3, ("bb1", "lunch", "bb2", "bb3", "pills")), [(6, 249.0, 195.3), (7, 199.0, 118.2)], ""),
    ("Region 4: deck 9's corridor", None, [(9, 110, 194)], ""),
    ("Region 5: deck 8 forward", None, [(8, 21, 74)], ""),
    ("Region 6: deck 11", None, [(11, 82, 102), (11, 110, 160), (11, 160, 194), (11, 202, 244)], "the cone, the canister, the coffee"),
    ("Region 8: deck 12 aft of Champs", None, [(12, 110, 146), (12, 146, 164), (12, 164, 194), (12, 202, 220)], "the cocktail, the cake, the coffee"),
    ("Region 9: the bow's decks", None, [(12, 31, 74), (7, 21, 74), (10, 40, 74), (11, 29, 74), (9, 24, 74)], ""),
    ("Region 7's hallways (optional)", None, [(8, 110, 194), (8, 202, 251), (9, 202, 249), (10, 110, 194), (10, 202, 247)], "the vase, the pillows, the tea"),
    # (Plan-the-rest §7f, the fill for the whole ship, step 1: what the measure had not walked.)
    ("Champs (deck 12)", None, [(12, 82, 110)], ""),
    ("The atriums of decks 8 to 10 (74 to 110 m)", None, [(8, 74, 110), (9, 74, 110), (10, 74, 110)], ""),
    ("Outside: the promenade (deck 6)", None, [("6 out", 100, 231)], ""),
    ("Outside: the boat walkway (deck 7)", None, [("7 out", 100, 231)], ""),
    ("Outside: the balcony rows (decks 8 to 10)", None, [("8 out", 63, 245), ("9 out", 63, 245), ("10 out", 63, 245)], ""),
]


def holds(cond, state):
    """Whether a condition of the data is true in a walk's state (region, flags)."""
    region, flags = state
    for part in cond.split("&"):
        neg, part = part.startswith("!"), part.lstrip("!")
        if part.startswith("region:"):
            v = region >= int(part.split(":")[1])
        elif part.startswith("flag:"):
            v = part.split(":")[1] in flags
        else:
            v = part in flags
        if v == neg:
            return False
    return True


def there(t, state):
    if state is None:
        return True
    return (not t.after or holds(t.after, state)) and (not t.until or not holds(t.until, state))


# The rest of what a walk has: I something E acts on, R a pickup, F someone who does nothing.
points = []
for e in w["ents"]:
    if "x" not in e or "y" not in e or area(e) is None:
        continue
    d, x, k = area(e), metres(e["x"]), e["kind"]
    cond = {"after": e.get("after") or "", "until": e.get("until") or ""}
    if k == "person" and not e.get("touch"):
        points.append((d, x, "I" if e.get("bubble") else "F", e["id"], cond))
    elif k in E_KINDS and k != "item":
        points.append((d, x, "I", e["id"], cond))
    elif k in ("tangerine", "item"):
        points.append((d, x, "R", e["id"], cond))
for r in w["rooms"]:
    for door in r["doors"]:
        if door.get("outRoute", "inside") == "inside":
            points.append((deck_of(door["outY"]), metres(door["outX"]), "I", "room:" + r["id"], {"after": "", "until": ""}))
for c in w["library"]["chairs"]:
    points.append((6, metres(c["x"]), "I", "chair", {"after": "", "until": ""}))


def walk_rows(name, state, legs):
    """The things of a walk in her order: (floor walked to its near edge, floor walked to its far edge, thing, leg)."""
    rows, walked, met = [], 0.0, set()
    for deck, a, b in legs:
        lo, hi, d = min(a, b), max(a, b), (1 if b >= a else -1)
        for t in things:
            # (Once a walk: a thing whose span reaches over two of its legs is met where she first comes to it.)
            if t.deck != deck or t.id in met or not there(t, state) or overlap(t.span, (lo, hi)) <= 0:
                continue
            met.add(t.id)
            near, far = (t.span[0], t.span[1]) if d > 0 else (t.span[1], t.span[0])
            near, far = min(max(near, lo), hi), min(max(far, lo), hi)
            rows.append((walked + abs(near - a), walked + abs(far - a), t, (deck, a, b)))
        walked += hi - lo
    rows.sort(key=lambda r: (r[0], r[1]))
    return rows, walked


def measure(name, state, legs):
    rows, floor = walk_rows(name, state, legs)
    obst = [r for r in rows if r[2].cls != "X"]
    gaps, at = [], 0.0
    for near, far, t, leg in rows:          # (a scene's floor ends a gap too: something happens there)
        gaps.append((max(0.0, near - at), at, near))
        at = max(at, far)
    gaps.append((floor - at, at, floor))
    c = collections.Counter()
    for deck, a, b in legs:
        lo, hi = min(a, b), max(a, b)
        for d, x, cls, i, cond in points:
            if d == deck and lo <= x <= hi and (state is None or ((not cond["after"] or holds(cond["after"], state)) and (not cond["until"] or not holds(cond["until"], state)))):
                c[cls] += 1
    return dict(rows=rows, floor=floor, H=sum(1 for r in obst if r[2].cls == "H"), S=sum(1 for r in obst if r[2].cls == "S"),
                longest=max(gaps), empty=[g for g in gaps if g[0] > 26], I=c["I"], R=c["R"], F=c["F"])


def kind_of_gap(g):
    return "" if g < 3 else "(a rush)" if g < 8 else "(steady)" if g < 14 else "(a breath)" if g <= 26 else "<< EMPTY"


def print_walks(decks):
    for name, state, legs in [(n, s, l) for n, s, l, _ in WALKS]:
        if decks and not any(d in decks for d, _, _ in legs):
            continue
        M = measure(name, state, legs)
        print(f"\n=== {name}  ({M['floor']:.0f} m" + (f"; region {state[0]}, done: {', '.join(state[1]) or 'nothing'}" if state else "; whenever") + ")")
        print("    legs: " + "; ".join(f"deck {d} {a:g} to {b:g} m" for d, a, b in legs))
        print(f"    {'gap':>6}  {'deck':>4} {'from':>6} {'to':>6}  cls  id                     what")
        at = 0.0
        for near, far, t, (deck, a, b) in M["rows"]:
            if decks and deck not in decks:
                at = max(at, far)
                continue
            g = max(0.0, near - at)
            n0, n1 = (t.span if b >= a else t.span[::-1])
            when = " ".join(x for x in (t.after and f"after {t.after}", t.until and f"until {t.until}") if x)
            print(f"    {g:6.1f}  {deck:>4} {n0:6.1f} {n1:6.1f}   {t.cls}   {t.id:22} {t.what}" + (f"  [{when}]" if when else "") + f"  {kind_of_gap(g)}")
            at = max(at, far)
        if not decks:
            print(f"    {M['floor'] - at:6.1f}  to the walk's end  {kind_of_gap(M['floor'] - at)}")


def print_table():
    print(f"{'the walk':58} {'floor':>6} {'hits':>4} {'in way':>6} {'a thing every':>13} {'longest gap':>11} {'empty':>5} {'E':>3} {'pick':>4} {'idle':>4}  load")
    for name, state, legs, load in WALKS:
        M = measure(name, state, legs)
        n = M["H"] + M["S"]
        every = f"{M['floor'] / n:.0f} m" if n else "-"
        print(f"{name:58} {M['floor']:5.0f}m {M['H']:4} {M['S']:6} {every:>13} {M['longest'][0]:9.1f} m {len(M['empty']):5} {M['I']:3} {M['R']:4} {M['F']:4}  {load}")
    print("  (hits: can hit her; in way: stands or moves in her way, no hit; empty: gaps over 26 m; E: answers E;"
          " pick: pickups; idle: people who do nothing)")


def print_free():
    for deck in sorted({t.deck for t in things}, reverse=True):
        ext = L.EXTENT.get(deck)
        if not ext:
            continue
        taken = [t.span for t in things if t.deck == deck] + [(p.m - p.clear, p.m + p.clear) for p in places if p.deck == deck]
        taken = sorted((max(ext[0], a), min(ext[1], b)) for a, b in taken if b > ext[0] and a < ext[1])
        free, cur = [], ext[0]
        for a, b in taken:
            if a - cur >= 4:
                free.append((cur, a))
            cur = max(cur, b)
        if ext[1] - cur >= 4:
            free.append((cur, ext[1]))
        print(f"deck {deck:2}: " + ", ".join(f"{a:.1f}-{b:.1f} ({b - a:.0f} m)" for a, b in free))


# --- As before 2026-11-29: per deck, the longest walk with nothing to do and the longest without a reward -----------
def print_decks(every):
    reward = {"tangerine", "item", "picture", "engraving", "quirk", "jackpot", "keep", "dog"}     # (the dog's: its owner's tennis ball)
    beat = {"swingdoor", "sprinkler", "trays", "dnd", "spill", "wet", "queue", "darter", "stack", "gull", "foodgull", "robot",
            "light", "low", "breakable", "rounds", "opendoor", "push", "solid", "dolly", "roller", "fetcher", "skimmer", "climb",
            "source", "cat", "checkpoint"}
    limits = {"beat": 20, "reward": 30}
    rows = collections.defaultdict(list)            # deck -> [(m, class)]
    for e in w["ents"]:
        if "y" not in e or "x" not in e or e.get("route", "inside") != "inside":
            continue
        k, d = e["kind"], deck_of(e["y"])
        if k == "person":
            if e.get("touch") or e.get("bubble") or e.get("walk"):
                rows[d].append((metres(e["x"]), "beat"))
        elif k in reward:
            rows[d].append((metres(e["x"]), "reward"))
        elif k in beat:
            rows[d].append((metres(e["x"]), "beat"))
    for r in w["rooms"]:
        for door in r["doors"]:
            if door.get("outRoute", "inside") == "inside":
                rows[deck_of(door["outY"])].append((metres(door["outX"]), "reward"))
    for o, p in objects("vacuum"):
        rows[deck_of(o["y"])].append((metres(o["x"]), "beat"))
    for deck in sorted(rows, reverse=True):
        ext = L.EXTENT.get(deck)
        if not ext:
            continue
        beats = sorted(mm for mm, _ in rows[deck])
        rewards = sorted(mm for mm, c in rows[deck] if c == "reward")
        line = [f"deck {deck:2}"]
        for name, pts in (("beat", beats), ("reward", rewards)):
            edges = [ext[0]] + pts + [ext[1]]
            gaps = sorted(((b - a, a, b) for a, b in zip(edges, edges[1:])), reverse=True)
            g, a, b = gaps[0]
            line.append(f"longest without a {name}: {g:5.1f} m ({a:.0f} to {b:.0f})")
            if every:
                for g, a, b in gaps:
                    if g > limits[name]:
                        print(f"deck {deck:2}: no {name} for {g:5.1f} m, {a:6.1f} to {b:6.1f}")
        print("   ".join(line))


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--plan" in args:
        del args[args.index("--plan"):args.index("--plan") + 2]
    decks = {int(a) for a in args if a.isdigit()}
    found = faults()
    if "--write-built" in args:
        BUILT_FILE.write_text(json.dumps({
            "note": "What tools/check_corridors.py found on the ship as built before the third round (docs/plan-the-rest.md §7f), "
                    "2026-11-29: not listed as new. Written once, on purpose (--write-built); never to hide a new fault.",
            "keys": sorted(k for k, _, _ in found)}, indent=1) + "\n", encoding="utf-8")
        print(f"{len(found)} written to {BUILT_FILE.name}")
        sys.exit(0)
    built = set(json.loads(BUILT_FILE.read_text(encoding="utf-8"))["keys"]) if BUILT_FILE.exists() else set()
    new = [f for f in found if f[0] not in built]
    faults_new = [f for f in new if f[0].split(":")[0] in FAULTS]
    notes_new = [f for f in new if f[0].split(":")[0] not in FAULTS]
    if "--decks" in args or "--all" in args:
        print_decks("--all" in args)
        sys.exit(0)
    if "--free" in args:
        print_free()
        sys.exit(0)
    if "--walks" in args:
        print_walks(decks)
    else:
        print_table()
    print()
    if "--built" in args:
        old = [f for f in found if f[0] in built and (not decks or f[1] in decks)]
        print(f"built before 2026-11-29: {len(old)}")
        for _, deck, text in old:
            print(f"  deck {deck:2}: {text}")
    else:
        kinds = collections.Counter(k.split(":")[0] for k, _, _ in found if k in built)
        print(f"built before 2026-11-29, not listed ({sum(kinds.values())}: " + ", ".join(f"{n} {k}" for k, n in sorted(kinds.items())) + "; --built lists them)")
    print(f"NEW: {len(faults_new)}" + ("" if faults_new else "  (none: nothing new breaks another thing's sequence)"))
    for _, deck, text in faults_new:
        print(f"  deck {deck:2}: {text}")
    if notes_new:
        print(f"new notes, each a choice to say in the walk's preview: {len(notes_new)}")
        for _, deck, text in notes_new:
            print(f"  deck {deck:2}: {text}")
    sys.exit(1 if faults_new else 0)
