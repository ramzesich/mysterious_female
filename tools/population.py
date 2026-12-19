"""Everything the plan puts on the ship (docs/population.md), as data: the rooms behind doors, the
checkpoints, the tangerines, the books, the pickups, Bumbot's beats, the posts she climbs, the
ladders between routes, the things outside. Positions are metres from the bow on the deck named
(the builder's `x_of`), or pixels from a room's left edge for things inside a room.

The map builder (tools/build_ship_map.py) turns this into maps/world.json, which the game's world
(src/world/) reads. Built step by step (docs/build-plan.md); what a step changed against the spec is
recorded in docs/progress-decisions.md.
"""

# --- Rooms behind doors ----------------------------------------------------------------------------
# A room she enters with E at its door; it shows in the corridor's place, the deck dimmed round it
# (the user's rule, CLAUDE.md). `m`: its door on the deck; on a cabin corridor it takes the nearest
# cabin door's place (`slot`). `width`: the drawing's (tools/draw_rooms.py), its door `door_x` in
# from its left edge. `lock`: as ship_layout's DOOR_LOCKS. `door`: how the door looks from the
# corridor ("crew", "cabin", "open": held open, "hatch", "bookcase"). `doors`: more ways out, each
# (x in the room, where it leads: route, deck, m, lock). `checkpoint`: she comes back at its door.
ROOMS = [
    # Her own crew cabin on deck 3, where the game starts (the user, 2026-11-14): its door in the crew
    # corridor, the sign "Crew" over it (`plate_up`), lit as a checkpoint from the start.
    # `mirror`: her standing mirror is by the cabin's forward wall, and she stops this far from the
    # cabin's edge, in front of it (the user: "an invisible barrier"); E there turns her to it and
    # she fixes her hair, once a press (the ship scene's `tryMirror`; the user, 2026-11-23).
    dict(id="crewcabin", deck=3, m=90, width=240, look="crewcabin", door="crew", plate="CREW", plate_up=True,
         checkpoint="cp_crew", mirror=36),
    # The Medical Center on deck 3 (plan-the-rest §7j, the user, 2026-12-07), behind the door its plaque is over (no plate of
    # its own). Its door 227 px in, so that the room ends where her crew cabin begins (the user: "It doesn't overlap her
    # own crew cabin, right?"): 80.8 to 88.8 m. Its porthole shows the live sea (`windows`: the glass's bounds; the picture
    # is clear only where the glass is).
    dict(id="medical", deck=3, m=85.5, width=384, door_x=227, look="crewcabin", door="crew", windows=[(114, 60, 18, 17)]),
    dict(id="laundry", deck=4, m=112, slot=True, width=336, look="laundry", door="crew", plate="LAUNDRY",
         lock=("card", "hk", 0), checkpoint="cp_laundry"),
    dict(id="store", deck=4, m=165, slot=True, width=240, look="store", door="crew", plate="DRY STORE",
         lock=("card", "hk", 0)),
    dict(id="smcabin", deck=4, m=232, slot=True, width=240, look="crewcabin", door="cabin", plate="STAGE MGR"),
    # (`plate_style`: a door plate's look, src/signs.js; navy on a dark wall, the user, 2026-11-21.)
    dict(id="pantry", deck=5, m=166, width=288, look="pantry", door="crew", plate="PANTRY", plate_style="navy", lock=("card", "hk", 0),
         doors=[dict(x=236, to="inside", deck=5, m=191.5, door="crew", plate="PANTRY", lock=("card", "hk", 0))]),
    # (Its door is at its aft end: the deck's last metres are structure, so the room lies forward of it.)
    # (`plate_lift`: its plate 10 px higher, over the pass's covered lunch: near-catch 1 remade, 2026-11-24.)
    # (A checkpoint since 2026-11-28, the user: with the lunch spilled she went back to deck 4's middle; lit as near-catch
    # 1 ends, `reachCheckpoint` in the ship scene, since she takes the lunch and goes forward, never past its door.)
    dict(id="galley", deck=5, m=250.1, width=336, door_x=336 - 59, look="galley", door="crew", plate="GALLEY",
         plate_side=-1, plate_lift=10, checkpoint="cp_galley"),     # (forward of its door: aft of it the plate was half behind the wall at the deck's end)
    # A cabin being made up, its door held open (population: `amb_maid`): a peek.
    dict(id="maid6", deck=6, m=48, slot=True, width=240, look="cabin", door="open",
         windows=[(181, 35, 19, 37), (202, 35, 20, 37)]),
    dict(id="nook", deck=6, m=189.4, width=240, look="nook", door="bookcase", needs="nook"),
    # The sleepwalker's cabin (rows 85 and 86, the user's plan, 2026-12-03): his door left ajar, she goes in; E at the
    # alarm clock on his nightstand rings it and he comes home (src/world/sleeper.js). Its door on its right (x 181), so the
    # cabin reaches forward from it, 57.1 to 62.1 m, clear of the cafe's glass door. Its picture: tools/build_sleeper.py.
    dict(id="sleeper6", deck=6, m=60.9, slot=True, width=240, door_x=181, look="cabin", door="open"),
    # (At 242.5 m its door and its plate lay on the speaker stack by the stage: the user, 2026-11-14.)
    dict(id="dressing", deck=6, m=241.3, width=240, look="dressing", door="crew", plate="STAGE DOOR", plate_style="navy",
         lock=("card", "ent", 0)),
    # (Its door at the balcony's aft end, by the parapet, so that the booth's window and its catwalk are over the stage: the
    # user, 2026-12-05, "having a light room with a catwalk which is not above the stage makes zero sense"; of the rough,
    # "remove one seat row and move the door to the left one row". It was at 206.1 m, the balcony's forward end.)
    dict(id="lighting", deck=7, m=241.65, width=480, look="lighting", door="crew", plate="LIGHTING", plate_style="navy",
         lock=("card", "ent", 0)),
    # (As long as the boat it is in, the user, 2026-11-21; in through its roof hatch, whose middle is 112 px from the boat's
    # forward end at 155.6 m (143 m until 2026-11-26, the user: "switch between the two red boats"), she climbing up behind
    # the boat into it (`roof`: tools/build_hatch.py), a ladder there inside; `door_x` is draw_rooms.py's LIFEBOAT_DOOR.)
    dict(id="lifeboat", deck=7, m=155.6 + 112 / 48, route="outside", width=408, door_x=112, look="lifeboat", door="roof"),
    dict(id="cleanup", deck=9, m=140, slot=True, width=240, look="cabin", door="open"),
    # (The guest cabin being made up on deck 10's midships hallway, `makeup10`, is gone: "The cabin serves no purpose anyway.
    # Let's remove it", the user, 2026-12-12. Its door stands open, its bedmaker in the doorway shaking out a sheet:
    # `BEDSHEETS`, `amb_makeup_door` in `OPENDOORS`.)
    dict(id="balcabin9", deck=9, m=150, slot=True, width=288, windows=[(243, 45, 18, 82), (263, 45, 18, 82)], look="balcabin", door="cabin",
         lock=("card", "hk", 0),
         doors=[dict(x=262, to="outside", deck=9, door="balcony")]),
    dict(id="adjoin", deck=9, m=176, slot=True, width=432, look="adjoin", door="cabin",
         doors=[dict(x=432 - 59, to="inside", deck=9, m=184, slot=True, door="cabin")]),
    dict(id="balcabin8m", deck=8, m=159, slot=True, width=288, windows=[(243, 45, 19, 82), (264, 45, 8, 82), (274, 45, 7, 82)], look="balcabin", door="cabin", lock=("oneway", 1),
         checkpoint="cp_hall_8m",
         doors=[dict(x=262, to="outside", deck=8, door="balcony")]),
    dict(id="balcabin8a", deck=8, m=230, slot=True, width=288, windows=[(243, 45, 19, 82), (264, 45, 8, 82), (274, 45, 7, 82)], look="balcabin", door="cabin", lock=("oneway", 1),
         checkpoint="cp_hall_8a",
         doors=[dict(x=262, to="outside", deck=8, door="balcony")]),
    dict(id="balcabin9a", deck=9, m=225, slot=True, width=288, windows=[(243, 45, 19, 82), (264, 45, 8, 82), (274, 45, 7, 82)], look="balcabin", door="cabin", lock=("oneway", 1),
         checkpoint="cp_hall_9a",
         doors=[dict(x=262, to="outside", deck=9, door="balcony")]),
    dict(id="balcabin10a", deck=10, m=215, slot=True, width=288, windows=[(243, 45, 19, 82), (264, 45, 8, 82), (274, 45, 7, 82)], look="balcabin", door="cabin", lock=("oneway", 1),
         checkpoint="cp_hall_10a",
         doors=[dict(x=262, to="outside", deck=10, door="balcony")]),
    dict(id="guest10", deck=10, m=235, slot=True, width=288, windows=[(243, 45, 32, 82)], look="balcabin", door="cabin", lock=("card", "hk", 0),
         doors=[dict(x=262, to="outside", deck=10, door="balcony", lock=("flag", "guest"))]),
    # (Between the café's two last windows, its plate over the door: at 185 m it stood in a window, the user, 2026-11-24.)
    # The restrooms by the Chapel (the user, 2026-11-24: "make it entreable to a small restroom cabin, not too wide"):
    # 124 px between the checkpoint's crew door and the glass doors, its door where it stood, 70 px in; a mirror at its
    # forward wall where she fixes her hair (`mirror`, as in her crew cabin).
    dict(id="restroom", deck=12, m=72.6, width=124, door_x=70, look="restroom", door="restroom", mirror=28),
    dict(id="coldroom", deck=11, m=170.458, width=240, look="coldroom", door="crew", plate="COLD ROOM", plate_up=True,
         lock=("card", "hk", 0)),
]

# The shaft (population §6.5; remade 2026-11-23, the user: docs/shaft-remake-log.md): a ventilation shaft from the
# linen room's forward wall to a grille over deck 8's forward corridor, at its true place and length on the ship.
# Its mouth sticks out of the room's left wall, its floor level with the laundry cart's rim (`LINEN["cart_top"]`), so
# that she crawls from the cart straight into it, facing forward as she pushed the cart. Right behind the wall it slopes
# down into the slab between decks 9 and 8 and runs forward there, over the midship lift hall, along the atrium under
# deck 9's side walk, over the forward lift hall, to the first cabins of deck 8 forward. Grilles in its floor show what
# is really under them (m from the bow, a name for the tests); the last one gives way under her.
# px in the linen room's picture: the mouth's ends, the slope's top and foot (from the room's left edge, forward of it
# negative); `height` the shaft's inside, `drop` how far the slope takes her down; `end` the dead end past the way out.
# (`end` was 64: a metre longer since 2026-12-07, for the fan at its forward end, the user. `spiders`: the four on their threads (the user),
# each a px x 38 px aft of a joint, so that no joint's flange is drawn over her gag wherever it has her: by the tangerine in the first
# dark stretch, in the second, between the forward lift hall's grille and the stairs', and just before the way out:
# src/world/shaftwind.js.)
SHAFT = dict(deck=9, drop_deck=8, m_out=66.1667, mouth=(4, 13), slope=(-6, -62), height=36, drop=48, end=112,
             spiders=[5276, 4700, 4220, 3740],
             # (Each straight over a thing that says where on deck 8 she is: a sign, a staircase, a door; the user,
             # 2026-11-23: over bare wall the looks "show nothing, only empty corridors". One to a place, well apart:
             # two close together "look weird" (the user; the atrium had two, the forward lift hall two, the forward
             # cabins three). None on a joint of the duct, which are laid every 2 m from the way out:
             # tools/build_shaft.py checks it.)
             grilles=[(108.7083, "hall"),        # the midship lift hall: its DECK 8 plaque, the lift's door
                      (103.6667, "stairs"),      # the midship stairs: their exit sign, the deck's directory
                      (92.7083, "atrium"),       # the atrium: its glass lift and its curving staircase, both
                      (80.6667, "lobby"),        # the forward lift hall: its DECK 8 plaque, the lift's door
                      (75.6667, "stairs_fwd"),   # the forward stairs: their exit sign, the deck's directory
                      (71.625, "party")])        # the door with the party's balloons       # the door with the party's balloons

# --- Checkpoints (population §2.5; plan-the-rest §7e, the user, 2026-11-19: "Yes, let's try those 19") -----------
# id: (deck, m, route, slot, door). Crew doors; `slot` takes a cabin door's place; `door` the door's picture where it is
# not the white crew door (the theatre's padded ones and the panelled rooms' wood ones, the user's four of 2026-11-26,
# `tools/build_checkpoint_doors.py`), or "trunk:<name>": the lamp over that trunk's own door, no door of its own. The
# rooms' own doors (`checkpoint` above), cabin 8206's and the balcony cabins' (`BALCONY_CPS`) are made by the game.
# A checkpoint stays only if a scare sends her back to it and taking it away would cost her hazards to do again; the
# nine that went (§7e): deck 6 forward, deck 4 aft, the boat walkway's station, the officers' corridor, deck 10's guest
# cabin both sides, the Chapel's lobby, the funnel's top, deck 9's balcony cabin's corridor side.
# A lamp hung lower over its door than the rest, px: Cagney's, clear of the sign over it (the user, 2026-12-18).
LAMPS_LOWER = {"cp_technical": 2}
CHECKPOINTS = {
    # (3 px aft of 72 m, clear of the banner beside it: the user, 2026-12-19.)
    "cp_gangway": (4, 72 + 3 / 48, "inside", False, None),
    # (Centred in the panelling between its pillar and the promenade door, which it stays beside: the promenade's
    # scares come back here.)
    "cp_library": (6, 160.9, "inside", False, "door-walnut"),
    # (A metre aft of the Stardust Lounge marquee's gold post, clear of its first seat.)
    "cp_foyer": (6, 205.3, "inside", False, "door-theatre-red"),
    # (In the Arcade, a clear metre each side: its second cabinet out, the claw machine and the rest a metre aft.)
    "cp_7_aft": (7, 189.15, "inside", False, "door-theatre-navy"),
    # (Deck 9's arrival: the lamp over the crew trunk's own door, the one she comes out of; its white twin 1.4 m aft
    # is gone.)
    "cp_9_arrive": (9, 118, "inside", False, "trunk:magnums"),
    # (Part 11's third round: the lamp over the midships trunk's door on deck 5, the user, 2026-11-28: "Yes". With the
    # wet floor, the car and the flamed pasta a hit on deck 5 sent her back to the gangway on deck 4.)
    "cp_5_trunk": (5, 125, "inside", False, "trunk:midships"),
    # Deck 4's (part 11's third round, step 3b, L2; the user, 2026-11-29: "Both"): the lamp over the theatre trunk's
    # door, as deck 5's. (L1, over the midships trunk's door at 125 m, moved to deck 5's pantry, the user, 2026-11-30:
    # "two lamps very close to each other", the laundry's 13.6 m forward of it.)
    "cp_4_theatre": (4, 240, "inside", False, "trunk:theatre"),
    # (Deck 5's pantry, the lamp over its aft door at 191.5 m: the user, 2026-11-30, "on deck 5 there is a large section
    # without a lamp" (125 to 250 m). `door:<id>`: over a room's door, the lamp only.)
    "cp_5_pantry": (5, 191.5, "inside", False, "door:pantry-2"),
    # (Deck 6's, L3 (part 11's third round, the user: "Ok"): the lamp over the midships trunk's door she arrives by; a bounce
    # on her way to the Library sends her back there, not down to deck 4 or 5.)
    "cp_6_trunk": (6, 125.2, "inside", False, "trunk:midships"),
    # (Deck 6 forward again, L10 (part 11's third round, the fill of deck 6 forward of the trunk): on the Internet Cafe's
    # aft wall, the white crew door, the user's choice of five, 2026-12-03; a hit among the cabins forward of it comes
    # back here, not 50 to 100 m aft at the trunk. The fern moved forward of it, beside the printer. At 73.0 the lobby's
    # glass door at 74 m opened against its frame, 0 px between: 7 px of wall now, the user's "1".)
    "cp_6_cafe": (6, 72.86, "inside", False, None),
    "cp_9_mid": (9, 190, "inside", True, None),
    # (On the strip of wall between the lobby's door and the gym's windows: at 84 m it stood on a
    # treadmill, in the windows.)
    # (In the middle of the panelling it stands in, px 4443: the user, 2026-12-17.)
    "cp_gym": (11, 4443 / 48 - 10, "inside", False, None),
    # (Inside the spa, L8 (part 11's third round; the user, 2026-12-15: "Yes", 11DV, then "swap it with the water cooler": forward of
    # the cooler, clear of the glass door's leaf as it stands open): off the forward stairs or the lift she never passes the
    # gym's, and the sauna's steam sent her back to Cagney's, on deck 12 at 165 m.)
    "cp_spa": (11, 72.2083, "inside", False, None),
    # (The pool attendant's hut aft of pool 2's rim: the kid's and the wet patch's frights come back here. 10 px aft of
    # where it stood, the whole hut on the deck's wood, the lounger beside it gone: the user, 2026-11-26.)
    "cp_pool": (11, 140.8125, "inside", False, None),
    # (Out of the café's window: its run ends short of it, its last table a metre forward.)
    "cp_garden": (11, 193.354, "inside", False, None),
    # (Half a metre clear of the wall across the deck; the wine cabinet beside it is gone.)
    "cp_technical": (12, 165, "inside", False, "door-mahogany"),
    # (Deck 10's officers' corridor, L7 (part 11's third round; the user, 2026-12-14: "10BB"): the white crew door 2 m past
    # the glass door the Officer's card opens, the twin of the bridge's at the corridor's other end. The last lamp on her
    # way down was Cagney's, on deck 12 at 165 m: a hit by the officer who tosses his cap cost her all of that again.)
    "cp_10_officers": (10, 72, "inside", False, None),
    # (Deck 7's teen club, L5, and deck 9's officers' corridor, L6 (part 11's third round; the user, 2026-12-19): the white crew door
    # by the glass door she comes in at, as decks 10's and 11's: the drone's, the cans', the kids' hits, and the measuring officer's, the
    # planes' and the waltz's, sent her back to the last lamp she had passed on another deck.)
    "cp_7_entourage": (7, 72.6667, "inside", False, None),
    "cp_9_officers": (9, 72, "inside", False, None),
    "cp_bridge": (10, 43, "inside", True, None),
    # (Deck 12's aft terrace, L4 (part 11's third round; the user, 2026-12-18: "Ok", and with the two restaurants made again): on the
    # outer face of the wall across the deck, over the terrace's door, where she arrives from the climb; she comes back a step aft of
    # the door. Teppanyaki's flare sent her back down to deck 11's café, 193 m, and up the whole climb. `wall:<metre>`: the face.)
    "cp_12_terrace": (12, 214.25, "inside", False, "wall:214"),
}

# --- Tangerines (population §2.3) ------------------------------------------------------------------
# id: (deck or room id, m or x in the room, count, what it rests on, needs). "table": a small side
# table of its own; a number: that many px up, on a piece already there. `needs`: a flag (the bowl
# Bumbot knocks over) or "break:<id>" (behind a breakable).
TANGERINES = {
    # Her crew cabin's bowl on deck 3 (the user, 2026-11-15): the three painted tangerines made
    # real, each exactly where it was painted (tools/draw_rooms.py `crewcabin`), the third on top.
    "tan_3_bowl_1": ("crewcabin", 121, 1, 33, None),
    "tan_3_bowl_2": ("crewcabin", 128, 1, 33, None),
    "tan_3_bowl_3": ("crewcabin", 125, 1, 38, None),
    "tan_4_30": (4, 31.2, 1, "table", None),
    "tan_4_laundry": ("laundry", 250, 1, 46, None),
    "tan_4_store": ("store", 150, 2, 40, None),
    # (Down onto the table's top beside its little fruit bowl, not on the bowl: the user, 2026-11-25.)
    "tan_5_cafe": (5, 83.6, 1, 23, None),
    "tan_5_dessert": (5, 186.4, 1, 26, None),
    # (Out of the Seven Seas' fruit bowl as Bumbot knocks it off the pass: each where it comes to rest, forward of the
    # spilled fruit; the game rolls them there, `passSpill` in src/world/pass.js. 2026-11-24.)
    "tan_5_bowl_1": (5, 245.25, 1, 0, "bb1"),
    "tan_5_bowl_2": (5, 244.7083, 1, 0, "bb1"),
    "tan_5_bowl_3": (5, 244.0833, 1, 0, "bb1"),
    "tan_5_galley": ("galley", 18, 2, 0, "broken:sec_crate_galley"),       # (where the crate stood: 36 until 2026-12-06)
    "tan_6_high": (6, 26.94, 1, 118, None),
    # (Along the bar's counter to its aft end, off the barmaid's hands: plan-the-rest §7d.)
    "tan_6_windjammer": (6, 142.5208, 1, 32, None),       # (with the bar, 0.5 m forward: step 5)
    # (Three, the user, 2026-12-06, refinement 16: out of the jackpot machine's tray and rolled forward onto the carpet in
    # front of the pair, 1 px forward to 17 px aft of its middle; she pulls from 39 px aft, none under her.)
    "tan_7_jackpot": (7, 153.24, 3, 0, "jackpot"),
    "tan_7_tradewinds": (7, 182.71, 1, 20, None),   # (in the shop's basket, moved with it for the carton, row 31's layout)
    # (Cabin 8206's two on its desk's top, 40 px up (tools/draw_cabin.py), right of the phone and the daily
    # programme: at 104 and 33 px they hung 7 px low in front of its edge, one over the phone; the user, 2026-11-22.)
    "tan_8_8206": ("cabin", 118, 2, 40, None),
    "tan_8_fwd": (8, 23.4, 1, "table", None),
    # (Two since 2026-12-14: one of the old lady's, the user: left on her lounger they looked "like she's a bird nesting them like eggs".)
    "tan_8_aft": (8, 246, 2, "table", None),
    "tan_8_balc_fwd": (8, 100, 1, "out", None),
    "tan_8_balc_aft": (8, 245, 1, "out", None),
    "tan_5_pantry": ("pantry", 190, 1, 23, None),      # (1 px up: the user, 2026-11-25)
    "tan_9_balcabin": ("balcabin9", 150, 1, 30, None),
    "tan_9_cart": (9, 169.6, 1, 28, None),
    "tan_9_luggage": (9, 185.6, 1, "table", None),
    "tan_9_fort": ("adjoin", 267, 2, 0, None),
    "tan_9_duct": ("duct", 567, 1, 0, None),
    "tan_9_balc": (9, 240, 1, "out", None),
    # (Part 11's T: one of the piñata's three moved to deck 9's first balcony, 65.5 to 68.1 m, forward of its plant, on
    # the same round table and in the same spot on it as the aft one, `TANGERINE_NUDGE`: the user, 2026-12-12.)
    "tan_9_balc_fwd": (9, 66.8, 1, "out", None),
    "tan_10_mid": (10, 182, 1, "table", None),
    # (On the reception's desk: 32 m, the spec's place, is inside the deck's front wall.)
    "tan_11_spa": (11, 35.3, 1, 40, None),
    "tan_11_topsiders": (11, 156.35, 1, 30, None),
    # (Off the bare side table inside the buffet queue (plan-the-rest §7d, 4): in the green fruit bowl on the café's table at
    # 187.2 m, past the queue and the cold room's door; the user, 2026-11-25. Its place in the bowl: `SEATS`.)
    "tan_11_fruit": (11, 166.8, 2, 0, None),
    "tan_11_crates": (11, 232.38, 1, 0, "broken:haz_crates_11"),     # (where the crates stand: 232.8 until 2026-12-06)
    "tan_11_crates_top": (11, 232.95, 1, 0, "broken:haz_crates_11_top"),     # (one in each crate since 2026-12-17; hops out aft or forward)
    # On the hot tub's canopy: reached by a jump under it from deck 11 (her head reaches it; nothing drops her from deck 12 since 2026-12-17).
    "tan_11_canopy": (11, 132.5, 1, 90, None),
    "tan_10_tray": (10, 129.8, 1, 0, "flag:trays_10m"),
    # Region 7: in the ice bucket's tray on deck 8 (the steward's rounds go by it), on deck 9 aft's
    # cart, and on the balcony where Bumbot swiped at the gull.
    "tan_8_mid": (8, 178.0 - 6 / 48, 1, 10, None),      # (in the ice bucket, over its rim: `haz_trays_8ice`)
    "tan_9_aft": (9, 244.4, 1, 28, None),
    "tan_10_balc": (10, 160.6, 1, "out", None),
    # (On the bar: 54 m is the grand piano.)
    # (The pair along the counter to its aft end, off the barman's chest: plan-the-rest §7d.)
    "tan_12_spinnaker": (12, 56.1458, 2, 32, None),
    # (Cagney's, balanced on its steel trolley's dome (plan-the-rest §7d, 7), moved to the restrooms' counter by the
    # Chapel, right of the tap: the user, 2026-11-24, "Place a tangerine here. Move some other tangerine here".)
    "tan_12_restroom": ("restroom", 44, 1, 33, None),
    "tan_12_pinata": (12, 210.75, 2, 0, "broken:sec_pinata"),    # (three until 2026-12-12: one went to deck 9's first balcony)
    "tan_funnel": ("funnel", 189.2, 1, 15, None),     # (on the generated toolbox's lid, 15 px up: 2026-11-27)
    # Region 9: on Splash Academy's low table (the plan's snack table), and one among the ball
    # pit's balls (src/world/bow.js shows it as the one orange ball with a leaf).
    "tan_7_splash": (7, 29.0, 1, 16, None),   # (P6, §7f: behind the pillow fort, on its own kids' table; at 41.2 m until 2026-11-26)
    "tan_7_ballpit": (7, 52.4, 1, 0, None),
    "tan_7_ballpit2": (7, 51.8, 1, 0, None),      # (the old lady's other one, the user, 2026-12-14: "into the ball pit, near the tangerine that's already there")
}
# A tangerine moved on what it rests on, the piece left where it stands: id: (px aft, px down).
# (Deck 9's two balconies: into the round table's top, the user, 2026-12-12.)
# (Deck 10's the same: "3px to the right, 2px down", then "1 more px to the right and 1 more px down", the user, 2026-12-14.)
TANGERINE_NUDGE = {"tan_9_balc": (4, 3), "tan_9_balc_fwd": (4, 3), "tan_10_balc": (4, 3),
                   "tan_8_balc_fwd": (4, 3), "tan_8_balc_aft": (4, 3),     # (and deck 8's two, shown to the user first: "Yes", 2026-12-14)
                   "tan_5_cafe": (0, 2)}     # (the atrium's café, into its table's top: the user, 2026-12-14)

# What a tangerine lies on (plan-the-rest §7d, the user's choices of 2026-11-25; the rule: on food service or in a fruit
# bowl, never on bare furniture, balanced on a thing, in the air or behind someone). `SEAT_SPOTS`: where in each piece's
# picture a tangerine lies, (px from the piece's middle, px over its foot), one per tangerine of the spot, measured on the
# approved mock-ups (`assets/source/things/tangerine-seats/`). `SEATS`: id: (piece, m, px along from that metre, px up the
# piece stands, whether the world puts the piece there, and options: `over`, the piece drawn in front of the prop it
# stands on). A tangerine's own `on` and metre are then the seat's.
SEAT_SPOTS = {
    "roomtray-dome": [(8, 19)],            # (at the tray's free end, 2 px into its top: the user)
    "roomtray-cup": [(8, 18)],
    # (The first in the green apple's place, the user; the second on the grapes, 1 px higher since 2026-12-14, the user: "Move the left tangerine 1px up"; only
    # the Garden Café's bowl has two.)
    "fruit-bowl-green": [(2, 10), (-7, 10)],
    "dessert-trolley-plate": [(7, 17)],    # (on the plate where its right dome was)
    "service-cart-plate": [(9, 20)],       # (on the plate by the dome, 3 px in from the cart's end: the user)
    "towel-trolley": [(6, 28)],            # (on the folded towels on its top, right of its handle: the user, 2026-11-25)
}
SEATS = {
    # A room-service tray on its chrome stand, in the early side table's place, the two loads in turn.
    # (`tan_4_30`, `tan_8_aft`: 14 px aft, clear of the corridor's extinguisher.)
    "tan_4_30": ("roomtray-dome", 31.2, 14, 0, True),
    # (P5, §7f: from the corridor at 49.3 m to the forward terrace, in a green bowl on a patio table by its door.)
    # (2 px forward and 1 down, the bowl drawn in front of its table: the user, 2026-12-11.)
    "tan_8_fwd": ("fruit-bowl-green", 23.4, 0, 23, True, dict(over=True)),
    # (Its two side by side at the free end, the aft one over the other: the user's pick of four, 2026-12-14; `spots`, its own.)
    "tan_8_aft": ("roomtray-dome", 246, 14, 0, True, {"spots": [(1, 19), (9, 19)]}),
    "tan_9_luggage": ("roomtray-cup", 185.6, 0, 0, True),      # (behind the luggage until that went, 2026-12-13)
    "tan_10_mid": ("roomtray-dome", 182, 0, 0, True),
    # The green bowl: on the spa's reception desk (its top 38 px up), on the Topsiders bar's counter between its
    # canopy's posts, and on the Garden Café's patio table beside its juice (`tools/build_ship_map.py`).
    "tan_11_spa": ("fruit-bowl-green", 35.3, -7, 37, True),      # (at the new counter's free end, clear of the receptionist, 2026-12-15)
    "tan_11_topsiders": ("fruit-bowl-green", 156.35, -11, 26, True),      # (aft of the barmaid, before its aft post)
    "tan_11_fruit": ("fruit-bowl-green", 166.8, 2, 27, True),         # (on the edge-on top of the café's table in profile, 2026-12-14)
    # The two trolleys, each the map's own piece with its plate.
    "tan_5_dessert": ("dessert-trolley-plate", 186.4, 0, 0, False),
    "tan_9_cart": ("service-cart-plate", 169.6, 0, 0, False),
    # (P4, §7f: from the towel trolley at 230 m, which stays, to a tray on its stand by the last cabin, 9245.)
    "tan_9_aft": ("roomtray-dome", 244.4, 0, 0, True),
}

