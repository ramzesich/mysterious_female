"""The world of the plan as the game reads it: maps/world.json, built from tools/population.py with
the map builder's positions (called by tools/build_ship_map.py). Rooms behind doors, checkpoints,
tangerines, pickups, Bumbot's beats, switches, the outside route's platforms and walls (the boat
walkway, the balconies and their partitions), the posts she climbs, ladders between routes, the
funnel's top.
"""

import json

import build_ship_map as B
from wash_levels import frame as wash_frame
from population import (BINOCULARS, DUSTERS, HOSES, READERS)
from population import (BEDSHEETS, BLENDERS, BLASTS, CARPENTERS, DINERS, WASHIE, DARTERS, LAMPS, DND, GLIMPSE_BALCONY, LINEN, LOWS, OPENDOORS, HIDERS, HURRIES, SHUTTLES, SOFAS, SPORTSBARS, STAIRFANS, TOWELCARTS, SIEGES, SPARKERS, SPRINKLERS, STACKS, SWINGDOORS, TECHS, WADES, SLEEPERS, DOORJETS, TOWELWARS, CARDSHARPS, CORKS, PIANIST, MAGNUMS_SITTERS, TARPS, CONGAS, CHOIRS, HAMMOCKS, DOLLIES, PERFUMES, PEOPLE)
from population import FLASHES, FOODGULLS, LIDO, MOPS, PLATFORMS, QUEUES, TRAYS, WETS
from population import BALCONY_CPS, BALCONY_SET, DRILL, GUSTS, OCCUPIED, PERCH, ROUNDS, WALKWAY_PERCH, WALKWAY_RAIL
from population import BALLS, COURT, FLARES, FLOCK_BIRDS, FLOCK_LIFT, FLOCKS, FUNNEL_TOP, LADY, SHRIMP, SUNDECK, TERRACE
from population import OWL_GULL, BOW, FINALE, PROM_AFT
from population import BLISS_DOOR_M, BREAKFASTS, CLIMB, DESK_FLAGS, DOGS, KEEPS, KNITTER, ROLLERS, SKIMMERS
from population import (BEAT_LIFT, DELIVERIES, BEATS, BREAKABLES, CATCH_M, CHECKPOINTS, LAMPS_LOWER, CHIPS, FLAG_GIVES, FLASH,
                        POSTS, GULLS, ITEMS, JACKPOTS, CLAW_MACHINES, HAT_PAIR, SNEEZER, BARBELLS, WRONG_COLOUR, POPCORN, BALLOON_DRIFT, GALLERY_PAINTING, LIBRARY, LIGHTS, LOOKOUTS, PEOPLE, PORTHOLES, PROPS, PUSHABLES, PUSH_MORE, PUSH_WALL, QUIRKS, ROBOTS, ROOMS, SHAFT, SIGNS,
                        SEAT_SPOTS, SEATS, PICTURES, ENGRAVING, SOLIDS, SOURCES, STAGE, SWITCHES, TANGERINES, TANGERINE_NUDGE, TRAPDOOR_LANDS, TRAPDOOR_M)
from ship_layout import CHAPEL, EXTENT, FUNNEL, LINEN_ROOM, OUR_CABIN, PROMENADE, VENUES

OUTSIDE = "promenade"       # the game's name for the outside route (deck 6's promenade came first)
ROOM_DOOR_X = 59            # a room's door, in from its left edge (the drawings agree)
PARTITION_H = B.PARTITION_H  # a balcony partition: a panel to the recess's ceiling
RAIL_H = B.BALCONY_RAIL_H     # the front's rail over the balcony's floor
DOORWAY = 89                # a balcony's open doorway, px aft of its forward partition's face
CLEAR = (30, 95)            # a balcony's furniture and towels stand between these, clear of where she comes in round a partition
UNIT = 125                  # a balcony, px
END_COVER = 40              # the side drawn over her past a row of balconies' end, px (her picture reaches past her body)
CLIMB_COLUMN = 219.23        # the walkway's one column she climbs to deck 8 (under its partition; the user, 2026-12-06, "CS")


STACK_DOOR_NUDGE, STACK_DOOR_REACH = 8, 100


def nudged(deck, x):
    """A cabin door's x, moved toward a towel stack within `STACK_DOOR_REACH` px of it."""
    for sdeck, m in STACKS.values():
        sx = B.exact_x(m)
        if sdeck == deck and abs(sx - x) < STACK_DOOR_REACH:
            return x + (STACK_DOOR_NUDGE if sx > x else -STACK_DOOR_NUDGE)
    return x


def cabin_slots(deck):
    """Every cabin door's x on a deck's corridors (the builder's own layout: one every 192 px)."""
    xs = []
    for d, a, b, _name, kind in VENUES:
        if d != deck or kind != "cabins":
            continue
        cols = [c for c in range(B.col(a), B.col(b))
                if B.covered(deck, B.metres(c)) and not B.in_structure(deck, c) and not B.in_end_wall(deck, c)]
        runs = []
        for c in cols:
            if runs and runs[-1][1] == c:
                runs[-1][1] = c + 1
            else:
                runs.append([c, c + 1])
        for c0, c1 in runs:
            xs += [x + 17 for x in range(c0 * B.TILE + 60, c1 * B.TILE - 30, 192)]
    # (A cabin door beside a towel stack stands `STACK_DOOR_NUDGE` px nearer to it, so that the fallen heap lies plainly
    # across its frame's foot: at the rhythm's place its top towels ended on the frame's edge and read as behind the door,
    # the user, 2026-11-26. The ship scene's `drawCabinDoors` keeps the same rule.)
    xs = [nudged(deck, x) for x in xs]
    return xs


def slot_x(deck, m):
    """The cabin door nearest to `m` on `deck`."""
    return min(cabin_slots(deck), key=lambda x: abs(x - B.x_of(m)))


def lift_of(what):
    """Px up: a number, or the height of the atlas piece something rests on."""
    if isinstance(what, str):
        art = json.loads((B.ROOT / "assets" / "ship" / "ship.json").read_text(encoding="utf-8"))["frames"]
        return art[what]["frame"]["h"]
    return what


def route_of(name):
    return OUTSIDE if name == "outside" else name


def balcony_units():
    """Each balcony drawn on the shell (deck, x of its forward partition), from the builder's run."""
    return sorted(set(B.BALCONY_UNITS))


def shaft_geometry():
    """The shaft's places in the world (population `SHAFT`; tools/build_shaft.py draws it by the same numbers): from the
    linen room's forward wall (`wallX`) its mouth reaches into the room to `mouthX`, its floor (`upper`) level with the
    laundry cart's rim; the slope from `slopeTop` down to `slopeFoot`; the run in the slab between the decks (`lower`,
    deck 8's ceiling line) forward to the dead end `x0`; the grilles in its floor, the last one (`exitX`) the way out,
    straight down onto deck 8's floor (`dropY`). `x1`: the aft end of her floor, the parked cart's."""
    x0r = slot_x(LINEN_ROOM["deck"], LINEN_ROOM["m"]) - LINEN_ROOM["door_x"]
    upper = B.floor_y(SHAFT["deck"]) - LINEN["cart_top"]
    exit_x = round(B.exact_x(SHAFT["m_out"]))
    cart = x0r + PUSHABLES["cart_linen"][2]
    return dict(x0=exit_x - SHAFT["end"], x1=cart + 22, roomX=x0r, wallX=x0r + SHAFT["mouth"][0], mouthX=x0r + SHAFT["mouth"][1],
                upper=upper, lower=upper + SHAFT["drop"], floor=upper + SHAFT["drop"], height=SHAFT["height"],
                slopeTop=x0r + SHAFT["slope"][0], slopeFoot=x0r + SHAFT["slope"][1],
                exitX=exit_x, dropX=exit_x, dropY=B.floor_y(SHAFT["drop_deck"]), deck=SHAFT["deck"], dropDeck=SHAFT["drop_deck"],
                grilles=[dict(x=round(B.exact_x(m)), what=what) for m, what in SHAFT["grilles"]],
                # (Its joints, a flange every 2 m from just forward of the way out: tools/build_shaft.py draws them there.)
                joints=list(range(exit_x - 50, x0r + SHAFT["slope"][1] - 30, 96)), spiders=SHAFT["spiders"])


def nearest_balcony(deck, x):
    return min((ux for d, ux in balcony_units() if d == deck), key=lambda ux: abs(ux + 6 + (UNIT - 6) / 2 - x))