# --- Pickups ---------------------------------------------------------------------------------------
# id: (deck or room, m or x, what she gets, needs flag[, px up on a piece already there[, the atlas
# piece it is drawn as]]). `what`: "verb:<name>" a new way to move, "book:<n>", "item:<name>" a pocket
# item. All taken with E (population §2.1, §2.2).
ITEMS = {
    # (On the free treadmill's belt, by its rear end, 8 px up, sunk into it a little in front of it (the user, 2026-11-20: it was on the yoga-mat
    # rack's top); its pictures since that day its close-up's: assets/source/closeups/.)
    "item_socks": (11, 89.19, "verb:socks", None, 8, "thing:grip-socks"),
    # Left at the old lady's sunbed when the horn sends her off: her parasol, leaning on it, and her book.
    # The Medical Center's strip of tablets (deck 3, plan-the-rest §7j), standing on its counter from the start (the user, 2026-12-07:
    # "it is better to be able pick up the pills from the start"; the plan had it there once the stage manager had asked),
    # until he has his pills (from here or from his shelf): a pocket thing, so that it goes up the ladder, shown on the HUD.
    "item_strip": ("medical", 36, "item:strip", None, 37, "thing:pills-strip", {"until": "flag:pills"}),
    "item_parasol": (12, 129.12 + 16 / 48, "verb:parasol", "horn", 0, "thing:parasol-closed"),
    # (Book 6, Harry Potter and the Philosopher's Stone, since 2026-11-23: her husband gives her book 1, Atomic Habits,
    # at his table, the user's swap. In the shore excursions' brochure stand at 134 m, in the bottom row's middle pocket,
    # its foot behind the pocket's lip (the stand's lowest five rows drawn again in front of it): the user, 2026-11-23,
    # the Atrium Café's table, book 1's old place, turned down.)
    "book_6": (5, 134 - 1 / 48, "book:6", None, 4, "", {"cover": ("brochure-stand-w20", 134, 5)}),
    "book_2": ("lifeboat", 46, "book:2", None, 17),      # (on the bench left of the ladder, where a vest hung, midway between the flare box and the water can: the user, 2026-11-21)
    "book_3": ("dressing", 118, "book:3", None, 31),
    "book_5": ("cabin", 186, "book:5", None, 32),
    # (Hers for her mojito since 2026-12-14, from the old lady's hand; left lying on the lounger as she runs if she never had one, so that
    # it cannot be missed: the user. `OLDLADY.lies` in src/config.js is the same place.)
    "book_8": (12, 128.5 + 7 / 48, "book:8", "flag:horn&!flag:lady", 14, "@oldlady-book-lying"),
    "book_10": (10, 37.5, "book:10", None, 33),       # on the chart table (1 px lower: the user, 2026-11-28)
    # (§4 2.1, 17: on the life-jacket box's lid at the boat walkway's aft end, its foot 2 px into the lid: the user.)
    "book_11": ("walkway", 230 + 2 / 48, "book:11", None, 30),
    # (§4 2.1, 20: on the console table at the end of deck 9's officers' corridor, left of the captain's door: the user's
    # choice of four, 2026-11-21; on its top row, the table 1 px down.)
    "book_14": (9, 27 + 30 / 48, "book:14", None, 27),
    # (The fifteenth, on top of Splash Academy's bookshelf (58 px tall, at 24.0 m): the user, 2026-11-27. On the way home
    # too, with Bumbot in her arms (`holding`, the user: "Let her also be able to pick up the book on her way").)
    "book_15": (7, 24.0, "book:15", None, 57, "", {"holding": True}),
    # The things to find (docs/plan-three-uses.md §4.1): `what` is "keep:<whose>:<name>", whose
    # being cat (Bumbot's), her or him. The tennis ball is the dog's owner's to give (DOGS).
    # (The feather toy on Entourage's air hockey table since 2026-12-09, in the car's place, mirrored (the user: "The feather (1) will
    # replace the toy car (10). Mirror the feather and place it so that it makes sense"): its handle along the table's top left of the
    # post, its tip 4 px past the forward edge, the cord and feathers hanging off that end (`hang`); `flip` mirrors its picture. It had
    # been on deck 4's climb's shelf since 2026-12-02. The car goes into the claw machine.)
    "keep_feather": (7, 57.85 - 8 / 48, "keep:cat:feather", None, 26, "thing:feather-toy", {"hang": 21, "flip": True}),
    "keep_wool": (5, 24.2, "keep:cat:wool", None, 7, "thing:wool"),                    # in the knitter's basket
    "keep_flag": (5, 140.7, "keep:her:flag", None, 34, "thing:flag-ua"),               # the desk's far end
    # §4 2.1 (2026-11-19), each with its close-up (assets/source/closeups/), placed for the user to judge in
    # play: Bumbot's snack tube on the dry store's bottom shelf, beside its tangerines (the green card);
    # his massage gun on the gym's rowing machine, on its seat (the user, 2026-11-20:
    # not the bench under the barbell); his car on Entourage's air hockey table, left of its post (the
    # user, 2026-11-20: not on the floor).
    "keep_snack": ("store", 173, "keep:cat:snack", None, 40, "thing:snack-tube"),
    # (His massage gun was here, on the gym's rowing machine; since 2026-11-22 the spa's masseur gives it to her after her
    # massage, the user's: `amb_masseur`, src/world/spa.js.)
    # (His car stood on Entourage's air hockey table, left of its post; since 2026-12-09 the feather toy is there, and the car goes into
    # the Arcade's claw machine, the user's.)
    # Hers: her Casio clock (`bookmark` by name) on the chest of drawers left of the door in the cabin being cleaned (deck 9;
    # on the stripped bed until 2026-12-13, the user: "a more appropriate place for the clock"), and her plant
    # on the maid's cabin's windowsill (deck 6): swapped from the plan's places, the cabin on deck 9 being
    # an inside one with no window (the user); the sill is reached with E from the bed, not the floor (`from`:
    # the user, 2026-11-20, "that's why we added the jump on top of the bed"). Her diary
    # on the Stardust balcony's last seat, by the railing over the stage.
    "keep_bookmark": ("cleanup", 16, "keep:her:bookmark", None, 32, "thing:bookmark-book"),
    "keep_plant": ("maid6", 203, "keep:her:plant", None, 56, "thing:plant-pot", {"from": 20}),
    # Bumbot's owl toy, in the beak of the gull on the promenade's wall light (`OWL_GULL`): on the deck
    # under its beak once a lob has made it drop it (the game sets it there, 9 px aft of the gull).
    "keep_owl": ("prom", 140.6, "keep:cat:owl", "flag:owl_dropped", 0, "thing:owl-toy"),
    # (Her massage pad in the diary's place, the user's, 2026-11-28: lying on the seat's near arm (its top outline 21 px
    # up, columns 9 to 31 of the seat's picture), along its middle, nothing over it.)
    # (On the balcony's last seat: 242.25 m till the lighting booth's door came to the balcony's aft end, 2026-12-05.)
    "keep_pad": (7, 240.35 - 2 / 48, "keep:her:pad", None, 21, "thing:massage-pad"),     # (2 px right of the arm's middle: the user)
    # Bumbot's tin of sardines (7), the sushi chef's for a tangerine: handed to her across the counter (E with one;
    # `sushi()` in src/world/topdeck.js), or, for a tangerine thrown at him, set on his glass case's top at his
    # front, where his hand held it, for her to take (the user, 2026-11-20). Since 2026-12-02 his flamingo; on the case its
    # own picture, sitting on the corner with its legs hanging down past the case's end (`hang`: 7 px under its top; the
    # user's option 3, its legs a tone darker: `assets/source/closeups/tries/flamingo/case.py`). (The longer case's corner since 2026-12-18.)
    "keep_sardines": (12, 174 + 162.5 / 48, "keep:cat:sardines", "flag:sushi_tin", 40, "thing:sardine-case", {"hang": 7}),
    # His navy t-shirt (13; in the plan's ice cream spoon's place, the user, 2026-11-21), folded on the first of the
    # sun deck's two loungers over the pools (deck 12, `sunlounger-long`), pressed a little into its slats: only after
    # the table scene, as all four of his ("not lying there before it"); deck 12 opens only by the wall jump past his
    # table. Its close-up is the top half of the shirt with the logo from his photo (`tools/draw_tshirt_logo.py`).
    "keep_tshirt": (12, 111.25, "keep:him:tshirt", "flag:table", 10, "thing:tshirt-folded"),
    # His sleep mask (14), pink-beige with one strap (the user, 2026-11-21), on the slats of deck 12's long lounger
    # on deck 10's first balcony (`BALCONY_SET`; the plan's §7f P3, the row's forward end), pressed a little into
    # them: only after the table scene. Its world picture is its close-up shrunk by hand, outlined, with its tabs.
    "keep_sleepmask": ("b10", 64.417, "keep:him:sleepmask", "flag:table", 12, "thing:sleepmask"),
    # His handheld (15), on the left seat cushion of Champs' new sofa (deck 12, in the aft high table's place): only
    # after the table scene. Its close-up a pro redraw of his model's photo; its world picture the user's own pixels.
    "keep_handheld": (12, 97.9167, "keep:him:handheld", "flag:table", 18, "thing:handheld"),
    # His guitar pick (16; his own, red, from the user's photo), on the amp on the Spinnaker's bandstand (by the piano since
    # 2026-12-15, 47.94 m before),
    # resting on its wide edge, point up (the user's): only after the table scene.
    "keep_pick": (12, 51.8333, "keep:him:pick", "flag:table", 16, "thing:guitar-pick"),
}

# How many things to find there are of each kind, for the HUD (§4.1).
KEEPS = {"cat": 8, "her": 4, "him": 4}

# --- Bumbot's beats (GAME_DESIGN.md §6.1.8) --------------------------------------------------------
# id: (deck or room, m or x, what he is doing, which way he bolts, where he is gone (m or x), needs).
# Each sets its own flag when he is away. Step 0: his built near-catch, no choreography yet.
BEATS = {
    # (Near-catch 1 remade, 2026-11-24, docs/near-catch-1-remake-log.md: on the pass's counter, at a plate of the lunch;
    # everything else of the pass stands from his spot, `PASS` in src/config.js.)
    "bb1": (5, 248.4167, "eat", -1, 203, None),
    # (Near-catch 2 remade, 2026-11-24, docs/near-catch-2-remake-log.md: asleep on top of the Library's return trolley
    # (the user: "He sleeps on top of the book return basket"), `LIBRARY["trolley"]`, so that he, the rope and the aft
    # door are in one picture; he was on the last reading table, 12.6 m from the door. `QUIET` in src/config.js.)
    "bb2": (6, 191.04, "asleep", 1, 195.0, None),
    # (Near-catch 3 remade, 2026-11-24, docs/near-catch-3-remake-log.md: centre stage, in a spotlight of his own, the
    # fly rope's loop over him; he sat at the piano's foot, black on black. `STAGE` here and in src/config.js.)
    "bb3": (6, 247.2917, "wash", 1, 250.6, None),
    # (Asleep on the linen room's bottle shelf, the forward rack's middle, since 2026-11-23: the user; he was on a heap of
    # towels on its floor. The room mirrored the same day: he bolts forward, into the shaft's mouth.)
    "bb4": ("linen", 63, "asleep", -1, 13, None),
    "bb5": (11, 131.27, "fish", 1, 160, None),
    # (Near-catch 6 remade, 2026-11-25, docs/near-catch-6-remake-log.md: washing on the console's aft end, the alarm
    # station beside him; he sat on the floor between the helm and the old panel. `BRIDGE` in src/config.js.)
    "bb6": (10, 30.508333, "wash", -1, 29.2, None),
}
# What a flag gives besides itself: a verb learned at a beat.
FLAG_GIVES = {"bb1": ["verb:dash"], "bb4": ["verb:crawl"], "bb5": ["flag:drain"], "bb6": ["flag:alarm"]}
# He lies this many px up (on the towels, on a counter).
BEAT_LIFT = {"bb4": 36, "bb1": 33, "bb2": 34, "bb6": 38}      # px, or the piece he is on (bb2: the return trolley's top)
# The linen room (tools/draw_linen.py; mirrored 2026-11-23, the user: its door at its aft end, the shaft's mouth on its
# forward wall, so that she pushes the cart, climbs in and crawls on all one way): the chute's hatch (its middle; it
# stands straight over the laundry's cart on deck 4, `laundry_cart` in the laundry's picture, where she lands), the
# cart's rim px up (the generated laundry cart's since 2026-11-23, the user: it replaced the one drawn in code, whose
# rim was 36). The shaft's mouth is `SHAFT["mouth"]`, its floor at the rim's height.
LINEN = dict(chute=129, cart_top=32, laundry_cart=200)

# --- Things she pushes (the push verb, region 4) ----------------------------------------------------
# id: (deck or room, m or x, how far it rolls (m or x), the atlas piece, flag set when it gets there,
# tall: it fills the doorway until then, the side she pushes from: -1 forward of it[, needs: the
# flag before which it is not hers to push]).
PUSHABLES = {
    # The steward's round (the user's VJ, 2026-12-13; src/world/steward.js): his trolley heaped to the ceiling with pillows, pushed
    # forward from its aft side, which she reaches through the family's cabins and the children's fort, past three cabin doors
    # (`PUSH_MORE`). (It had been jammed at 185.2 m behind luggage stacked across the corridor, and at 122.6 before that.)
    "cart_steward": (9, 182, 172, "thing:steward-trolley-bare", "cart_free", True, 1),
    # The linen room's laundry cart: in her way between the door and the towels ("rim": solid, she stands on its rim; the
    # user, 2026-11-23: "make the cart an obstacle there: we cannot move past it, we have to push it"; it stood by the wall
    # and she walked past it, "top"), hers to push from the start: past the towels, where Bumbot wakes and is off into the
    # vent (near-catch 4), and on under the vent, where she climbs onto it.
    # (The generated laundry cart, region 1's, since 2026-11-23: the drawn one's wheels were square and its sheets showed
    # through its rim, the user.)
    # (Mirrored with the room, 2026-11-23: it starts in front of the chute's hatch, where such a cart is parked, and
    # rolls forward to the shaft's mouth, its end against the mouth's, its rim level with the shaft's floor.)
    # (Its end against the mouth's: 13 px further in since the mouth was made half as deep, 2026-11-24.)
    # (The empty cart since 2026-11-24, a stack of pillows in it until Bumbot scatters them, `PUSH_WALL`: the user, "The
    # laundry cart has stack of pillows on top of it. We cannot jump past it, or on top of it"; "Use this cart, but empty.
    # Don't put the pillows on top of the cart linen".)
    "cart_linen": ("linen", 131, 35, "thing:laundry-cart-empty", "cart_linen", "rim", 1),
}
# A pushable that is a wall to the ceiling until a flag is set, whatever its kind after: the linen room's cart under its
# pillows (tools/build_linen_pillows.py, src/world/linen.js).
PUSH_WALL = {"cart_linen": "bb4"}
# More of a pushable: the cabin doors it stops at (m, slots), each a delivery; px she stands further from it; px its block reaches
# forward and aft of its middle (forward he is in it, pulling; aft she is stopped where she takes hold); a condition after which it is gone.
PUSH_MORE = {"cart_steward": {"doors": [179.6, 175.6, 171.6], "stop": 20, "gap": 4, "block": [48, 23], "until": "flag:steward_gone"}}

# The trap door in the stage and the tip of the bow (m), where the catch is.
# (The trap door 246.3 until 2026-11-24: where its new picture has the hole, tools/build_stage.py.)
TRAPDOOR_M = 246.5625
TRAPDOOR_LANDS = ("galley", 86)     # on the flour sacks
# The stage (deck 6, 244-250.67 m; its picture and near-catch 3's pieces: tools/build_stage.py): `wing`, where the
# rival stands hidden behind the forward curtain; `rope`, the fly rope Bumbot rides up, its loop over his spot;
# `spot`, the lantern of the lighting bar that lights him. (The trap door is TRAPDOOR_M; the swinging light is in
# LIGHTS.)
STAGE = dict(deck=6, wing=244.4167, rope=247.625, spot=246.8958)
CATCH_M = 6

# --- Switches: E on a thing sets a flag (step 0's stand-ins for scenes) ----------------------------
# id: (deck or room, m or x, flag, needs, label).
SWITCHES = {
}

# --- Posts she climbs in the grip socks (region 6; 2026-12-03, the user: "this jump mechanic is ridiculous and it should
# be removed ... The socks mechanic should be the same everywhere", the balconies' ↑ and Space): ↑ and Space at one, she
# takes hold, climbs it as a partition's fin (src/world/balcony.js, `tryPost`) and hops onto what it holds up.
# (deck, m, px up to the post's top, px up to where she lands, px along from the post to her landing: toward the
# middle of what she lands on.) The wall jump's grips are gone with it: the atrium's two "pillars" at 86 and 98 m (no
# pillar was ever drawn at either), the sun cover's aft post and the canopy's posts as kick grips.
POSTS = [
    # The Great Outdoors' sun cover, its two posts: the climb up to deck 12 (region 8's way in) starts on the canvas.
    (11, 226, 112, 112, 0), (11, 233, 112, 112, -6),
    # (Not the hot tub canopy's two posts: climbed, her head went through deck 12's floor over it, the user, 2026-12-03:
    # "Canopy doesn't make sense to me". Its tangerine is reached from above, ↓ through deck 12's walk.)
]

# --- People (GAME_DESIGN.md §6.1.6, docs/population.md §3 and §7) ----------------------------------
# id: dict(at=(deck or room, m or x), who=<tools/cast.py name>, face=1 east / -1 west, ...):
#   idle: the clip she or he loops standing; walk=(from m, to m, m/s[, clip]) a loop, with
#   stops=[m...] where they turn aside for stop_ms (out of her way meanwhile), end_ms at each end;
#   touch=(kind, width px, height px[, fright, dx]) what running into them does: "scare" (a fright,
#   or a spill if she carries a tray), "spill" (only ever a spill); carry=[(atlas piece or "@" a
#   picture the game draws, dx, dy, front)] what goes along with them; bubble=(pictogram, when,
#   unless[, range m]) their request; until / after: a condition (src/world/world.js `cond`) that
#   takes them away / brings them; layer: "behind" furniture (a desk), "back" (scenery people,
#   behind her), default beside her; cover=[(atlas piece, m, px up)] built furniture drawn again in
#   front of them (a bar's counter, when its back bar must stay behind them); pose: "front" turned
#   to us (at a rail), "back" turned away (reading a wall); hear: what her cry (D) shows over them,
#   "♥" (one who likes cats) or "shh" (a quiet place), or "own" (their part of the story answers it;
#   docs/plan-three-uses.md §2); walkers stop and stand aside, the rest standing about turn to look.
PEOPLE = {
    # Region 1, deck 4.
    # (The tourist who stood at 24 m, washed, "serves no purpose" (the user, 2026-11-29): since deck 4's fill he paces
    # there with his map, in her way, `haz_lost_4` in `QUEUES`, 42.)
    "haz_porter": dict(at=(4, 58), who="porter", face=1, walk=(53.5, 64, 1.0, "cart"), end_ms=1500,
                       touch=("scare", 46, 44, "cart", 12),
                       # (In the air only these, by her middle: him to under his shoulders, the bags' heap to 36 px of its
                       # 54, a few px in from its ends, a hop passing through its top bags (the user's C, 2026-11-28: with
                       # the whole box a hop over him was "very hard", caught in mid air); px from his middle the way he
                       # faces, and px up. Swept: a full hop at him walking at her clears from 9 of 17 take-offs, 4
                       # before; at him standing 5, none before; from behind none, he turns at his loop's end.)
                       # (A part's fourth number: its top, px up, where she can come down on it. Over the bags in
                       # a jump that is going to be caught, by them or by the man past them, she is caught there and
                       # then, at their top, not sunk into them or into him; the user, 2026-11-29: "Don't make her go
                       # down and then up". The same take-offs clear as before: 8 of 17 at him walking at her.)
                       touch_parts=[(-4, 4, 44), (15, 34, 36, 54)],
                       carry=[("luggage-trolley", 24, 0, False), ("suitcases", 24, 29, False)]),
    # (1 px lower: he stood a px over the floor, the user, 2026-12-11.)
    "npc_officer": dict(at=(4, 65.6), who="officer", face=1, idle="idle", dy=-1,
                        bubble=("tray", "!card:deck", None, 4)),
    # (The lady in her bathrobe at 130 m is a standing line of one since 2026-11-29, `QUEUES` `haz_robe_4`: as she was
    # she spilled every load, making way for nothing.)
    # (At the folding table, 22 px aft of the wall shelf: in front of it she hid its tangerine; plan-the-rest §7d.)
    "amb_folder": dict(at=("laundry", 280), who="folder", face=1, idle="idle"),
    # Region 1, deck 5.
    # The security officer on deck 5's forward stairs, his first appearance: he stands on the second step, his net's foot on the third, looking
    # up them, and is what keeps her from going up: no rope and no sign, nothing she does reaches him (the user, 2026-12-17: "He just stands
    # there, looking up (animation). We cannot use the stairs. That's it"). He stood past the lift, the rope and its SEARCH IN PROGRESS
    # across the stairs' foot, and shook his head at her. In his own colours (`in_way`; at 12% "too strong", the user).
    "amb_search_5": dict(at=(5, 78.5417), who="rival", face=-1, idle="upstairs", layer="flight", dy=18, in_way=True, until="region:2"),
    # Deck 5's midship stairs (plan-the-rest §7l, 2; the user, 2026-12-18): the cleaner on their fourth step, facing up them, her mop on the step
    # above (`mop-stairs`, assets/source/people/cleaner-raw/mop_stairs.py), behind her as the officer; no rope at the foot, the yellow WET FLOOR
    # stand there instead (`prop_wetfloor`), and under the mop the puddle it leaks onto the floor through the open steps (`haz_mop_5`). She does
    # not bounce her ("The cleaner stops bouncing us"). Until 2026-12-18 she stood in her way at their foot (a standing line of one,
    # `haz_cleaner_5`), turning round by turns to mop a strip forward of them that dried.
    "amb_clean_5": dict(at=(5, 106.0833), who="cleaner", face=-1, idle="mop-stairs", layer="flight", dy=36, in_way=True, until="region:3"),
    # Deck 5's aft stairs (plan-the-rest §7l, 3; the user, 2026-12-18, mock-up 3A, "Swap them"): the show's two dancers rehearsing their number on
    # them, their own `dance`, facing each other, he on the second step facing up, she on the fifth facing down; behind her as the officer, nothing
    # she does stirs them; no rope at the foot, REHEARSAL IN PROGRESS on deck 6's end only. Off to the stage when region 3 opens (they are on it
    # meanwhile too, `amb_dancer_her`, 50 m away and never in the same view). Until 2026-12-18 a rope alone, nobody.
    "amb_rehearse_him": dict(at=(5, 199.0 - 22 / 48), who="dancer_him", face=-1, idle="dance", layer="flight", dy=18, in_way=True, until="region:3"),
    "amb_rehearse_her": dict(at=(5, 199.0 - 55 / 48), who="dancer_her", face=1, idle="dance", layer="flight", dy=45, in_way=True, until="region:3"),
    # (`npc_`, in full colours, since 2026-12-14: she has a letter for her, QUIRKS' `gs_letter`; an envelope in her cloud
    # until she has handed it over once, the user.)
    "npc_reception": dict(at=(5, 99.55), who="receptionist", face=-1, idle="idle", layer="behind", dy=-1,
                          bubble=("envelope", None, "flag:letter", 4)),
    # (The photo session on the atrium's double staircase, the user, 2026-12-12, "make more sense now that we changed the
    # staircase": "place the photographer and the lady he photographs on the opposite stairways, somewhere just below the
    # middle of the way up", then "replace the old lady there with the bride from the wedding ceremony". He on the forward
    # arm, she on the aft one, each on its sixth step of sixteen (82 px from the staircase's middle, 92.1667 m; 64 px up,
    # 1 px down as deck 5's standing people), behind the near balustrade as she is when she climbs (`layer="stairs"`).
    # Out of her reach behind the block's rope, so no longer the standing lines `haz_photo_5`, `haz_posed_5`; in full
    # colour all the same (`in_way`), as they were shown and approved: they are why the stairs are shut. There until the
    # block is out of her way (`lifted`: region 3, or `?cards=all`, when the stairs are hers to climb).)
    "amb_photo_5": dict(at=(5, 90.4583), who="photographer", face=1, idle="idle", layer="stairs", dy=63, in_way=True, until="lifted:photographer"),
    "amb_posed_5": dict(at=(5, 93.875), who="wed_bride", face=-1, idle="idle", layer="stairs", dy=63, in_way=True, until="lifted:photographer"),
    # (The photographer, the lady he photographs and the cleaner stand in her way since 2026-11-29, each a standing line
    # of one: `haz_photo_5`, `haz_posed_5`, `haz_cleaner_5` in `QUEUES`. The gentleman who posed with the lady is gone:
    # the user, "one of the people, whom he photographs, should go".)
    # (Restaurant Reservations, part 11's third round, 35: the wife and the clerk talk at the desk's forward side, in
    # her way, `haz_talk_5` in `QUEUES`; her husband paces with his phone, `haz_pacer_5`, when his clip is approved.)
    # (He serves the two diners' tables, 2 and 4, and clears them on his next round, the way he faces each: forward
    # at table 2, aft at table 4 (`serve`: the table's m, his facing; `WAITER` in src/config.js; his clip
    # assets/ship/waiter/). Bumped into: she bounces off him and sits, as off the lady in her bathrobe, 10f, and he
    # steadies his tray (the user, 2026-11-28; he only spilled her tray before). At his loop's ends he stands as he walks,
    # his tray up (`hold`): his still facing us has a dish of its own drawn in, "a double dish".)
    "haz_waiter": dict(at=(5, 172), who="waiter", face=1, walk=(170.2, 192.2, 1.5, "serve"), serve=[(175.4, -1), (184.2, 1)],
                       hold="serve", end_ms=900, touch=("scare", 22, 56, "waiter"), dy=-1,
                       # (His tray and cloche 1 px lower with him, 2026-12-03: 42 and 45 before.)
                       carry=[("@tray", 9, 41, True), ("@load-cloche", 9, 44, True)]),
    # (The Seven Seas' host stands in her way since 2026-11-29, the user: "Yes, the host is an obstacle too":
    # `haz_host_5` in `QUEUES`.)
    "amb_chef_7s": dict(at=("galley", 182), who="chef", face=-1, idle="idle"),
    # Diners (drawn seated, each on a chair of their own, in a dining chair's place at a table).
    # (The diners on the restaurants' own chairs, 2026-11-26, sat as her husband sits at his table: the back 1 px in front
    # of the backrest's inner edge, the thighs on the seat, the knees under the table; on the Seven Seas' chairs redrawn
    # side-on (each chair's place: `around()` in
    # tools/build_ship_map.py, a px is 1/48 m). They had chairs of their own drawn over the room's, the user, 2026-11-26.)
    # (Made again, each with a loop of their own (the user, 2026-12-18: "The NPC's that we're redoing, have to be redone properly"): she props her elbow
    # on the table, her chin on her hand, gazes out, sighs, sits up; he drums his fingers and leans to look for the waiter. Their hands lie on the
    # table, so they are in front of it, no `cover`. Nothing reaches them, neither her cry nor a tangerine, as Cagney's couple.)
    "amb_cucina_her": dict(at=(5, 159.8 - 20 / 48), who="cucina_lady", face=1, layer="back", idle="hold", hear="own",
                           cycle=[("hold", 1), ("up", 1), ("rest", 1), ("lift", 1), ("gaze", 1), ("sigh", 1), ("rest", 1), ("down", 1)]),
    "amb_cucina_him": dict(at=(5, 164.1 + 20 / 48), who="cucina_man", face=1, layer="back", idle="hold", hear="own",
                           cycle=[("hold", 1), ("drum", 3), ("hold", 1), ("lean", 1), ("look", 1), ("back", 1)]),
    # (The waiter's two diners, tables 2 and 4 of the Seven Seas' forward part, 2026-11-28; made again, each with a loop of their own, the user, 2026-12-19, 5ZM: the extravagant
    # lady in the turban sips her wine; the man in burgundy nods off, wakes with a start, sits up. Their pictures' middle is their table's; the armchair's near arm and the table
    # over them. Nothing reaches them, as La Cucina's two.)
    "amb_7s_green": dict(at=(5, 175.4), who="seas_turban", face=1, layer="back", idle="hold", hear="own", cycle=[("hold", 1), ("sip", 1)],
                         cover=[("velvet-chair-arm", 175.4 - 19 / 48, 0), ("seas-table-flowers-w20", 175.4, 0)]),
    "amb_7s_burgundy": dict(at=(5, 184.2), who="seas_burgundy2", face=1, layer="back", idle="hold", hear="own",
                            cycle=[("hold", 1), ("drowse", 1), ("sleep", 2), ("start", 1), ("settle", 1)],
                            cover=[("velvet-chair-arm", 184.2 + 19 / 48, 0, True), ("seas-table-flowers-w20", 184.2, 0)]),
    # (The aft part's two, made again, each with a loop of their own, the user, 2026-12-19, 5ZO, and swapped, "Please swap these two": the man in white at the first table reads his watch,
    # straightens his bow tie, looks up hopefully; the extravagant lady in the plumed hat sips her wine, facing him. Both turned, their pictures' middle their table's, the table over them.)
    "amb_7s_him": dict(at=(5, 213.0), who="seas_white2", face=-1, layer="back", idle="hold", hear="own",
                       cycle=[("hold", 1), ("lift", 1), ("read", 1), ("lower", 1), ("hold", 1), ("reach", 1), ("tie", 2), ("rest", 1), ("up", 1), ("hope", 1), ("back", 1)],
                       cover=[("seas-table-dinner-lt", 213.0, 0)]),
    "amb_7s_her": dict(at=(5, 221.8), who="seas_hat", face=-1, layer="back", idle="hold", hear="own", cycle=[("hold", 1), ("sip", 1)],
                       cover=[("seas-table-dinner-lt", 221.8, 0)]),
    # Region 2, deck 6: the cabins, the Internet Cafe, the atrium walk, Bliss, the shops, the Windjammer.
    # (Twice her bed-making, then she stretches her back, in a loop: `cycle`, the user, 2026-11-20.)
    "amb_maid": dict(at=("maid6", 150), who="maid", face=1, idle="make", cycle=[("make", 2), ("stretch", 1)]),
    # (On the café's office chair at its middle terminal, an ergonomic one side-on, its armrest drawn again over her;
    # 4 px up and 2 back, the user's, her feet on a footrest, the desk's legs drawn again over them. The Seven Seas' two have their table drawn again in front of them, `cover`, as her husband his chair's arm.)
    # (Her chair at 73 m less 282 px since 2026-12-03, the café's desks closer together and centred, the user; it was
    # at 67.6 m: `tools/build_ship_map.py`.)
    "amb_surfer": dict(hear="shh", at=(6, 73 - (282 - 8) / 48), who="surfer_braids", face=1, layer="back", dy=4, idle="round",
                       cover=[("office-chair-arm-lt", 73 - (282 - 2) / 48, 19), ("cafe-desk-under-lt", 73 - (282 - 26) / 48, 0)]),
    # (The couple at the atrium's rail are `haz_couple_6` in QUEUES since 2026-12-03, row 82.)
    # Part 11's third round, deck 5: the boy whose car it is, by the wall map (20); La Cucina's waiter at his cheese
    # trolley, facing the lady's table (21: his `flourish` is the flare's tell).
    "amb_rc_boy": dict(at=(5, 129.3), who="rc_boy", face=1, idle="idle"),
    "amb_cucina_waiter": dict(at=(5, 157.35), who="cucina_waiter", face=1, dy=-1),
    # (Standing, hands down, until she dances; then his `bob`, slower: the world's dance quirk. 2 px aft: the user, 2026-12-02.)
    "amb_dj": dict(at=(6, 121.3 + 2 / 48), who="dj", face=-1, layer="behind"),
    # On Bliss's sofa, behind her way (the user, 2026-12-15): a lady with a martini, watching the couple twist; src/world/bliss.js sets
    # her frames.
    "amb_bliss_lady": dict(at=(6, 112.5625), who="bliss_lady", face=1),
    # (The Photo Studio's photographer and the model ship's guest are standing lines of one since deck 6's fill, `QUEUES`
    # `haz_studio_6`, `haz_modelguest_6`: the user, 2026-12-01, "1. Obstacle 2. Obstacle".)
    "amb_barman_wj": dict(at=(6, 142.1), who="barmaid", face=-1, idle="idle", layer="back",
                          cover=[("bar-counter-bg", 142.1, 0), ("tan-bar-stool-bg", 142.1, 0)]),
    # The blues guitarist's audience (part 11's third round, step 5; the user's guitarist, 2026-12-01: "In front of a
    # middle-aged audience, sitting in their armchairs or a sofa"), placed by the user in the editor (docs/editor/
    # take-windjammer): the man in burgundy and the guest in coral in the club chairs at the round table, "obscured by
    # the armchairs, but they should obscure the table" (the chairs drawn again over them; the aft one is the mirrored
    # chair); on the sofa, facing him, the man with the beer and the lady with the wine in front of him.
    # (Each with a loop of their own, the user, 2026-12-19, 6G: he pats his knee and nods; she sways, sips her cocktail; he taps his foot, a swig of beer; she sways with her eyes closed, sips her wine.
    # The same four pictures, in their own colours. Nothing reaches them, neither her cry nor a tangerine.)
    "amb_wj_burgundy": dict(at=(6, 139.2708), who="wj_burgundy2", face=1, layer="back", idle="hold", hear="own",
                            cycle=[("pat", 4), ("hold", 1), ("pat", 2), ("hold", 2)],
                            cover=[("club-chair-side-bg", 139.125, 0)]),
    "amb_wj_guest": dict(at=(6, 139.9583), who="wj_guest2", face=-1, layer="back", idle="hold", hear="own",
                         cycle=[("sway", 3), ("hold", 1), ("sip", 1), ("hold", 1)],
                         cover=[("club-chair-side-bg", 140.0833, 0, True)]),
    "amb_wj_beer": dict(at=(6, 145.7708), who="wj_beer2", face=-1, layer="back", idle="hold", hear="own",
                        cycle=[("tap", 6), ("hold", 1), ("swig", 1), ("hold", 1)]),
    "amb_wj_wine": dict(at=(6, 146.25), who="wj_wine2", face=-1, layer="back", idle="hold", hear="own",
                        cycle=[("sway", 2), ("hold", 1), ("sip", 1), ("hold", 1)]),

    # The Library: she stands behind her desk; her bubble while any book is in her pocket.
    "npc_librarian": dict(hear="own", at=(6, 192.3), who="librarian", face=-1, idle="idle", layer="behind",
                          bubble=("book", "books:held", None, 4)),
    # The promenade: the jogger's loop on the JOGGING lane (she hops him or stands aside, ↑). (The rival peering under a
    # boat at 190 m, `riv_prom`, who ran off as she came, was taken out: the user, 2026-12-05, "Not needed".)
    "haz_jogger": dict(at=("prom", 150), who="jogger", face=1, walk=(116.5, 210.6, 2.2, "run"), end_ms=400,
                       touch=("scare", 14, 40, "jogger")),
    # (Deck 7's carpet fitter, by the 7-8 flight's foot, is in QUEUES since the play-test: `haz_fitter_7`.)
    # (The couple at the plaques, `amb_couple_7_her` and `_him`, are `haz_plaques_7a` in QUEUES since row 89, 2026-12-05:
    # both walk the aft plaque wall since row 90, each a half of it.)
    # Region 3, the theatre (deck 6). The stage manager at the curtain; two dancers rehearsing on
    # the stage until Bumbot's beat, standing by the front row after; the rival where the trap
    # door dropped him, on the galley's flour sacks; three in the stalls.
    # (He is all in black: in front of the red curtain's leg, where he shows; at 245 m he stood in the
    # drum kit, black on the dark stage. The user, 2026-11-19: he and the swinging light change places,
    # he to the stage's aft curtain, facing it.)
    # (Near-catch 3 remade, 2026-11-24, the user: "switch places: the stage manager and the dancers": he between
    # Bumbot's spot and the dancers, turned to them, his back to the cat until the scene; they at the aft curtain.
    # After it he faces the hole: the Story turns him, `stageAfter`.)
    "npc_stagemanager": dict(at=(6, 248.5), who="stagemanager", face=1, idle="idle",
                             bubble=("pills", "flag:bb3", "card:ent", 4)),
    "amb_dancer_her": dict(at=(6, 249.3333), who="dancer_her", face=1, idle="dance", until="flag:bb3"),
    "amb_dancer_him": dict(at=(6, 250.25), who="dancer_him", face=-1, idle="dance", until="flag:bb3"),
    # (Off the stage they stand by the front row, talking. They sat on the floor there at first: the
    # user, 2026-11-14: "What are they doing? They look weird and out of place.")
    # (Since 2026-11-24 they stay where they rehearsed, stopped, turned to the hole in the stage: they vanished from
    # it in one frame and stood by the front row.)
    # (Gone once the stage is cleared for her bow, the user, 2026-12-05: "Remove the two dancers". With no walk of their own,
    # that is done out of her sight: `stage_clear`, src/world/stage.js.)
    "amb_dancer_her_off": dict(at=(6, 249.3333), who="dancer_her", face=-1, idle="idle", after="flag:bb3", until="flag:stage_clear"),
    "amb_dancer_him_off": dict(at=(6, 250.25), who="dancer_him", face=-1, idle="idle", after="flag:bb3", until="flag:stage_clear"),
    "riv_galley": dict(at=("galley", 62), who="rival", face=1, still="sit", after="flag:bb3", until="region:4"),
    "amb_audience_1": dict(at=(6, 212.29), who="aud_gent", face=1, layer="back"),
    # Region 4 (Housekeeping). The steward at his jammed cart (the story moves him with it), the
    # honeymooners at their door, the bedmaker in the cabin being cleaned; strollers on the atrium's
    # walks; the security officer in the laundry, waiting for his uniform.
    # (On his round since 2026-12-13, src/world/steward.js; gone once he has wheeled his trolley in at the crew door.)
    "npc_steward": dict(at=(9, 181.6), who="steward", face=1, idle="tug", until="flag:steward_gone",
                        bubble=("cart", "!flag:cart_free", None, 4)),
    # (Their camera in the bride's hands; both 2 px lower than their sheet, as their scene has them: the user, 2026-12-13,
    # "move them 1px down", of its picture on the floor's row; src/world/honeymoon.js takes over from these very frames.)
    "npc_bride": dict(at=(9, 135.0 - 3 / 48), who="bride", face=-1, idle="camera", until="flag:photo", dy=-2,
                      bubble=("camera", None, "flag:photo", 3)),
    "npc_groom": dict(at=(9, 135.75), who="groom", face=-1, idle="wait", until="flag:photo", dy=-2),
    # (The man with the deck plan who stood at 104.7 m is gone: the golfer, `haz_golfer_9`, has the lobby; the user, 2026-12-12.)
    # (The man photographing the dome who stood at 86.6 m is an obstacle now: `haz_domeman_10`; the user, 2026-12-13.)
    "riv_laundry": dict(at=("laundry", 124), who="rival_towel", face=1, after="region:4", until="region:6"),
    # Region 5 (deck 8 forward, "calm, hers"): the birthday girl at the door with the balloons.
    # (Half her corridor's wash, its 35% too strong on her: the user, 2026-12-03, "Her wash has to be tuned", as the
    # photographer's and the lady's on the way home.)
    # (Gone to bed with the catch, the party over for the night: its door shut, its balloons and music gone; the user,
    # 2026-12-05.)
    "amb_birthday": dict(at=(8, 71.95), who="partygirl", face=-1, idle="dance", layer="back", wash_by=0.5, until="flag:catch"),
    # Region 6 (Lido, deck 11). The gym's two; the kid with the water pistol, in the hot tub until
    # Bumbot's beat and on the aft pool deck after (the story moves him: src/world/lido.js); (the
    # security officer on his knees at a lounger was taken out: the user, 2026-12-18); Topsiders' barman; the fans on the
    # flights up; her husband at the first table by the ice cream machine; guests at the far tables.
    # (The treadmills' consoles are at their forward ends: she faces it, on the belt behind it; in front of the machine
    # and 2 px higher on its belt since 2026-11-26 (the user: "shift her 2 pixels up, and change her depth to obscure the
    # treadmill"); its near handrail was drawn again across her until then.)
    "amb_treadmill": dict(at=(11, 86.6 + 0.21), who="runner", face=-1, idle="run", layer="back", dy=9),
    # (The man with the dumbbells has a barbell across her way since 2026-12-17: `BARBELLS`.)
    "npc_kid_tub": dict(hear="own", at=(11, 132.96), who="kid", face=-1, layer="behind", until="flag:bb5"),
    "npc_kid": dict(hear="own", at=(11, 146.0), who="kid", face=-1, idle="idle", after="flag:bb5",
                    bubble=("softserve", "!flag:kid_fed&!flag:home", None, 5)),
    "amb_barman_top": dict(at=(11, 155.65 + 6 / 48), who="barman_top", face=-1, idle="shake", layer="behind"),
    # (First in the queue for the Sports Bar, facing its door, against the wall, clear of the lift's doors: the user, 2026-12-15, 11BY;
    # washed 12%, as the third on the stairs and all three in the bar, not the lobby's 20%.)
    "blk_fan_a": dict(at=(11, 200.6), who="fan_a", face=1, idle="waiting", until="region:8", layer="back", wash_by=0.6),
    "blk_fan_b": dict(at=(11, 201.3), who="fan_b", face=1, idle="waiting", until="region:8", layer="back", wash_by=0.6),
    # (The third, `fan_c`, sits on the stairs on deck 10: `STAIRFANS`, the user, 2026-12-14.)
    # (On the evening of the catch he waits in cabin 8206, and stays there after the ending: `npc_husband_home`, region 10.
    # The evening goes on after the ending, the user, 2026-11-23: "I want the exploration after the ending have the same
    # state as at the ending".)
    # (In the patio chair left of the table: his back on its backrest, its near arm drawn in front of him, his far leg
    # behind the table, `under`; 219.73 and 219.646 put them on the chair's px.)
    "npc_husband": dict(at=(11, 219.73), who="husband", face=1, idle="idle", until="flag:catch",
                        under="far", cover=[("patio-chair-arm-w20", 219.646, 0)],
                        bubble=("softserve", None, "flag:table", 5)),
    # (The reader at the table before theirs is a line of one since 2026-12-15: `haz_reader_11`, QUEUES.)
    # (The couple at the last table: `HAT_PAIR` since 2026-12-15.)
    "amb_audience_2": dict(hear="shh", at=(6, 213.25), who="aud_lady", face=1, layer="back"),
    # (The man with the popcorn tub, `haz_popcorn`: in deck 6's stalls at 226.54 m until 2026-12-05, then the Stardust
    # balcony's first seat, the user: "Move the popcorn man from deck 6 here, put him at the first forward row".)
    "amb_audience_3": dict(at=(7, 204.2), who="aud_popcorn", face=1, layer="back"),
    # (Deck 6's 12, the second popcorn guest (the user, 2026-12-02: "a", "A woman"): in the aisle seat at 233.2 m, her tub
    # tipped now and then as the man's, `POPCORN`.)
    "amb_popcorn2": dict(at=(6, 233.2), who="aud_popcorn2", face=1, layer="back"),
    # Region 3, deck 7: Magnum's, the casino, Tradewinds, the Arcade, the Stardust balcony.
    "amb_barman_mag": dict(at=(7, 113.6), who="barman", face=1, idle="idle", layer="back",
                           cover=[("bar-counter-bg", 113.6, 0), ("chrome-stool-bg", 113.6, 0)]),
    # (Magnum's pianist is one picture with his piano since 2026-12-05: `PIANIST` below, tools/build_pianist.py.)
    # (The croupier and the old lady at the roulette, made again at its new table, one picture on one clock so that they are always in step: the bet laid, the wheel spun, she leans in, loses, slumps; the user,
    # 2026-12-19, plan 7n's place 5; assets/source/people/roulette-raw/clips.py, whose middle column stands here. The wheel's handle is theirs. Nothing reaches them.)
    "amb_croupier": dict(at=(7, (8055 - 480) / 48), who="roulette_pair", face=1, layer="back", idle="hold", hear="own",
                         cycle=[("hold", 1), ("bet", 1), ("spin", 1), ("turn", 3), ("slow", 1), ("stop", 1), ("lose", 1), ("sad", 1), ("up", 1)]),
    "amb_player_cowboy": dict(at=(7, 162.4), who="cowboy", pose="back", layer="back"),
    "amb_shopper": dict(hear="♥", at=(7, 173.8), who="shopper", face=-1, idle="idle", layer="back"),
    "amb_teen": dict(at=(7, 187.0), who="teen", pose="back", layer="back"),
    "amb_balcony_1": dict(at=(7, 219.4), who="aud_girl", face=1, layer="back"),
    "amb_balcony_2": dict(hear="♥", at=(7, 231.76), who="aud_granny", face=1, layer="back"),
    # Region 7 (Outside). The guest locked out on his own balcony, deck 10 aft (in his cabin once
    # she has let him in: the story walks him in); the boat drill's two. (The security officer looking into a tender on the
    # boat walkway was taken out: the user, 2026-12-18.)
    "npc_balcony_guest": dict(at=("b10", 236.2), who="balcony_guest", face=-1, idle="idle", until="flag:guest",
                              bubble=("padlock", None, "flag:guest", 5)),     # (a lock alone: the user, 2026-12-14; his round: src/world/lockedout.js)
    # (In, 16 px aft of where he stood: the wall lamp sat on his head, the user, 2026-11-26.)
    "npc_guest_in": dict(at=("guest10", 212), who="balcony_guest", face=-1, idle="idle", after="flag:guest"),
    # (The winch's crewman is the drill's own since 2026-11-21: one picture of him and his winch, `DRILL["winch"]`.)
    "amb_drill_officer": dict(at=("walkway", 192.6), who="drill_officer", face=-1, idle="idle", layer="back"),
    # Region 8 (deck 12 from Champs aft, the funnel). Champs' three at the TVs; the old lady on her
    # sunbed across the sun deck's walk (src/world/topdeck.js: she glares, dozes over her mojito,
    # bolts at the horn); the security officer on his knees at the loungers; the shuffleboard's two;
    # the engineer at the technical ladder's foot, and on the funnel's top once he has had his
    # coffee (by the cord until the horn, reading after); the restaurants' people; the fans in the
    # Sports Bar once they are off the stairs.
    # (The fan in stripes standing at the bar's forward stool gave way to a seated fan at the bar's forward end, facing it:
    # the user, 2026-11-21, when the bar grew.)
    # (1.7 m forward at the longer counter's forward end: 2026-12-17.)
    # (Made again at full size, their stools in profile, and the bartender behind the counter, 10 px up to show his hands: the user, 2026-12-18. src/world/fan.js sets their frames.)
    "amb_champs_d": dict(at=(12, 4756 / 48 - 10), who="champs_woman", face=1, layer="back", dy=-1),
    "amb_barman_champs": dict(at=(12, 4817 / 48 - 10), who="champs_tender", face=1, layer="behind", dy=10),
    # (The two fans 15 px forward and 2 px down, the seated one at the bar's aft end facing it, off the high table that
    # gave way to the sofa: the user, 2026-11-21.)
    # (The fan before the screen is `haz_fan_12` in `QUEUES` since 2026-12-18: src/world/fan.js, which sets the man in green's cheer by the goals too.)
    "amb_champs_c": dict(at=(12, 4967 / 48 - 10), who="champs_man", face=-1, layer="back", dy=-1),
    # (Made again from scratch, the user, 2026-12-14: what is seen of her is src/world/oldlady.js's own sheet, this her place, her wish,
    # over her head at the lounger's head end, and what is asked of her.)
    "npc_oldlady": dict(at=(12, 128.5), who="oldlady", face=1, idle="read", until="flag:horn", dy=-6, bubble_dx=-26,
                        bubble=("cocktail", "!flag:lady", None, 3.4)),
    # (From 134.75 m: the user, 2026-12-17, "Move the rival to the left as well", "even more to the left": midway between the old lady's duffel and the
    # sunbather's lounger. `LADY`'s `rival` and `card`, and `CARD_SPOTS` in tools/ship_layout.py, go with him.)
    "riv_sundeck": dict(at=(12, 132.8), who="rival", face=1, idle="search", wash_by=0.6, until="flag:horn"),     # (washed 12%, the user, 2026-12-18)
    "amb_shuffle_a": dict(at=(12, 156.05), who="shuffle_a", face=1, layer="back"),
    # (54, 2026-12-17: they play, src/world/shuffle.js; she with a cue of her own, 1.1 m further aft, the lane as much longer.)
    "amb_shuffle_b": dict(at=(12, 160.35), who="shuffle_b", face=-1, layer="back"),
    # (Both of him 1 px down, as everyone in her way: the user, 2026-12-18.)
    "npc_engineer": dict(at=(12, 166.2), who="engineer", face=1, dy=-1, idle="idle", until="flag:engineer",
                         bubble=("coffee", None, "flag:engineer", 4)),
    # (He stays at his door once he has had his coffee: the user, 2026-11-27, the horn's scene remade, "Remove the
    # engineer from there". He stood by the cord with a cloud of a horn, and read on the top after it.)
    "npc_engineer_break": dict(at=(12, 166.2), who="engineer", face=1, dy=-1, idle="idle", after="flag:engineer"),
    # (Cagney's couple at dinner in their booth at the window, made again with it and the table (the user, 2026-12-18: 12BC): she swirls her wine and sips, he cuts his
    # steak and eats, each in their own time. Nothing reaches them, neither her cry nor a tangerine.)
    "amb_cagneys_her": dict(at=(12, 164 + 382 / 48), who="cagneys_lady", face=1, layer="back", idle="hold", cycle=[("hold", 1), ("swirl", 1), ("hold", 1), ("sip", 1)], hear="own"),
    "amb_cagneys_him": dict(at=(12, 164 + 438 / 48), who="cagneys_gent", face=1, layer="back", idle="hold", cycle=[("cut", 1), ("hold", 1), ("bite", 1), ("hold", 1)], hear="own"),
    # (His cloud shows a tangerine once she is near, until he has one: the tin of sardines is his for it, 7.)
    "amb_sushi_chef": dict(at=(12, 178.0), who="sushi_master", face=-1, layer="behind", dy=10, idle="press", cycle=[("press", 1), ("set", 1)], hear="own", wash_by=0.67,     # (8%: the user, 2026-12-19, "make the chef's wash a bit less")
                           bubble=("tangerine", None, "flag:sushi", 3)),
    # (The three made again, the user, 2026-12-18: an old master, 10 px up behind his case; a tourist whose sushi slips from his chopsticks; a woman who eats on beside her tower
    # of plates. Her dash: nothing; a tangerine rolls by the two.)
    "amb_sushi_a": dict(at=(12, 174 + 132 / 48), who="sushi_tourist", face=1, layer="back", idle="slip", cycle=[("slip", 2), ("eat", 1)], hear="own"),
    "amb_sushi_b": dict(at=(12, 174 + 252 / 48), who="sushi_expert", face=1, layer="back", idle="eat", hear="own"),
    # (Teppanyaki's six made again, the user, 2026-12-18, in the style of Cagney's couple; assets/source/people/teppan-raw/. The same two chefs, 12 px up behind their counters: he chops, she tosses shrimp (`SHRIMP`),
    # their flourish the flame's tell as before. Left a girl and her dad: at every flame she cheers and he leans back (`guests` of `FLARES`); right two friends: she catches every shrimp, he misses. Her dash: nothing; a tangerine rolls by.)
    "amb_teppan_chef_a": dict(at=(12, 185.4), who="teppan_him", face=1, idle="chop", layer="behind", dy=12, hear="own"),
    "amb_teppan_chef_b": dict(at=(12, 190.4), who="teppan_her", face=1, idle="hold", cycle=[("hold", 2), ("flip", 1)], layer="behind", dy=12, hear="own"),
    "amb_teppan_1": dict(at=(12, 182 + 114 / 48), who="teppan_girl", face=1, layer="back", idle="eat", hear="own"),
    "amb_teppan_2": dict(at=(12, 182 + 215 / 48), who="teppan_dad", face=1, layer="back", idle="eat", hear="own"),
    "amb_teppan_3": dict(at=(12, 182 + 351 / 48), who="teppan_lanky", face=1, layer="back", idle="hold", hear="own"),
    "amb_teppan_4": dict(at=(12, 182 + 455 / 48), who="teppan_strong", face=1, layer="back", idle="hold", hear="own"),
    # (Le Bistro's couple on their anniversary at the window, with their table and chairs (the user, 2026-12-18): hand in hand, every
    # five seconds he kisses hers. Only eyes for each other: neither her cry nor a tangerine reaches them, `hear`. The old pair and
    # Los Lobos' waiter in the sombrero went with the old rooms.)
    "amb_bistro_pair": dict(at=(12, 206.3), who="anniversary", face=1, layer="back", idle="hold", cycle=[("hold", 1), ("kiss", 1)], hear="own"),
    # (The extravagant lady at the other table, its left chair (12AP), with her table: a sip of wine every seven seconds; she takes no notice either. The
    # couple's kiss is the violinist's to time since she is there, `haz_violin_12`, src/world/violinist.js.)
    "amb_bistro_lady": dict(at=(12, 10290 / 48 - 10), who="beehive", face=1, layer="back", idle="hold", cycle=[("hold", 1), ("sip", 1)], hear="own"),
    "amb_sportsbar_a": dict(at=(11, 205.9), who="fan_a", face=1, idle="cheer", after="region:8", layer="back"),
    # (The one in the middle with her back to us, under the big screen: the user, 2026-12-15.)
    "amb_sportsbar_b": dict(at=(11, 206.75), who="fan_b", face=1, idle="watch", after="region:8", layer="back"),
    "amb_sportsbar_c": dict(at=(11, 207.5), who="fan_c", face=-1, idle="cheer", after="region:8", layer="back"),
    # Region 9 (The bow). The wedding party across deck 12's forward lobby, the planner at the rope
    # on Champs' side of its door (the story takes them into the chapel: src/world/bow.js), and in
    # the chapel after; Cagney's pastry chef by the cake; the Spinnaker's barman; two kids at the
    # kids' pool; the spa's receptionist, masseuse, stylist and step class; an officer walking each
    # officers' corridor; the kids' club's counsellor; the security officer on the bridge, creeping
    # up on Bumbot from the forward end, and sat on its floor after.
    # (1 px down, and no way past her, no bounce: the user, 2026-12-17: `plannerStands` in src/world/wedding.js.)
    "npc_planner": dict(at=(12, 83.25), who="planner", face=1, idle="idle", until="flag:wedding", dy=-1,
                        bubble=("cake", None, "flag:wedding", 4.5)),
    # (The couple clear of the stairway's door, 79.6 to 80.4 m: the groom stood in it, the user, 2026-11-26.)
    "amb_wed_groom": dict(at=(12, 80.65), who="wed_groom", face=1, idle="fuss", until="flag:wedding"),
    "amb_wed_bride": dict(at=(12, 81.35), who="wed_bride", face=-1, idle="idle", until="flag:wedding"),
    "amb_wed_a": dict(at=(12, 79.1), who="wed_guest_a", face=-1, idle="sip", until="flag:wedding"),
    "amb_wed_b": dict(at=(12, 78.3), who="wed_guest_b", face=1, until="flag:wedding"),
    "amb_wed_c": dict(at=(12, 77.2), who="wed_guest_c", face=-1, until="flag:wedding"),
    "amb_wed_d": dict(at=(12, 76.4), who="wed_guest_d", face=1, until="flag:wedding"),
    # (Where each stands at the ceremony, 12V, the user, 2026-12-17: `CEREMONY.at` in src/config.js has the same places.)
    "amb_cer_planner": dict(at=("chapel", 28), who="planner", face=1, idle="idle", after="flag:wedding"),
    "amb_cer_a": dict(at=("chapel", 92), who="wed_guest_a", face=1, after="flag:wedding", until="flag:catch&!flag:home"),
    "amb_cer_b": dict(at=("chapel", 259), who="wed_guest_b", face=-1, after="flag:wedding", until="flag:catch&!flag:home"),
    "amb_cer_c": dict(at=("chapel", 146), who="wed_guest_c", face=1, after="flag:wedding", until="flag:catch&!flag:home"),
    "amb_cer_groom": dict(at=("chapel", 191), who="wed_groom", face=1, after="flag:wedding"),
    "amb_cer_bride": dict(at=("chapel", 213), who="wed_bride", face=-1, idle="idle", after="flag:wedding"),
    "amb_cer_d": dict(at=("chapel", 118), who="wed_guest_d", face=1, after="flag:wedding", until="flag:catch&!flag:home"),
    # (Behind Cagney's counter, 10 px up as Champs' bartender, the cake on it before him: the user, 2026-12-18.)
    "npc_pastrychef": dict(at=(12, 164 + 268 / 48), who="pastrychef", face=-1, idle="idle", layer="behind", dy=10),
    # (Behind his counter, a picture of the room's: src/world/spinnaker.js.)
    "amb_barman_sp": dict(at=(12, 55.7), who="barman_sp", face=-1, idle="shine", layer="back"),
    # The Spinnaker's two guests on the seats in its picture (redrawn to her proportions, 2026-12-15, with loops of their own: she turns
    # a page and looks up now and then, he sips his coffee); src/world/spinnaker.js sets their frames.
    "amb_lounge_her": dict(at=(12, 44 + 43 / 48), who="spin_lady", face=1, dy=-1, hear="own"),
    "amb_lounge_him": dict(at=(12, 44 + 184 / 48), who="spin_man", face=1, dy=-1, hear="own"),
    # (At the pool's very rim, the water 8 px before him: his toes in it, a start and a shiver, a hop of joy, and a rest between each.)
    "amb_poolkid_a": dict(at=(12, 58.5), who="poolkid_a", face=1, idle="rest", layer="back",
                          cycle=[("rest", 1), ("wait", 1), ("rest", 1), ("dip", 1), ("rest", 2), ("joy", 1)]),
    # (In the kids' pool's bubble bath, not under the mushroom since 2026-12-05: the user, "inside the bubble bath ...
    # visible from his ring up", the water over him from his ring's middle down: `kidInBath` in src/world/bow.js.)
    "amb_poolkid_b": dict(at=(12, 66.1), who="poolkid_b", face=-1, idle="hop", layer="back"),
    "amb_spa_reception": dict(at=(11, 35.8), who="spa_reception", face=1, layer="behind"),
    # The spa's massage (the user, 2026-11-22; src/world/spa.js): the masseur behind the second table kneading his guest's
    # back, she lying on it face down in a towel wrap. E at the table: he goes to its far end and stretches, she gets up
    # and goes out through the sauna, Bumbusik lies down for rounds of massage and gets his massage gun (6) the first time.
    "amb_masseur": dict(at=(11, 45.45), who="masseur", face=1, idle="mf-knead", layer="behind"),
    "amb_massage_guest": dict(at=(11, 45.45), who="massage_guest", face=1, layer="back"),
    # (The salon's stylist and his client: `WRONG_COLOUR` since 2026-12-15.)
    # (The step class: its man pulls the elastic band since 2026-12-17, `haz_band_11`; she 38 px further forward, the user.)
    "amb_stepper_a": dict(at=(11, 3692 / 48 - 10), who="stepper_a", face=1, idle="board", layer="back"),
    # (Deck 10's officer is an obstacle now, 10AT: `haz_capofficer_10`; the user, 2026-12-13.)
    # (Deck 9's officer on her round, 54 to 70 m, is a line of her own since part 11's deck 9, item 7: `haz_officer_9`.)
    # (Splash Academy's counsellor taken out with its toddlers, 2026-11-27, the user.)
    # (On the bridge the security officer is the scene's own, in clips made there: frozen mid-creep behind Bumbot until
    # `bb6`, sat under his own net after it until `catch`: src/world/bridge.js, near-catch 6 as remade 2026-11-25.)
}