def build_world():
    rooms, ents = [], []
    room_x0 = {}        # room id -> its drawing's left edge
    room_floor = {}

    def lock(spec):
        return B.lock_text(spec) if spec else ""

    # The rooms built before the plan keep their own code in the game; things in them are placed
    # from their left edge all the same.
    room_x0["cabin"] = slot_x(OUR_CABIN["deck"], OUR_CABIN["m"]) - ROOM_DOOR_X
    room_floor["cabin"] = B.floor_y(OUR_CABIN["deck"])
    room_x0["linen"] = slot_x(LINEN_ROOM["deck"], LINEN_ROOM["m"]) - LINEN_ROOM["door_x"]
    room_floor["linen"] = B.floor_y(LINEN_ROOM["deck"])
    room_x0["chapel"] = B.exact_x(CHAPEL["m"]) - ROOM_DOOR_X
    room_floor["chapel"] = B.floor_y(CHAPEL["deck"])

    for r in ROOMS:
        deck = r["deck"]
        door = slot_x(deck, r["m"]) if r.get("slot") else B.exact_x(r["m"])
        x0 = door - r.get("door_x", ROOM_DOOR_X)
        floor = B.floor_y(deck)
        room_x0[r["id"]], room_floor[r["id"]] = x0, floor
        doors = [dict(id=r["id"], x=door, outX=door, outY=floor, outRoute=route_of(r.get("route", "inside")),
                      kind=r.get("door", "crew"), plate=r.get("plate", ""), plateSide=r.get("plate_side", 1),
                      plateUp=bool(r.get("plate_up")), **({"plateStyle": r["plate_style"]} if "plate_style" in r else {}),
                      **({"plateLift": r["plate_lift"]} if "plate_lift" in r else {}),
                      lock=lock(r.get("lock")))]
        for i, d in enumerate(r.get("doors", [])):
            if d["to"] == "outside":
                ux = nearest_balcony(d["deck"], door)
                # (The middle of the doorway in the balcony's picture with its door slid open: assets/ship/balconies/.)
                out_x, out_y = ux + DOORWAY, B.floor_y(d["deck"])
            else:
                out_x = slot_x(d["deck"], d["m"]) if d.get("slot") else B.exact_x(d["m"])
                out_y = B.floor_y(d["deck"])
            doors.append(dict(id=f"{r['id']}-{i + 2}", x=x0 + d["x"], outX=out_x, outY=out_y, outRoute=route_of(d["to"]),
                              kind=d.get("door", "crew"), plate=d.get("plate", ""), lock=lock(d.get("lock"))))
        rooms.append(dict(id=r["id"], deck=deck, x0=x0, floor=floor, width=r["width"], look=r["look"],
                          art=(B.ROOT / "assets" / "ship" / "rooms" / f"{r['id']}.png").exists(),
                          front=(B.ROOT / "assets" / "ship" / "rooms" / f"{r['id']}-front.png").exists(),
                          needs=r.get("needs", ""), checkpoint=r.get("checkpoint", ""), doors=doors,
                          **({"mirror": r["mirror"]} if "mirror" in r else {}),
                          # (Its window panes, x y w h in its picture: their glass is clear there and the live sea and sky
                          # show behind it, as in cabin 8206; the user, 2026-11-24.)
                          **({"windows": [list(w) for w in r["windows"]]} if "windows" in r else {})))

    # The shaft, at its true place and length (the user, 2026-11-23: it was drawn shorter than its way, over the atrium).
    duct = shaft_geometry()

    def spot(where, at):
        """(x, y, route) of a thing on a deck at `at` m, or in a room `at` px from its left edge (in
        the shaft: px forward along its run from the slope's foot)."""
        if where == "funnel":
            return B.exact_x(at), funnel_top()["y"], "inside"
        if where == "duct":
            return duct["slopeFoot"] - at, duct["lower"], "duct"
        # Outside: the promenade's deck, the boat walkway over it.
        if where in ("prom", "walkway"):
            return B.exact_x(at), B.floor_y(6 if where == "prom" else 7), OUTSIDE
        # On a balcony of deck 8, 9 or 10 ("b8"...).
        if isinstance(where, str) and where[0] == "b" and where[1:].isdigit():
            return B.exact_x(at), B.floor_y(int(where[1:])), OUTSIDE
        if isinstance(where, str):
            return room_x0[where] + at, room_floor[where], where
        return B.exact_x(at), B.floor_y(where), "inside"

    for cid, (deck, m, route, slot, door) in CHECKPOINTS.items():
        x = slot_x(deck, m) if slot else B.exact_x(m)
        cp = dict(kind="checkpoint", id=cid, x=x, y=B.floor_y(deck), route=route_of(route))
        if cid in LAMPS_LOWER:
            cp["lower"] = LAMPS_LOWER[cid]
        if door and door.startswith("trunk:"):
            # (Over a trunk's own door, at its x: the lamp only, above its arrows.)
            cp.update(x=B.x_of(m), trunk=door[6:])
        elif door and door.startswith("door:"):
            # (Over a room's door, at its middle: the lamp only, as a room's own checkpoint.)
            d = next(d for r in rooms for d in r["doors"] if d.get("id") == door[5:])
            cp.update(x=d["outX"], over=True)
        elif door and door.startswith("wall:"):
            # (On the outer face of the wall across the deck, over its door: the lamp in profile, at this metre, which she
            # passes and comes back to a step from.)
            cp["wall"] = B.exact_x(float(door[5:])) - x
        elif door:
            cp["door"] = door
        ents.append(cp)
    # On the balconies: at each ajar balcony door, a lamp over it.
    for cid, rid in BALCONY_CPS.items():
        d = next(d for r in rooms if r["id"] == rid for d in r["doors"] if d["kind"] == "balcony")
        ents.append(dict(kind="checkpoint", id=cid, x=d["outX"], y=d["outY"], route=OUTSIDE, bare=True))

    for tid, (where, at, count, on, needs) in TANGERINES.items():
        outside = on == "out"
        x, y, route = spot(where, at)
        if outside:
            x = nearest_balcony(where, x) + 40
            route = OUTSIDE
        if tid in SEATS:
            # On its seat (`SEATS`): the piece, put there by the world or already the map's, and each tangerine where the
            # piece's picture has room for it.
            piece, m, dx, up, own, *opts = SEATS[tid]
            px = B.exact_x(m) + dx
            # (`spots`: this seat's own, where the piece's are not the ones wanted.)
            own_opts = dict(opts[0]) if opts else {}
            spots = own_opts.pop("spots", None) or SEAT_SPOTS[piece]
            assert len(spots) >= count, tid
            if own:
                ents.append(dict(kind="prop", id=f"seat_{tid}", x=px, y=y, route=route, frame=f"{piece}-bg", dy=up,
                                 **own_opts))
            for k in range(count):
                sx, sy = spots[k]
                ents.append(dict(kind="tangerine", id=tid if count == 1 else f"{tid}#{k}", x=px + sx, y=y, route=route,
                                 on=up + sy, needs=needs or "", first=k == 0))
            continue
        nudge = dict(zip(("nx", "ny"), TANGERINE_NUDGE[tid])) if tid in TANGERINE_NUDGE else {}
        for k in range(count):
            ents.append(dict(kind="tangerine", id=tid if count == 1 else f"{tid}#{k}", x=x + k * 9 - (count - 1) * 4, y=y,
                             route=route, on="table" if on in ("table", "out") else int(on), needs=needs or "",
                             first=k == 0, **nudge))

    for iid, (where, at, what, needs, *on) in ITEMS.items():
        x, y, route = spot(where, at)
        # `on`: px up, on a piece already there (a table); else on a side table of its own.
        # (`from`: px up she must stand to take it, and only there: the plant on the maid's windowsill, from
        # her bed; any other thing more than 40 px up is hers only from up there.
        # `cover`: (piece, m, px) the piece of furniture it is in, at m, whose lowest px rows (its near
        # part) are drawn again in front of it: the diary in its seat, its foot under the near arm.)
        opts = on[2] if len(on) > 2 else {}
        cover = opts.get("cover")
        ents.append(dict(kind="item", id=iid, x=x, y=y, route=route, what=what, needs=needs or "",
                         on=on[0] if on else None, frame=on[1] if len(on) > 1 else "", **({"from": opts["from"]} if "from" in opts else {}),
                         # (`holding`: E takes it with Bumbot in her arms too: book 15, on the way home, the user.)
                         **({"holding": True} if opts.get("holding") else {}),
                         # (`hang`: its picture reaches that many px under what it lies on: the feather toy's cord over its shelf's end.)
                         **({"hang": opts["hang"]} if "hang" in opts else {}),
                         # (`flip`: its picture mirrored: the feather toy on the air hockey table, its cord off the forward end.)
                         **({"flip": True} if opts.get("flip") else {}),
                         **({"until": opts["until"]} if "until" in opts else {}),
                         cover=dict(frame=cover[0], x=B.exact_x(cover[1]), rows=cover[2]) if cover else None))

    for pid, d in PEOPLE.items():
        x, y, route = spot(*d["at"])
        e = dict(kind="person", id=pid, x=x, y=y, route=route, who=d["who"], face=d.get("face", 1),
                 idle=d.get("idle", ""), cycle=d.get("cycle", []), layer=d.get("layer", ""), until=d.get("until", ""), after=d.get("after", ""),
                 pose=d.get("pose", ""), still=d.get("still", ""), dy=d.get("dy", 0), hear=d.get("hear", ""))
        # (`in_way`: in her way, in full colour, though what stops her is not their own body (src/highlight.js's `inHerWay`);
        # `wash_by`: their place's wash times this, for people out of her way whose place's wash is too strong for them.)
        if d.get("in_way"):
            e["inWay"] = True
        if "wash_by" in d:
            e["washBy"] = d["wash_by"]
        if "walk" in d:
            a, b, v, *clip = d["walk"]
            e["walk"] = dict(a=spot(d["at"][0], a)[0], b=spot(d["at"][0], b)[0], v=v, clip=clip[0] if clip else "walk",
                             stops=[spot(d["at"][0], m)[0] for m in d.get("stops", [])],
                             stopMs=d.get("stop_ms", 2200), endMs=d.get("end_ms", 600))
        if "touch" in d:
            kind, w, h, *rest = d["touch"]
            e["touch"] = dict(kind=kind, w=w, h=h, fright=rest[0] if rest else "", dx=rest[1] if len(rest) > 1 else 0)
            if "touch_parts" in d:
                e["touch"]["parts"] = d["touch_parts"]
        if "carry" in d:
            e["carry"] = [dict(frame=f, dx=dx, dy=dy, front=front) for f, dx, dy, front in d["carry"]]
        if "cover" in d:
            # (A fourth field mirrors the piece: the Windjammer's aft club chair, 2026-12-01.)
            e["cover"] = [dict(frame=f, x=spot(d["at"][0], m)[0], dy=dy, flip=bool(fl and fl[0])) for f, m, dy, *fl in d["cover"]]
        if "under" in d:
            e["under"] = d["under"]
        # (The waiter's tables: each table's middle and the way he faces it there; `hold`: the clip whose first frame he
        # shows standing at his loop's ends.)
        if "serve" in d:
            e["serve"] = [dict(x=spot(d["at"][0], m)[0], dir=face) for m, face in d["serve"]]
        if "hold" in d:
            e["hold"] = d["hold"]
        if "bubble" in d:
            icon, when, unless, *rng = d["bubble"]
            e["bubble"] = dict(icon=icon, when=when or "", unless=unless or "", range=rng[0] if rng else 4)
            # (Over their own head in a picture of them lying: px from its middle.)
            if "bubble_dx" in d:
                e["bubbleDx"] = d["bubble_dx"]
        ents.append(e)

    for pid, (where, at, frame, dy, opts) in PROPS.items():
        x, y, route = spot(where, at)
        ents.append(dict(kind="prop", id=pid, x=x, y=y, route=route, frame=frame, dy=dy, **opts))
    for sid, (where, at, frame) in SOLIDS.items():
        x, y, route = spot(where, at)
        ents.append(dict(kind="solid", id=sid, x=x, y=y, route=route, frame=frame))
    for bid, (where, at, pieces, *opts) in BREAKABLES.items():
        x, y, route = spot(where, at)
        ents.append(dict(kind="breakable", id=bid, x=x, y=y, route=route, pieces=pieces, **(opts[0] if opts else {})))
    for sid, (where, at, gives, after, show, *rest) in SOURCES.items():
        x, y, route = spot(where, at)
        # (`when`: it is there to see, but hers to take only then; `until`: gone after.)
        opts = dict(rest[2]) if len(rest) > 2 else {}
        # (`pour`: a station's middle, given in metres.)
        if "pour" in opts:
            opts["pour"] = B.exact_x(opts["pour"])
        ents.append(dict(kind="source", id=sid, x=x, y=y, route=route, gives=gives, after=after or "", show=show,
                         when=rest[0] if rest else "", until=rest[1] if len(rest) > 1 else "", **opts))
    for did, (deck, m, load, flag, book, number, up, *opts) in DELIVERIES.items():
        # (At the cabin door's own middle: the corridor's doors stand every 192 px.)
        x, y, route = slot_x(deck, m), B.floor_y(deck), "inside"
        ents.append(dict(kind="delivery", id=did, x=x, y=y, route=route, load=load, flag=flag, book=book, number=number,
                         plateUp=up, **(opts[0] if opts else {})))
    for qid, (where, at, trigger, clip, ms, opts) in QUIRKS.items():
        x, y, route = spot(where, at)
        opts = dict(opts)
        if "glitter" in opts:
            gm, up = opts["glitter"]
            opts["glitter"] = [spot(where, gm)[0], y - up]
        ents.append(dict(kind="quirk", id=qid, x=x, y=y, route=route, trigger=trigger, clip=clip, ms=ms, **opts))
    for sid, (where, at, text, style, dy, opts) in SIGNS.items():
        x, y, route = spot(where, at)
        ents.append(dict(kind="sign", id=sid, x=x, y=y, route=route, text=text, style=style, dy=dy, **opts))

    for rid, (deck, a, b, v, *opts) in ROBOTS.items():
        ents.append(dict(kind="robot", id=rid, x=B.exact_x(a), y=B.floor_y(deck), route="inside", x0=B.exact_x(a),
                         x1=B.exact_x(b), v=v, **(opts[0] if opts else {})))
    x, y, route = spot(*OWL_GULL["at"])
    ents.append(dict(kind="owlgull", id="gull_owl", x=x, y=y - OWL_GULL["up"], floor=y, route=route,
                     item=OWL_GULL["item"], flag=OWL_GULL["flag"]))
    for gid, (where, at, up) in GULLS.items():
        x, y, route = spot(where, at)
        ents.append(dict(kind="gull", id=gid, x=x, y=y - up, route=route))
    for kind, table in (("picture", PICTURES), ("engraving", ENGRAVING)):
        for sid, (where, at, up, *rest) in table.items():
            x, y, route = spot(where, at)
            # (A condition, and a dict of options: `art`, a picture standing on the floor instead of a small frame on the wall.)
            after = next((r for r in rest if isinstance(r, str)), "")
            opts = next((r for r in rest if isinstance(r, dict)), {})
            ents.append(dict(kind=kind, id=sid, x=x, y=y, route=route, dy=up, after=after, **opts))

    for lid, (deck, m, flag, short, long, amp, period) in LIGHTS.items():
        ents.append(dict(kind="light", id=lid, x=B.exact_x(m), top=B.floor_y(deck) - 128, floor=B.floor_y(deck), route="inside",
                         flag=flag, short=short, long=long, amp=amp, period=period))
    for lid, (deck, m, reach, (dx, dy), opened, opts) in LOOKOUTS.items():
        e = dict(kind="lookout", id=lid, x=B.exact_x(m), y=B.floor_y(deck), route="inside", reach=round(reach * 48),
                 dx=dx, dy=dy, open=opened)
        if "drop" in opts:
            a, b, under = opts["drop"]
            e["drop"] = dict(x0=B.exact_x(a), x1=B.exact_x(b), floor=B.floor_y(under), decks=[deck, under])
        if "frame" in opts:
            e["frame"] = [B.exact_x(opts["frame"][0]), B.exact_x(opts["frame"][1])]
        ents.append(e)
    for pid, (deck, m, up) in PORTHOLES.items():
        ents.append(dict(kind="porthole", id=pid, x=B.exact_x(m), y=B.floor_y(deck), route="inside", up=up))
    for cid, (deck, m, half) in CHIPS.items():
        ents.append(dict(kind="spill", id=cid, x=B.exact_x(m), y=B.floor_y(deck), route="inside", half=round(half * 48), top=64))
    for pid, (deck, m) in HAT_PAIR.items():
        ents.append(dict(kind="hatpair", id=pid, x=B.exact_x(m), y=B.floor_y(deck), route="inside"))
    for pid, (deck, x) in WRONG_COLOUR.items():
        ents.append(dict(kind="wrongcolour", id=pid, x=x, y=B.floor_y(deck), route="inside"))
    for pid, (deck, x) in BARBELLS.items():
        ents.append(dict(kind="barbell", id=pid, x=x, y=B.floor_y(deck), route="inside"))
    for pid, (deck, x) in SNEEZER.items():
        ents.append(dict(kind="sneezer", id=pid, x=x, y=B.floor_y(deck), route="inside"))
    for pid, (deck, m, who, *opts) in POPCORN.items():
        ents.append(dict(kind="popcorn", id=pid, x=B.exact_x(m), y=B.floor_y(deck), route="inside", who=who, **(opts[0] if opts else {})))
    # The Art Gallery's painting (part 11's item 10).
    gp = GALLERY_PAINTING
    ents.append(dict(kind="painting", id="haz_painting", x=B.exact_x(gp["a"]), y=B.floor_y(gp["deck"]), route="inside",
                     x0=B.exact_x(gp["a"]), x1=B.exact_x(gp["b"])))
    # The party's balloons on deck 8 (part 11's item 14): each its frame in assets/ship/balloons.png (tools/build_balloons.py).
    BC, BP = ["red", "yellow", "blue", "green", "pink"], ["u", "l", "r"]
    items = [dict(colour=c, frame=BC.index(c) * 3 + BP.index(k), x=B.exact_x(m), up=up, front=bool(f))
             for c, k, m, up, f in BALLOON_DRIFT["items"]]
    ents.append(dict(kind="balloons", id="amb_balloons", x=min(i["x"] for i in items), y=B.floor_y(BALLOON_DRIFT["deck"]),
                     route="inside", items=items, x0=min(i["x"] for i in items) - 8, x1=max(i["x"] for i in items) + 8))
    for jid, (deck, m, flag) in JACKPOTS.items():
        ents.append(dict(kind="jackpot", id=jid, x=B.exact_x(m), y=B.floor_y(deck), route="inside", flag=flag))
    for cid, (deck, m) in CLAW_MACHINES.items():
        ents.append(dict(kind="claw", id=cid, x=B.exact_x(m), y=B.floor_y(deck), route="inside"))

    # Region 4's hazards (src/world/movers.js).
    for did, (deck, m, px, reach, dart) in DARTERS.items():
        ents.append(dict(kind="darter", id=did, x=slot_x(deck, m) + px, y=B.floor_y(deck), route="inside",
                         reach=round(reach * 48), dart=round(dart * 48)))
    for sid, (deck, m) in STACKS.items():
        ents.append(dict(kind="stack", id=sid, x=B.exact_x(m), y=B.floor_y(deck), route="inside"))
    # (Deck 4's fill, 47: the housekeeper in a hurry, src/world/movers.js `Hurry`: the doors' middles as the corridor
    # draws them, round px.)
    for hid, h in HURRIES.items():
        ents.append(dict(kind="hurry", id=hid, x=round(B.exact_x(h["a"])), y=B.floor_y(h["deck"]), route="inside", who=h["who"],
                         a=round(B.exact_x(h["a"])), b=round(B.exact_x(h["b"])), v=h["v"], open=h["open"], turn=h["turn"],
                         inside=h["inside"], over=h["over"], reach=h["reach"]))
    # (The midship stairs' stuck sofa, src/world/sofa.js: where it is drawn is its sheet's, tools/build_sofa.py.)
    for sid, h in SOFAS.items():
        ents.append(dict(kind="sofa", id=sid, x=round(B.exact_x(h["at"])), y=B.floor_y(h["deck"]), route="inside", block=h["block"]))
    # (The carpenter on the midship stairs up from deck 11, src/world/carpenter.js; where he is drawn: tools/build_carpenter.py.)
    # (The Garden Café's two diners, turned, and Washie by its forward door: src/world/buffet.js, src/world/washie.js; the buffet's six are the queue `haz_queue`.)
    for did, (deck, at, who) in DINERS.items():
        ents.append(dict(kind="diner", id=did, x=B.exact_x(at), y=B.floor_y(deck), route="inside", who=who, flip=who in ("man", "lady")))
    ents.append(dict(kind="washie", id="npc_washie", x=WASHIE["x"], y=B.floor_y(WASHIE["deck"]), route="inside"))
    for cid, h in CARPENTERS.items():
        ents.append(dict(kind="carpenter", id=cid, x=round(B.exact_x(h["at"])), y=B.floor_y(h["deck"]), route="inside", block=h["block"]))
    # (The fan on the aft stairs, src/world/stairfan.js.)
    for fid, h in STAIRFANS.items():
        ents.append(dict(kind="stairfan", id=fid, x=round(B.exact_x(h["at"])), y=B.floor_y(h["deck"]), route="inside", block=h["block"], way=h["way"], after=h.get("after")))
    # (The Sports Bar, closed and open, src/world/sportsbar.js.)
    for bid, h in SPORTSBARS.items():
        ents.append(dict(kind="sportsbar", id=bid, x=round(B.exact_x(h["at"])), y=B.floor_y(h["deck"]), route="inside", opens=h["opens"]))
    # (Deck 10's aft end: the linen cart and its towel animals, src/world/towelart.js.)
    for tid, h in TOWELCARTS.items():
        cx = round(B.exact_x(h["at"]))
        ents.append(dict(kind="towelcart", id=tid, x=cx, y=B.floor_y(h["deck"]), route="inside", door=round(B.exact_x(h["door"])),
                         clear=[cx - 24, cx + 24]))
    # (Deck 10 aft, row 66: the two brothers in swim goggles, src/world/goggles.js `Shuttle`: the doors' middles, px.)
    for hid, h in HIDERS.items():
        from build_atrium import COLUMNS
        x0 = round(B.exact_x(B.ATRIUM["span"][0]))
        cols = [x0 + COLUMNS[i] for i in h["cols"]]
        ents.append(dict(kind="hider", id=hid, x=cols[0], y=B.floor_y(h["deck"]), route="inside", who=h["who"], cols=cols))
    for sid, h in SHUTTLES.items():
        ents.append(dict(kind="shuttle", id=sid, x=round(B.exact_x(h["a"])), y=B.floor_y(h["deck"]), route="inside",
                         a=round(B.exact_x(h["a"])), b=round(B.exact_x(h["b"])), open=h["open"], turn=h["turn"], gap=h["gap"],
                         kids=h["kids"]))
    # (Deck 6's cafe technician, 83, src/world/tech.js `TechRound`: his chair's middle at his two desks, px.)
    for tid, h in TECHS.items():
        x0 = round(B.exact_x(73))
        ents.append(dict(kind="tech", id=tid, x=x0 + h["desk"], y=B.floor_y(h["deck"]), route="inside",
                         desk=x0 + h["desk"], printer=x0 + h["printer"], offset=h["offset"]))
    # (Deck 6's sleepwalker, 85 and 86, src/world/sleeper.js `Sleeper`: his round's turns, his door, his cabin's left edge.)
    for sid, sl in SLEEPERS.items():
        door = slot_x(sl["deck"], sl["door"])
        room = next(r for r in ROOMS if r["id"] == sl["room"])
        ents.append(dict(kind="sleeper", id=sid, x=round(B.exact_x(sl["fwd"])), y=B.floor_y(sl["deck"]), route="inside",
                         fwd=round(B.exact_x(sl["fwd"])), aft=round(B.exact_x(sl["aft"])), door=door,
                         room=sl["room"], roomX0=door - room["door_x"], pillows=door + sl["pillows"]))
    # (Deck 11's two ladies at their towel, src/world/towelwar.js: the middle between them.)
    for tid, tw in TOWELWARS.items():
        ents.append(dict(kind="towelwar", id=tid, x=round(B.exact_x(tw["m"])), y=B.floor_y(tw["deck"]), route="inside"))
    # (Deck 6's sticker door, 87, src/world/doorjet.js `DoorJet`: the door's middle, the jet's landing.)
    for jid, dj in DOORJETS.items():
        ents.append(dict(kind="doorjet", id=jid, x=slot_x(dj["deck"], dj["door"]), y=B.floor_y(dj["deck"]), route="inside",
                         land=round(B.exact_x(dj["land"]))))
    # (Los Lobos' bartender and his blender, src/world/blender.js `Blender`.)
    for bid, bl in BLENDERS.items():
        ents.append(dict(kind="blender", id=bid, x=B.exact_x(bl["room"]), y=B.floor_y(bl["deck"]), route="inside", pinata=bl["pinata"]))
    # (Magnum's champagne, 88, src/world/cork.js `Cork`: its barman, the cork's two landings.)
    for cid, ck in CORKS.items():
        ents.append(dict(kind="cork", id=cid, barman=ck["barman"], x=round(B.exact_x((ck["fore"] + ck["aft"]) / 2)),
                         y=B.floor_y(ck["deck"]), route="inside", fore=round(B.exact_x(ck["fore"])),
                         aft=round(B.exact_x(ck["aft"])), after=ck["after"]))
    # (The casino's angry poker player, 50, src/world/cards.js `CardSharp`.)
    for cid, ck in CARDSHARPS.items():
        ents.append(dict(kind="cards", id=cid, who=ck["who"], x=round(B.exact_x(PEOPLE[ck["who"]]["at"][1])), y=B.floor_y(ck["deck"]),
                         route="inside", fore=round(B.exact_x(ck["fore"])), aft=round(B.exact_x(ck["aft"]))))
    # (Entourage's drone and vending machine, deck 7's play-test, 3, src/world/entourage.js; the places: tools/build_entourage.py.)
    et = json.loads((B.ROOT / "assets/ship/entourage/entourage.json").read_text(encoding="utf8"))
    ents.append(dict(kind="entourage", id="haz_entourage", x=round(B.exact_x(et["rings"][0])), y=B.floor_y(7), route="inside",
                     machine=round(B.exact_x(et["machine"])), rings=[round(B.exact_x(m)) for m in et["rings"]],
                     pilot=[round(B.exact_x(et["pilot"][0])), et["pilot"][1]],
                     places=[[n, round(B.exact_x(m)), up, how, dep] for n, m, up, how, dep in et["places"]]))
    ents.append(dict(kind="pianist", id="amb_pianist_mag", x=B.exact_x(PIANIST["m"]), y=B.floor_y(PIANIST["deck"]), route="inside"))
    # (Magnum's three sitters, row 32: each where `around()` would put their chair.)
    ms = MAGNUMS_SITTERS
    ents.append(dict(kind="sitters", id="amb_magnums_sitters", x=B.exact_x(ms["seats"][0][0]), y=B.floor_y(ms["deck"]), route="inside",
                     seats=[[B.exact_x(m) + side * ms["off"], row, first, every] for m, side, row, first, every in ms["seats"]]))
    # (Deck 4's fill, 46: the electrician at his power board, src/world/movers.js `Sparker`.)
    for sid, sp in SPARKERS.items():
        y = B.floor_y(sp["deck"])
        ents.append(dict(kind="sparker", id=sid, x=round(B.exact_x(sp["at"])), y=y, route="inside", left=round(B.exact_x(sp["board"])),
                         top=y - sp["top"], z0=B.exact_x(sp["z"][0]), z1=B.exact_x(sp["z"][1]), tell=sp["tell"], burst=sp["burst"],
                         period=sp["period"], offset=sp["offset"], clear=[B.exact_x(m) for m in sp["clear"]]))
    # (The boat walkway's tarp, row 78 made over, src/world/tarp.js `Tarp`: `left` the tarp canvas's left, its stack's
    # forward end 100 px on.)
    for tid, tp in TARPS.items():
        ents.append(dict(kind="tarp", id=tid, x=round(B.exact_x(tp["at"])), y=B.floor_y(7), route=OUTSIDE,
                         left=round(B.exact_x(tp["at"])) - 100, rest=tp["rest"]))
    # (Deck 8 forward's conga line, row 52, src/world/conga.js `Conga`: `x0`, `x1` its stretch.)
    for cid, cp in CONGAS.items():
        x0, x1 = round(B.exact_x(cp["fore"])), round(B.exact_x(cp["aft"]))
        ents.append(dict(kind="conga", id=cid, x=(x0 + x1) // 2, y=B.floor_y(cp["deck"]), route="inside", x0=x0, x1=x1))
    # (Deck 8 forward's choir door, src/world/choir.js `Choir`: `x` near the door, which the game finds among the corridor's
    # cabin doors and takes the middle of.)
    for cid, cp in CHOIRS.items():
        ents.append(dict(kind="choir", id=cid, x=round(B.exact_x(cp["m"])), y=B.floor_y(cp["deck"]), route="inside"))
    # (The boat walkway's hammock, row H, src/world/hammock.js: `x` the recess's forward edge, `ceiling` its ceiling, the
    # underside of deck 8 where the boats' davits hang, 16 px under deck 8's floor.)
    for hid, hp in HAMMOCKS.items():
        ents.append(dict(kind="hammock", id=hid, x=B.x_of(hp["edge"]), y=B.floor_y(7), ceiling=B.floor_y(8) + 16, route=OUTSIDE))
    # (Deck 7's duty-free carton on its cart, row 31, src/world/dolly.js `Dolly`: `x0`, `x1` its way, cut short at the doors.)
    for did, dp in DOLLIES.items():
        ents.append(dict(kind="dolly", id=did, x=round(B.exact_x(dp["at"])), y=B.floor_y(dp["deck"]), route="inside",
                         x0=round(B.exact_x(dp["fore"])), x1=round(B.exact_x(dp["aft"])), frame=dp["frame"], roll=dp["roll"]))
    # (Tradewinds' perfume tester, row 23, src/world/perfume.js `Perfume`: at the shopper's place; the shop's doors its walls.)
    for pid, pp in PERFUMES.items():
        y = B.floor_y(pp["deck"])
        ents.append(dict(kind="perfume", id=pid, x=B.exact_x(PEOPLE[pp["shopper"]]["at"][1]), y=y, route="inside",
                         shopper=pp["shopper"], dolly=pp["dolly"], x0=B.exact_x(pp["walls"][0]) + 10,
                         x1=B.exact_x(pp["walls"][1]) - 10, top=y - 122))
    # (Deck 7's stage tech on his ladder at the Stardust balcony's lamp, row 93, src/world/movers.js `LampSparker`.)
    for lid, lp in LAMPS.items():
        y = B.floor_y(lp["deck"])
        left = round(B.exact_x(lp["seat"])) + lp["left"]
        ents.append(dict(kind="lampsparker", id=lid, x=left + lp["lamp"], y=y, route="inside", left=left, top=y - 136,
                         lensY=y - 136 + lp["lens"] + 1, z0=left + lp["lamp"] - lp["zone"], z1=left + lp["lamp"] + lp["zone"],
                         tell=lp["tell"], burst=lp["burst"], period=lp["period"], offset=lp["offset"]))
    # (Deck 6's blues guitarist's solo and cable, src/world/movers.js `Blaster`.)
    for bid, bl in BLASTS.items():
        y = B.floor_y(bl["deck"])
        ents.append(dict(kind="blaster", id=bid, x=B.exact_x(bl["at"]), y=y, route="inside", line=bl["line"], amp=list(bl["amp"]),
                         cable=list(bl["cable"]), z0=B.exact_x(bl["zone"][0]), z1=B.exact_x(bl["zone"][1]),
                         tell=bl["tell"], burst=bl["burst"], tail=bl.get("tail", 0), period=bl["period"], offset=bl["offset"]))
    # (Deck 6's fill: 60, the Library's cleaner and her dust, `Duster`; 75, the deckhand's hose, `Hose`; 76, the reader's
    # paper, `Reader`; 13, the binoculars on the sill, by E. src/world/movers.js.)
    for did, du in DUSTERS.items():
        ents.append(dict(kind="duster", id=did, x=B.exact_x(du["at"]), y=B.floor_y(du["deck"]), route="inside",
                         **{k: v for k, v in du.items() if k not in ("deck", "at")}))
    for hid, h in HOSES.items():
        ents.append(dict(kind="hose", id=hid, x=B.exact_x(h["at"]), y=B.floor_y(6), route=OUTSIDE, tap=B.exact_x(h["tap"]),
                         tapUp=h["tapUp"], x0=B.exact_x(h["wet"][0]), x1=B.exact_x(h["wet"][1]), land=B.exact_x(h["land"])))
    for rid, r in READERS.items():
        ents.append(dict(kind="reader", id=rid, x=B.exact_x(r["at"]), y=B.floor_y(6), route=OUTSIDE, period=r["period"],
                         peak=r["peak"], to=B.exact_x(r["to"]), lie=r["lie"]))
    for bid, bn in BINOCULARS.items():
        ents.append(dict(kind="binoculars", id=bid, x=B.exact_x(bn["at"]), y=B.floor_y(6), route=OUTSIDE, up=bn["up"]))
    # (Deck 4's fill, 44: the pillow fight, Splash Academy's lob between two doorways, src/world/splash.js.)
    for sid, sg in SIEGES.items():
        xs = [B.exact_x(m) for m in sg["at"]]
        ents.append(dict(kind="siege", id=sid, x=sum(xs) / 2, y=B.floor_y(sg["deck"]), route="inside", who=sg["who"], xs=xs,
                         release=sg["release"], peak=sg["peak"], flight=sg["flight"], lie=sg["lie"], lieUp=sg["lieUp"],
                         pillow=sg["pillow"], doorways=[round(x) for x in xs], clear=[B.exact_x(m) for m in sg["clear"]]))
    # (Deck 4's fill, 43: a rail of uniforms she wades through, src/world/movers.js `GarmentRail`.)
    for wid, (deck, ms, *look) in WADES.items():
        xs = [B.exact_x(m) for m in ms]
        ents.append(dict(kind="wade", id=wid, x=sum(xs) / len(xs), xs=xs, y=B.floor_y(deck), route="inside",
                         **({"look": look[0]} if look else {})))
    for sid, (deck, m, half, period, on, offset) in SPRINKLERS.items():
        ents.append(dict(kind="sprinkler", id=sid, x=B.exact_x(m), y=B.floor_y(deck), top=B.floor_y(deck) - 128, route="inside",
                         half=round(half * 48), period=period, on=on, offset=offset))
    for sid, (deck, m, reach, delay, who) in SWINGDOORS.items():
        ents.append(dict(kind="swingdoor", id=sid, x=slot_x(deck, m), y=B.floor_y(deck), route="inside",
                         reach=round(reach * 48), delay=delay, who=who))
    for did, (deck, m, who) in DND.items():
        ents.append(dict(kind="dnd", id=did, x=slot_x(deck, m), y=B.floor_y(deck), route="inside", who=who))
    for oid, (deck, m, what, *more) in OPENDOORS.items():
        ents.append(dict(kind="opendoor", id=oid, x=slot_x(deck, m), y=B.floor_y(deck), route="inside", what=what,
                         **(more[0] if more else {})))
    for bid, (deck, m) in BEDSHEETS.items():
        ents.append(dict(kind="bedsheet", id=bid, x=slot_x(deck, m), y=B.floor_y(deck), route="inside"))

    # Region 1's decks filled (docs/plan-three-uses.md §4.2; src/world/movers.js).
    for rid, (deck, a, b, v, *opts) in ROLLERS.items():
        ents.append(dict(kind="roller", id=rid, x=B.exact_x((a + b) / 2), x0=B.exact_x(a), x1=B.exact_x(b), y=B.floor_y(deck),
                         v=v, route="inside", **(opts[0] if opts else {})))
    for did, (deck, m, who, reach, gives) in DOGS.items():
        ents.append(dict(kind="dog", id=did, x=slot_x(deck, m), y=B.floor_y(deck), who=who, reach=round(reach * 48),
                         gives=gives, route="inside"))
    for sid, (deck, a, b, v, who, *opts) in SKIMMERS.items():
        x0, x1 = B.exact_x(a), B.exact_x(b)
        ents.append(dict(kind="skimmer", id=sid, x=(x0 + x1) // 2, x0=x0, x1=x1, y=B.floor_y(deck), v=v, who=who,
                         doors=[x for x in sorted(cabin_slots(deck)) if x0 + 40 < x < x1 + 60], route="inside", **(opts[0] if opts else {})))
    for i, (m, piece) in enumerate(CLIMB["steps"]):
        x, y = B.exact_x(m), B.floor_y(CLIMB["deck"])
        if piece == "shelf":
            ents.append(dict(kind="shelf", id=f"climb_{i}", x=x, y=y, up=CLIMB["shelf"], route="inside"))
        else:
            ents.append(dict(kind="solid", id=f"climb_{i}", x=x, y=y, route="inside", frame=piece))
    # (Her cabin's door, a little open: the cabin door's own ajar picture, washed as the doors round it. It stood wide
    # open on a drawn room: "Redraw the door as a regular door around. Now, it looks like it is enterable, which it is
    # not"; "Make the door a bit open, we already have those in the game", the user, 2026-11-29.)
    ents.append(dict(kind="opendoor", id="amb_knitter_door", x=slot_x(KNITTER["deck"], KNITTER["door"]),
                     y=B.floor_y(KNITTER["deck"]), route="inside", what="ajar"))
    ents.append(dict(kind="knitter", id="amb_knitter", x=B.exact_x(KNITTER["chair"]), y=B.floor_y(KNITTER["deck"]),
                     route="inside", who=KNITTER["who"], basket=B.exact_x(KNITTER["basket"])))
    for bid, (deck, doors, who, *opts) in BREAKFASTS.items():
        xs = [slot_x(deck, m) for m in doors]
        ents.append(dict(kind="breakfast", id=bid, x=xs[0], y=B.floor_y(deck), doors=xs, who=who, route="inside", **(opts[0] if opts else {})))
    ents.append(dict(kind="deskflags", id="deskflags", x=B.exact_x(DESK_FLAGS["m"]), y=B.floor_y(DESK_FLAGS["deck"]),
                     on=DESK_FLAGS["on"], flags=DESK_FLAGS["flags"], route="inside"))
    for lid, (where, a, b, frame, *rest) in LOWS.items():
        x0, y, route = spot(where, a)
        until = [r for r in rest if isinstance(r, str)]
        opts = next((r for r in rest if isinstance(r, dict)), {})      # (`dy`: its pictures that many px lower)
        ents.append(dict(kind="low", id=lid, x=(x0 + spot(where, b)[0]) // 2, x0=x0, x1=spot(where, b)[0], y=y, route=route,
                         frame=frame or "", until=until[0] if until else "", **opts))

    # Region 6's (src/world/movers.js, src/world/lido.js).
    for pid, (deck, a, b, up, *front) in PLATFORMS.items():
        (x0, y, route), (x1, _, _) = spot(deck, a), spot(deck, b)
        # (`floor`: one at a room's floor line, its floor where the deck has none, the lighting booth's over the stage:
        # the loose tangerines land on it too.)
        ents.append(dict(kind="platform", id=pid, x0=x0, x1=x1, y=y - up, route=route, front=front[0] if front else "", floor=up == 0,
                         roomX=room_x0.get(deck, 0) if front else 0, roomY=room_floor.get(deck, 0) if front else 0))
    for wid, (deck, a, b, chair) in WETS.items():
        ents.append(dict(kind="wet", id=wid, x=B.exact_x((a + b) / 2), x0=B.exact_x(a), x1=B.exact_x(b), y=B.floor_y(deck),
                         chairX=B.exact_x(chair), route="inside"))
    for gid, (deck, a, b, count, wait, off) in FOODGULLS.items():
        e = dict(kind="foodgull", id=gid, x=B.exact_x((a + b) / 2), x0=B.exact_x(a), x1=B.exact_x(b), y=B.floor_y(deck),
                 count=count, off=off or "", route="inside")
        if wait != "circle":
            e["perch"] = dict(x=B.exact_x(wait[0]), y=B.floor_y(deck) - wait[1])
        ents.append(e)
    for mid, (deck, a, b, who, *opts) in MOPS.items():
        ents.append(dict(kind="mop", id=mid, x=B.exact_x((a + b) / 2), x0=B.exact_x(a), x1=B.exact_x(b), y=B.floor_y(deck), who=who,
                         route="inside", **(opts[0] if opts else {})))
    for qid, (deck, a, b, v, who, *opts) in QUEUES.items():
        # (`route`: the promenade's, deck 6's power walkers; inside by default.)
        o = dict(opts[0]) if opts else {}
        if "clear" in o:
            o["clear"] = [B.exact_x(m) for m in o["clear"]]
        # (`doorAt`: one door of his own, the flamingo dad's, in metres.)
        if "doorAt" in o:
            o["doorAt"] = B.exact_x(o["doorAt"])
        # (`doors`: the doors deck 9's measuring officer hooks her tape on, in metres, each way.)
        if "doors" in o:
            o["doors"] = {k: [B.exact_x(m) for m in v] for k, v in o["doors"].items()}
        # (`planeDoors`: the two cabin doors deck 9's cadets throw from, in metres: near which each stands.)
        if "planeDoors" in o:
            o["doors"] = [B.exact_x(m) for m in o.pop("planeDoors")]
        ents.append(dict(kind="queue", id=qid, x=B.exact_x(a), x0=B.exact_x(a), x1=B.exact_x(b), y=B.floor_y(deck), v=v,
                         who=who, route=o.pop("route", "inside"), **o))
    for tid, (deck, a, b, door, flag, *rest) in TRAYS.items():
        # (A list: its own dishes; a dict: options, `until` a condition after which it is gone.)
        dishes = [r for r in rest if isinstance(r, list)]
        opts = next((r for r in rest if isinstance(r, dict)), {})
        ents.append(dict(kind="trays", id=tid, x=B.exact_x((a + b) / 2), x0=B.exact_x(a), x1=B.exact_x(b), y=B.floor_y(deck),
                         door=door, flag=flag, route="inside", **({"dishes": dishes[0]} if dishes else {}), **opts))
    # Bliss's room (src/world/bliss.js; the user, 2026-12-15): its left edge, its floor, the crew door its rays cross.
    ents.append(dict(kind="bliss", id="bliss", x=B.exact_x(110), y=B.floor_y(6), route="inside", door=B.exact_x(BLISS_DOOR_M)))
    # The rooms whose back is one still picture (src/world/roompicture.js): the Excursion Hall's, the Four Seasons' and the Seven Seas' (the user, 2026-12-15), Champs Bar's (2026-12-17).
    ents.append(dict(kind="roompicture", id="excursion", x=B.exact_x(110), y=B.floor_y(5), route="inside"))
    ents.append(dict(kind="roompicture", id="seasons", x=B.exact_x(168), y=B.floor_y(5), route="inside"))
    ents.append(dict(kind="roompicture", id="sevenseas", x=B.exact_x(202), y=B.floor_y(5), route="inside"))
    ents.append(dict(kind="roompicture", id="champs", x=B.exact_x(82), y=B.floor_y(12), route="inside"))
    # The stair and lift halls (src/world/halls.js, tools/build_halls.py; the user, 2026-12-17): which of each one's five panels
    # stay bare of a picture (the directory board's on decks 8 to 10; the first where a door swings into the hall over it, and
    # where the spa's sign hangs).
    halls = []
    for core, (a, _) in B.CORES.items():
        for deck in B.PLAYABLE:
            bare = {0} if B.swings_in(deck, a) or (deck, a) == (11, B.SPA_WALL_M) else set()
            if deck in (8, 9, 10):
                bare.add(1 if 0 in bare else 0)
            if (deck, core) == (7, "midship"):
                bare.add(2)                     # (the Art Gallery's easel stands before it)
            halls.append(dict(core=core, deck=deck, x=B.col(a) * B.TILE, y=B.floor_y(deck), bare=sorted(bare)))
    ents.append(dict(kind="halls", id="halls", x=halls[0]["x"], y=halls[0]["y"], route="inside", halls=halls))
    # (And deck 11's aerobics studio's, the user, 2026-12-17, 11EJ; tools/build_aerobics.py.)
    ents.append(dict(kind="roompicture", id="aerobics", x=B.exact_x(65), y=B.floor_y(11), route="inside"))
    # (And its gym's, the user, 2026-12-17, 11EQ; tools/build_gym.py.)
    ents.append(dict(kind="roompicture", id="gym", x=B.exact_x(82), y=B.floor_y(11), route="inside"))
    # (And deck 12's Le Bistro and Los Lobos, the user, 2026-12-18, 12AK; tools/build_restaurants.py.)
    ents.append(dict(kind="roompicture", id="bistro", x=B.exact_x(202), y=B.floor_y(12), route="inside"))
    ents.append(dict(kind="roompicture", id="lobos", x=B.exact_x(208), y=B.floor_y(12), route="inside"))
    # (And its Cagney's, the user, 2026-12-18, 12AV, 12AZ; tools/build_cagneys.py.)
    # (And deck 6's Internet Cafe, the user, 2026-12-18, 6C; tools/build_cafe6.py.)
    ents.append(dict(kind="roompicture", id="cafe6", x=B.exact_x(64), y=B.floor_y(6), route="inside"))
    # (And deck 7's Tradewinds, the user, 2026-12-18, 7F; tools/build_tradewinds.py.)
    ents.append(dict(kind="roompicture", id="tradewinds", x=B.exact_x(172), y=B.floor_y(7), route="inside"))
    # (And its Art Gallery, the user, 2026-12-18, 7N; tools/build_artgallery.py.)
    ents.append(dict(kind="roompicture", id="artgallery", x=B.exact_x(130), y=B.floor_y(7), route="inside"))
    # (And deck 7's casino, the user, 2026-12-19, 7W; tools/build_casino.py.)
    ents.append(dict(kind="roompicture", id="casino", x=B.exact_x(150), y=B.floor_y(7), route="inside"))
    # (And deck 4's gangway lobby, the user, 2026-12-19, 4A; tools/build_gangway.py.)
    ents.append(dict(kind="roompicture", id="gangway", x=B.exact_x(60), y=B.floor_y(4), route="inside"))
    ents.append(dict(kind="roompicture", id="cagneys", x=B.exact_x(164), y=B.floor_y(12), route="inside"))
    # (And its Sushi Bar, the user, 2026-12-18, 12BE, 12BH; tools/build_sushi.py.)
    ents.append(dict(kind="roompicture", id="sushi", x=B.exact_x(174), y=B.floor_y(12), route="inside"))
    # (And its Teppanyaki, the user, 2026-12-18, 12BO; tools/build_teppanyaki.py.)
    ents.append(dict(kind="roompicture", id="teppanyaki", x=B.exact_x(182), y=B.floor_y(12), route="inside"))
    # The Spinnaker Lounge's room (src/world/spinnaker.js; the user, 2026-12-15): its left edge, its floor.
    ents.append(dict(kind="spinnaker", id="spinnaker", x=B.exact_x(44), y=B.floor_y(12), route="inside"))
    # Region 7's (src/world/outside.js).
    # (The steward on his rounds, made again on the breakfast round's pattern, 2026-12-11: his doors, as hers.)
    for rid, (deck, doors, who, *opts) in ROUNDS.items():
        xs = [slot_x(deck, m) for m in doors]
        ents.append(dict(kind="rounds", id=rid, x=xs[0], y=B.floor_y(deck), doors=xs, who=who, route="inside", **(opts[0] if opts else {})))

    for bid, (where, at, activity, escape, gone, needs) in BEATS.items():
        x, y, route = spot(where, at)
        exit_x = spot(where, gone)[0]
        ents.append(dict(kind="cat", id=bid, x=x, y=y, route=route, activity=activity, escape=escape, exitX=exit_x,
                         needs=needs or "", lift=lift_of(BEAT_LIFT.get(bid, 0))))

    for pid, (where, at, to, frame, flag, tall, sides, *needs) in PUSHABLES.items():
        x, y, route = spot(where, at)
        # (`goal`: the end it is pushed to, either way: the linen room's cart rolls forward, toward the bow.)
        goal = spot(where, to)[0]
        # (`doors`: its stops, the last its goal: the steward's round.)
        more = dict(PUSH_MORE.get(pid, {}))
        if "doors" in more:
            x, more["doors"] = B.exact_x(at), [slot_x(where, m) for m in more["doors"]]
            goal = more["doors"][-1] + more.pop("stop")
        ents.append(dict(kind="push", id=pid, x=x, y=y, route=route, min=min(x, goal), max=max(x, goal), goal=goal, frame=frame,
                         flag=flag or "", tall=tall, sides=sides, needs=needs[0] if needs else "", wall=PUSH_WALL.get(pid, ""), **more))

    for sid, (where, at, flag, needs, label) in SWITCHES.items():
        x, y, route = spot(where, at)
        ents.append(dict(kind="switch", id=sid, x=x, y=y, route=route, flag=flag, needs=needs or "", label=label))

    # The outside route (§6.1.3, region 7): the promenade's deck, the boat walkway at deck 7's height,
    # the balconies of decks 8-10: each a floor she lands on from above and can drop through, a
    # partition between two that only a wall jump gets over.
    pa, pb = (B.x_of(m) for m in PROMENADE["span"])
    platforms = [dict(x0=pa, x1=pb, y=B.floor_y(6), solid=True, id="promenade"),
                 dict(x0=pa, x1=pb, y=B.floor_y(7), solid=False, drop=False, id="walkway")]
    walls, posts, glass = [], [], []
    # Each partition she can go round, up or down at (src/world/balcony.js): its middle, its balcony's floor, and where
    # there is a balcony for her: forward and aft of it on its deck, and on those two sides a deck up and a deck down.
    partitions = []
    # What stands between balconies, for her picture (the user, 2026-11-21: it showed through a partition and through
    # the hull at a row's end): each partition's panel, drawn again over her by the game; and the side past each row's
    # end (as far as her picture can reach past her body), where the game cuts her picture.
    covers = []
    units = balcony_units()
    # The balconies a picture's `stop` keeps her from crossing (deck, the balcony's forward x).
    stopped = set()
    for where, at, up, *rest in PICTURES.values():
        opts = next((r for r in rest if isinstance(r, dict)), {})
        if opts.get("stop") and isinstance(where, str) and where[0] == "b" and where[1:].isdigit():
            d, sx = int(where[1:]), B.exact_x(at)
            stopped |= {(d, u) for dd, u in units if dd == d and u <= sx < u + UNIT}
    # A laundry line: the partition nearest to it is folded open (no panel, no pole).
    lines = B.line_units(units, UNIT)
    for deck, ux in units:
        y = B.floor_y(deck)
        platforms.append(dict(x0=ux, x1=ux + UNIT, y=y, solid=False, drop=True, id=f"balcony-{deck}-{ux}"))
        glass.append(dict(x0=ux + 6, x1=ux + UNIT, y=y, deck=deck))
        if (deck, ux) in lines:
            glass.append(dict(x0=ux, x1=ux + 6, y=y, deck=deck))
            continue
        walls.append(dict(x=ux + 3, y0=y - PARTITION_H, y1=y, w=6))
        covers.append(dict(kind="panel", x0=ux, x1=ux + 6, y0=y - PARTITION_H, y=y, deck=deck))
        # (The panel is a wall to the ceiling. Her way past it is outside the rail, round its outer edge; up and down,
        # by its fin, which runs on up the slab where a partition stands over it.)
        has = lambda d, u: (d, u) in units
        fin = lambda d: has(d, ux) and (d, ux) not in lines
        # (She climbs a partition holding it from both its sides: only where both decks the climb crosses have a
        # balcony on each side of it; a row's first partition, nothing forward of it, is not climbed (the user,
        # 2026-12-02: "we hold onto the partition from both of its sides"; "other similar partitions have to work/not
        # work the same"). And a balcony stopped short of its forward partition by a thing on it, `stop` in PICTURES: no
        # way up from it there, nor down onto it from the balcony above.)
        both = lambda d: has(d, ux - UNIT)
        partitions.append(dict(x=ux + 3, y=y, deck=deck, fore=has(deck, ux - UNIT), aft=True,
                               upFore=fin(deck + 1) and both(deck) and both(deck + 1),
                               upAft=fin(deck + 1) and both(deck) and both(deck + 1) and (deck, ux) not in stopped,
                               downFore=fin(deck - 1) and both(deck) and both(deck - 1),
                               downAft=fin(deck - 1) and both(deck) and both(deck - 1) and (deck - 1, ux) not in stopped))
        # A row's last balcony ends in the ship's wall.
        if (deck, ux + UNIT) not in units:
            walls.append(dict(x=ux + UNIT + 3, y0=y - 128, y1=y, w=6))
            covers.append(dict(kind="end", x0=ux + UNIT, x1=ux + UNIT + END_COVER, y0=y - 116, y=y, deck=deck))
        if (deck, ux - UNIT) not in units:
            walls.append(dict(x=ux - 3, y0=y - 128, y1=y, w=6))
            covers.append(dict(kind="end", x0=ux - END_COVER, x1=ux, y0=y - 116, y=y, deck=deck))
    # The recess's end walls: from the walkway up to deck 8's floor, each a grip on its open side;
    # and the white column under deck 8's partition, deck 7's height, her way between the two.
    # (The white columns between the boats are her ways between the walkway and deck 8's balconies, climbed on their
    # outside as a partition's fin is: src/world/balcony.js. They and the recess's end walls were grips for the kick,
    # which took her up through deck 8's floor.)
    for m, side in zip(PROMENADE["span"], (1, -1)):
        walls.append(dict(x=B.x_of(m), y0=B.floor_y(8), y1=B.floor_y(7), w=8))
    # Only the aft column is climbed (the user, 2026-12-06, "CS": from the others she went up through the air over
    # nothing and came over the rail in front of a balcony's glass; the aft one stands under deck 8's partition, moved
    # there on 2026-11-28 "so that the climb would make more sense visually"). The rest are drawn, not climbed.
    columns = [dict(x=B.exact_x(m), y=B.floor_y(7), top=B.floor_y(8)) for m in PROMENADE["columns"] if m == CLIMB_COLUMN]
    # The rope across the promenade at its enclosed aft end (part 11's P1): a wall from its forward post up to under the
    # walkway (she cannot hop it; on the walkway she is over it), its card the sign she is shown.
    rx = B.exact_x(PROM_AFT["rope"])
    ropes = [dict(x=rx, y=B.floor_y(6), text=PROM_AFT["sign"])]
    walls.append(dict(x=rx, y0=B.floor_y(7) + 8, y1=B.floor_y(6), w=50))   # (its face 10 px forward of the post: her run leans past her body)

    # (No grips on the stern's tiers: on the aft terraces she is out of sight behind the stern's
    # plating, the user's rule, so the plan's climb up the stern is left out.)

    # The balconies' own things (src/world/outside.js): the laundry lines, the perched gulls, the
    # balconies with someone on them; towels on the rails (they flap before a gust) and the
    # furniture, by a rule that leaves the balconies with something on them clear.
    def unit_at(deck, m):
        return nearest_balcony(deck, B.exact_x(m))

    perch = [dict(id=gid, x=unit_at(deck, m) + 88, y=B.floor_y(deck) - RAIL_H + 1, floor=B.floor_y(deck), x0=unit_at(deck, m))     # (its feet round the rail's top px, not on its edge: the user, 2026-12-13)
             for gid, (deck, m) in PERCH.items()]
    perch += [dict(id=gid, x=B.exact_x(m), y=B.floor_y(7) - WALKWAY_RAIL, floor=B.floor_y(7), route=OUTSIDE, eager=True)
              for gid, m in WALKWAY_PERCH.items()]
    occupied = [dict(id=oid, x0=unit_at(deck, m), x1=unit_at(deck, m) + UNIT, y=B.floor_y(deck), frame=frame)
                for oid, (deck, m, frame) in OCCUPIED.items()]
    busy = {(B.floor_y(deck), ux) for (deck, ux) in lines} | {(B.floor_y(deck), ux - UNIT) for (deck, ux) in lines}
    busy |= {(o["y"], o["x0"]) for o in occupied}
    busy |= {(d["outY"], nearest_balcony(r["deck"], d["outX"])) for r in rooms for d in r["doors"] if d["kind"] == "balcony"}
    busy |= {(e["y"], nearest_balcony(deck, e["x"])) for e in ents for deck in (8, 9, 10)
             if e.get("route") == OUTSIDE and e["y"] == B.floor_y(deck) and e["kind"] in ("tangerine", "picture", "person")}
    towels, furniture = [], []
    sets = [[("cafe-chair-bg", 34, False), ("cafe-table-bg", 62, False), ("cafe-chair-bg", 90, True)],
            [("sunlounger-bg", 60, False)], [("deck-chair-bg", 40, False), ("small-plant-bg", 104, False)],
            [("bistro-table-bg", 84, False), ("bistro-chair-bg", 56, False)], [("plant-bg", 100, False)],
            [("sunlounger-2-bg", 74, True), ("side-table-bg", 34, False)], [("deck-chair-2-bg", 82, True)]]
    own_sets = {(deck, unit_at(deck, m)): v for (deck, m), v in BALCONY_SET.items()}
    for deck, ux in units:
        y = B.floor_y(deck)
        h = (ux * 7919 + deck * 104729) % 1000
        own = own_sets.get((deck, ux), {})
        # (A busy balcony gets nothing by rule; what `BALCONY_SET` names it still gets.)
        if (y, ux) in busy and "furniture" not in own:
            continue
        if "towel" in own:
            if own["towel"]:
                towels.append(dict(x=ux + own["towel"][0], y=y - RAIL_H, tint=own["towel"][1]))
        elif h % 10 < 3:
            towels.append(dict(x=ux + CLEAR[0] + h % (CLEAR[1] - CLEAR[0]), y=y - RAIL_H, tint=h % 5))
        # (Nothing by rule on a balcony she comes up onto from a column of the walkway.)
        over_column = deck == 8 and any(ux <= c["x"] < ux + UNIT for c in columns)
        if "furniture" in own:
            for frame, dx, flip in own["furniture"]:
                furniture.append(dict(x=ux + dx, y=y, frame=frame, flip=flip))
        elif (h // 10) % 10 < 6 and not over_column:
            for frame, dx, flip in sets[(h // 100 + deck) % len(sets)]:
                furniture.append(dict(x=ux + min(max(dx, CLEAR[0]), CLEAR[1]), y=y, frame=frame, flip=flip))
    balcony = dict(gust=GUSTS, towels=towels, furniture=furniture, perch=perch, occupied=occupied,
                   lines=[dict(id=lid, x=ux + 3, y=B.floor_y(deck), look=look) for (deck, ux), (lid, look) in lines.items()],
                   top=B.floor_y(10) - 144, bottom=B.floor_y(8), x0=min(u for _, u in units), x1=max(u for _, u in units) + UNIT)
    drill = dict(x=B.exact_x(DRILL["m"]), y=B.floor_y(7), top=B.floor_y(8), period=DRILL["period"], down=DRILL["down"],
                 tell=DRILL["tell"], winch=B.exact_x(DRILL["winch"]))

    for deck, m, height, land, inward in POSTS:
        fy = B.floor_y(deck)
        posts.append(dict(x=B.exact_x(m), y=fy, top=fy - height, land=fy - land, inward=inward))

    # Ladders between routes: the lifeboat station's on the promenade, up its column to the walkway; folded up out of
    # her reach until the Deck card is used at its reader, ↑ at its foot or E at the reader (`latch`, the flag, kept);
    # from above she lets it down as the aft one (the user's D6, 2026-12-02).
    ladders = [dict(id="gate", x=B.x_of(125), y0=B.floor_y(6), y1=B.floor_y(7), routeBottom=OUTSIDE, routeTop=OUTSIDE,
                    lock="card:deck:1", gate=True, latch="ladder_gate"),
               # The promenade's aft end's (part 11's P1): past the drill, let down from the walkway (`latch`).
               dict(id="aft", x=B.x_of(PROM_AFT["ladder"]), y0=B.floor_y(6), y1=B.floor_y(7), routeBottom=OUTSIDE,
                    routeTop=OUTSIDE, latch=PROM_AFT["latch"])]
    # Ladders on the map that open on a flag (the bridge's hatch, after the alarm).
    # (`art`: its ladder and its lid are the scene's own pictures, not the map's tiles: src/world/bridge.js.)
    gates = [dict(x=B.BRIDGE_HATCH_COL * B.TILE + B.TILE // 2, y0=B.floor_y(11), y1=B.floor_y(10), needs="alarm", hide=True, art="bridge")]
    # The technical ladder at Cagney's, up to the roof: chained off until the engineer has had his
    # coffee and gone up it (population: `scn_engineer`).
    ladder_x = B.funnel_ladder_col() * B.TILE + B.TILE // 2
    gates.append(dict(x=ladder_x, y0=B.ROOF_ROW * B.TILE, y1=B.floor_y(12), needs="engineer", hide=False,
                      sign="TECHNICAL\nCREW ONLY"))

    lib_y = B.floor_y(LIBRARY["deck"])
    case = json.loads((B.ROOT / "assets" / "ship" / "ship.json").read_text(encoding="utf-8"))
    case_w = case["frames"]["bookcase-bg"]["frame"]["w"]
    library = dict(shelf=dict(x0=B.exact_x(LIBRARY["shelf"][0]) - case_w // 2,
                              x1=B.exact_x(LIBRARY["shelf"][1]) - case_w // 2 + case_w, y=lib_y - LIBRARY["shelf"][2]),
                   trolley=dict(x=B.exact_x(LIBRARY["trolley"]), y=lib_y), chair=dict(x=B.exact_x(LIBRARY["chair"]), y=lib_y))
    # Every armchair she reads in: the red one, and the two at each reading table (where the map builder's `around()`
    # puts them, the right one turned).
    frames = case["frames"]
    off = (frames["reading-table-bg"]["frame"]["w"] + frames["reading-chair"]["frame"]["w"]) // 2 - 5
    library["chairs"] = [dict(x=library["chair"]["x"], y=lib_y, flip=False)] + [
        dict(x=B.exact_x(m) + k * off, y=lib_y, flip=k > 0) for m in LIBRARY["tables"] for k in (-1, 1)]
    flash = dict(x0=B.exact_x(FLASH[1]), x1=B.exact_x(FLASH[2]), y=B.floor_y(FLASH[0]), period=FLASH[3])
    flashes = [dict(x0=B.exact_x(a), x1=B.exact_x(b), y=B.floor_y(deck), period=every, **(opts[0] if opts else {}))
               for deck, a, b, every, *opts in FLASHES]
    for f in flashes:
        if "lamps" in f:
            f["lamps"] = [dict(x=B.exact_x(m) + dx, up=up, w=w, h=h) for m, dx, up, w, h in f["lamps"]]

    stage_y = B.floor_y(STAGE["deck"])
    stage = dict(floor=stage_y, top=stage_y - 128, x=B.col(B.STAGE) * B.TILE, wingX=B.exact_x(STAGE["wing"]),
                 trapX=B.exact_x(TRAPDOOR_M), ropeX=B.exact_x(STAGE["rope"]), spotX=B.exact_x(STAGE["spot"]))

    linen = dict(x0=room_x0["linen"], chuteX=room_x0["linen"] + LINEN["chute"],
                 cartTop=LINEN["cart_top"], laundryCartX=room_x0["laundry"] + LINEN["laundry_cart"])
    gdeck, gm = GLIMPSE_BALCONY
    gx = nearest_balcony(gdeck, slot_x(gdeck, gm))
    glimpse_balcony = dict(x0=gx, x1=gx + UNIT, y=B.floor_y(gdeck), railY=B.floor_y(gdeck) - RAIL_H)

    ly = B.floor_y(LIDO["deck"])
    pools = [dict(x0=B.col(a) * B.TILE, x1=B.col(b) * B.TILE) for a, b in B.POOLS]
    lido = dict(y=ly, leverX=B.exact_x(LIDO["lever"]), ladderX=B.exact_x(LIDO["ladder"]), tubX=B.exact_x(LIDO["tub"]),
                kidA=B.exact_x(LIDO["kid"][0]), kidB=B.exact_x(LIDO["kid"][1]),
                chessX=B.exact_x(LIDO["chess"]), machineX=B.exact_x(LIDO["machine"]), husbandX=B.exact_x(LIDO["husband"]),
                tableX=B.exact_x(LIDO["table"]), kidChairX=LIDO["chair"],
                pools=pools, tankY=ly + B.POOL_DEPTH, drainX=B.exact_x(LIDO["drain"]))

    # Region 8's (src/world/topdeck.js): the old lady's sunbed, the court's balls, the flares, the
    # pinata, the aft terrace's gusts and gull, the funnel's wind, gulls and top, the bow's flocks.
    y12 = B.floor_y(12)
    ft = funnel_top()
    topdeck = dict(
        y=y12,
        lady=dict(x=B.exact_x(LADY["m"]), y=y12, half=LADY["half"], tall=LADY["tall"], rivalX=B.exact_x(LADY["rival"]),
                  cardX=B.exact_x(LADY["card"]), viewX=B.exact_x(LADY["view"])),
        shuffle=dict(a=B.exact_x(PEOPLE["amb_shuffle_a"]["at"][1]), b=B.exact_x(PEOPLE["amb_shuffle_b"]["at"][1]), y=B.floor_y(12)),
        balls=[dict(id=bid, x=B.exact_x(m), y=B.floor_y(deck), dir=way, reach=round(reach * 48), period=period, offset=offset)
               for bid, (deck, m, way, reach, period, offset) in BALLS.items()],
        court=dict(ballX=B.exact_x(COURT["ball"]), hoopX=B.exact_x(COURT["hoop"]), y=B.floor_y(COURT["deck"])),
        flares=[dict(id=fid, x=B.exact_x(m), y=B.floor_y(deck), half=round(half * 48), period=period, on=on, offset=offset,
                     chef=chef, **(opts[0] if opts else {})) for fid, (deck, m, half, period, on, offset, chef, *opts) in FLARES.items()],
        shrimp=dict(x=B.exact_x(SHRIMP["m"]), y=B.floor_y(SHRIMP["deck"]), **{k: SHRIMP[k] for k in ("chef", "left", "right")}),
        terrace=dict(gust=TERRACE["gust"], x0=B.exact_x(TERRACE["span"][0]), x1=B.exact_x(TERRACE["span"][1]),
                     top=y12 - 260, bottom=B.floor_y(11), y=y12,
                     towels=[dict(x=B.exact_x(m), y=y12 - up, tint=i + 1) for i, (m, up) in enumerate(TERRACE["towels"])],
                     gull=dict(id="gull_terrace", x=B.exact_x(TERRACE["gull"][0]), y=y12 - TERRACE["gull"][1], floor=y12)),
        sundeck=dict(gust=SUNDECK["gust"], x0=B.exact_x(SUNDECK["span"][0]), x1=B.exact_x(SUNDECK["span"][1]),
                     top=y12 - 200, bottom=y12, y=y12,
                     towels=[dict(x=B.exact_x(m), y=y12 - up, tint=i + 2, colour=SUNDECK["colours"][i]) for i, (m, up) in enumerate(SUNDECK["towels"])],
                     towelDepth=3.11),
        funnel=dict(gust=FUNNEL_TOP["gust"], gulls=FUNNEL_TOP["gulls"], swoop=FUNNEL_TOP["swoop"],
                    hornX=B.exact_x(FUNNEL_TOP["horn"]), toolboxX=B.exact_x(FUNNEL_TOP["toolbox"]),
                    telescopeX=B.exact_x(FUNNEL_TOP["telescope"]), y=ft["y"], roofY=ft["foot"][1], ladderX=ladder_x,
                    x0=ladder_x - 60, x1=ft["x1"] + 40,
                    look=dict(x=B.exact_x(LIDO["machine"]), y=ly, id="src_icecream")),
        # (`front`: a flock on the windscreen's rail, nearer to us than she is on the balcony, the user, 2026-11-23.)
        # (`birds`: each gull's place, pose, facing and whether it floats, FLOCK_BIRDS.)
        # (`x0`, `x1`: from its first gull to its last.)
        flocks=[dict(id=fid, x0=min(B.exact_x(g[0]) for g in FLOCK_BIRDS[fid]), x1=max(B.exact_x(g[0]) for g in FLOCK_BIRDS[fid]),
                     y=B.floor_y(deck) - up, n=len(FLOCK_BIRDS[fid]), front=up > 0,
                     birds=[dict(x=B.exact_x(m), y=B.floor_y(deck) - bu, pose=pose, flip=bool(fl), float=bool(fa))
                            for m, bu, pose, fl, fa in FLOCK_BIRDS[fid]],
                     **(dict(open=[B.exact_x(m) for m in FLOCK_LIFT[fid][0]], lift=FLOCK_LIFT[fid][1]) if fid in FLOCK_LIFT else {}))
                for fid, (deck, a, b, n, up) in FLOCKS.items()])

    # Region 9's (src/world/bow.js).
    wd, br, st, pit = BOW["wedding"], BOW["bridge"], BOW["steam"], BOW["pit"]
    slide_x0 = B.col(B.ALL_POOLS[-1][2]) * B.TILE
    cap_deck, cap_m = BOW["captain"]
    bow = dict(
        wedding=dict(y=B.floor_y(wd["deck"]), plannerX=B.exact_x(wd["planner"]), chapelX=B.exact_x(wd["chapel"]),
                     lookX=B.exact_x(wd["look"]), doors=["part-door-12-82", "part-door-12-74"]),
        piano=dict(x=B.exact_x(BOW["piano"][1]), y=B.floor_y(BOW["piano"][0])),
        # The slide stands on the deck, its chute's foot on the kids' pool's aft rim, its ladder at
        # its aft end (the builder's piece, 63 px long, 46 tall).
        slide=dict(x0=slide_x0, ladderX=slide_x0 + 55, topX=slide_x0 + 44, y=B.floor_y(BOW["slide"]["deck"]), top=42,
                   poolX=slide_x0 - 30),
        captain=dict(x=slot_x(cap_deck, cap_m), y=B.floor_y(cap_deck)),
        nook=dict(x=B.exact_x(BOW["nook"]["m"]), y=B.floor_y(BOW["nook"]["deck"]), up=BOW["nook"]["up"]),
        # (Inside the sauna: its walls' inner faces, 6 px from their middles, and its ceiling's beam, 122 px over the floor;
        # the stove's coals 26 px over it.)
        steam=dict(id="haz_steam", x=B.exact_x(st["stove"]), y=B.floor_y(st["deck"]), half=round(st["half"] * B.PER_M * B.TILE),
                   x0=B.exact_x(st["walls"][0]) + 6, x1=B.exact_x(st["walls"][1]) - 6, top=B.floor_y(st["deck"]) - 122,
                   coals=26, period=st["every"], on=st["on"], tell=st["tell"]),
        siege=dict(id="haz_siege", y=B.floor_y(BOW["siege"]["deck"]), knightX=B.exact_x(BOW["siege"]["knight"]),
                   kingX=B.exact_x(BOW["siege"]["king"]), x=B.exact_x((BOW["siege"]["knight"] + BOW["siege"]["king"]) / 2),
                   until="flag:catch"),
        tag=dict(id="haz_tag", y=B.floor_y(BOW["tag"]["deck"]), x0=B.exact_x(BOW["tag"]["a"]), x1=B.exact_x(BOW["tag"]["b"]),
                 x=B.exact_x((BOW["tag"]["a"] + BOW["tag"]["b"]) / 2), until="flag:catch"),
        pit=dict(id="haz_ballpit", x0=B.exact_x(pit["a"]), x1=B.exact_x(pit["b"]), y=B.floor_y(pit["deck"]),
                 tangerines=[dict(id=i, x=next(e["x"] for e in ents if e["id"] == i)) for i in pit["tangerines"]]),
        bridge=dict(y=B.floor_y(br["deck"]), ceil=B.floor_y(br["deck"]) - 128, x0=B.exact_x(br["a"]), x1=B.exact_x(br["b"]),
                    consoleX=B.exact_x(br["console"]), stationX=B.exact_x(br["station"]), helmX=B.exact_x(br["helm"]),
                    hatchX=B.BRIDGE_HATCH_COL * B.TILE + B.TILE // 2))

    # Region 10 (src/world/finale.js): the sunset's balcony, the air down to the mooring deck, the
    # catch, the cabin.
    F = FINALE
    fb, fm, fh = F["balcony"], F["mooring"], F["home"]
    by, my = B.floor_y(fb["deck"]), B.floor_y(fm["deck"])
    hatch = next(g for g in gates if g["needs"] == "alarm")
    finale = dict(
        balcony=dict(y=by, x0=B.exact_x(fb["a"]), x1=B.exact_x(fb["b"]), backX=B.exact_x(fb["back"]), hatchX=hatch["x"]),
        terrace=dict(x=B.exact_x(F["terrace"]["m"]), y=B.floor_y(F["terrace"]["deck"])),
        gust=F["gust"],
        socks=[dict(x=B.exact_x(m), y=B.floor_y(deck)) for deck, m in F["socks"]],
        gulls=[dict(y=by + g["drop"], x0=B.exact_x(g["a"]), x1=B.exact_x(g["b"]), v=round(g["v"] * 48)) for g in F["gulls"]],
        mooring=dict(y=my, x0=B.exact_x(fm["a"]), x1=B.exact_x(fm["b"]), catX=B.exact_x(fm["cat"]), wallX=B.exact_x(fm["wall"]),
                     railX=B.exact_x(fm["rail"])),
        home=dict(x0=room_x0["cabin"], y=room_floor["cabin"], stepX=room_x0["cabin"] + fh["step"], sitX=room_x0["cabin"] + fh["sit"],
                  catX=room_x0["cabin"] + fh["cat"], husbandX=room_x0["cabin"] + fh["husband"], downShut=fh["down_shut"], upShut=fh["up_shut"],
                  walls=[dict(x=B.exact_x(m), y=B.floor_y(deck), sign=sign) for deck, m, sign in fh["walls"]]),
        # (The pictures are counted by the list `PICTURES` in src/config.js, as the secrets are.)
        totals=dict(tangerines=sum(e.get("count", 1) for e in ents if e["kind"] == "tangerine" or (e["kind"] == "delivery" and e.get("tangerine"))), keeps=KEEPS))

    # (An id is one thing's: an id twice among the things or among the rooms stops the build. The housekeeper of deck 4
    # stood in the map twice, and the game built her twice, one over the other, for days: plan-the-rest §7f, the fill for
    # the whole ship, step 1. A room's door naming its room is not a second room.)
    for what, items in (("thing", ents), ("room", rooms)):
        ids = [e["id"] for e in items if e.get("id")]
        twice = sorted({i for i in ids if ids.count(i) > 1})
        if twice:
            raise SystemExit(f"build_world: the same {what} id more than once: {', '.join(twice)}")

    return rewash(dict(rooms=rooms, ents=ents, flagGives=FLAG_GIVES, funnel=funnel_top(), duct=duct, linen=linen, lido=lido,
                topdeck=topdeck, bow=bow, finale=finale,
                glimpseBalcony=glimpse_balcony, balcony=balcony, drill=drill,
                library=library, flash=flash, flashes=flashes, stage=stage,
                outside=dict(platforms=platforms, walls=walls, ropes=ropes, glass=glass, covers=covers, partition=PARTITION_H, rail=RAIL_H, partitions=partitions, columns=columns,
                             unit=UNIT, units=[dict(x=ux, y=B.floor_y(deck), deck=deck) for deck, ux in units]),
                posts=posts, ladders=ladders, ladderGates=gates,
                hatchPool=dict(x=B.exact_x(LIDO["hatch"]), y=B.floor_y(11), toY=B.floor_y(10)),
                trapdoor=dict(x=B.exact_x(TRAPDOOR_M), y=B.floor_y(6), room=TRAPDOOR_LANDS[0],
                              landX=room_x0[TRAPDOOR_LANDS[0]] + TRAPDOOR_LANDS[1]),
                catch=dict(x=B.x_of(CATCH_M), y=B.floor_y(7)),
                waterY=(B.WATER_ROW + 1) * B.TILE))


def rewash(world):
    """Every background piece the world names (`-bg`) turned into its place's twin: the user's wash levels
    (tools/wash_levels.py), by the deck its y stands on and its metre, the balconies' furniture and anything on
    the outside route of decks 8 to 10 at the balconies' level. A `cover` (a piece drawn again in front of
    someone) has no y of its own: it takes its owner's, so it matches the piece it covers."""
    floors = sorted((B.floor_y(d), d) for d in B.FLOOR_ROW)

    def deck_of(y):
        return next((d for fy, d in floors if fy >= y - 4), None)

    def walk(o, y=None, route=None, balcony=False):
        if isinstance(o, list):
            for v in o:
                walk(v, y, route, balcony)
            return
        if not isinstance(o, dict):
            return
        y = o.get("y", y) if isinstance(o.get("y", y), (int, float)) else y
        route = o.get("route", route)
        f = o.get("frame")
        if isinstance(f, str) and f.endswith("-bg") and y is not None and isinstance(o.get("x"), (int, float)):
            deck = deck_of(y)
            out = balcony or (route == OUTSIDE and deck in (8, 9, 10))
            o["frame"] = wash_frame(f, deck, B.metres(int(o["x"]) // B.TILE), balcony=out)
        for k, v in o.items():
            if k != "frame":
                walk(v, y, route, balcony or k == "furniture")

    walk(world)
    return world


def funnel_top():
    """The funnel's stairway and top (§6.1.10), from the funnel as the game draws it: the roof, the
    casing's shoulder, the lattice's raked front up to its top, the platform along the top."""
    fa = B.x_of(FUNNEL[0]) - 8
    fb = fa + B.x_of(FUNNEL[1]) - B.x_of(FUNNEL[0]) + 16
    base = B.ROOF_ROW * B.TILE
    # (The stairway 12 px out from the lattice's front, the whole of it (the user, 2026-11-18: on its
    # edge the sky showed over the steps, "it looks like a glitch"): the frame's navy edge is a stringer
    # under the treads. Its top still lands on the grating, which reaches 18 px past the corner.)
    out = 12
    return dict(foot=[fa - 14 - out, base], shoulder=[fa + 150 - out, base - 108], head=[fa + 560 - out, base - 500],
                x0=fa + 560, x1=fb - 150, y=base - 500)