# --- Things the plan adds to the decks -------------------------------------------------------------
# Props: id: (deck or room, m or x, atlas piece, dy px up, options: until/after a condition, front,
# back (behind furniture), flip).
PROPS = {
    # (P5, §7f: the forward terrace's patio table, by its door, clear of its stairs; tan_8_fwd's bowl on it.)
    "prop_table_terrace8": (8, 23.4, "patio-table", 0, {}),
    # (The session's screen with its two flashes, forward of the staircase where the user marked it, 2026-12-12; it stood
    # at 90.9 m, at the old flight's foot. While the stairs are shut it does nothing: "they just stand there". Once they
    # are open the photographer works at it, `haz_photo_5`, and it is gone with him at the catch: he is on deck 8's
    # stairs for the way home.)
    # (1 px down, the user, 2026-12-12: "Move it 1px down (both states, open and closed)"; its lamps' light with it.)
    "prop_backdrop": (5, 88.375, "photo-backdrop", -1, dict(until="flag:catch")),
    # (Forward of the cleaner's puddle, where the user put it, 2026-12-18; at 109.2 m, by the lift, until then.)
    "prop_wetfloor": (5, 105.0, "wet-floor-sign-bg", 0, dict(until="region:3", back=True)),
    "prop_coffee_cafe": (5, 85.72, "coffee-cup", 23, {}),
    # (The atrium café's fruit bowl, smaller than the tangerine before it and hidden by it, taken away: the user, 2026-12-14.)
    "prop_bowl_7s": (5, 247.1875, "fruit-bowl", 33, {}),      # (on the pass's counter's forward end, 33 px up)
    "prop_board": (4, 190.6, "notice-board", 40, dict(back=True)),
    # (A framed painting of a cruise ship at golden hour where the climb's shelf was, at the corridor's pictures' height: the
    # user's JF of four, 2026-12-09; assets/source/ship/deck-pictures/tries/.)
    "prop_pic_4": (4, 146.37, "thing:picture-d4-ship", 36, dict(back=True)),
    # Region 2. The fire-hose cabinet high on the wall (a tangerine on its top), the rope stand Bumbot knocked over. (The
    # Photo Gallery's cat photo, `sec_cat_photo`, is a quirk since the secrets' refinement 21: QUIRKS.)
    "prop_hose": (6, 26.94, "hose-cabinet", 91, dict(back=True)),
    # (The Library's fallen rope stand, `prop_rope_down`, went with near-catch 2's remake, 2026-11-24: what lies in the
    # doorway is the last frame of the stand's own fall, src/world/quiet.js.)
    # What stands in the way on deck 7's flights up: the carpet's roll, the florist's flowers for
    # the wedding, the auction's crates and a canvas.
    # (Since 2026-12-18, plan-the-rest §7l, 5, the user's 5A: the florist's vases on the forward flight's first six steps
    # themselves, flowers and roses by turns, behind her as anyone on a flight (`flight`); were three on the floor beside it.
    # Its foot at 79.0 m, a step 11 px along and 9 up.)
    **{f"prop_florist_{k}": (7, 79.0 - 11 * k / 48, "rose-vase" if k % 2 == 0 else "flower-vase", 9 * k, dict(until="region:5", flight=True))
       for k in range(1, 7)},
    # (The auction's two crates one generated picture since 2026-12-06, the user: "Proper auction crates have to be generated
    # and placed there"; try 1, its stencils drawn again by pixels and its glasses touched up by the user in Paint:
    # assets/source/things/tries/auction-crates/.)
    # (Since 2026-12-18, plan-the-rest §7l, 6, the user's 6B: four small boxes cut from that picture, on the midship flight's
    # steps 2, 5, 8 and 11, behind her (`flight`); were the two crates on the floor beside it, 105.9 m. The foot is at
    # 107.0 m, a step 11 px along and 9 up; a step is clear from 3 px before its middle, where the next one up ends: the
    # box's back edge there, its middle over the step. The rail's posts stand between the boxes.)
    **{f"prop_auction_box_{k}": (7, 107.0 + (7 - 11 * k) / 48, "@auction-box-glass" if i % 2 == 0 else "@auction-box-arrows", 9 * k,
                                 dict(until="region:4", flight=True))
       for i, k in enumerate((2, 5, 8, 11))},
    # (The easel and the crates washed 12%, the user, 2026-12-07: "Give these props a bit of a background wash", GY of 12 and 20; the boxes none since 2026-12-18. The
    # easel 16 px aft of where it was, 104.6, as the boxes went up: "Move the painting a bit to the right", 2026-12-18.)
    "prop_auction_3": (7, 104.935, "easel-whale-lt", 0, dict(until="region:4")),
    # The way home's block 3 (the user, 2026-12-03): deck 8's forward lobby aft of the stairs, in front of the lift and the
    # aft door: the evening's art auction being set up, a rope with its card, the gallery cart of paintings aft of the lift
    # (the user's choice of three generated looks, `assets/source/things/tries/auction/`; the code-drawn crates' orange
    # label read as a tangerine).
    "eve_rope_8": (8, 78.95, "rope-barrier", 0, dict(after="flag:catch", until="flag:home")),
    "eve_cart_8": (8, 81.1, "thing:auction-cart", 0, dict(after="flag:catch", until="flag:home")),
    # The wedding bouquet she caught (src/world/ceremony.js), in a vase on cabin 8206's desk as she comes home with Bumbot and ever after; none if she missed
    # it (the user, 2026-12-17). Counted nowhere.
    "prop_bouquet_vase": ("cabin", 105, "thing:bouquet-vase", 40, dict(after="flag:bouquet&flag:catch", room=True)),
    # Region 3. The microphone's cable the rival trips on; the painting of a black
    # cat on an easel (`prop_cat_painting`, Bumbot as a nobleman since 2026-12-07); the theatre's scenery flats across the aft flight up.
    "prop_cable": (6, 245.75, "@cable", 0, {}),
    "prop_cat_painting": (7, 140.0, "easel-cat-lt", 0, dict(back=True)),
    # (The flats generated since 2026-12-09, deck 7's play-test, 8: "these two paintings have to be generated and look good";
    # the user's pick of two tries each, assets/source/things/tries/flats/, washed 20% as the props round them.)
    # (Since 2026-12-18, plan-the-rest §7l, 7, the user: "Just place the paintings on the stairs as we did with the flowers and
    # with the crates. Leave the rope Scenery Move": the palm on the aft flight's second step, the sunset on its fifth (from the fifth and the eighth, the user: "one stair lower", three times), behind
    # her (`flight`), between the rail's posts; were on the floor beside it, 198.15 and 197.3 m.
    # The foot is at 199.0 m; each one's back edge where the next step up ends, 3 px before its own step's middle.)
    "prop_flat_1": (7, 199.0 + (8 - 11 * 2) / 48, "thing:flat-palm", 9 * 2, dict(until="region:4", flight=True)),
    "prop_flat_2": (7, 199.0 + (8 - 11 * 5) / 48, "thing:flat-sun", 9 * 5, dict(until="region:4", flight=True)),
    # Region 4. The wet-floor sign under the sprinkler; the "Do Not Disturb" card. (The towel
    # animals across the midship flight up from deck 10 went 2026-12-13: the stuck sofa, `SOFAS`.)
    "prop_wet_9": (9, 146.2, "wet-floor-sign-bg", 0, dict(back=True)),
    # Region 5. A steward's cart with a towel swan on it. (The shaft's way out is the shaft's own; Bumbot's dusty paw
    # prints from under it to the lobby's door were dropped, 2026-11-24, the user: "Let's drop the prints entirely".)
    # (In the background, washed as the corridor's props, behind her: it serves nothing and she passes it; the user,
    # 2026-12-11.)
    "prop_swan_cart": (8, 29.3, "towel-trolley-bg", 0, dict(back=True)),
    "prop_swan_cart_swan": (8, 29.3, "towel-swan-bg", 28, dict(back=True)),
    # (The shaft's own pictures since its remake, 2026-11-23: the cover of its mouth again, tools/build_shaft.py; shut it
    # lies in the ceiling over the way out, open it hangs from its hinge beside the opening.)
    # (The shaft's way out, the hatch in deck 8's ceiling shut and then hanging open, is the shaft's own since 2026-11-24:
    # a grille like the others, that falls with her and lies on the corridor's floor, the slot left in the ceiling; built
    # by `buildDuct` in src/world/world.js from tools/build_shaft.py's pieces.)
    # Region 6. The rack with the yoga mats, the socks on its top; two sunbathers on the loungers by
    # the first pool; that pool's second ladder, at the end where Bumbot fishes; the attendant's hut
    # (a checkpoint); the wet-floor sign by the showers; deck 10's wet-floor sign.
    "prop_yoga_rack": (11, 95.75, "yoga-rack", 0, {}),
    # (The two sunbathers here until 2026-12-13, on loungers of their own: the towel war since, `TOWELWARS`; the lounger they
    # both want, the user's of deck 12, behind them.)
    "prop_towelwar_bed": (11, 116.43, "sunlounger-long-bg", 0, dict(back=True)),
    "prop_ladder_aft": (11, 130.5, "pool-ladder-bg", -15, dict(back=True, flip=True)),
    "prop_pool_hut": (11, 140.8125, "@pool-hut", 0, dict(back=True)),
    "sign_wet_11": (11, 150.55, "wet-floor-sign-bg", 0, dict(back=True)),
    "sign_wet_10m": (10, 154.2, "wet-floor-sign-bg", 0, dict(back=True)),
    # Region 7's hallways: the wet-floor signs under the sprinklers. (Deck 8's ice bucket and glasses on their tray are a
    # trap since 2026-11-23: `haz_trays_8ice`.)
    # (Every wet-floor sign in the background, washed and behind her, as deck 11's: it is passed freely, and in full colour
    # in front of her it read as something in her way; the user, 2026-12-11, of deck 8's: "Put this sign in the
    # background, as it is freely passable"; of the rest, "Yes".)
    "sign_wet_8m": (8, 146.2, "wet-floor-sign-bg", 0, dict(back=True)),
    "sign_wet_9a": (9, 216.5, "wet-floor-sign-bg", 0, dict(back=True)),
    # The drill's rope across the walkway's inboard side and its sign.
    # (No `back` outside: that depth is behind the ship's side, and the rope was never seen.)
    "prop_drill_rope": ("walkway", 183.2, "rope-barrier", 0, {}),
    # The life-jacket box at the walkway's aft end, past the drill, against the railing (book 11 on its lid): 1 px up, the
    # user's placing (2026-11-21); behind her and behind the walkway's railing.
    "prop_lifejacket_box": ("walkway", 230 + 10 / 48, "thing:lifejacket-box", 1, {}),
    # The console table at the end of deck 9's officers' corridor, between its end wall and the captain's door (book 14 on
    # it): generated, the user's choice of four (2026-11-21, a half-moon one), 1 px down (the user's placing).
    "prop_console_9": (9, 27 + 30 / 48, "thing:console-table", -1, {}),
    # Region 8. A sunbather on one of the sun deck's loungers, made again at full size on the ship's standard one (12Z, the user, 2026-12-17: "he
    # looks small", "a little bit further to the left. He stays in the background": 20% washed, from 136.7 m, 2 px down as the deck's two empty
    # loungers; assets/source/things/tries/sunbather-12/); the old lady's parasol leaning on her sunbed while she is there (hers to take after).
    "amb_sun_12a": (12, 136.15, "thing:sunbather-12", -2, dict(back=True)),
    # (A second, smaller one at 138.8 m until 2026-12-14: the user, "Remove the small sunbather, she looks off".)
    "prop_lady_parasol": (12, 129.12 + 16 / 48, "thing:parasol-closed", 0, dict(until="flag:horn")),
    # (Since 2026-12-18, plan-the-rest §7l, 8, the user's 8C: deck 11's forward flight up dressed for the wedding: the Chapel's
    # flower stands on its steps 2 and 5, set as deck 7's paintings, and its white bows with a ribbon on the handrail, one picture,
    # assets/source/things/tries/wedding-rail/make.py (`flight="rail"`: just over the rail, behind her on the floor). Gone with its rope,
    # once the party is in the Chapel. The foot at 79.0 m.)
    **{f"prop_wedding_stand_{k}": (11, 79.0 + (4 - 11 * k) / 48, "flower-pedestal", 9 * k, dict(until="lifted:wedding", flight=True)) for k in (2, 5)},
    "prop_wedding_rail": (11, 79.0 - 66 / 48, "@wedding-rail", 43, dict(until="lifted:wedding", flight="rail")),
    # Region 9. The guests in two of the Spinnaker's armchairs (each
    # drawn in an armchair of its own, in a built one's place); a bench on its balcony; in the spa a
    # guest on the second massage table and a client in the second salon chair; three toddlers at
    # Splash Academy's play kitchen.
    # (The Spinnaker's two guests are people of their own since 2026-12-15: `amb_lounge_her`, `amb_lounge_him` in PEOPLE.)
    "prop_bench_12": (12, 37.0, "gallery-bench", 0, dict(back=True)),
    # (Splash Academy's three toddlers at the play kitchen taken out, 2026-11-27, the user: its kids to be made again
    # with the room's obstacle.)
}
# Things standing in the way that she hops: id: (deck, m, atlas piece).
SOLIDS = {
    "haz_cart_4_90": (4, 90, "service-cart"),
    "haz_cart_4_182": (4, 182, "towel-trolley"),
    "haz_cart_4_220": (4, 220, "service-cart"),
    "haz_cart_5_30": (5, 30, "towel-trolley"),
    "haz_cart_9_172": (9, 169.6, "service-cart-plate"),      # (out of the steward's round's way, 172.6 until 2026-12-13; a plate by its dome, its tangerine on it: `SEATS`)
    "haz_cart_10_118": (10, 118, "towel-trolley"),
    "haz_cart_8_186": (8, 186, "service-cart"),
    "haz_cart_9_230": (9, 230, "towel-trolley"),
    "haz_cart_10_237": (10, 237.7, "service-cart"),
    # Part 11's third round, deck 5 (plan-the-rest §7f, 26 and 27; the user, 2026-11-29: "Approved"): a guest's cabin
    # bag between the cafe's two tables (the plan's 85.8 m is the second table), and a wine delivery, two crates on
    # a dolly, between the palm and La Cucina's door (the plan's 146.6 m is the palm). Pictures of their own size,
    # the dolly as tall as the service cart: a load lands on it.
    "haz_bag_5": (5, 84.6, "thing:cabin-bag"),
    # (Deck 5's wine is two crates she breaks since 2026-12-17: `haz_wine_5` in BREAKABLES.)
    # (Part 11's third round, the stretches still empty, 38, 40, 41; the user, 2026-11-29: "all". Things that cannot
    # hit a load, on the lunch's ways: clean table linen on a dolly in deck 5's aft lobby, come up by the lift; crates
    # of bottled water for the cabins on deck 4; bags waiting for the porter by deck 4's forward lift.)
    "haz_linen_5": (5, 195.2, "thing:linen-dolly"),
    "haz_water_4": (4, 84.6, "thing:water-crates"),
    "haz_bags_4": (4, 78.3, "thing:porter-bags"),
    # Deck 6's fill (the preview approved 2026-12-02): 28, a display basket of rolled beach towels in the gift shop's
    # aisle, between the dress stand and the counter (the user: "similar spacing between them"); 29, the pile of returned
    # books the assistant shelves, left of the bookcase between it and the moved armchairs. A hop; no hit.
    "haz_basket_6": (6, 127.9167, "thing:towel-basket"),      # (9 px gaps with the shop's props: the user's D8)
    "haz_books_6": (6, 175.64, "thing:returned-books"),
}
# Things the dash goes through: id: (deck or room, m or x, [(atlas piece, dx, dy)]).
BREAKABLES = {
    # (The beach bag on top taken off, she stands on the cases' top row: the user, 2026-11-30, "remove the top handbag
    # from this heap, and let her walk on top of the third row of the bags there".)
    # (`inset` 1: her shoes on the top case's lid, not 3 px into it.)
    "haz_luggage_4": (4, 30, [("suitcases", -13, 0), ("suitcases", 14, 0)], {"inset": 1}),
    # The galley's crate (refinement 19, the user, 2026-12-06): its own generated picture, 20 x 18, a tangerine painted on
    # its side (assets/source/things/tries/crate-galley/), moved from 36 to 18; the other crates keep `crate-big`.
    # (`splinters`: it breaks into its own pieces and its tangerines hop out, src/world/crate.js.)
    "sec_crate_galley": ("galley", 18, [("@crate-galley", 0, 0)], {"splinters": True}),
    # (Deck 9's luggage, stacked to the ceiling at 180 m, gone 2026-12-13: the steward's round has its place, `cart_steward`.)
    # Crates of cones and syrup, stacked between the Garden Café's two palms aft of her husband's table (the user, 2026-11-23:
    # at 217.9 m they stood between the soft serve machine and his table, and a cone cannot go over or through them).
    # (The galley's crate twice since 2026-12-06, the user: "the same crates with all the same mechanics", moved forward
    # "by one crate width", 20 px, from 232.8 m; the upper one on the lower one's posts, 1 px aft.)
    # (Each a crate of its own since 2026-12-17, the user: "One crate at a time please": `up`, the px it stands over the floor, `on` the one under it, which takes it
    # along in her dash; `slot`, its tangerine's place.)
    "haz_crates_11": (11, 232.38, [("@crate-galley", 0, 0)], {"splinters": True}),
    "haz_crates_11_top": (11, 232.38, [("@crate-galley", 1, 18)], {"splinters": True, "up": 18, "on": "haz_crates_11", "slot": 1}),
    # The wine delivery's two on their dolly (deck 5, 148.2 m), empty (the user, 2026-12-17: "non-tangerine crates ... Let's make them breakable too. But they're
    # empty"): one picture, `thing:wine-crates`, each its rows of it; the dolly stays.
    "haz_wine_5": (5, 148.2, [("thing:wine-crates", 0, 6, (11, 22))], {"splinters": True, "up": 6, "cuts": "low", "stays": ("thing:wine-crates", (22, 28))}),
    "haz_wine_5_top": (5, 148.2, [("thing:wine-crates", 0, 16, (0, 12))], {"splinters": True, "up": 17, "on": "haz_wine_5", "cuts": "top"}),
    # Los Lobos' pinata (`sec_pinata`), hung on a string at head height across the way (`hang`: px
    # up to its foot): under it on hands and knees, or the dash through it: its tangerines.
    "sec_pinata": (12, 210.75, [("pinata", 0, 40)], dict(hang=40, string=True)),
}
# Quirks: a moment of hers. id: (deck or room, m or x, trigger: "E" or "still:<s>", her clip, ms it lasts, options: needs).
# A `sec_` one is a secret (`SECRETS` in src/config.js: its chime and its count); the rest are not (the user's list,
# 2026-12-05, docs/plan-secrets.md). (The Four Seasons' ice swan had one, E: she shivered; since 2026-12-05 it is a
# background piece only, the user.)
QUIRKS = {
    # (While she dances the disco ball over the floor throws its lights: `glitter` = m, px up.)
    # (Under the disco ball between the trunk's door and the DJ, set off by a second standing still: the user's Bliss in
    # the editor, 2026-12-02, docs/editor/2026-12-02-185817, "Trigger the dance on one second idle". It was at 117.2 m,
    # 3 s, where nothing showed a dance floor.)
    # (`moved`: not again until she has moved after it: the user, 2026-12-02, "Don't restart the dance if she didn't move
    # after her previous dance".)
    "sec_dance": (6, 117.2 + 113 / 48, "still:1", "dance", 10000, dict(reach=36, glitter=(119.4, 89), moved=True)),
    # On the stage, aft of the open trap door, where the dancers had stood: she bows to the house. (Moved from centre stage,
    # 247.3, to where the user stood in their screenshot, and 1 s of standing still, not 3: the user, 2026-12-05.)
    "sec_spotlight": (6, 248.95, "still:1", "bow", 2000, dict(reach=14, needs="bb3", face=-1)),
    # The cat's portrait (not a secret): a second standing in front of it, or ↑ there: she looks at it, her back to us, scratches
    # her head, turns to us and shrugs, as at the Medical Center's eye chart (the user, 2026-12-07; it was a double-take). `here`:
    # where she stands; `moved`, `cool`: again as soon as she has moved.
    "sec_cat_look": (7, 140.0, "still:1", None, 0, dict(reach=26, gag="chart", up=True, here=True, moved=True, cool=0)),
    # The Photo Gallery's cat photo (the secrets' refinement 21, the user, 2026-12-06): Bumbot sitting on a deck, in the
    # upper row of its last column, 158.8 m (`dy` px up, its foot; the user moved it there from 157.4 m, out of the browsers'
    # reach: `haz_gallery`). Standing under it a second (within a photo's width, `reach`), or ↑
    # there (`up`): she looks at it, her back to us; he yawns and lazily walks out of the picture to the right; the chime;
    # she turns to us and shrugs. Empty after, until her next respawn or a reload; under the empty photo nothing happens.
    # No pulse. (src/world/catphoto.js, tools/build_cat_photo.py.)
    "sec_cat_photo": (6, 158.8, "still:1", None, 0, dict(reach=26, gag="catphoto", up=True, dy=72)),
    # An open cabin, the sea in its window: E, she steps in and bounces on its bed
    # (the user, 2026-11-18: standing still there played only her look-around, and "nothing happened").
    "sec_peek_sea": (10, 139.604, "E", "bed-joy", 0, dict(reach=20, gag="bed", door="amb_peek_sea")),
    # (The restrooms' hand dryer had E, its roar and warm air (2026-11-24); not interactable since 2026-12-05, the user.)
    # The restrooms' stall (deck 12), shut, someone in it (their shoes under its door, their humming): E, she knocks;
    # "Occupied!" from over its top (`top` px up); her embarrassed gag (23) and her checkpoint (the user, 2026-11-25).
    # Not a secret.
    "quirk_stall": ("restroom", 104, "E", None, 0, dict(reach=12, gag="stall", top=74)),
    # Guest Services (the user, 2026-12-14; src/world/guestservices.js): E at the desk, the receptionist hands her a letter, which
    # opens full screen; from the start, every time (the first time sets the flag `letter`, which takes the envelope out of her
    # cloud). Its text is the user's. Not a secret. No pulse (the user).
    "gs_letter": (5, 99.75, "E", None, 0, dict(reach=34, gag="letter")),
    # Its paging microphone at the counter's aft end (the user, the same day): she taps it, it squeals, everyone on the atrium's
    # floor claps their hands over their ears (`wince`, seen whole), then looks at her; she shrugs. The twenty-fifth secret.
    "sec_mic": (5, 100.7917, "E", None, 0, dict(reach=27, gag="mic", frame="thing:desk-mic", up=38, hands=True)),
    # The lighting booth's console (the user, 2026-12-14; src/world/lampbar.js): the catwalk's bar of lamps hangs across the way to the
    # words on the handrail (`sec_engraving`); E at the desk and it goes up, for good. Not a secret.
    "booth_console": ("lighting", 144, "E", None, 0, dict(reach=58, gag="lampbar", until="flag:lampbar", hands=True)),
    # The Medical Center's three moments (plan-the-rest §7j, deck 3; secrets since 2026-12-13; src/world/medical.js). The desk's
    # bell: she rings it, waits, looks round; nobody comes; she shrugs. (`frame`: its picture,
    # its foot `up` px over the floor, on the desk's top; E anywhere along the desk.)
    "sec_bell": ("medical", 282, "E", None, 0, dict(reach=22, gag="bell", frame="thing:desk-bell", up=33)),
    # Its eye chart (tools/draw_eye_chart.py): she looks at it, her back to us, scratches her head, turns to us and shrugs.
    "sec_eye_chart": ("medical", 330, "E", None, 0, dict(reach=12, gag="chart", frame="thing:eye-chart", up=53)),
    # Its scale: she steps onto it, its needle swings round (further the more tangerines she carries: `MEDICAL.scale` in the
    # config), she leans in to read it and steps down. (Its picture is cut from the room's, over itself, for the pulse.)
    "sec_scale": ("medical", 184, "E", None, 0, dict(reach=27, gag="scale", frame="thing:med-scale")),
}
# Trays to take: id: (deck or room, m or x, what, after, [(texture, dy)] shown there, when hers to take, until, options).
# `lift`: it is one tray, gone from its place while she carries it (back as a fresh one if she spills it).
SOURCES = {
    # (On the pass's counter from the start, hers to take once Bumbot has been at it: it popped in with the flag
    # before; near-catch 1 remade, 2026-11-24. Off the counter while she has it, and for good once the officer has his
    # lunch: the user, 2026-11-24, "when pick up tray, it should stop being on the counter".)
    # (A px lower than it stood, on the counter's top as the plate he eats from: the user, 2026-11-28.)
    "src_lunch": (5, 249.3542, "lunch", None, [("tray", 32), ("load-cloche", 35)], "flag:bb1", "flag:lunch", {"lift": True}),
    # Region 8's two errands: the engineer's coffee from the Great Outdoors' coffee station (hot for
    # 50 s), the old lady's mojito from Topsiders' bar.
    # (Filled at the station since 2026-12-06, the user: "It has to work when I stand anywhere, covering the coffee
    # machine": `pour`, the station's middle in metres, E anywhere she overlaps it, `reach` px; src/world/coffee.js.)
    "src_coffee": (11, 212.42, "coffee", "region:8", [("coffee-cup", 22)], None, "flag:engineer", {"pour": 212.8, "reach": 31}),
    # (One mojito: off the bar while she has it, there again if she spills it, none once the old lady has had hers: the user, 2026-12-14.)
    "src_cocktail": (11, 155.38, "cocktail", "region:8&!flag:horn", [("load-mojito", 26)], None, "flag:lady", {"lift": True}),
    # The ice cream mix, on the cold room's shelf: taken once the machine has run empty. (One canister: off the shelf
    # while she carries it, as the lunch's tray, 2026-11-24.)
    # The stage manager's pills (region 3), on the shelf in his cabin on deck 4, carried up to him in her hands since
    # 2026-11-26 (the user: "another deliverable, not in our pocket"): so not up the theatre's trunk but by the aft
    # stairs, past the second vacuum and under the stage's swinging lamp. One bottle, off the shelf while she has it; on
    # the shelf only once near-catch 3 is over, as the pickup was (the user, 2026-11-26).
    "item_pills": ("smcabin", 174, "pills", "flag:bb3", [("thing:pills-bottle", 51)], None, "flag:pills", {"lift": True}),
    # (On the shelf from the start: the machine is empty until it is filled, before the first cone, and once for good: the user,
    # 2026-12-17. The room's Housekeeping card is hers by then: the linen room on the only way up here asks for it too.)
    "item_canister": ("coldroom", 150, "canister", None, [("thing:canister", 30)], None, "flag:refilled", {"lift": True, "back": True}),
    # Region 9: the wedding cake on its table by the pastry chef, until the wedding has it.
    # (On the round side table: its 21 px less 2, as everything on it, the user, 2026-11-22. There from the start and hers
    # at any time, the planner met or not: the user, 2026-12-17; only once she had been met before, since 2026-12-02. One cake: off its table while
    # she carries it, a fresh one if it goes over: the user, 2026-12-17. On Cagney's counter, 45 px up, since the room was made again: 2026-12-18, "1".)
    "src_cake": (12, 164 + 226 / 48, "cake", None, [("tray-cake", 45), ("thing:wedding-cake", 50)], None, "flag:wedding", {"lift": True}),
    # The deliveries (plan-the-rest §5 3.2; `DELIVERIES`): each at its hallway's end by a lobby door, there from the start
    # until it is delivered (shown only once she had been through a lobby door, it "magically appears behind me": the
    # user, 2026-11-23). 1, the vase of flowers on its low table (the user's
    # choice, 2026-11-23), its narrow tray on the table's top (24 px), its tag with the cabin's number hanging from the
    # top's front edge.
    "src_vase": (8, 193.0, "vase", None,
                 [("thing:tray-stand", 0), ("tray-18", 24), ("thing:delivery-vase", 27), ("sign:card:8215", 23)], None,
                 "flag:dlv_vase"),
    # 2, the pot of tea (deck 10 midships; the user, 2026-11-23): on the same low table, by the forward lobby door
    # between cabins 10211 and 10212, the other way from the vase's; a shorter, thinner tray (22 px, 3 tall) on the
    # table's top, the teapot and its cup on it (26: the tray's top row less one), its tag 10230.
    "src_tea": (10, 113.2, "tea", None,
                [("thing:tray-stand", 0), ("tray-22", 24), ("thing:delivery-teapot", 26), ("sign:card:10230", 23)], None,
                "flag:dlv_tea"),
    # 3, the stack of pillows (deck 9 aft; the user, 2026-11-23): on the laundry cart emptied of its sheets ("an appropriate
    # laundry trolley", the user) by the forward lobby door, between cabins 9235 and 9236 (the swinging door at 207.6 m
    # swings clear of it), its three pillows on its rim (32 px up, each on the one under it), its tag 9245 on its side.
    "src_pillows": (9, 205.2, "pillows", None,
                    [("thing:laundry-cart-empty", 0), ("thing:delivery-pillow-bottom", 32), ("thing:delivery-pillow-mid", 37),
                     ("thing:delivery-pillow-top", 43),
                     ("sign:card:9245", 24)], None, "flag:dlv_pillows"),
}
# The deliveries' cabins (plan-the-rest §5 3.2): id: (deck, m of its door, what she brings, the flag once delivered, the
# book it pays or None, its number, px up to the number's plate on the door: unused since 2026-12-11, the number is cabin
# 8206's brass one at its place, `cabinNumber` in the ship scene). The number is the corridor's own count
# (`cabins-8-360`: 8214 at its first door, 111.6 m).
DELIVERIES = {"dlv_vase": (8, 115.6, "vase", "dlv_vase", 12, "8215", 48),
              # (`cabins-10-360`: 10211 at its first door, 111.2 m.)
              "dlv_tea": (10, 187.6, "tea", "dlv_tea", 13, "10230", 48),
              # (`cabins-9-636`: 9235 at its first door, 203.2 m; 9245 the last. A thank-you, `thanks`, and a tangerine out of
              # the gap into her hands, `tangerine`, its id: the user, 2026-12-13, "We will get a tangerine for the delivery".)
              "dlv_pillows": (9, 243.6, "pillows", "dlv_pillows", None, "9245", 48, {"thanks": True, "tangerine": "tan_9_pillows"})}
# Signs: id: (deck, m, text, style, dy px up, options). The style is a look of src/signs.js (notice, bulletin,
# plaque, painted, card: the user's, 2026-11-21), or `plate`, a brass name plate (options: size, wrap).
SIGNS = {
    # (The "SEARCH IN PROGRESS" poster at 56 m, on the porter's stretch, taken out: the user, 2026-11-30, "it doesn't make
    # any sense there". The rope's own card on deck 5 stays.)
    # (Each 3 px clear of its door's frame, as the stage manager's plate is: BOSUN touched it, PURSER lay over it, the
    # user, 2026-11-24.)
    "eve_sign_8": (8, 78.95, "ART AUCTION", "rope", 15, dict(after="flag:catch", until="flag:home", front=True)),
    "sign_name_1": (4, 224.27, "BOSUN", "plate", 52, {}),
    "sign_name_2": (4, 228.29, "PURSER", "plate", 52, {}),
    "sign_name_3": (4, 236.12, "DJ", "plate", 52, {}),
    # The promenade's two lanes, painted on its wall: the track by the rail, the walk by the wall.
    "sign_lane_1": ("prom", 114.2, "JOGGING TRACK\nby the rail", "plaque", 58, {}),
    "sign_lane_2": ("prom", 119.4, "WALKERS:\nkeep to the wall ↑", "painted", 58, {}),
    "sign_lane_3": ("prom", 213.6, "JOGGING TRACK\nby the rail", "plaque", 58, {}),
    # Region 4: the honeymooners' door, the card over it.
    # (1 px aft and 1 up, the user, 2026-12-13.)
    "sign_married": (9, 135.6 + 1 / 48, "JUST\nMARRIED", "card", 84, {}),
    "sign_drill": ("walkway", 183.2, "BOAT DRILL", "bulletin", 42, {}),
    # Region 9: the captain's cabin, the first door of deck 9's officers' corridor. (The name on
    # its plate is the user's to give: GAME_DESIGN.md §6.4.)
    "sign_captain": (9, 28.604 + 0.68, "CAPTAIN", "plate", 52, {}),
    # The Medical Center, over its desk and its bell, above her head (plan-the-rest §7j, 2026-12-07).
    "sign_nurse": ("medical", 281, "RING FOR\nNURSE", "bulletin", 76, {}),
}

# --- Region 2's own things (docs/population.md, deck 6) ---------------------------------------------
# The library (GAME_DESIGN.md §6.1.2): the shelf with a gap for each of the fourteen books, on the wall
# over the two bookcases by the librarian's desk, from the first's left side to the second's right (the user,
# 2026-11-21: the bookcases' places, m; px up to its board, 2 px higher than the ten's), the return trolley,
# the red reading chair; the three reading tables (m), an armchair each side, every one a seat she reads in (§2.3b).
# (The middle table and its armchairs 0.9 m forward, 174.0 m: the pile of returned books between them and the bookcases aft;
# the user, 2026-12-02: "Put the pile of returned books to the left of the book case, and move left the two armchairs".)
LIBRARY = dict(deck=6, shelf=(189.4, 190.7, 62), trolley=191.04, chair=166.75, tables=(168.0, 174.0, 181.0))
# The delivery robot (`haz_robot`): id: (deck, from m, to m, m/s). She rides on its top.
# (Deck 6's to 46 m since 2026-12-05, plan-the-rest §7f "The robots": the sleepwalker and the maid's door have the floor
# aft of it; `seek`: it sets off toward her as soon as she is in its corridor, the stretch between the walls across it.)
ROBOTS = {"haz_robot": (6, 24.6, 46, 0.8, {"seek": True})}
# (Deck 9's second robot, the officers' coffee at 30.5 to 50 m, went with item 8: the user, 2026-12-12, "I would also love to
# remove the robot. I think, one robot is enough, and it is quite boring"; the waltzing couple and the cadets have its floor.)
# The gull with Bumbot's owl toy (§4 2.1, thing 4; the user, 2026-11-20): on the round wall light at
# 140.6 m (`prop_lamp_prom_3`), between door 138 and the column; where it stands (m), its feet px up (the
# light's hood), the thing it holds (ITEMS) and the flag of its drop. It keeps its place when she comes; her
# cry sends it up flapping, the owl kept; a lob that reaches it is caught, the owl drops to the deck and
# the gull is off with the fruit for good.
OWL_GULL = dict(at=("prom", 140.6), up=90, item="keep_owl", flag="owl_dropped")
# Gulls perched on a rail (`gull_prom`): id: (where, m, px up to the rail's top). (The first moved from the deckhand's
# water, 150.5 m, to 135.0 m, between the life ring and crew door 138: the user's D7, 2026-12-02, "Place the sitting gull,
# that's currently at the puddle, here, where I stand".)
GULLS = {"gull_prom_1": ("prom", 135.0, 31), "gull_prom_2": ("prom", 175, 31), "gull_prom_3": ("prom", 202.31, 31)}     # (the third from 200 m: white on a white davit, 2026-12-17)
# The pictures (population §2.4; counted on the win screen by the list `PICTURES` in src/config.js; their ids `pic_`, the
# user, 2026-12-06: `slot_` "is a very misleading prefix"): id: (where, m or x, px up).
# (The lifeboat's: where the forward oar's blade was, its top just under the oar's shaft: the user, 2026-11-21; 2 px lower,
# 2026-11-25, "shift the picture two pixels down"; then, with its photo, standing on the bench under it, its foot on the
# bench's top row (17 px up): "Shift the photo down, place it on the lifeboat's shelf"; and aft along it, where the user
# stood her ("Move it here, behind the player"), between the aft life jacket and the next harness. The lighting
# booth's had gone into that comment's line from then till 2026-11-23, and was not in the game: `region3` found it.)
# (The lighting booth's catwalk had a photo slot at its far end (446) till 2026-12-02; the user: "why would there be a
# picture on the wall ... That's a walkway above the stage ... Instead of a picture (remove that frame) we'll do another
# secret": the words of their photo, "ФСБ ПАСУТ СУКИ!", scratched into the handrail's far end, where the railing now ends
# at a post (tools/draw_rooms.py's `rail_end`). No picture stands there (`inroom`: its pixels are the room's, pulsed by
# `IN_ROOM.sec_engraving` in src/highlight.js); E shows the close-up `view` (assets/source/closeups/engraving/).)
PICTURES = {"pic_lifeboat": ("lifeboat", 336, 32),
            # In the reading nook. (The Chapel's, `slot_chapel`, once the ceremony had been seen, went on 2026-12-06: the
            # user, "I'm taking the photo out of here"; the ceremony stays, a secret. Its place is the Sushi Bar's, below.)
            "pic_nook": ("nook", 152, 70),
            # The Sushi Bar's wall (deck 12), right of the chef's counter, from the start: the user's photo of Bumbot eyeing a
            # packet of crab sticks (the secrets' refinement 26, 2026-12-06: "Sushi bar"; the mock's place, "Move it left a
            # little bit"; "From the start"). assets/source/photos/sushi/.
            "pic_sushi": (12, 180.04, 66),
            # (The photo of the two of them at his table: on La Cucina's wall between its entrance and its first window,
            # once the table scene is done; it stood on his table and came at the same moment as his book, the user,
            # 2026-11-23: "I would leave only the book. The picture has to move somewhere else"; "La Cucina wall. I will
            # also provide a photo for that"; "between the entrance and the first window". Hung there from the start since
            # 2026-12-02, the user: "Remove the flag logic from it. The picture always hangs there".)
            "pic_cucina": (5, 154.25, 52),
            # On deck 8's first balcony of all, at the forward end of the row (the plan's `slot_stern`: the stern's
            # terraces are out of sight behind its plating). A painting on an easel standing on the balcony's floor, behind
            # its glass front, seen in profile, its face aft (the user, 2026-12-02: "a picture hung on the window is weird.
            # Let's replace it with a painting on an easel"; their easel 3 of three, "where she stands in your screenshots").
            # `up`: the canvas's middle, for the telescope's glint; `art`: the picture standing there in place of a frame;
            # `stop`: she is stopped this many px aft of it, in front of it, as at her crew cabin's mirror (the user: "Make it
            # work like the mirror in the crew cabin on deck 3. We cannot pass it, we're stopped in front of it"); so the
            # balcony's forward partition has no way up from it nor down onto it (the aft one has both: "Can't we go up and
            # down through the partition behind us?"). 20 px: at 14 "This is too close. Make her stop earlier. 4px earlier", then "2 more px earlier".)
            "pic_balcony": ("b8", 74.1667, 45, {"art": "easel-profile", "stop": 20}),
            # Deck 7's forward plaque wall: its certificate (plaque 4 of the wall's eight, the second column's lower one, at
            # her chest: tools/build_ship_map.py) is a picture frame (plan-the-rest §7f, row 90; the user, 2026-12-05: "4.
            # The picture itself will be added later by me. This will count as another picture in the game ... It should
            # behave as a picture frame"; "S", the certificate stays on the wall as it is). `piece`: its picture on the wall
            # is the map's own piece, which pulses (src/highlight.js's PIECES); E opens the user's picture in the gold frame
            # (`photo-pic_plaque`, assets/ship/photos/pic_plaque.png). Since 2026-12-06 the picture is the user's watercolour
            # of a reader ("It is not a certificate, as I planned"; BO, assets/source/photos/plaque/), and the wall's piece in
            # the certificate's place is it small in a gold frame (`plaque-reader`, BT, at the wall's 20%).
            "pic_plaque": (7, 84.03, 44, {"piece": True}),
            # Her crew cabin, over her bed (the user, 2026-12-09: "This we're turning into a picture as well. Not a secret"):
            # its small picture of Bumbot by the fruit bowl is the room's own (tools/draw_rooms.py's `bumbot_picture`,
            # `inroom`: pulsed by `IN_ROOM.pic_crewcabin` in src/highlight.js); E opens the photo it came from, blurred
            # round him and the bowl and redrawn (assets/source/photos/crewcabin/). x: the frame's middle, 198.
            "pic_crewcabin": ("crewcabin", 198, 68, {"inroom": True})}
# The lighting catwalk's engraving (secret 22, above): as a picture is, E opens its close-up, but it is no picture (its own
# kind, `engraving`, built and played by the pictures' code).
ENGRAVING = {"sec_engraving": ("lighting", 459, 0, {"view": "engraving-fsb", "inroom": True})}
# The Photo Studio's flash (`haz_flash`): deck, from m, to m (between its softboxes), every s.
FLASH = (6, 132.45, 134.75, 6)
# Part 11's third round (17): every flash, the studio's first. Deck 5's: the photographer's session at the atrium
# stairs' foot, between his camera (87.9 m) and the couple (90.35 m), until he packs up (region 3). (deck, from m, to
# m, every s[, {"until": a condition, "lamps": [...]}]).
# (The flash comes from its lamps, not a white box over the place: the user, 2026-12-02, "make it look more like a flash
# which has its sources"; of three looks drawn in the game, C, "the place lit". `lamps`: (m, px from the piece's middle,
# px up, the lit face's w, h): the studio's two softboxes' faces (132.2 m and 135.0 m, the second turned), deck 5's flash
# unit on the photographer's own camera. Each warms as the tell; src/world/story.js `flashLamps`.)
# (Deck 5's since 2026-12-12: the photographer is up on the staircase's forward arm with the bride on the aft one, and
# his camera's flash is only for show, `show`: "What periodically flashes is the flash on the photographer's own
# camera. This is for the scene to look more live, it doesn't do anything else." No pose, no photo; its lamp 14 px ahead
# of his middle, 56 px over his feet, as it was on the floor.)
FLASHES = [(*FLASH, {"lamps": [(132.2, 6, 21, 8, 16), (135.0, -6, 21, 8, 16)]}),
           (5, 90.46, 90.96, 6, {"until": "lifted:photographer", "show": True, "lamps": [(90.4583, 14, 119, 2, 2)]}),
           # (Once the stairs are open, the user, 2026-12-12: "Standing in front of the screen triggers the photo sequence,
           # as it does in case of the female photographer on another deck": in front of the screen, between its two
           # stands, the light from its two lamps' faces, as the studio's softboxes; until the catch.)
           (5, 87.7292, 89.0208, 6, {"after": "lifted:photographer", "until": "flag:catch",
                                     "lamps": [(88.375, -19, 34.5, 2, 9), (88.375, 19, 34.5, 2, 9)]})]
# Part 11's third round (18): the cleaner's wet floor. id: (deck, from m, to m, the cleaner whose mop is its tell[,
# {"until"}]): she turns round and mops the strip behind her, it shines wet, it dries (`MOP` in src/config.js).
# (The cleaner was the standing line `haz_cleaner_5`'s one, in her way: the user, 2026-11-29, until 2026-12-18. `haz_puddle_5`: the Seven
# Seas' ice swan drips, a puddle in front of it that nobody mops, `still`: 37 of the third round; 29 px, half a load's
# hop.)
# (Since 2026-12-18 `haz_mop_5` is the puddle under the cleaner's mop on the midship stairs' fourth step, leaked through the open steps, wet
# for good: 48 px (the user: "a little bit wider" than 36), its middle under the mop's head, 55 px forward of the stairs' foot; `drip`: a drop
# falls into it from the step's underside, that many px over the floor. With a load it is hopped, its slip zone 48 px of the hop's 67.)
MOPS = {"haz_mop_5": (5, 105.3542, 106.3542, None, {"until": "region:3", "still": True, "glints": [[10, 6, 1], [28, 5, 2]], "drip": 41}),
        "haz_puddle_5": (5, 177.0, 177.6, None, {"still": True}),
        # (Row 92, 2026-12-05: a popsicle dropped from the seller's tray on the Stardust balcony, between the little girl's
        # seat and the next (the user: "between her seat and the seat next to her"), the seller's own popsicle on its side
        # in lime ("so it won't look like blood"), its melt the paler lime (AF); 24 px, as the swan's puddle a slip (1).)
        "haz_popsicle_7": (7, 219.625, 220.125, None, {"still": True, "look": "lime", "thing": "popsicle-lying",
                                                       "glints": [[14, 4, 1]]})}
# (The promenade's porthole where two black ears showed once, `bb_glimpse_window` at 168.3 m: taken out, the user's D9
# of 2026-12-02, "Remove it completely, it is not needed". The porthole is the ship's own and stays.)

# --- Region 3's own things (docs/population.md, decks 6 and 7) --------------------------------------
# Stage lights that swing once their flag is set (`haz_lights`): id: (deck, m, flag, cable px while
# hauled up, cable px let down, swing in degrees, period s). From the ceiling.
# (At 249.1 m by the piano until 2026-11-19; the user: it and the stage manager change places. At his
# 244.42 m it swung out over the wings' speakers, its cable across the curtain: 1.5 m in, over the drums,
# its whole swing on the stage.)
LIGHTS = {"haz_light": (6, 245.9, "bb3", 30, 74, 55, 3.2)}
# (Part 11's 13, a second lamp over the Stardust balcony's aisle at 224.8 m, `haz_light_7`, built 2026-11-27: taken out
# 2026-12-05, the user: "That particular lamp doesn't make any sense there. Let's remove it completely".)
# The look-outs (plan-the-rest §5 3.1, docs/plan-three-uses.md §4.3): standing still two seconds on the spot eases the
# camera from her to the view; it holds while she is still and comes back when she moves. Nothing is counted.
# id: (deck, m, reach m either side, the view's middle from her middle in px (x, y), decks opened while she looks,
# options). Options: `drop`, a drop under it (from m, to m, the deck she lands on): hopping over its rail, both decks
# stay open as she falls, the one under her opened at once from its dim, and the one she left closes, dimmed, only once
# she has landed (the user, 2026-11-23: "I don't want to be shown an undimmed hull during that jump"); jumping from the
# view, the view holds till she lands.
# 1, the Stardust balcony's far end at its rail (244 m), the stage seen from above: the camera eases aft and down to
# frame the stage under her, deck 6 opened under deck 7 (`world.lookOpen`, the ship scene's cut-away).
# (3, deck 5's forward end, a porthole on the bow wave: dropped, the user, 2026-11-23.)
# 5, the Great Outdoors' stern rail (deck 11): aft at her height over the open sea and the islands, she at the rail at
# the frame's left; at sunset the sun beside her with its path (the sun holds its place on the screen: at 160 px it
# stood on her head). Not down to the wake: the user, 2026-11-23, "Ease aft, not down". And zoomed out as it goes (the
# user: "Showing a bit less than rear half of the ship"): `frame`, the metres shown across at its end, the ship closed
# as from outside, the far background held at its size on the screen, its horizon down onto the waterline. Then moved
# aft "until only half of the ship shown here remains in view" (the user): from 142-266 m to 197.6-321.6 m, the stern's
# half on the left, the sea and the sky aft of it on the right (along the user's arrow, up too, the sea left the frame).
LOOKOUTS = {"look_stardust": (7, 243.45, 0.5, (180, 44), [6], {"drop": (244, 256, 6)}),
            "look_outdoors": (11, 243.52, 0.5, (200, 0), [], {"frame": (197.6, 321.6)}),
            # Look-out 4 (plan-the-rest §7f's P2; the user, 2026-11-23): the Spinnaker's balcony's forward end, its first metre
            # from the windscreen, where she stands against it (at 33 m it was never found; to the first palm it went off
            # "when we stand back a little": "only at the front"), zoomed out
            # forward over the bow as 5 is aft, its mirror (the user's choice of two): 63 m of sea ahead of the bow to 61 m
            # aft, every deck closed. The windscreen stays in front of her ("Leave as it is").
            "look_spinnaker": (12, 31.5, 0.5, (0, 0), [], {"frame": (-63.4, 60.6)})}
# Look-out 2 is a porthole she looks out of by E (the user, 2026-11-23, turning down a wait that eased the camera out of
# the ship to the wake): she turns her back to us at it, and the outside view (O) shows, the whole ship from outside;
# any movement key (or O, Esc) brings her back. The corridor's brass porthole, the live sea in its glass, in the place
# of the corridor's picture there. id: (deck, m, px up its middle).
PORTHOLES = {"look_wake": (4, 249.96, 52)}
# Slot machines that pay out over the floor (`haz_chips`): id: (deck, m, half the spill's width m).
# (The two either side of the jackpot's machine, 151.9 and 154.29, taken out: the user, 2026-12-06, refinement 16.)
CHIPS = {"haz_chips_3": (7, 166.79, 0.9)}
# The couple at the Great Outdoors' last table (the user, 2026-12-15: the sun hat; `HatPair` in src/world/hatpair.js). id: (deck, m of their table).
HAT_PAIR = {"amb_hat_pair": (11, 241.0)}
# The salon's man under the hood dryer (row 70; the user, 2026-12-15; `Sneezer` in src/world/sneezer.js). id: (deck, his picture's middle, px: tools/build_salon.py).
SNEEZER = {"haz_sneezer": (11, 3552)}
# Deck 11's man with the barbell across her way, at the gym's aft end (the user, 2026-12-17: 11EK; `Barbell` in src/world/barbell.js). id: (deck, his middle, px).
BARBELLS = {"haz_barbell_11": (11, 5300)}
# The salon's stylist and his client, the wrong colour (the user, 2026-12-15; `WrongColour` in src/world/wrongcolour.js). id: (deck, their pictures' left edge, px).
WRONG_COLOUR = {"amb_wrong_colour": (11, 3168)}
# The theatre's popcorn (part 11's item 12, 2026-11-27): the man with the tub tips it now and then, and it lies on the
# aisle's floor ahead of him (`Popcorn` in src/world/movers.js). id: (deck, m of the man, his person's id).
POPCORN = {"haz_popcorn": (7, 204.2, "amb_audience_3"),     # (deck 6, 226.54 m until 2026-12-05: `amb_audience_3`)
           # (Deck 6's 12: the second guest, her own clip and her own popcorn, assets/ship/popcorn2.png; tools/build_popcorn.py.
           # Her clip at 10 a second throughout, as the approved preview (`slow` 0); slippery from its frame 7, the popcorn
           # out on the floor (`live`).)
           "haz_popcorn2": (6, 233.2, "amb_popcorn2", {"look": "popcorn2", "slow": 0, "live": 7})}
# The Art Gallery's painting (part 11's item 10, the user, 2026-11-28; `GalleryPainting` in src/world/movers.js,
# `PAINTING` in src/config.js): two handlers carry a large framed painting to and fro along her lane, its middle from `a`
# to `b` (m), where they lean it on the wall clear of the gallery's easels and benches (134.2: between the easel at 132.4
# and the bench at 135.9; 145.5: between the bench at 143.7 and the easel at 147.4). The two and the painting:
# tools/build_painting.py.
GALLERY_PAINTING = dict(deck=7, a=134.2, b=145.5)
# The party's balloons drifted across deck 8's corridor by its door (part 11's item 14, the user's, 2026-11-28; `Balloons`,
# `BALLOONS` in src/config.js): (colour, pose: `u` upright, `l`/`r` lying with its knot that way, m, px up, in front of
# her?). Eleven from 70 to 73 m round the party's door (71.6 m), the birthday girl among them; one on top of two.
BALLOON_DRIFT = dict(deck=8, items=[
    ("red", "l", 70.15, 0, 0), ("blue", "u", 70.55, 0, 0), ("yellow", "r", 70.95, 0, 0), ("pink", "l", 72.55, 0, 0),
    ("green", "u", 72.9, 0, 0),
    ("yellow", "r", 70.3, 0, 1), ("pink", "l", 70.75, 0, 1), ("green", "r", 71.2, 0, 1), ("blue", "l", 70.55, 14, 1),
    ("red", "u", 72.35, 0, 1), ("blue", "r", 72.75, 0, 1)])
# The jackpot machine (`sec_jackpot`, the pair of slot machines under the MONEY JACKPOT sign; src/world/jackpot.js): id:
# (deck, m, flag it sets). (Its glint taken off, the user, 2026-12-06: its pulse shows it, as every secret's.)
JACKPOTS = {"sec_jackpot": (7, 153.1, "jackpot")}
# The Arcade's claw machine (deck 7; the user's play-test, 7, 2026-12-09; src/world/claw.js, tools/build_claw.py): id: (deck, m).
# Its own picture in place of the map's old `arcade-claw` (the user's JC: a small copy of the close-up's machine, 0.05 m aft of
# where that one stood); E plays it, its toy car the prize (Bumbot's, `keep:cat:car`).
CLAW_MACHINES = {"arc_claw": (7, 188.0)}

# --- Region 4's own things (docs/population.md, deck 9: "housekeeping hour") ------------------------
# The robot vacuum by the cabin being cleaned (`haz_vacuum_9`): id: (deck, m of the door, px from its
# middle, how near she comes before it goes (m), how far it darts (m)). On the corridor's floor just forward of the door's
# frame (the user, 2026-12-13: "This vacuum should be moved to sit to the left of the door"; it stood in the doorway).
DARTERS = {"haz_vacuum_9": (9, 139.6, -31, 2.0, 2.0)}
# A stack of towels that topples (`haz_towels_9`): id: (deck, m). A jump landed beside it, or the
# dash, brings it down on her.
STACKS = {"haz_towels_9": (9, 141.6),
          # Part 11 (plan-the-rest §7f, 1): deck 4 aft, alone, midway between the cabin doors at 167.6 and 171.6 m.
          "haz_towels_4": (4, 169.6)}   # midway between the cabin doors either side (the user, 2026-11-18: its heap had fallen over the open one): the heap reaches 90 px out the way it falls, the doors' frames are 159 px apart, so its last towel's tip touches a frame by 10 px
# Sprinklers (`haz_sprinkler`): id: (deck, m, half its rain's width (m), every s, for s, offset s).
# Deck 4's fill, 43 (plan-the-rest §7f "Deck 4 filled"): a rail of pressed uniforms she wades through, half her speed,
# drawn in front of her, inside the first vacuum's round: id: (deck, m).
# (Two racks one after the other between the doors at 135.6 and 139.6 m, side by side: the user, 2026-11-30, "put two dry
# racks together, one after the other, at that location between the two doors".)
# (Deck 6's dress rack in the gift shop, waded the same way: the user's D8, 2026-12-02, "Let's make the rack less
# washed-out, and add to it the same slowing-down logic as those two racks on deck 4"; of three washes drawn in the game
# they kept its 20%, "1". Its picture the map's piece as it stood, cut in two: assets/source/things/tries/deck6/
# shop_rack_cut.py. `look`: its frame and dresses, its size, the dresses' place in it.)
WADES = {"haz_rail_4": (4, [137.0, 138.2]),
         "haz_rack_6": (6, [130.6042], dict(frame="shop-rack", clothes="shop-rack-clothes", w=58, h=48, at=[5, 4]))}
# Deck 4's fill, 44: the pillow fight at bedtime, Splash Academy's lob (`PillowSiege`, src/world/splash.js) between two
# kids in their pyjamas, each on the threshold of a cabin's open doorway (151.6 and 155.6 m), the forward one first. Its
# numbers by the kids' own clips at 0.72 (measured on the sheet, 2026-11-30): each one's release [the throw's frame it
# leaves the hands, px ahead, px up]; where it lands at the other's toes (`lie` px ahead, `lieUp` px up: its picture's
# middle); the lob's peak under the corridor's ceiling (80 px, the preview's) in 1.3 s; their own pillow (`pj-pillow`, cut
# from their clip). `clear`: the corridor's housekeeping trolley that stood by the boy's door, in the pillow's way (m).
# Deck 4's fill, 46: the electrician at his power board (src/world/movers.js `Sparker`): `board` the piece's left (m;
# assets/source/things/tries/deck4/board/piece.py: the cabinet 189.0 to 189.5 m, its top 78 px over the floor), `at` the
# cabinet's middle where he stands, the discharge's reach (m), its clock (s: the tell, the discharge, the period: quiet
# 1.5 s, the user), and `clear`: the corridor's trolley at 188.25 m and its picture at 189.56 m that stood there (moved).
# Deck 4's fill, 47: the housekeeper in a hurry between two cabins (src/world/movers.js `Hurry`): the doors' metres (the
# corridor's own sticker door at 207.6 m and plain one at 211.6 m), her run (84 px/s: her clip's 6 px a frame at 14 a
# second), how long her door is ajar as she comes out (`open`), her back to us at the other (`turn`), inside (`inside`,
# "two seconds or so"); `over`: her feet that high clear her heap (a well-timed hop); `reach`: px past half her body.
HURRIES = {"haz_hurry_4": dict(deck=4, who="housekeeper", a=207.6, b=211.6, v=84, open=0.3, turn=0.3, inside=2.0, over=40, reach=8)}
# The sofa stuck on the midship stairs, deck 10 to 11 (the user, 2026-12-13, 10X to 10AD; src/world/sofa.js): the block it stands for
# (`BLOCKS` in tools/ship_layout.py), the stairs' foot (m).
SOFAS = {"blk_sofa": dict(deck=10, at=103.33, block="sofa")}
# The carpenter on the midship stairs, deck 11 to 12 (the user, 2026-12-14, 11AI; src/world/carpenter.js), in place of the painter who stood
# before the lift's doors: the block he stands for, the stairs' foot (m).
CARPENTERS = {"blk_carpenter": dict(deck=11, at=107.0, block="panel")}
# The fan waiting on the aft stairs (the user, 2026-12-14, 10BH; 2026-12-15, 11BY; src/world/stairfan.js): the flight's foot, its way up, its block,
# and the block that must be gone before he is there.
STAIRFANS = {"blk_fan_c": dict(deck=10, at=195.3333333, way=1, block="fans10"),
             "blk_fan_c11": dict(deck=11, at=199.0, way=-1, block="fans", after="fans10")}
# The Sports Bar (src/world/sportsbar.js): its forward end, the condition that opens it.
SPORTSBARS = {"sportsbar": dict(deck=11, at=202.0, opens="region:8")}
# Deck 10's aft end (the plan's row S, the user, 2026-12-13, 10T to 10W; src/world/towelart.js): the linen cart (its middle, m) where
# she folds towel animals, and the last cabin's door, the corridor's own, where a hand takes each in. The corridor's own washed
# cart by that door gives way to it (`clear`).
TOWELCARTS = {"towelcart_10": dict(deck=10, at=241.05, door=239.6)}
# Deck 10's girl at hide-and-seek (the Refinement session, the user, 2026-12-13: 10AL, 10AO; src/world/hidegirl.js): behind the
# atrium gallery's last two columns (the third and the fourth of tools/build_atrium.py's `COLUMNS`), tiptoeing from one to the
# other behind Bumbusik. Never in her way: no hit, nothing to hop.
HIDERS = {"amb_hidegirl_10": dict(deck=10, who="hidegirl", cols=[2, 3])}
# Deck 10 aft, row 66: the two brothers in swim goggles shuttling between their family's two cabins (src/world/goggles.js
# `Shuttle`; the Refinement session, the user, 2026-12-12, 10P to 10S): the corridor's own doors at 227.6 and 231.6 m (the
# sticker door the aft one); the armbands kid starts in the forward cabin, the snorkel kid in the aft one, and they take turns
# (A to B, B to A, B to A, A to B). Each kid's run (px/s, by his clip's planted foot: 4 and 6.4 px a frame at 16 and 13 a
# second), `over` (her feet that high clear him: about two thirds of his 35 and 50 px), `reach` (px past half her body) and `h`
# (his height, px: a thrown tangerine that reaches him there is his);
# his door opening before he is out (`open`), his back to us at the other (`turn`), the gap from one in to the next out (`gap`,
# the user: "The wait is 0.5 seconds", its last `open` s the next one's door opening).
SHUTTLES = {"haz_goggles_10": dict(deck=10, a=227.6, b=231.6, open=0.3, turn=0.3, gap=0.5,
                                   kids=[dict(who="goggles_arm", v=64, over=24, reach=5, h=35), dict(who="goggles_sno", v=83, over=34, reach=6, h=50)])}
# Deck 6's Internet Cafe's technician (83; src/world/tech.js `TechRound`, his clock `TECH` in src/config.js): his chair's
# middle at his desk (the forward station, the map's chair there is his) and at the printer's desk (the fourth), px from
# 73 m as tools/build_ship_map.py lays the stations; `offset` s into his round at the game's start.
TECHS = {"haz_tech_6": dict(deck=6, desk=-366, printer=-114, offset=0)}
# Deck 6's sleepwalker (rows 85 and 86, src/world/sleeper.js `Sleeper`, `SLEEP` in src/config.js; the user's plan of
# 2026-12-03): his round's two turns (his axis, m: forward the user's "A", aft so that his duvet never reaches the cafe's
# glass door, approved), his cabin (`room`, its door at `door` m), the two pillows by his door (px forward of its middle).
SLEEPERS = {"haz_sleeper_6": dict(deck=6, room="sleeper6", door=60.9, fwd=55.4, aft=62.65, pillows=-36)}
# Deck 11's towel war (part 11's deck 11, item 1; the user, 2026-12-13: "VS"; src/world/towelwar.js, `TOWELWAR` in
# src/config.js): the middle between the two ladies, between the chess set's pergola and the first pool's rim.
TOWELWARS = {"haz_towelwar_11": dict(deck=11, m=116.43)}

# Deck 6's sticker door (row 87, src/world/doorjet.js `DoorJet`, `DOORJET` in src/config.js; the user, 2026-12-05): the
# cabin door's slot (m) and where the kid's jet comes down to the floor, aft (m).
DOORJETS = {"haz_doorjet_6": dict(deck=6, door=40.9, land=44.2)}
# Magnum's champagne cork (row 88, src/world/cork.js `Cork`, `CORK` in src/config.js; the user, 2026-12-05): the barman
# who pops it, where the cork comes down forward of his bar (she comes from the atrium) and aft of it (from the casino:
# between the aft stool, 114.6 m, and the pianist's bench, 115.35 m), m; from region 3, when Magnum's opens.
# Magnum's pianist at his grand piano (the user, 2026-12-05; tools/build_pianist.py, `pianist` in src/world/world.js):
# one generated picture of the two, his bench's first column at `m`, his playing loop; the old pianist and the piano
# prop gone.
PIANIST = dict(deck=7, m=115.35)
# Magnum's three sitters in the club chairs, facing us (row 32; the user, 2026-12-06: "Two people on the right one, one
# person of the left one"; tools/build_magnums.py): the table's m, which chair (-1 forward of it, 1 aft), the sheet's row,
# and their sips: the first, then every so many seconds.
MAGNUMS_SITTERS = dict(deck=7, seats=[(121.2, -1, 0, 0.5, 5.5), (125.6, -1, 1, 2.6, 4.2), (125.6, 1, 2, 4.4, 6.0)], off=29)
# The casino's angry poker player (row 50 made over, src/world/cards.js `CardSharp`, `CARDS` in src/config.js; the user,
# 2026-12-07): who, and where his thrown cards come down forward and aft of him (aft, short of the chip machine's), m.
CARDSHARPS = {"haz_cards_7": dict(deck=7, who="amb_player_cowboy", fore=157.0, aft=165.6)}
# Los Lobos' bartender and his blender with no lid (deck 12; the user, 2026-12-18: 12AT, "A blender with no lid"; src/world/blender.js): the room's left edge, m, and the
# pinata on the way to him from the terrace.
BLENDERS = {"haz_blender_12": dict(deck=12, room=208, pinata="sec_pinata")}
CORKS = {"haz_cork_7": dict(deck=7, barman="amb_barman_mag", fore=111.2, aft=115.0, after="region:3")}
# The Stardust balcony's stage tech on his ladder (row 93; the user, 2026-12-06: "an electrician on a ladder, fixing a
# lamp above? Sparks flying down, and an electricity discharge from above shocks us. The discharge has to look a bit
# differently from the one that we already have, it has to cover a narrower area, clear of the sitting neighbors"; his
# place in front of the three empty seats (AK, AS), he and the ladder centred as one on the middle seat's drawn middle
# (`seat` m, its picture's 3 px forward of its point), the lamp flush on the ceiling over the seat; his look the theatre's
# stage tech (AX), try B; the discharge AT made over: two thin bolts; her shock, 29 (BA)). Its pictures: tools/build_stagetech.py,
# one frame of 88 x 136 placed with its left `left` px from the seat's point and its row 135 on the floor's; the lamp's
# middle `lamp` px from its left, its lens's lowest row 20; a round of `period` s: the tell (`tell` s: sparks out of the
# lamp, his flinch), the discharge (`burst` s: two bolts to the floor, `reach` px either side of the lamp's middle at most;
# in it within `zone` px of the lamp's middle, shocked), then quiet (his work). (src/world/movers.js `LampSparker`.)
# The boat walkway's tarp (row 78 made over; the user, 2026-12-06: of five ideas "BW", its look CE (olive-khaki canvas)
# and CJ, "make the loose end lay on the ground", the gag CB): deck chairs stacked under a canvas tarp in the walkway's
# empty bay between its columns (131.5 to 142.2 m), its forward end at `at` m, one corner loose; at rest it lies on the
# deck (`rest` s), a gust lifts it and it flaps out forward at her head's height, then settles. Run into it while it is
# out, coming aft, it wraps her head (CB): a nuisance, no hit ("Drop the respawn"); the stack is solid, hopped onto and
# walked along ("Make the wrapped thing an obstacle"); from aft the stack alone (CL). It waits while she stands within its reach. Pictures: tools/build_tarp.py.
# (src/world/tarp.js `Tarp`.)
TARPS = {"haz_tarp_7": dict(at=138.6, rest=2.0)}
# Deck 8 forward's conga line (row 52, the user, 2026-12-09: JQ, JM, JR, JV; src/world/conga.js): the stretch it dances
# along (m), between the shut cabin door at 55.3 m and the shaft's drop at 66.2 m; gone with the catch.
CONGAS = {"haz_conga_8": dict(deck=8, fore=56.8, aft=64.5)}
# Deck 8 forward's choir door (the user, 2026-12-09; src/world/choir.js): the plain cabin door at 35.3 m, the first aft of
# the sunset picture (the sticker door 4 m aft of it was taken first: "This is the wrong door"); notes come out of it, E
# and she leans in to listen, a Chinese choir sings until she moves.
CHOIRS = {"ear_choir": dict(deck=8, m=35.27)}
# The crew's hammock at the boat walkway's forward end (row H; the user, 2026-12-06: CY, CW, DC, DE, DG): placed from the
# recess's forward edge (`PROMENADE["span"][0]`), src/world/hammock.js, tools/build_hammock.py.
HAMMOCKS = {"src_hammock_7": dict(edge=100)}
# Deck 7's duty-free carton on its cart in Tradewinds (row 31; the user, 2026-12-06: the layout DL, the look try E,
# "When we hop on top of it, it slides a few meters in the direction of our hop", EB, EF): she hops onto it and it rolls
# about `roll` m the way of her hop, slowing to a stop, with her riding on its top; it stays where it stops and rolls
# again on her next hop; its middle never past `fore` m forward (short of the perfume's puff, row 23, from 180.4 m) or
# `aft` m aft (short of the Arcade's doorway at 186 m). A thing to hop; no hit. src/world/dolly.js `Dolly`.
# (After the user's play, 2026-12-06: made wider and higher, 44 x 23 px, `tries/duty-carton/widen.py`; she is held where she
# lands while it rolls; every hop rolls it, `roll` m, its only limits the shop's glass doors at 172 and 186 m (`fore`, `aft`
# past them: it stops short of the door's face, ShipScene `stopShort`), where she opens the door by E from its top; in the
# shop's middle, the shopper moved to its forward end. How it meets the shopper is settled with row 23.)
DOLLIES = {"haz_carton_7": dict(deck=7, at=180.5, fore=171.0, aft=187.0, frame="thing:duty-carton", roll=2.5)}
# Tradewinds' perfume tester (row 23; the user, 2026-12-06): the shopper (`amb_shopper`, her bottle in every clip) tries a
# perfume now and then, the bottle at arm's length, the spray back at her and its cloud covering her (the user: "That
# leaves us with only one variant"); caught in it, the Library dust's coughing fit (32). As the carton (`dolly`) rolls past she holds her spray (EK), lowers the
# bottle and turns to us, annoyed, a foot tapping; if it stops in front of her she waits in profile until it is moved
# off. The shop's glass doors at 172 and 186 m are the puff's walls. src/world/perfume.js `Perfume`, `PERFUME` in config.
PERFUMES = {"haz_perfume_7": dict(deck=7, shopper="amb_shopper", dolly="haz_carton_7", walls=(172.0, 186.0))}
LAMPS = {"haz_lamp_7": dict(deck=7, seat=227.0, left=-50, lamp=50, lens=20, zone=14, tell=0.8, burst=1.2, period=3.5, offset=0.0)}
SPARKERS = {"haz_board_4": dict(deck=4, board=186.5 + 119 / 48, top=78, at=189.27, z=(188.3, 190.2), tell=0.8, burst=1.2,
                                period=3.5, offset=0, clear=(188.0, 189.7))}
# Deck 6's blues guitarist's solo (the user, 2026-12-01: "She's blown back by his solo, and also she can trip over his
# cable"; the blast "On his own clock"; src/world/movers.js `Blaster`): the line he stands in (`line`), his amp at the
# wall and his cable, each picture's top left in world px as the user placed them (docs/editor/take-windjammer; the cable
# drawn by rule, docs/part-11-round-3/deck6_cable_rule.py, its floor run 3 px over its first drawing); every `period` s his
# lean back into the solo (`tell`), then the blast sweeping the floor forward of him (`zone`, m) for `burst` s: in it,
# blown back (31, her `blast`). (His cable tripped her, 30, until 2026-12-19: "It's unclear why I fall there", the user; it only lies there now.) The amp at the background's
# depth (the user: "the amp layering fix: reverse it"), the cable in front of the floor.
# (2026-12-02, the user: "Reduce a bit the delay between solos, and make the sound wave a bit earlier with his bend": the
# blast 0.4 s into his lean, he is bent back from 0.33 s; `tail`: his solo held on after the blast while his clip comes
# upright; a solo every 5 s.)
BLASTS = {"haz_blast_6": dict(deck=6, line="haz_guitar_6_1", at=144.1458, amp=(7425, 1256), cable=(7401, 1252), zone=(142.0, 144.1),
                              tell=0.4, burst=1.2, tail=0.6, period=5.0, offset=0.0)}
# The faces the theatre usher's torch lights (`haz_usher_6`'s `light`): world px, the middle of each sitter's skin between
# 40 and 60 px over the floor in the game's own picture of the rows (docs/part-11-round-3/deck6_usher_faces.py); the
# sitter at 218.96 m is the seat's dealt one (tools/build_ship_map.py `USHER_SEATS`, never empty): measured again if the
# deal changes.
FACE_212, FACE_219 = [10669.7, 1237.8], [10987.8, 1237.8]
# Deck 6's fill, 60 (the preview approved 2026-12-02): the Library's cleaner dusts the shelves (her `dust`), and every
# `period` s shakes her feather duster out (`shake`, the tell), a cloud of dust drifting forward along her lane over `drift`
# px for `cloud` s from `from` px forward of her; run into it (head-on as it comes, or from behind), a fit of violent
# coughing standing in the dust, then her checkpoint (the user, 2026-12-02: "Maybe she shouldn't sit after coughing. More
# sense would make her just violently coughing and then respawning"; her clip `cough`). She is out of her way, washed
# as the Library's props. (src/world/movers.js `Duster`; times in s from the round's start, as the preview's `c60`.)
DUSTERS = {"haz_dust_6": dict(deck=6, at=164.2, period=6.0, shake=3.6, cloud=4.4, last=3.0, drift=70, start=22)}
# 75: a deckhand hosing the promenade's planks at its rail, out of her way, washed as the promenade's props: his hose
# from a brass tap low on the wall aft of him (`tap`, m, px up), the water on the planks from `wet` (m) with its flow out
# both ways from where the spray lands (`land`); run onto the water, she slips (1, as deck 5's cleaner's wet floor). His
# clip 3 a second (the user: "even slower, and reduce the moving amplitude"). (`Hose`; the preview's `d75`.)
# (No dry way past: 3 m of water, longer than her jump, and she has one speed; past it is in at the door at 138 m and out
# at 162 m. Not designed so; the user, 2026-12-02, D12: "Keep it, the detour is a nice addition".)
HOSES = {"haz_hose_6": dict(at=152.9, tap=154.1, tapUp=6, wet=(149.0, 152.0), land=150.4)}
# 76: a reader in his deck chair by the promenade's wall; every `period` s a gust flutters his paper's top (his clip
# `flutter`, played straight through at 8 a second) and at its peak (`peak` s) a sheet leaves his paper's top and slides
# aft along the deck to `to` (m), where it lies a moment and is gone; stepped on as it slides or lies, the paper's slip
# (4a, 4b). (`Reader`; the preview's `r76`.)
READERS = {"haz_reader_6": dict(at=170.8, period=6.0, peak=0.5, to=177.0, lie=1.2)}
# 13: the binoculars on the sill of the promenade's enclosed forward end's first window bay (the user, 2026-12-01:
# "Binoculars on a ledge"; 2026-12-02: "Place the binoculars on the windowsill at roughly 101m", "Shift the binoculars
# 1 px down"): E, she looks through them, the view through them close (`view`, a close-up). (m, px up the sill.)
# (Its view: the Gdańsk winter swimmers, the user's D5 of 2026-12-02, src/world/binoculars.js.)
BINOCULARS = {"look_binoc_6": dict(at=101.2, up=29)}
SIEGES = {"haz_pillows_4": dict(deck=4, who=["pj_boy", "pj_girl"], at=[151.6, 155.6],
                                release={"pj_boy": [11, 17, 34], "pj_girl": [12, 17, 35]}, peak=80, flight=1.3, lie=13, lieUp=4,
                                pillow="pj-pillow", clear=(152.0, 152.5))}
SPRINKLERS = {"haz_sprinkler_9": (9, 148.0, 1.0, 5, 2, 0), "haz_sprinkler_10m": (10, 156.0, 1.0, 5, 2, 1.5),
              # Region 7: deck 8 midships' one; deck 9 aft's two, out of phase: a rhythm to run.
              "haz_sprinkler_8m": (8, 148.0, 1.0, 5, 2, 0.7),
              "haz_sprinkler_9a": (9, 213.0, 1.0, 5, 2, 0), "haz_sprinkler_9b": (9, 220.0, 1.0, 5, 2, 2.5)}
# A cabin door that flies open (`haz_swing`): id: (deck, m of the door, how near (m), after s, who
# looks out). Takes a cabin door's place.
SWINGDOORS = {"haz_swing_9": (9, 159.6, 3.0, 0.6, "kid"), "haz_swing_10m": (10, 143.6, 3.0, 0.6, "hurry"),
              "haz_swing_8m": (8, 135.6, 3.0, 0.6, "swing_hawaiian"), "haz_swing_8a": (8, 239.6, 3.0, 0.6, "swing_sunhat"),
              "haz_swing_9a": (9, 207.6, 3.0, 0.6, "swing_ring"), "haz_swing_10a": (10, 223.6, 3.0, 0.6, "swing_suit")}
# "Do Not Disturb" doors (`haz_dnd`): id: (deck, m of the door, who is in). E at one: "Startled".
DND = {"haz_dnd_9": (9, 167.6, "spaguest"), "haz_dnd_10m": (10, 131.6, "sleeper"), "haz_dnd_10m2": (10, 171.6, "curlers"),
       "haz_dnd_8m": (8, 127.6, "dnd_shaver"), "haz_dnd_8a1": (8, 211.6, "dnd_facemask"),
       "haz_dnd_8a2": (8, 223.6, "dnd_boxers"), "haz_dnd_10a": (10, 207.6, "dnd_toothbrush"),
       # Part 11 (plan-the-rest §7f, 9): the night watch asleep after his watch, the last cabin of deck 10's officers'
       # corridor before the bridge (the user, 2026-11-26: here, not the plan's 53.6 m, where the officer's trolley walks).
       "haz_dnd_10f": (10, 45.6, "dnd_nightwatch")}
# Things she must crawl under or through: id: (deck or room, from, to (m or x), a picture drawn
# in front of her or None).
LOWS = {"haz_fort_9": ("adjoin", 236, 300, "@fort", {"dy": 1}),      # (1 px lower: she showed under it, crawling; the user, 2026-12-13)
        # Region 9: the pillow fort across Splash Academy (a PixelLab piece, 169 px long). (Taken
        # down for the night on the evening of the catch: with Bumbot in her arms she cannot crawl.)
        # (Since 2026-11-27 a pillow castle, the user's choice of four new forts, 95 px tall so that not getting on top
        # reads right (her jump's feet rise 65): two cushion towers, a quilt between them; a red crawl tube through each
        # tower's foot, its openings at both ends in profile (the linen room's shaft's way: the tube in front of her, its
        # dark behind her), so she shows crawling under the quilt between; 198 px, centred where the old fort was.
        # assets/source/things/tries/pillow-fort-3/README.md.)
        "haz_fort_7": (7, 30.54, 34.66, "thing:pillow-fort", "flag:catch", {"dy": 1})}   # (1 px lower: the user, 2026-11-27)
# --- Region 5's own things (docs/population.md, deck 8 forward) --------------------------------------
# Cabin doors standing open, each in a cabin door's place: id: (deck, m, what shows: "party" the
# door with the balloons (`amb_party`), "sea" a made-up cabin with the sea in its window
# (`amb_peek_sea`)).
# (The sea cabin moved from deck 8 forward (56 m), a few doors from cabin 8206, to deck 10 midships, the emptiest stretch
# of the hallways (131.6 to 143.6 m): the user, 2026-12-03, "Here it is very close to our own cabin 8206"; their door
# there is a shut one again, and the rule that shut it while she held Bumbot went with the move.)
# (A fourth field, a dict: the party's door is open until the catch, shut after it, the user, 2026-12-05.)
OPENDOORS = {"amb_party": (8, 72, "party", dict(until="flag:catch")), "amb_peek_sea": (10, 139.6, "sea"),
             # (The cabin being made up on deck 10, its bedmaker in the doorway: `BEDSHEETS`; nothing behind it, "open".)
             "amb_makeup_door": (10, 163.6, "open")}
# Deck 10's bedmaker in her doorway shaking out a fresh sheet along the corridor (part 11's fill, 10F, in place of rows 25
# and 64; the Refinement session, 2026-12-12; src/world/bedsheet.js, tools/build_bedsheet.py): id: (deck, m of the doorway).
BEDSHEETS = {"haz_bedsheet_10": (10, 163.6)}

# Where Bumbot shows from the balcony cabin's balcony (`bb_glimpse_balcony`): the deck her balcony
# is on, the cabin's door (m). He sits on the top of its aft partition, and is gone up to the next deck.
GLIMPSE_BALCONY = (9, 151.6)

# --- Region 6's own things (docs/population.md, deck 11 "Lido" and deck 10's hallway under it) -------
# Roofs she can stand on, landing from above: id: (deck, from m, to m, px up); in a room: (room, from px,
# to px, px up[, a picture drawn over her while she stands on it]), there only while she is in it.
PLATFORMS = {"plat_canopy": (11, 130.92, 134.03, 90),
             # The maid's cabin's bed, its mattress (the user, 2026-11-20: "like in cabin 8206").
             "plat_bed_maid6": ("maid6", 161, 228, 20, "maid6-onbed"),
             # The lighting booth's floor over the stage (2026-12-05: the booth at the balcony's aft end, the user's): in a
             # room only the deck's floor holds her, and deck 7 has none past the balcony's parapet (244 m, the void over
             # the stage); from 2 m short of it (room px 160) to the room's aft end.
             "plat_booth": ("lighting", 160, 480, 0)}
# The pool's beat (`bb5`, src/world/lido.js): the drain lever's housing on the first pool's aft rim,
# the ladder Bumbot comes out by, the hot tub the kid squirts from, the kid's beat on the aft pool
# deck after (from m, to m), the low chair he sleeps in (px, its middle), the chess set.
# (The pool's scene remade, the user, 2026-11-24, docs/pool-remake-log.md: the hot tub 22 px further aft, so that the
# drain's lever has room to be thrown over toward it; `lever`, where its stand is bolted to the deck; `drain`, the grate
# in the tank's floor at its aft end, where the water goes; `hatch`, the maintenance hatch in the tank's floor, near
# enough to the aft rim to be in view as the water leaves it, and clear of the tray on deck 10's floor under it.)
LIDO = dict(deck=11, lever=131.73, ladder=130.5, tub=132.96, kid=(142.6, 149.3), chair=7384, chess=112.4,
            machine=214.6, husband=219.52, table=220.0, drain=129.8125, hatch=128.5)
# A wet patch she slides on without the socks, the pool shower over it running, and a deck chair that
# stands at its aft end, its front legs in the puddle (`haz_wet`, `haz_deckchair`): id: (deck, from m,
# to m, where the chair stands (m)). (The chair stands still since 2026-11-19, the user: one sliding
# at her had no cause; forward from 153.35 m so that she meets it while still on the wet tiles.)
WETS = {"haz_wet": (11, 150.9, 152.9, 153.0)}
# Gulls that dive at food carried in the open (`gull_pool`, `gull_go`): id: (deck, from m, to m,
# how many, where they wait: "circle" overhead or a perch (m, px up), the flag that keeps them off).
FOODGULLS = {"gull_pool": (11, 140.9, 145.6, 2, "circle", "kid_fed"),
             # (The Great Outdoors' on the rail's forward end, over the café's menu board: at 213.9 m it sat by the
             # soft serve machine, "make it less obvious", the user, 2026-11-23.)
             "gull_go": (11, 210.6, 219.2, 1, (210.9, 46), None)}
# The buffet queue (`haz_queue`): id: (deck, from m, to m, m/s, who). They shuffle toward the
# counter (forward) in threes, solid bodies that shove her back; for crew with a tray they turn aside.
# Those of deck 9 she can pass, washed 20% then, not the 35% of their place (`washBy`: a part of the place's; src/highlight.js): the
# scooter lady, the boy in the cape, the waltzing couple, the measuring officer, the breakfast stewardess. (The user, 2026-12-13, of the
# scooter lady in her dash: "her wash is too strong"; "All five"; "21% figure is weird ... 35%, 20%, or 12%, or 8%".)
WASH_20 = 0.2 / 0.35
# **The Garden Café's buffet** (the user, 2026-12-14, 11AN; part 11's row 34; docs/part-11-round-3-log.md), px in the world: the forward stall's middle and the
# distance from one to the next, the stalls from forward aft (their signs), the trays' stand, the two screens, the tiled wall. `haz_queue` walks from the forward screen's
# middle to the aft one's (`way`; src/world/buffet.js). (The room was mirrored the same day, the user's 11BA: x to 17952 - x.)
BUFFET = dict(first=8939, pitch=90, trays=8860, screens=(8787, 9389), wall=(8744, 9366),
              stalls={"salad": "SALAD BAR", "pasta": "PASTA", "bakery": "BAKERY", "desserts": "DESSERTS", "juices": "JUICES"})
# The two diners at its aft tables ("Two contrasts", the user, 2026-12-14): the big man with his heap, the thin lady with her leaf; and two at the forward ones, back to back
# ("Dessert and the dieter"): the boy with his sundae, the man with his one banana (the aft two turned as the room was: tools/build_world.py): id: (deck, the table's m, who).
DINERS = {"amb_diner_man": (11, 191.708, "man"), "amb_diner_lady": (11, 189.233, "lady"),
          "amb_diner_boy": (11, 164.2, "boy"), "amb_diner_dieter": (11, 166.8, "dieter")}
# Washie just inside the door from the pool deck (by the aft lifts until the room was mirrored; plan-the-rest §7g, the user's and the player's own joke): "Washie, washie, happy, happy!" (src/world/washie.js): where he stands, px.
WASHIE = dict(deck=11, x=8249)
QUEUES = {"haz_queue": (11, 173.0625, 185.604, 0.7, ["queue_a", "queue_b", "queue_c", "queue_d", "queue_e", "queue_f"],
                        {"buffet": [BUFFET["first"] + i * BUFFET["pitch"] for i in range(5)], "way": 1, "fed": "turn"}),
          # Part 11 (plan-the-rest §7f, 11): the Photo Gallery (deck 6, between its two wall pillars, 150 to 159 m), three
          # of the buffet queue's own passengers a day earlier, their plates edited out (the user, 2026-11-26: "a"),
          # browsing to and fro along the photo wall looking for their pictures: bodies to hop at the gaps.
          # (Each walks to and fro over a stretch of their own, side by side so they never pass through each other, out of step: `roam`, [from, to, m/s] px along; 1 px lower
          # than the sheet stands them, `dy`; the user, 2026-11-26.)
          # (Made over, deck 6's fill, 33 (plan-the-rest §7f; the user, 2026-11-28: "they would turn their backs to us while
          # admiring a picture"): each walks between two photos of their stretch at 0.3 m/s and stands at each with their back
          # to us, 3 s, out of her way; walking, they bounce her; each eats a tangerine. Their stretches (151.3 to 152.6,
          # 154.0 to 156.0, 157.4 to 158.7 m) and their pace as the approved preview (docs/part-11-round-3/deck6_preview.py's
          # `g33`); 2 px lower than their sheet in every state (the user, 2026-12-02: "shift them down by 1 px. All of their
          # states: standing, walking, eating"; they were 1 px lower).)
          # (The cat photo, the secret, in the last column since 2026-12-06, the user: "reshuffle the walkers, so that they
          # don't reach that column"; of three ways, 2: the third walks 156.0 to 157.4 m, sharing the 156.0 photo with the
          # second, never at it together. The third walks slower, 0.21 m/s, so that both take the second's time a way; they
          # start in step, the second at 156.0 as the third is at 157.4; and `apart`: none makes for a photo another stands at
          # or makes for, whatever has held either up.)
          "haz_gallery": (6, 150.3, 158.8, 0.3, ["gallery_a", "gallery_b", "gallery_e"],
                          {"browse": [[48.0, 110.4, 0.3, [48.0, 110.4]], [177.6, 273.6, 0.3, [177.6, 273.6]],
                                      [273.6, 340.8, 0.21, [273.6, 340.8]]], "look": 3000, "bounce": True, "dy": -2,
                           "apart": True,
                           # (Out of step from the first moment, as the preview: the first at its photo, the other two
                           # on their way, in step with each other.)
                           "startAt": [None, 225.6, 307.2]}),
          # Part 11's third round (plan-the-rest §7f, N1 and 19; the user, 2026-11-28: "I would like all of the
          # passengers bounce her, except for the queue on deck 11"). `bounce`: run into, her gag and her
          # checkpoint, in place of being held back. N1: deck 6's couple strolling on the atrium floor, each over a
          # stretch of their own, until the lunch is delivered (the red suitcase has that floor then, and they are
          # at their rail on deck 6). 19: at Shore excursions, along its wall of posters (`browse`: each a stretch of
          # their own, [from, to, m/s, their picture], px along; at the picture their back to us, out of her way;
          # walking, they bounce her). First built as a standing line facing the desk; the user, 2026-11-29: "the
          # people just stand; I thought they were supposed to walk around and admire the pictures", and of the man who
          # stood at the desk before (`agent`): "he should join the same routine". Their pictures: the posters at
          # 113.3, 116.4 and 118.4 m, and the sailing boat at 122.0 m, right of the orchid (the user, 2026-11-29).
          # (`slide`: their walk's planted foot slides back 4.5 px a frame, measured in all six clips: the clip is
          # played at the pace they move at. And they move at a walk, about half a metre a second: at 0.3 their six
          # frames at 8 a second were 2.4 times too fast, and slowed to match they would crawl.)
          "haz_stroll_5": (5, 93.0, 97.5, 0.5, ["atriumwoman", "railman"],
                           {"gaps": [48, 172], "roam": [[0, 101, 0.5], [115, 216, 0.44]], "bounce": True, "until": "flag:lunch", "slide": 4.7, "dy": -1}),
          # (`slide` 4.7 since the two were made again, 2026-12-03: their new walks' planted foot, measured in both.)
          # (Those who stood on deck 5 and did nothing, in her way since 2026-11-29, the user: "I wanted to turn them
          # into an obstacle ... the cleaning lady ... and basically all who were standing there": each a standing line
          # of one (`stand`): over their head she is clear, a load near and they turn their back, her cry turns them.
          # Tried in the running game first, docs/part-11-round-3/standing_proto.py: two hops in a row over the
          # photographer and the lady, the flash between them; the cleaner by her wet floor.)
          # (Deck 5's standing people 1 px down, level with her and the Restaurant Reservations trio, the user, 2026-12-03: "All of the standing NPC's (except for the kid with his toy car) move one pixel down. Both their walking and standing states".)
          # (The photo session, the user, 2026-12-12. While the atrium's stairs are shut the photographer and the wedding's
          # bride stand on the staircase's arms, `amb_photo_5`, `amb_posed_5`, and nobody on the floor. "When the way is
          # open ... There's noone on the stairways. The photographer stands just to the left of the screen. To the right
          # of the screen there's some other person that he is taking photos of": the old lady, as before ("we can put her
          # there with the photographer in the atrium, when the way opens"). The two standing lines they were, in her way
          # again, either side of the screen (88.375 m), from the block's lifting until the catch: both are on deck 8's
          # stairs for the way home, `eve_photo`, `eve_posed`.)
          "haz_photo_5": (5, 87.25, 87.45, 0, ["photographer"], {"stand": True, "gaps": [0], "bounce": True, "face": 1, "dy": -1,
                                                               "after": "lifted:photographer", "until": "flag:catch"}),
          "haz_posed_5": (5, 89.4167, 89.6167, 0, ["lady"], {"stand": True, "gaps": [0], "bounce": True, "face": -1, "dy": -1,
                                                           "after": "lifted:photographer", "until": "flag:catch"}),
          # (The cleaner, `haz_cleaner_5`, stood here at the midship stairs' foot until 2026-12-18: she is on their steps, `amb_clean_5`.)
          "haz_host_5": (5, 205.3, 205.5, 0, ["maitre"], {"stand": True, "gaps": [0], "bounce": True, "face": -1, "dy": -1}),
          # Deck 6's blues guitarist (the user, 2026-12-01: "Between bar and sofa", placed by the user in the editor):
          # she passes in front of him, he never bumps her (`pass`; the user: "Does he also bump me? That isn't supposed
          # to happen"); his riff his idle; a tangerine: his hands are full, his back turned (`fed`); 2 px into the floor
          # as placed. His solo's blast and his cable are `BLASTS`, the hazards here.
          # Deck 6's fill (part 11's third round, step 5; the preview approved 2026-12-02, the user's 18 points), by
          # docs/people-rules.md. 1 and 2: the Photo Studio's photographer and the model ship's guest, in her way (the user,
          # 2026-12-01: "Obstacle"), each a standing line of one, eating a tangerine (their `bite`); 1 px lower than their
          # sheet in every state (the user, 2026-12-02: "shift them down by 1 px").
          # (The photographer where the user stood, facing aft, his studio before him: their D8, 2026-12-02, "Place the
          # photographer here, where I stand, facing right (aft)"; at 135.45 m he stood aft of it, facing forward.)
          "haz_studio_6": (6, 131.6667, 131.8667, 0, ["studio"], {"stand": True, "gaps": [0], "bounce": True, "face": 1, "idle": "idle", "dy": -1}),
          "haz_modelguest_6": (6, 148.3, 148.5, 0, ["modelguest"], {"stand": True, "gaps": [0], "bounce": True, "face": 1, "idle": "idle", "dy": -1}),
          # 59: the library assistant shelves the returned books, from bookcase to bookcase (176.95 to 178.8 m; the user,
          # 2026-12-02: "She has to start and end at a bookshelf"), her back to us at each with her shelving clip
          # (`lookClip`), 2.4 s; at 0.5 m/s, her walk's planted foot 3 px a frame at 8 a second; her hands full, a tangerine
          # and she turns her back (`fed`).
          # 81: the Photo Studio's Viking (deck 6's forward part, the user's answers of 2026-12-02 and the approved clips):
          # marching between the PHOTO SESSION sign and the pillar (he stops a loop of his walk short of an end at the
          # most), his battle cry at both ends, out of her way; marching he bounces her, run into from his front his
          # shield up; a tangerine he catches on his axe in the air or chops on the floor. His own walker: src/world/viking.js.
          "haz_viking_6": (6, 95.6, 100.9, 0.71, ["viking"], {"viking": True, "bounce": True, "dy": -1}),
          "haz_assistant_6": (6, 176.95, 178.8, 0.5, ["assistant"], {"browse": [[0, 88.8, 0.5, [0, 88.8]]], "look": 2400, "lookClip": "shelve",
                                                                      "bounce": True, "slide": 3.0, "dy": -1, "fed": "turn"}),
          # N3: the usher walks the aisle and stops at the rows where someone sits (212.8 m, between the two named sitters;
          # 219.4 m, between the two seats never left empty, tools/build_ship_map.py `USHER_SEATS`), her torch on the row,
          # her back to us, 2.6 s; while it is raised, the face of the sitter forward of her lit a little (`light`, the user,
          # 2026-12-02: "Maybe the face of the sitting person there should be lit up a bit from the light"): world px of each
          # face's middle, measured on the game's own picture (docs/part-11-round-3/deck6_preview.py's `find_face`), and the
          # torch's frames that light it, with their strength.
          # Part 11's third round (91): the Stardust balcony's popsicle seller (the user, 2026-12-05: look "X", "Let him
          # sell popsicles instead", try "B"; his places approved on a rough between the popcorn man's spill and the rolling
          # cup). He walks between two seated guests and stops 0.6 m on the stage side of each, his back to us, a popsicle
          # held out in front of the guest's face (`hand`, its frames mirrored: never mirrored in the game); 0.75 m/s by his
          # planted foot (3.5 px a frame at 10 a second); walking, he bounces her; hands full, he turns his back at a
          # tangerine. The guests' seats are held (`SELLER_SEATS` in tools/build_ship_map.py).
          "haz_seller_7": (7, 211.45, 217.14, 0.75, ["seller"], {"browse": [[0, 273.12, 0.75, [0, 273.12]]], "look": 2600,
                                                                 "lookClip": "hand", "bounce": True, "slide": 3.5, "dy": -1,
                                                                 "fed": "turn"}),
          "haz_usher_6": (6, 212.8, 219.4, 0.5, ["usher"], {"browse": [[0, 316.8, 0.5, [0, 316.8]]], "look": 2600, "lookClip": "torch",
                                                            "bounce": True, "slide": 3.0, "dy": -1, "fed": "turn",
                                                            "light": {"faces": [FACE_212, FACE_219],
                                                                      "frames": {"2": 0.5, "3": 1, "4": 1, "5": 1, "6": 1, "7": 0.5}}}),
          # 77: the two power walkers on the promenade, in step 24 px apart, to and fro over 194.5 to 203.5 m at 0.9 m/s
          # (their walks 10 a second, by their planted foot), 0.8 s at each end; they bounce her; they eat a tangerine. On the
          # promenade as she is: 1 px lower, their lowest row left off (the user, 2026-12-02: "the bottom line of their feet
          # should be obscured, look at the jogger and at Bumbusik").
          # (`over`, `reach`: the two one hop, as Restaurant Reservations' pair: the user, "24 px apart, one hop".)
          "haz_walkers_6": (6, 194.5, 203.5, 0.9, ["walkher", "walkhim"], {"pair": 24, "hold": 800, "bounce": True, "dy": -1,
                                                                           "route": "promenade", "over": 30, "reach": 4}),
          # Deck 8's lady with the bags in the atrium's gallery (plan-the-rest §7f, the six checks: docs/part-11-round-3/
          # deck8_bags_checks.py; the user, 2026-12-09, KB: "a walker in her lane"): to and fro over 84.2 to 90.4 m at 0.7 m/s,
          # 1.8 s at each end, as she walked in the background before; she bounces her (10f). A tangerine bounces off her into
          # her red bag: she sets the bags down, looks into them, searches the red one, picks them up and walks on, passable
          # meanwhile (`fed: 'bag'`, `BAGS` in src/config.js; her clips: assets/source/people/bagslady-raw/look/). Her dash: the
          # lines' own (the user: "A dash passes her in a regular way"). Out of her way she is washed 20%, not the atrium's 35%
          # (`wash`; the user: "Let her fade to 20%").
          "haz_bagslady_8": (8, 84.2, 90.4, 0.7, ["bagslady"], {"pair": 24, "hold": 1800, "bounce": True, "dy": -1, "fed": "bag",
                                                               "wash": 0.2}),
          # Deck 8's two more (the user, 2026-12-10: "Let's put something here as well", of 139 to 149 m; and of row 72, "I don't
          # want two carpet fitters in the game. Let's put something else there"): KL, the steward polishing the corridor's
          # handrail on his knees, his way along the stretch of rail between two cabin doors (139.6 and 143.6 m), turning back at
          # each, his body clear of both whichever way he faces (the user, LM: crossing a doorway his raised cloth read as "cleaning
          # the middle of the door"), src/world/polisher.js; KO, the older gent filming the atrium from
          # the gallery's railing, facing us, stepping along it from 97.6 m (clear of the gallery's pillar) to 100.4 m (the aft
          # door at 101.6), src/world/filmer.js. Both bounce her; `over`: the steward on his knees is 50 px.
          "haz_polisher_8": (8, 140.45, 142.75, 0, ["polisher"], {"browse": [[0, 110, 1, 0]], "bounce": True, "dy": -1, "polisher": True,
                                                                "over": 50}),
          # Row 62, the flamingo dad (the user, 2026-12-10): a pool dad with a pink pool flamingo round his waist walks the cabin
          # corridor between the towel cart (152 m) and 157.3 m (MN), at his door (155.6 m) his back to us, fumbling for his
          # card as the ring slips (MF); her dash: the ring squeaks, he hugs it, glances after her (MI); a tangerine rolls by;
          # run or jumped into, the ring throws her about 1 m back (LW, 10g). No hop over him (`over`: the ring is too big); she
          # is thrown once she is pressed into the ring (`reach`: "Let the bounce start from when she is a bit closer to him"). src/world/flamingo.js.
          "haz_flamingo_8": (8, 153.2, 157.3, 0, ["flamingo"], {"browse": [[0, 197, 1, 0]], "bounce": True, "flamingo": True,
                                                                 "doorAt": 155.6, "over": 70, "reach": 12, "dy": -1}),
          # Row 65, deck 10 midships (the Refinement session, the user, 2026-12-12: 10L to 10O): the guest of 10230 in his
          # dressing gown paces 173.5 to 180.5 m waiting for his tea, a look at his watch at each end; walked into he bounces her
          # (10f), her dash past his front his look back, a tangerine eaten. With the tea near he walks ahead to his door
          # (187.6 m, `doorAt`) and takes it from her there (`tea`: the delivery he takes), the heart, book 13; the door shuts on
          # him, and he is not seen again. src/world/guest.js.
          "haz_guest_10": (10, 173.5, 180.5, 0, ["guest10230"], {"browse": [[0, 336, 1, 0]], "bounce": True, "guest": True,
                                                                "doorAt": 187.6, "tea": "dlv_tea", "until": "flag:dlv_tea", "dy": -1}),
          # Row 63, deck 9 aft (the user, 2026-12-11): the kid in a towel cape "on patrol" between the doors at 235.6 and 239.6 m,
          # his ear to each (`listen`, his back to us, 4 s; the doors stay shut: he only listens); walking at 0.45 m/s, his
          # walk's planted foot 2 px a frame at 0.68; in her way he only holds her (no `bounce`: a kid not running,
          # people-rules D.16), a hop clears him; a load: he turns to his door; a tangerine he eats; her dash: his spin into a
          # hero pose. src/world/capekid.js.
          "haz_capekid_9": (9, 233.5, 241.5, 0.45, ["capekid"], {"browse": [[0, 384, 0.45, [100.8, 292.8]]], "look": 4000,
                                                                 "lookClip": "listen", "slide": 2.0, "dy": -1, "capekid": True, "washBy": WASH_20}),
          "haz_filmer_8": (8, 97.6, 100.4, 0, ["filmer"], {"browse": [[0, 134, 1, 0]], "bounce": True, "dy": -1, "filmer": True}),
          # Deck 10's atrium gallery (the Refinement session, the user, 2026-12-13: 10AE, 10AJ): the man photographing the dome.
          # At the aft end he leans back with his camera up at the dome and shuffles backwards, forward along the gallery, not
          # looking where he goes; at the other end he takes the picture, lowers the camera, walks back and begins again. Clear
          # of the glass door (82 m) and of the forward lift's door (91.4 m); 240 px, fifteen rounds of his shuffle (16 px) and
          # ten of his walk (24 px). Run into, he bounces her (10f), a hop clears him; her dash: he nearly topples; a
          # tangerine he eats. src/world/domeman.js.
          "haz_domeman_10": (10, 84.5, 89.5, 0, ["domeman"], {"browse": [[0, 240, 1, 0]], "bounce": True, "dy": -1, "domeman": True}),
          # Deck 10's officers' corridor (the Refinement session, the user, 2026-12-13: 10AT): the officer on his round, 54 to 70 m (cut from
          # 50 m, so that the ride on the night watch's tray does not end in him). He strolls, stops, tosses his cap and catches it on
          # his head; Bumbusik coming, he misses, it rolls at her on its side (her trip, `cap`), he after it, bent; a hop clears each. He
          # bounces her (10f); her dash: he salutes; a tangerine: caught in his cap and eaten. src/world/capofficer.js.
          "haz_capofficer_10": (10, 54, 70, 0, ["officer_10"], {"browse": [[0, 768, 1, 0]], "bounce": True, "dy": -1, "capofficer": True}),
          # Row 73, deck 9's atrium gallery (the user, 2026-12-12): OH the holiday granny on her red mobility scooter (OS), to
          # and fro over 83 to 89.5 m at 0.6 m/s (clear of the glass lifts, the forward one's door at 91.2 m), 0.8 s at each
          # end and flipped round (no turning clip); run into, she bounces her (10f), a hop clears her; OK her dash: a brake
          # with a jolt, her hat held down; OP a tangerine: she stops and eats it on her scooter. src/world/scooter.js.
          "haz_scooter_9": (9, 83.0, 89.5, 0.6, ["scooter"], {"pair": 24, "hold": 800, "bounce": True, "dy": -1, "scooter": True, "washBy": WASH_20}),
          # Part 11's deck 9, item 6 (the user, 2026-12-12: in place of the deck-plan man, "something more unique and
          # interesting"; OU, PO): the golfer in the midship stairs' lobby, at 103.4 m facing aft (1.4 m from the glass doors),
          # putting into a paper cup on its side at 105.8 m (the line's aft end), the stairs' spot (106.7 m) clear; PK his one
          # ball fetched, his walk 0.62 m/s; PB in her way (10f), OY the ball rolling her slip (1), PD her dash his juggle, PH a
          # tangerine putted after his ball, short of the cup, and left for her. 1 px lower than his sheet ("Move him 1px down");
          # out of her way washed 12%, not the lobby's 35% (PU: "His wash is too strong"). src/world/golfer.js.
          "haz_golfer_9": (9, 103.4, 105.8, 0.62, ["golfer"], {"stand": True, "bounce": True, "dy": -1, "golfer": True, "wash": 0.12}),
          # Part 11's deck 9, item 7 (the user, 2026-12-12: "give her some more unique and interesting mechanic"): the
          # officer measuring the officers' corridor, 54 to 70 m, her tape measure hooked on a door's frame and let out
          # 3 m as she backs away bent over it; its end reeling back is the hit (`tape`); she bounces her; src/world/officer.js.
          # `doors`: the cabin doors she measures at (their forward edges, m), going aft and going forward (QW).
          "haz_officer_9": (9, 54, 70, 1.0, ["officer_9"], {"stand": True, "bounce": True, "dy": -1, "measurer": True, "washBy": WASH_20,
                                                          "doors": {"aft": [56.25, 64.25], "fwd": [68.25, 60.25]}}),
          # Part 11's deck 9, item 8, P (the user, 2026-12-12: "Let's think of unique and fun NPC's to put there"; RZ and SA,
          # SD): the officer and his wife waltzing, 31 to 40 m (43 until 2026-12-13: "there has to be more space" before the cadets), gliding 0.5 m/s and turning, their kneeling dip at each end
          # (the only hop over them), the spin when run into; src/world/waltz.js.
          "haz_waltz_9": (9, 31.0, 40.0, 0.5, ["waltz"], {"stand": True, "bounce": True, "dy": -1, "waltz": True, "washBy": WASH_20}),
          # Bliss's old couple at the twist, between its speakers (the user, 2026-12-15, where the fog machine was): too tall to hop
          # standing, hopped when low; run or jumped into, 10f; src/world/twist.js.
          # Deck 12's birdwatcher on the sun deck (69; the user, 2026-12-17: 12AA), under the pool's real gull, 1.25 m/s by his planted foot; at each end at the
          # rail, his back to us. His aft end is the user's, off the court, "a bit more space to securely wait for the basketball throws"; src/world/birdwatcher.js.
          # (Out of her way the deck's whole 20%, not the players' 12%, which hardly showed on his khaki: the user, 2026-12-17.)
          "haz_bird_12": (12, 140.35, 144.65, 1.25, ["birdwatcher"], {"browse": [[0, 206.4, 1.25, [0, 206.4]]], "bounce": True, "dy": -1, "bird": True, "until": "flag:catch"}),
          # Deck 12's tai chi class on the sun deck (55; the user, 2026-12-17: a teacher and two pupils, 12AB to 12AD), 2.5 m apart ("a little bit closer to each
          # other, but so that we could still jump over each one. The guy in the center stays where he is"), between the glass wall's posts; src/world/taichi.js.
          "haz_taichi_12": (12, 116.5, 121.5, 0, ["taichi_teacher", "taichi_man", "taichi_woman"], {"stand": True, "gaps": [0, 120, 240], "bounce": True, "face": -1, "dy": -1, "taichi": True, "until": "flag:catch"}),
          # Champs' fan with the foam finger (56; the user, 2026-12-18: 12AF), before the bar's screen: at each goal she leaps round into her way; src/world/fan.js.
          # Le Bistro's violinist (53; the user, 2026-12-18: 12AL, 12AR), from the lady's table to the couple's and back, 30 px/s; src/world/violinist.js.
          "haz_violin_12": (12, 10296 / 48 - 10, 10387 / 48 - 10, 0.625, ["violinist"], {"browse": [[0, 91, 0.625, [0, 91]]], "bounce": True, "dy": -1, "violin": True, "until": "flag:catch"}),
          "haz_fan_12": (12, 94.7917, 94.7917, 0, ["champs_fan"], {"stand": True, "bounce": True, "dy": -1, "fan": True, "roomX": (82 + 10) * 48, "until": "flag:catch"}),
          "haz_twist_6": (6, 116.4, 116.6, 0, ["twist"], {"stand": True, "bounce": True, "dy": -1, "twist": True}),
          # Deck 11's man with the elastic band across the aerobics studio, tied to its wall bars (the user, 2026-12-17: 11EF, A); src/world/band.js.
          "haz_band_11": (11, 3846 / 48 - 10, 3846 / 48 - 10, 0, ["bandman"], {"browse": [[0, 0, 1, 0]], "band": True, "until": "flag:catch"}),
          # And the two cadets throwing paper planes from their doorways (SA), he in the cabin door nearest 44 m, she in the
          # one nearest 52 m (`planeDoors`, m); src/world/planes.js.
          # (`clear`: the robot's old lane, 30.5 to 50 m, kept free of the corridor's carts and pictures as it was, the look
          # the previews were approved in.)
          "haz_planes_9": (9, 44.0, 52.0, 0, ["cadet_m", "cadet_f"], {"planes": True, "planeDoors": [44.0, 52.0],
                                                                    "clear": [30.5, 50.0]}),
          # Row 89 (plan-the-rest §7f; the user, 2026-12-05): the couple who stood at the forward plaque wall walk the aft
          # one (tools/build_ship_map.py: its plaque columns at 97.75 + 0.68 n), each a half of it, he the aft two columns,
          # she the forward two, at 0.3 m/s, standing 3 s at each plaque with their back to us, out of her way; walking,
          # they bounce her; each eats a tangerine (their walk and bite: assets/source/people/plaquewoman-raw/README.md).
          # 1 px lower than their sheet (the user, of the preview: "Move both of them 1px down"). Out of step: he starts on
          # his way (`startAt`). (Row 90, the user, 2026-12-05: she walked the forward wall until then; moved here, "P",
          # so that the forward wall is free for the plaque she reads close.)
          "haz_plaques_7a": (7, 97.75, 99.79, 0.3, ["plaqueman", "plaquewoman"],
                             {"browse": [[65.28, 97.92, 0.3, [65.28, 97.92]], [0, 32.64, 0.3, [0, 32.64]]], "look": 3000,
                              "bounce": True, "dy": -1, "startAt": [80, None]}),
          # Row 32 made over (the user, 2026-12-06 and 07): Magnum's cocktail waiter, between the two round tables, at each
          # his back to us setting a glass down (`serve`), 5 px aft of the table's middle (his tray clear of the sitters'
          # heads: "he should be in front of them always"), out of her way; walking (0.85 m/s by his planted foot, 5.1 px a
          # frame at 8 a second) he bounces her with a gag of his own (35, src/world/cocktails.js). A tangerine rolls past
          # him: no `fed`, no eating clip.
          "haz_cocktails_7": (7, 121.2 + 5 / 48, 125.6 + 5 / 48, 0.85, ["cocktailwaiter"],
                              {"browse": [[0, 211.2, 0.85, [0, 211.2]]], "look": 2600, "lookClip": "serve", "bounce": True,
                               "slide": 5.1, "dy": -1, "cocktails": True}),
          # Deck 7's play-test, 3, the forward lobby (the user, 2026-12-07: GF, GQ): the florist whose vases close the stairs up,
          # between her two urns, 75.5 and 80.95 m (she stops `stop` px short of each), 1.125 m/s by her planted foot, 5.4 px a
          # frame at 10 a second; a mover of her own (src/world/florist.js). Her hands full, a tangerine turns her back.
          # Row 67 (the user, 2026-12-15, 11BY, 11CG, 11CM): the Sports Bar's waitress while it is closed, between the counter forward of its beer tap and the
          # crate of mugs by the big screen: a column of clean mugs there, her hands empty back; her back to us at each, out of her way. A mover of her own
          # (src/world/barwaitress.js); behind the counter once it is open (src/world/sportsbar.js). 3 px a frame by her planted foot at 12 a second.
          "haz_barwaitress_11": (11, 202 + 87 / 48, 202 + 280 / 48, 0.75, ["barwaitress"],
                                 {"browse": [[0, 193, 0.75, [0, 193]]], "bounce": True, "slide": 3, "dy": -1, "barwaitress": True, "until": "region:8"}),
          # Row 71 (the user, 2026-12-15): the old lady with a tablet at the Great Outdoors' table at 237 m, in its own chair: she gets up to stretch in
          # Bumbusik's way and sits again; a mover of her own (src/world/reader11.js). Her picture's middle.
          # `washBy`: 12% out of the way, the terrace's 20% for what is round her (the user, 2026-12-15).
          "haz_reader_11": (11, 236.625, 236.625, 0, ["go_reader"], {"browse": [[0, 0, 1, 0]], "bounce": True, "reader11": True, "washBy": 0.6}),
          "haz_florist_7": (7, 75.5 + 26 / 48, 80.95 - 26 / 48, 1.125, ["florist"],
                            {"browse": [[0, (80.95 - 75.5) * 48 - 52, 1.125, [0, (80.95 - 75.5) * 48 - 52]]], "look": 2600, "bounce": True,
                             "slide": 5.4, "dy": -1, "fed": "turn", "stop": 26, "florist": True, "until": "flag:catch"}),
          # Deck 7's play-test, 4 (the user, 2026-12-07: GT): the carpet fitter after the bulge under his carpet, along the atrium
          # walk, 1.5 m/s by his planted foot, 6.5 px a frame at 11 a second; a mover of his own (src/world/fitter.js). `clear`:
          # metres the bulge never comes up at, the CARPET WORKS sign's.
          "haz_fitter_7": (7, 86.6, 95.6, 1.5, ["fitter"],
                           {"browse": [[0, 432, 1.5, [0, 432]]], "bounce": True, "slide": 6.5, "dy": -1, "fitter": True,
                            "clear": [88.6, 90.85], "until": "flag:catch"}),
          # Deck 7's play-test, 7 (the user, 2026-12-07: GD, HK, HP): the Arcade's girl boxing in a VR headset, her middle's ends; a
          # mover of her own (src/world/vrgirl.js).
          "haz_vrgirl_7": (7, 192.05 - 42.16 / 48, 192.05 + 42.16 / 48, 0, ["vrgirl"], {"browse": [[0, 84, 1, 0]], "bounce": True, "dy": -1, "vrgirl": True, "until": "flag:catch"}),
          "haz_guitar_6": (6, 144.1458, 144.3458, 0, ["guitarist"], {"stand": True, "gaps": [0], "pass": True, "face": -1,
                                                                     "idle": "play", "fed": "turn", "dy": -2}),
          # (Deck 4's lady in her bathrobe, 130 m, on the lunch's way down the aft stairs: as deck 5's standing people,
          # over her head she is clear, run into she bounces off, **a load near and she turns her back and lets it
          # by** (F8, the user's play, 2026-11-29: with the cart gone the lunch was walked on and she spilled it every
          # time; "Yes, make her turn"). Her back view is her character's own. She was `amb_robe`, a person with a
          # touch (`robe`, 10f) and a heart at the cry.)
          "haz_robe_4": (4, 130.0, 130.2, 0, ["robe"], {"stand": True, "gaps": [0], "bounce": True, "face": -1}),
          # Deck 4's fill (part 11's third round, step 3b; plan-the-rest §7f "Deck 4 filled", the preview approved
          # 2026-11-30). Each walks by its planted foot's pace (`slide`), 1 px lower than its sheet (`dy`, the user,
          # 2026-11-30: "Shift the three walkers here one pixel down"), stops at a cabin door with its back to us.
          # 42: the lost tourist with his map, 24.1 to 27.6 m, at the door at 24.9 m; walking he bounces her, over his
          # head she is clear; each bump: he holds his map out to her, its close-up, then her checkpoint (`shows`:
          # Queue.showsMap; the user, 2026-11-30: "every time we bump into him ... Not respawn near him").
          # (No stop at the door at 24.9 m since 2026-11-30, the user: "he doesn't stop and turn his back to the screen
          # anymore"; a tangerine that reaches him he eats, then holds his map out to her if she is near: Queue.offered.)
          "haz_lost_4": (4, 24.1, 27.6, 0.78, ["tourist"], {"browse": [[0, 168, 0.78, []]], "bounce": True, "slide": 4.7,
                                                             "walk": "walk-map", "look": 2600, "dy": -1,
                                                             "shows": {"clip": "show", "closeup": "tourist-map"}}),
          # 49: the minibar stewardess with her crate of water, between the water on its dolly (84.6 m) and the cabin
          # door at 87.6 m, which opens a little while she is at it (`ajar`, the user: "the door has to slightly open and
          # close, for it to make sense"); over her head she is clear.
          "haz_minibar_4": (4, 85.2, 87.6, 0.97, ["minibar"], {"browse": [[0, 115.2, 0.97, [115.2]]], "bounce": True, "slide": 5.8,
                                                               "ajar": True, "dy": -1, "fed": "turn"}),
          # (`fed`: a tangerine that reaches them, they turn their back as at a door, and it is gone: the user, 2026-11-30.)
          # 45: the towel steward behind his pile, 172.4 to 180.4 m, at the doors at 175.6 and 179.6 m, each a little
          # open while he is at it; no hop over him (his pile).
          "haz_towelman_4": (4, 172.4, 180.4, 0.7, ["towel_steward"], {"browse": [[0, 384, 0.7, [153.6, 345.6]]], "bounce": True, "slide": 4.2,
                                                                      "ajar": True, "dy": -1, "over": 200, "fed": "turn"}),
          # (Restaurant Reservations' two, the user, 2026-11-29, of the wife at the desk and the clerk at its aft end:
          # "Move both of them to the left side of the desk, conversing. Make them obstacles, but place them so that I
          # can pass them": face to face 24 px apart, forward of the desk, one hop over the two, `over` and `reach`.)
          # (35, her husband: he paces with his phone at his ear, forward of the two, to and fro over 2.8 m, at a walk;
          # he bounces her, and turns his back to a load. His walk: the template's, his arms held, 4.5 px a frame.)
          "haz_pacer_5": (5, 134.4, 137.2, 0.5, ["res_pacer"], {"gaps": [30], "roam": [[0, 134, 0.5]], "bounce": True, "slide": 4.5, "dy": -1}),
          # (82, the couple at deck 6's atrium rail, the user, 2026-12-03, of a still of them face to face 24 px apart:
          # "When they talk to each other, they look at each other like you showed me. Move them closer together a little
          # bit. It is when they are obstacles"; "Periodically, they turn to look out, facing the screen ... we move freely
          # past them. They obscure us, we run behind them": 20 px apart, talking 6 s, out 4 s (`chat`), one hop over the
          # two as Restaurant Reservations' pair. At their rail once the lunch is delivered, `after`: until then they stroll
          # on deck 5's atrium floor, `haz_stroll_5`. Made again the same day, couple6-remake.)
          # (Him forward, her aft: "Switch those two", their places, the user, 2026-12-03.)
          "haz_couple_6": (6, 84.3, 84.7167, 0, ["railman", "atriumwoman"], {"stand": True, "gaps": [0, 20], "faces": [1, -1], "bounce": True,
                                                                             "over": 30, "reach": 4, "chat": [6000, 4000], "after": "flag:lunch",
                                                                             "dy": -1}),
          # (`dy` -1: 1 px down, level with her, as on deck 5, the user, 2026-12-03.)
          "haz_talk_5": (5, 138.75, 139.25, 0, ["res_wife", "res_clerk"], {"stand": True, "gaps": [0, 24], "faces": [1, -1], "bounce": True,
                                                                         "over": 30, "reach": 4, "dy": -1}),
          # (`dy` -1: the three of them stand 1 px lower, the user, 2026-11-29: "The husband, the wife and the clerk one
          # pixel down".)
          "haz_line_5": (5, 111.8, 123.0, 0.3, ["agent", "line_a", "line_b", "line_c"],
                         {"browse": [[10, 120, 0.5, 72], [163, 264, 0.46, 221], [288, 379, 0.52, 317], [403, 518, 0.44, 490]], "bounce": True, "slide": 4.5,
                          "dy": -1})}
# Room-service trays left on a hallway's floor (`haz_trays`): id: (deck, from m, to m, the "Do Not
# Disturb" door their clatter opens, the flag set by the first clatter). Under two metres: a jump clears them.
TRAYS = {"haz_trays_10m": (10, 128.9, 130.7, "haz_dnd_10m", "trays_10m"),
         "haz_trays_8m": (8, 125.4, 126.8, "haz_dnd_8m", ""),
         # Deck 8 aft, "the breakfast rush": six lots along the hallway, two doors.
         "haz_trays_8a1": (8, 204.9, 206.3, "haz_dnd_8a1", ""), "haz_trays_8a2": (8, 209.4, 210.8, "haz_dnd_8a1", ""),
         "haz_trays_8a3": (8, 212.4, 213.8, "haz_dnd_8a1", ""), "haz_trays_8a4": (8, 216.9, 218.3, "haz_dnd_8a2", ""),
         "haz_trays_8a5": (8, 221.4, 222.8, "haz_dnd_8a2", ""), "haz_trays_8a6": (8, 224.4, 225.8, "haz_dnd_8a2", ""),
         "haz_trays_10a1": (10, 205.4, 206.8, "haz_dnd_10a", ""), "haz_trays_10a2": (10, 208.4, 209.8, "haz_dnd_10a", ""),
         # (Part 11, §7f, 9: the night watch's tray from the night, just aft of his door, between it and the next.)
         "haz_trays_10f": (10, 47.0, 48.4, "haz_dnd_10f", ""),
         # Deck 8 midships' ice bucket and two glasses on a tray outside a door, a trap as the rest since 2026-11-23 (the
         # user: "should this tray be a gag? We just walk past it"); no door its clatter opens. Its own dishes: (the ship's
         # atlas piece, px from the tray's middle), on the trays' base.
         "haz_trays_8ice": (8, 177.3, 178.7, "", "", [("ice-bucket", -6), ("wine-glasses", 4)]),
         # Part 11 (plan-the-rest §7f, 4): the Seven Seas' plates and trays Bumbot knocked down on his way in to the lunch,
         # three lots between its tables, there from the start until the lunch is delivered (`until`); no door behind them.
         "haz_trays_5a": (5, 218.7, 220.1, "", "", {"until": "flag:lunch"}),
         "haz_trays_5b": (5, 226.1, 227.5, "", "", {"until": "flag:lunch"}),
         "haz_trays_5c": (5, 235.7, 237.1, "", "", {"until": "flag:lunch"}),
         # Deck 4's fill, 48 (plan-the-rest §7f "Deck 4 filled", "Let's take 48b"; the red board, the preview's choice): a
         # skateboard left outside a crew cabin's door; stepped on at a run she rides it off (3), its own base (`base`).
         "haz_board_ride_4": (4, 212.5, 213.1, "", "", {"base": "skateboard"})}

# --- Region 7's own things (docs/population.md: the outside; src/world/outside.js) ------------------
# Gusts along the ship's side, on the balconies: every s, for s, the tell before (s: the towels on
# the rails and the laundry flap), px/s aft while she is in the air.
GUSTS = dict(every=7.0, blow=1.5, tell=0.7, drift=60)
# Gulls perched on the balconies' rails (`gull_8`...): id: (deck, m). She comes within three
# metres: a quarter of a second and it goes up over her, a second later a swoop: "Swooped" (two seconds' lingering until
# 2026-12-13: run past, they never moved, the user).
PERCH = {"gull_8_1": (8, 120), "gull_8_2": (8, 166), "gull_8_3": (8, 200), "gull_8_4": (8, 240),
         "gull_9_1": (9, 130), "gull_9_2": (9, 170), "gull_9_3": (9, 210),
         # (Part 11's row 79: on the balcony 86.3 to 88.9 m, at 88.1 m; the one forward of it has a towel where a gull
         # perches. The user, 2026-12-12.)
         "gull_9_4": (9, 87.6),
         "gull_10_1": (10, 150), "gull_10_2": (10, 190), "gull_10_3": (10, 231),
         # (Part 11's row 79 on deck 10, 10AQ: on the balcony 83.8 to 86.4 m, only a towel on it, at 85.6 m. The user, 2026-12-13.)
         "gull_10_4": (10, 85)}
# Gulls on the boat walkway's rail (plan-the-rest §7f, 6; the user, 2026-11-26, "Yes, those two"; its gusts dropped, "No
# gusts there"): id: m. In the gaps between the boats, which are drawn in front of her and of the rail (at the plan's 160 m
# one hid it): between two lifeboats, and 5 m forward of the boat drill, where waiting out the boat is what it punishes.
# They answer her coming (the user: "triggered too late, I can run past them without even realizing they would move"):
# the moment she is within reach one goes straight up, no hop on the rail first ("Make it just fly up straight away"), and
# dives at where her speed puts her (`eager`, `PerchGull`).
WALKWAY_PERCH = {"gull_walk_1": 165.4, "gull_walk_2": 181.0}
WALKWAY_RAIL = 30           # px, the walkway rail's top over its floor (measured)
# Laundry lines (`haz_line`): id: (deck, m, its laundry): the partition nearest is folded open (a family's two
# balconies made one) and a line of washing stands across the gap on two poles; she wades through it at half her speed, as
# deck 4's garment rail (the user, 2026-12-10). Each line its own laundry (the user, 2026-12-10), its picture
# `assets/ship/balconies/washing[-n].png`: 1 a striped towel, a white tee, a blue swimsuit, a pink top; 2 two white bath
# towels and grey socks; 3 a child's yellow tee, red shorts, a striped beach towel; 4 a navy swimsuit, a white blouse, a
# green beach towel; 5 an orange beach towel and two pillowcases; 6 jeans and a pink dress; 7 a family's beach day (a child's coral
# swimsuit and navy shorts, a straw hat, a teal and yellow towel; 10AR, the user, 2026-12-13). Deck 8's at 95 m is part 11's
# row 79 (the forward 43.5 m of deck 8's row held nothing; its partition at 94.2 m, the nearest).
LINES = {"haz_line_8": (8, 95, 2), "haz_line_8a": (8, 135, 1), "haz_line_8b": (8, 215, 3), "haz_line_9": (9, 195.7, 4),
         "haz_line_10a": (10, 125.4, 5), "haz_line_10b": (10, 224.4, 6),
         # (Part 11's row 79 on deck 10, 10AR: the partition at 99.4 m, its laundry its own. The user, 2026-12-13.)
         "haz_line_10c": (10, 99.4, 7)}
# Balconies with someone on them behind a "Do Not Disturb" sign (`haz_sunbather`): id: (deck, m,
# the picture). Landing on one: "Startled". The way past is by another deck.
# Balconies furnished by hand, not by the builder's rule (deck, m on the balcony): what stands there (atlas piece,
# px from its forward partition, flipped) and the towel on its rail (px from the partition, colour) or none; what
# is not named is the rule's. Deck 10's first balcony holds his sleep mask (14) on deck 12's long lounger, its towel
# moved to the next balcony aft, blue and 35 px in as on deck 9's below (the user, 2026-11-21).
BALCONY_SET = {(10, 62.9): dict(furniture=[("sunlounger-long-bg", 60, False)], towel=None),
               (10, 66.9): dict(towel=(35, 1)),
               # (Deck 9's first balcony keeps the plant the rule gave it, aft of the tangerine's table: the user, 2026-12-12.)
               (9, 66.8): dict(furniture=[("plant-bg", 95, False)], towel=None)}
OCCUPIED = {"haz_sunbather": (8, 181.4, "thing:balc-sunbather"), "haz_breakfast": (10, 178.8, "thing:balc-breakfast"),
            # (Part 11's row 79: a couple playing cards on deck 9's balcony 107.1 to 109.7 m, their loop played, `loop:`;
            # tools/build_balc_cards.py. No reaction to her dash or a tangerine: she never reaches them. The user, 2026-12-12.)
            "haz_cards": (9, 108.4, "loop:balc-cards")}
# Checkpoints on balconies, each at an ajar balcony door (a lamp over it): id: the room.
BALCONY_CPS = {"cp_balc_9": "balcabin9", "cp_balc_8m": "balcabin8m", "cp_balc_8a": "balcabin8a",
               "cp_balc_9a": "balcabin9a", "cp_balc_10a": "balcabin10a"}
# The boat drill on the walkway (`haz_drill`): a rescue boat on its falls in the gap between the
# boats, its forward end (m); it hangs high (she walks under it), and every `period` s the crew
# lower it onto the walkway for `down` s: under it as it comes: "Bumped".
# Part 11's P1 (plan-the-rest §7f; the user, 2026-11-28, "the way you suggested"): the promenade's aft end. A ladder up
# to the walkway past the drill, between its two tenders, its lower part folded up out of her reach until she lets it
# down from above (`latch`, the flag, kept; then both ways): once she has passed the drill, the way round it. The
# promenade roped off at the enclosed end's face, 212.2 m (the last 19 m hid her behind the ship's side, the audit's
# V5; a rope at 212 stood behind that wall): its forward post 211.36 m, the jogger turning at 210.6 m, short of it.
# (Its card says why the deck is closed: she is crew, "CREW ONLY" made no sense for her; the user, 2026-11-28.)
PROM_AFT = dict(ladder=208.7, latch="ladder_aft", rope=211.67, sign="MAINTENANCE")
DRILL = dict(m=186.0, period=10.0, down=3.0, tell=1.0,
             # The winch and its crewman, one generated picture of the two (the user, 2026-11-21: "a single generated
             # animation of a worker turning the valve"; tools/build_drill.py): his middle's metre, where he stood.
             winch=184.6)
# The steward on his rounds (`haz_steward_rounds`; made again 2026-12-11, the user's design on the breakfast round's
# pattern, `Rounds` in src/world/movers.js): a housekeeping steward wheels his cart door to door and hands in a towel stack
# with a towel swan: id: (deck, the doors' m, who). (Until then (deck, 162, 182 m, 0.9 m/s, two doors he pulled his cart
# into for 3 s, who), a block across the hallway.)
# Bliss's crew door (the Bliss/Magnum's trunk's), which its disco ball's rays cross (m). (The DJ's fog machine, `haz_fog`, stood
# between its speakers until 2026-12-15: the user, "sending the fog onto the chairs"; the old couple twists there.)
BLISS_DOOR_M = 118.17

# --- Region 1's decks filled (docs/plan-three-uses.md §4.2; step 4, 2026-11-16) -----------------
# A suitcase on its wheels rolling to and fro with the ship's slow roll: id: (deck, m from, m to, m/s).
# (1.6 m/s at its fastest, from 1.1: the user, 2026-11-17, with her ride on it made quicker.)
# (1.85 m/s, the user, 2026-11-30: "Increase a little bit the max speed of the rolling luggage. Both of them".)
ROLLERS = {"haz_suitcase_4": (4, 38.5, 45.5, 1.85),
           # Part 11 (plan-the-rest §7f, 3): deck 5's atrium, a guest's case by Guest Services (the user, 2026-11-26: a
           # suitcase belongs in a cabin corridor or the atrium where guests check in; the plan had Shore excursions),
           # between the glass lift (92.9 m) and the palm before the desk (97.4 m). There only once the lunch is
           # delivered (the user: a tray's low hop, 26 px, does not clear its 30, and the lunch's way runs the whole
           # deck), as the Seven Seas' plates go. Red (the user: "Make two suitcases different colors"; red of four tries):
           # tools/recolour_suitcase.py.
           "haz_suitcase_5": (5, 93.4, 97.0, 1.85, {"after": "flag:lunch", "look": "red"}),
           # Part 11 (plan-the-rest §7f, 8): the gym's two balls rolling with the ship (`thing`: a ball, its own pictures,
           # tools/build_gym_ball.py; the user, 2026-11-26: "both blue and purple"): the purple in front of the two bikes,
           # clear of the socks on the treadmill (89.2 m) and short of the cross trainer; the blue aft of the yoga rack, in
           # front of the rower and the bench, short of the trainer (100 m). A hit is "Bumped", her sit-down (25).
           "haz_gymball_1": (11, 90.6, 94.2, 1.4, {"thing": "gymball", "look": "purple"}),
           # (1.1 m shorter since the man with the barbell, so that she can stand and wait for his bar clear of it: 2026-12-17.)
           "haz_gymball_2": (11, 96.3, 98.2, 1.4, {"thing": "gymball", "look": "blue"}),
           # Part 11's third round (36): La Cucina's wheel of parmesan, loose, rolling with the ship between the two
           # diners' tables (the user, 2026-11-29: "A wheel of parmesan"; "add a cut out triangle, like a cheese wheel
           # has"). `thing: "wheel"`: the balls' code, its own pictures (tools/build_cheese_wheel.py). 25a, 25b.
           "haz_wheel_5": (5, 160.6, 163.4, 0.9, {"thing": "wheel"}),
           # Part 11's third round (20): a boy's remote-control car on deck 5, between the trunk's door and the
           # brochure stand. `thing: "car"`: driven, not rolling with the ship (a steady 2 m a second, a pause at each
           # end, turned the way it goes); 14 px with its antenna, a load's hop clears it; her cry stops it 3 s.
           "haz_car_5": (5, 127.6, 132.0, 2.0, {"thing": "car"}),
           # Deck 6's fill: 22, the Library's step stool rolling with the ship as the suitcases do (the user, 2026-12-02:
           # "the speed and acceleration must match those of the rolling luggage cases"), tilted 4 degrees, a creak at each
           # end, 1.5 m clear of the moved armchairs; run into, 25a or 25b. 61: a cup with a straw rolling on its side in
           # the theatre's aisle (the user: "Roll a Coke cup with a straw in it (a look from the top of the cup, it rolls on
           # its side) here. Make it the tripping gag"), its lid with the straw turned as one picture by the distance rolled
           # (tools/build_cup.py); 25a or 25b.
           "haz_stool_6": (6, 169.95, 172.05, 1.85, {"thing": "stool"}),
           "haz_cup_6": (6, 221.0, 224.5, 1.85, {"thing": "cup"}),
           # (The same cup on the Stardust balcony's aft part, the user, 2026-12-05: "put the same rolling coke cup, somewhere
           # in the aft part"; the lane as deck 6's, 2 m short of the massage pad's seat and 3.4 m of the booth's door.)
           "haz_cup_7": (7, 234.5, 238.0, 1.85, {"thing": "cup"})}
# A small dog on a long lead, its owner in her cabin's doorway: id: (deck, the door's m, owner,
# the lead's reach in m, what the owner gives after three fetches).
DOGS = {"haz_dog_4": (4, 99.6, "dogowner", 4.0, "keep:cat:ball")}
# The paper round: a steward skimming folded papers along the carpet to each door: id: (deck, m
# from, m to, m/s, who).
# (An optional dict of options last: `dy`. (Deck 5's standing people 1 px down, level with her and the Restaurant Reservations trio, the user, 2026-12-03: "All of the standing NPC's (except for the kid with his toy car) move one pixel down. Both their walking and standing states".))
SKIMMERS = {"haz_papers_5": (5, 26.0, 42.0, 0.7, "paperboy", {"dy": -1}),        # (clear of the knitting lady at 23.3)
            # (A second round where the forward cabins meet the stair hall: the user, 2026-11-16.)
            "haz_papers_5b": (5, 57.5, 72.0, 0.7, "paperwoman", {"dy": -1})}      # (the stair hall's wall is at 73.9)
# The breakfast round (the user, 2026-11-16: the stewardess with a tray given a purpose): door to
# door with a tray from her room-service trolley: id: (deck, the doors' m, who).
# (Doors where none is drawn, beside a lift's or a crew door, are passed over in the game.)
# (An optional dict of options last: `dy`, 1 px down since 2026-12-03 as deck 5's standing people.)
BREAKFASTS = {"haz_breakfast_5": (5, [44.9, 48.9, 52.9], "roomservice", {"dy": -1}),      # (48.9: a lift's door, passed over)
              # (Part 11, §7f row 51: deck 5's round placed again on deck 9's corridor, as she is (the user, 2026-12-11: "Ok,
              # let's do it"). Two doors, not three: at 131.6 m she would be within the darting vacuum's ride (135.8 m).)
              "haz_breakfast_9": (9, [123.6, 127.6], "roomservice", {"washBy": WASH_20})}
# The climb on deck 4 (the feather on its shelf: ITEMS `keep_feather`): a laundry cart, a shelf
# on the wall under the ceiling. Each: (m, atlas piece or "shelf", px up its top).
# (The laundry cart is its own generated picture: the linen room's, drawn in code, had stood in for
# it. The art rule looked back over, the user, 2026-11-17.)
# (The room-service cart before it taken out, and the two moved a metre forward: the user,
# 2026-11-17; then 0.8 m further apart, for a harder jump across, each by half: the user. From
# the floor to the laundry cart's towels is one jump.)
# (**Two pillows in the cart's place since 2026-11-29** (F8, the user's play: "Let's replace the cart with something
# low she can low-hop over ... But make it so that she still can normal-jump from it to the shelf"; "Make a low stack
# of two pillows instead"): the cart, 44 px, ended the lunch's way down the aft stairs. The pillows, 31 x 13, their body
# 25 x 10: with the lunch she hops onto them and off; from 13 of 17 spots on their top a jump lands on the shelf
# (lower is better: her jump off them is cut by the ceiling, and from a 14 px body only 9 of 17 reach it). 0.1 m aft of
# the cart's place. The shelf holds her only from above (`onto` in src/world/world.js): it had been reached from the
# floor aft of it.)
# (The shelf out since 2026-12-09, a picture in its place, `prop_pic_4` (the user: "let's replace the shelf on deck 4 with a nice
# picture. The pillows can stay there"): the feather it held went to Entourage's air hockey table.)
CLIMB = dict(deck=4, steps=[(145.0, "thing:pillow-pair")], shelf=66)
# The knitting lady on deck 5 (§4.2): on her own armchair in the corridor, a little forward of her
# cabin's door (the user, 2026-11-16), her basket beside her with the wool.
# (`chair`: its back's edge, against the deck's forward end wall, which runs to 23.33 m; the basket
# between her feet and her door.)
KNITTER = dict(deck=5, door=24.9, chair=23.35, who="knitter", basket=24.2)
# The little desk flags of the Baltic's ports at Shore excursions' desk, hers among them (§4.1).
DESK_FLAGS = dict(deck=5, m=140.25, on=34, flags=["se", "fi", "ee", "dk"])

ROUNDS = {"haz_steward_rounds": (8, [167.6, 171.6, 175.6], "steward_rounds")}      # (the user: the three middle doors)

# --- Region 8's own things (docs/population.md: deck 12 from Champs aft, the roof, the funnel;
# src/world/topdeck.js) ------------------------------------------------------------------------------
# The old lady's lounger across the sun deck's walk (`npc_oldlady`, src/world/oldlady.js): deck, its middle (m), and the invisible wall
# round it until the horn (the user, 2026-12-14: "We cannot jump over, dash through, or pass in any other way"): half its width and its
# height, px. What it shuts and the ways round it, checked: docs/part-11-round-3-log.md, "1b, the cocktail".
LADY = dict(deck=12, m=128.5, half=48, tall=400, rival=132.8, card=132.05, view=131.625)     # (`view`: the middle of the horn's shot of the sun deck, as it was with the rival at 134.75)
# Basketballs out of the sports court (`haz_balls`): id: (deck, the hoop (m), the way the ball
# bounces: 1 aft, how far (m), every s, offset s). It comes off the rim (the tell), bounces twice
# along the walk and rolls back: "Bonked".
# (Since 2026-11-19 each hoop has its player, who shoots at it and picks the ball up where it lies, at their feet: a
# round of 5 s, the two half a round apart, never in step (the user); 1.6 m, so the two stand apart.)
BALLS = {"haz_balls_a": (12, 146.9, 1, 1.6, 5.0, 0.0), "haz_balls_b": (12, 154.4, -1, 1.6, 5.0, 2.5)}
# The court's quirk (`sec_court`): a ball lying at the court's side (m); E: she shoots at the hoop (m).
COURT = dict(deck=12, ball=150.65, hoop=154.4)
# Teppanyaki's shrimp (`ShrimpToss`, src/world/topdeck.js; the user, 2026-12-18: "the shrimp catchers"): the right grill's chef tosses one each time she comes to her `flip`, by turns to the friend who catches and to the one who misses.
SHRIMP = dict(deck=12, m=190.4, chef="amb_teppan_chef_b", left="amb_teppan_3", right="amb_teppan_4")
# Teppanyaki's flares (`haz_flare`): id: (deck, the grill (m), half the flame's reach (m), every s,
# for s, offset s, the chef whose flourish is the tell). "Singed"; a tray is spilled.
# (The flame's reach 0.8 m, about the grill's own width: the user, 2026-11-18, "too big, make them less
# wide"; it was 1.25 m.)
FLARES = {"haz_flare_a": (12, 185.4, 0.8, 6.0, 1.0, 0.0, "amb_teppan_chef_a", {"up": 28, "plate": 28, "guests": {"amb_teppan_1": "cheer", "amb_teppan_2": "lean"}}),
          "haz_flare_b": (12, 190.4, 0.8, 6.0, 1.0, 3.0, "amb_teppan_chef_b", {"up": 28, "plate": 28}),
          # Part 11's third round (21): pasta flamed at the table in La Cucina (deck 5), in the waiter's pan over his
          # cheese trolley, by the lady's window table. `up`: the plate the flame stands on, px over the floor (his pan; a
          # grill's is 31); `tall`: the flame's height against a grill's. A pan's flame, not a grill's: 1 m wide, 0.6 as tall
          # (at a grill's size it hid him and his trolley and read as a fire).
          # (Every 4 s: the user, 2026-11-29, "Decrease the delay between the pasta flames"; it was 6, the grills'.)
          "haz_flare_5": (5, 157.6, 0.5, 4.0, 1.0, 1.5, "amb_cucina_waiter", {"up": 40, "tall": 0.6})}
# The aft terrace (`gust_terrace`, `gull_terrace`): gusts over it and the sun cover's upper end, the
# jump over its rail (every s, for s, the tell, px/s aft in the air), the span they blow over (m:
# no further aft than the towels can be seen from), towels on its deck chairs (the tell), a gull on
# the end rail.
TERRACE = dict(deck=12, gust=dict(every=7.0, blow=1.5, tell=0.7, drift=60), span=(214.5, 225),
               # (The gull on the planter palm's aft frond, its feet on the frond's top: at 220.0 m, 40 px up, it stood on
               # nothing, past the glass screen's end closed and over the end post open; the user, 2026-11-27.)
               towels=[(215.85, 24), (217.65, 24)], gull=(219.15, 59))
# The sun deck (`gust_sundeck`; plan-the-rest §7f, 7): gusts as the aft terrace's over its open part, from the stair core to
# the court (m), so that the hop over the old lady's sunbed is timed and the cake (after the horn) wobbles in them unless
# she stands still (`BALANCE.gust` in src/world/carry.js); towels over the two loungers' backrests the tell (m, px up: the
# backrest's top, 33 px forward of the lounger's middle). The palm is left still (turned, its pot would tip with it).
SUNDECK = dict(deck=12, gust=dict(every=7.0, blow=1.5, tell=0.7, drift=60), span=(110.5, 144.0),
               towels=[(111.02 - 33 / 48, 32), (112.9 - 33 / 48, 32)],
               # (Muted, and drawn just over the loungers, under the deck's door: the user, 2026-11-26.)
               colours=[0xa9c4d6, 0xdccba6])
# The funnel (`gust_funnel`, `gull_funnel`, `horn_cord`, `sec_telescope`): gusts on the roof and the
# stairway (climbing in one she slips back down the flight), two gulls circling (one comes down at
# her every `swoop` s, in a lull); on the top (m): the horn's post and cord, the engineer's toolbox
# with his lunch box, the telescope (aimed aft and down: it looks at the Great Outdoors' soft-serve machine, deck 11,
# `LIDO["machine"]`, where her husband overfills a bowl; the user, 2026-12-05).
FUNNEL_TOP = dict(gust=dict(every=5.0, blow=1.2, tell=0.7, drift=60), gulls=2, swoop=10.0,
                  horn=185.0, toolbox=189.2, telescope=192.3)
# Flocks of gulls on the bow until the horn sends them off (`gull_bow_a`, `gull_bow_b`): id: (deck,
# from m, to m, how many, px up: the kids' pool's rims, the Spinnaker balcony's windscreen). (Since 2026-11-27 each
# gull's own place is `FLOCK_BIRDS`; the stretch and the count here are the world builder's no more, only the deck and
# the height the flock answers at.)
FLOCKS = {"gull_bow_a": (12, 57.75, 63.3, 6, 0), "gull_bow_b": (12, 33.0, 42.5, 6, 96)}
# Each flock's gulls (the hull's top review's 10, the user, 2026-11-27: "they look copied"; the poses generated, the
# layout approved in the running game): id: [(m, px up from the deck's floor, pose, facing aft, afloat)]. The pose is
# `gull-<pose>` among the things; most face forward (left) unflipped. The windscreen's six at uneven gaps along its
# rail; the kids' pool's clear of the kid, his bucket and the slide (its rims are some 18 px free each side): one on
# the forward rim, two on the splash mushroom's cap, two afloat (the one on the slide's top gone: the user, 2026-12-05).
FLOCK_BIRDS = {
    "gull_bow_b": [(33.1667, 96, "look", 0, 0), (33.7083, 96, "perched", 1, 0), (34.1875, 96, "preen", 0, 0),
                   (37.9167, 96, "doze", 1, 0), (40.8542, 96, "perched", 0, 0), (42.25, 96, "sit", 1, 0)],
    "gull_bow_a": [(57.625, 0, "look", 0, 0), (64.5208, 60, "doze", 1, 0),
                   (64.9375, 60, "preen", 0, 0), (59.6875, -4, "sit", 1, 1), (61.25, -4, "sit", 0, 1)],
}
# How each flies up out of her way and sits down again (the user, 2026-12-14), by flock: where she must be (m to m: the open
# deck and the lounge's doorway; at the shut door she stands at 56.9, behind the wall) and each gull's flight, px aside (+ aft) and px up: the rim's over her head and clear of
# the wall, the mushroom's two apart, the two afloat straight up.
FLOCK_LIFT = {"gull_bow_a": ((57.0, 67), [(14, 72), (-10, 34), (10, 34), (0, 34), (0, 34)])}

# --- Region 9's own things (docs/population.md: deck 12 forward, the spa, the officers' corridors,
# the bridge, the kids' clubs; src/world/bow.js) -----------------------------------------------------
# The wedding (`scn_wedding`): the planner's place, the chapel's door the party files into, the
# lobby's middle the camera goes to.
# The Spinnaker's piano (`sec_piano`: where she stands at its keys); the kids' pool's slide
# (`sec_slide`); the captain's door (`sec_captain`: deck, m of a cabin door); the odd book on the
# Library's bookcase (`scn_nook`: deck, m, px up).
# The sauna's steam (`haz_steam`; the user, 2026-11-22: no longer out of its aft door): up from the stove's coals (`stove`,
# m) inside the sauna (its walls at `walls`), every `every` s for `on` s after a tell of `tell` s, a column `half` m either
# side of the stove's middle, spreading under the ceiling; a timing obstacle to pass, as the sprinkler.
# The ball pit (`haz_ballpit`: from, to).
# The bridge's beat (`bb_6`, remade 2026-11-25: src/world/bridge.js): the console, the alarm station hard against its
# aft end, the helm (m; the map builder places the console and the helm by the same numbers); the bridge's ends.
BOW = dict(
    wedding=dict(deck=12, planner=83.25, chapel=68.6, look=76.6),
    piano=(12, 53.02), slide=dict(deck=12), captain=(9, 30), nook=dict(deck=6, m=189.4, up=44),
    steam=dict(deck=11, stove=51.7, walls=(47.9, 52.9), half=0.3, every=4.6, on=1.6, tell=0.8),
    pit=dict(deck=7, a=49.3, b=53.7, tangerines=["tan_7_ballpit", "tan_7_ballpit2"]),
    # Splash Academy's kids (plan-the-rest §7f; the user, 2026-11-27: "1 and 2", tag "between the entrance from the
    # corridor and the fort"): the pillow siege's knight between the play kitchen and the kids' table, its king by the
    # teddy, each facing the castle (`haz_siege`, m; 2.5 and 3.7 m from its towers, so that the lob clears them and their
    # flags all the way: by the beanbags, 1.2 m from it, it came down through the aft tower); tag over 41.3 to 44.6 m
    # (`haz_tag`; its forward end 2 m aft, the user, 2026-11-27: "nearly impossible to clear"). Gone to bed with the catch.
    siege=dict(deck=7, knight=27.7, king=38.4),
    tag=dict(deck=7, a=41.3, b=44.6),
    bridge=dict(deck=10, console=30.216667, station=31.445833, helm=32.3, a=28.4, b=40.0),
)

# --- Region 10: the sunset, the glide, the catch, the way home (docs/population.md §6.11;
# src/world/finale.js) ---------------------------------------------------------------------------
# The balcony forward of the spa (`scn_sunset`): its ends, and where she is put back after a miss.
# Deck 8's forward terrace, under it: where a fright on the mooring deck sends her before the alarm.
# The air between the balcony's rail and the tip: `gust_finale` (every `every` s it blows aft for
# `blow` s, after a tell), the windsocks that show it (deck, m), and the two gulls that cross her
# path: each flies level `drop` px under the balcony's floor, to and fro between two metres, `v`
# m/s. The mooring deck (`scn_catch`): how far she and Bumbot can go on it, where he sits looking
# out. The way home (`scn_home`): in cabin 8206 (px from its left edge) where she steps onto the
# bed, where she sits, where he curls up.
FINALE = dict(
    balcony=dict(deck=11, a=24.5, b=29.5, back=27.6),
    terrace=dict(deck=8, m=23.2),
    # (`drift`: as on the balconies, she is carried about twice this many px a second: here, back
    # by two metres a gust if she does not steer, and still forward, slowly, if she does.)
    gust=dict(every=4.0, tell=0.7, blow=1.1, drift=48),
    socks=[(11, 24.475), (7, 1.05)],     # (the balcony's 30 px forward of 25.1 m: the user, 2026-11-27)
    gulls=[dict(drop=190, a=9.0, b=23.2, v=2.3), dict(drop=395, a=2.5, b=19.5, v=2.0)],
    # (`rail`: the inner face of the tip's forward rail, where she stops walking. With Bumbot in her arms it is a wall to the
    # sky there, so that she cannot hop over it into the sea; only then: the user, 2026-12-03.)
    mooring=dict(deck=7, a=1.4, b=20.4, cat=4.0, wall=21.4, rail=1.0),
    # (`sit` 12 px aft of where it was, the user, 2026-12-05: her new sit's leg swings over the bed's side, and at 206 it came
    # down over Bumbot's hindquarters.)
    home=dict(step=128, sit=218, cat=178, husband=160,
              # (With Bumbot in her arms she cannot go down the forward stairs from deck 7: off the way home, nothing placed there;
              # the user, 2026-12-03: "She just cannot get down the stairs (only when holding Bumbot in her hands)".)
              down_shut="stairs-forward-6-7",
              # (Nor up the forward stairs from deck 8, the gala portraits on them: block 4. And walls in the lobbies, aft of
              # the stairs, while she holds him: (deck, m of the wall's forward face, the sign that lights when she meets it):
              # deck 7's at the wedding guests (block 1), deck 8's at the auction's rope (block 3), 8 px short of its card: at its
              # edge her picture stood in the rope, its card over her legs.)
              up_shut="stairs-forward-8-9", walls=[(7, 79.45, ""), (8, 78.45, "eve_sign_8")]),
)
PEOPLE.update({
    # Her husband, waiting in the cabin on the evening of the catch: on the sofa under the window, behind the bed, facing
    # us (the user, 2026-11-22: "place me on the sofa that's under the window, facing the screen"; "I already have my
    # facing the screen sprite, use that one. My lower body isn't visible anyway"): his front view (`front`), the bed
    # drawn again over him (`@cabin-8206-bed`, the room's own pixels: its 240 x 144 canvas's middle 40 px left of him,
    # its bottom the slab's, 16 px under the floor).
    "npc_husband_home": dict(at=("cabin", FINALE["home"]["husband"]), who="husband", face=1, pose="front",
                             carry=[("@cabin-8206-bed", -40, -16, True)], after="flag:catch"),
    # The way home's blocks (the user, 2026-12-03: the route to cabin 8206 the only one, from the catch until she is
    # home). 1, deck 7's forward lobby aft of the stairs: the four wedding guests from the Chapel, waiting for the lift on
    # their way to the reception (in the chapel again after). 4, deck 8's stairs up: the photographer at the flight's
    # foot and the lady he photographs on its steps, gala-night portraits. (Half their place's wash, deck 8's 35% too strong
    # on them: the user's choice of four strengths, "50% of it". The wedding guests stop her: in full colour, and in front
    # of the lift's frame, `ahead`.)
    "eve_wed_a": dict(at=(7, 79.8), who="wed_guest_a", face=1, layer="ahead", in_way=True, idle="sip", after="flag:catch", until="flag:home"),
    "eve_wed_b": dict(at=(7, 80.5), who="wed_guest_b", face=-1, layer="ahead", in_way=True, after="flag:catch", until="flag:home"),
    "eve_wed_c": dict(at=(7, 81.1), who="wed_guest_c", face=1, layer="ahead", in_way=True, after="flag:catch", until="flag:home"),
    "eve_wed_d": dict(at=(7, 81.65), who="wed_guest_d", face=-1, layer="ahead", in_way=True, after="flag:catch", until="flag:home"),
    "eve_photo": dict(at=(8, 77.7), who="photographer", face=-1, wash_by=0.5, after="flag:catch", until="flag:home"),
    # (The lady three steps lower, on the flight's second step, the user, 2026-12-12: "put her a few stairs down here";
    # she stood on its fifth, at 76.3 m, 38 px up. Each step is 8 px up and about 10 along; 2 px into its tread as she was.)
    "eve_posed": dict(at=(8, 75.6458), who="lady", face=1, dy=14, wash_by=0.5, after="flag:catch", until="flag:home"),
    # (The way home had four of those she helped outside her cabin, clapping her in, each away from their own place that
    # evening: taken out, the user, 2026-12-03: "let's remove all of the greeting people from there. They return to their
    # normal placements".)
})
# The promenade's wall lights (the user, 2026-11-20: "a few along the promenade, with our gull sitting on
# top of one of them"): round and oval in turn, their middles 80 px up, clear of the doors, the portholes,
# the window wall, the columns and the plating's butts (149.6, not 149: on a butt, the user). (173.5 and 206.5 moved
# forward off the davits' legs, the user, 2026-12-17: "They have to make sense".)
PROPS.update({f"prop_lamp_prom_{i + 1}": ("prom", m, "thing:lamp-round" if k == "r" else "thing:lamp-oval", 69 if k == "r" else 72, {})
              for i, (m, k) in enumerate([(118, "o"), (134.5, "o"), (140.6, "r"), (149.6, "o"), (165, "r"), (173.135, "o"),
                                          (181.5, "r"), (190, "o"), (198.5, "r"), (204.54, "o")])})
PROPS.update({
    # The kids' club's fort, taken down for the night.
    # (Since 2026-11-27 the pillow castle taken down where it stood, its middle: try 1 of three with try 2's tube openings
    # set in, `assets/source/things/tries/pillow-pile-2/`; washed 20% into the background, the user.)
    "prop_pillow_pile": (7, 32.6, "thing:pillow-castle-down", -1, dict(back=True, after="flag:catch")),   # (1 px lower: the user)
})
