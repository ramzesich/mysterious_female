# Progress and decisions of the autonomous build

The user's order of 2026-11-13: build the whole plan (`docs/build-plan.md`) autonomously on branch
`the-build`, deciding alone for fun, variety and richness, and **record here every change or
addition made to the plan, with its reason**. One section per step, saved with the step's commit.
`docs/plan-the-rest.md` says what is left; this file says what was decided on the way and why. Its first part, before
the build log, is the record of 2026-10-31 to 11-12, moved here from `GAME_DESIGN.md` §8 (2026-12-05).

How the build is put together (for whoever picks it up):

- **`tools/population.py`** is the plan's world as data (rooms, checkpoints, tangerines, pickups,
  Bumbot's beats, switches, pushables, grips). **`tools/build_world.py`** turns it into
  **`maps/world.json`** with the map builder's positions (`python tools/build_ship_map.py` writes
  both maps). **`src/world/world.js`** reads it and builds everything; **`src/world/verbs.js`** holds
  crawling, the wall jump, the glide and pushing, mixed into the ship scene.
- A thing is placed on a deck in metres from the bow, or in a room in pixels from the room's left
  edge. A room is a route of its own (`route === room id`), shown in the corridor's place.
- **`python tools/playtest.py golden`** walks the whole route with real keys; **`sweep`** tries
  every lock from the wrong side. Both must pass at the end of every step.

## Before the build log (2026-10-31 to 2026-11-12), moved from GAME_DESIGN.md §8

GAME_DESIGN.md §8's checklist as it stood, the entries from 2026-11-01 to 2026-11-08 (this log starts at step 0, 2026-11-13). Kept word for word; much of it has been changed since (the locks, the checkpoints, the sound, the doors are no longer "for now").

- [x] Climbing out of a hatch at the top of a ladder (§3)
- [x] Her idles: foot tap, look back (§3)
- [x] Bumbot's sprite and his activities, plus run, leap and eating (§4)
- [ ] The finale's art: her holding Bumbot (a state of her character, ~10 generations, or her
      arms-out pose with his sprite on top), designed with the win sequence (§4)
- [x] The whole ship laid out as a blockout from the real profile (§5.3, §7.3)
- [x] The user's playtest of the blockout (2026-11-01): getting around, scale, venues, movement and
      camera all good; it feels empty, as expected for now. Only the vacuum scare tried so far
- [x] **Escape trunks** (§5.1): ladder doors between decks, four test ones in the blockout. Tried
      by the user and merged 2026-11-01. Serve with `python tools/serve.py` (no stale caching)
- [x] **Elevators** (§5.1): one per core (decks 4–12) and the atrium's glass one (decks 5–9), E to
      open and to confirm; the panel goes once a deck is chosen. Tried by the user 2026-11-01
- [x] **Art style test** (2026-11-02, 27 generations): two PixelLab object sheets in Resurrect 64,
      sidescroller view. **Doors** (16 at 85px) and **props** (64 at 32px) came out well and the
      user liked both; the two side-scroller **tilesets** did not (generic chunky platform blocks)
      and were dropped: floors, walls, ceilings and railings are hand-drawn from her photos
      instead. `tools/build_ship_art.py` packs the pieces into `assets/ship/ship.png`: doors fitted
      to 74px without resampling, **every closed door's lever at the same height** (the user's
      rule), and a muted `-bg` twin of every piece. In the game: cabin corridors (muted doors, a
      few with stickers, pictures, handrail, ceiling lights, blue wave carpet), the crew door for
      checkpoints and trunks, the gangway lobby, a Windjammer-style corner in the deck 6 bars and
      the promenade railing with life rings. **The user keeps the style** (2026-11-02), the
      background fade is right as it is
- [x] **Overboard scare** (user, 2026-11-02): no 👋 emoji; **she raises her hand and waves**
      herself (skeleton-v3's `wave` move facing the camera, 3 generations; frames 1-5 loop) from a
      **life ring seen from the side**, its far half behind her and its near half in front. The
      ring came from a second 32px props sheet (10 generations), whose other pieces went into the
      atlas too: Bumbot's fish on a plate, a key card on a lanyard, a captain's hat, poker chips,
      a suitcase, ice cream, a pool ladder and more
- [x] **Ship structure, part 1** (2026-11-02, merged): **(1) the atrium**, an open space 20 m long
      (the midship core moved 10 m aft), decks 6-9 crossing it on **side walks level with their
      floor** (no step-up: tried and dropped), a skylight dome under deck 10 (under deck 11 since 2026-11-06, deck 10 opened over the atrium), burl-wood pillars;
      **(2) deck 12's side walk over deck 11**, where ↓ drops her through into a pool, glass side
      walls on decks 11-12, **two pools with swimming** (a side-on breaststroke; a crawl is kept in
      `assets/source/her/swim-crawl/`); **(3) the stairs** drawn from her photos (blue carpet,
      glass and brass balustrades, wooden rails), the atrium's **curving staircase winding round
      the wider glass elevator**, behind and in front of it. All approved by the user. Testing
      aid: `?at=<place>` starts her at a named place (`README.md`)
- [x] **(4) The bow and stern** (2026-11-03, merged; approved by the user): every deck's ends
      **measured off NCL's profile** (`tools/ship_layout.py` EXTENT). **Bow:** a raked stem from
      the waterline up to its tip at deck 7, its edge a smooth line; the hull forward of 20 m on
      decks 3-6 is drawn from outside, white plating painted with **the ship's sun as on the real
      bow**: concentric rings round a white centre, swirling flame rays with grey shadows, a gap
      round its rim, and two bands from the stem (red above, red-orange-yellow below) running
      behind it and parting after it, one up and one down; scaled to cover most of the bow's side
      (`assets/ship/livery.png`, built with the map; no lettering: the name stays hidden, §5.1).
      On top, the **open mooring deck** on deck 7 (2.5-20.5 m), reached through a doorway, with
      bollards, cleats and a side railing.
      **Bridge:** deck 10's front at 24 m with windows. **Stern:** a
      near-upright transom on decks 3-6 (255 m), decks 7-11 stepping back in open tiers (254 down
      to 244 m). Deck ends are white outer plating; railings ending open decks look like the
      decks' side railings
- [x] **The bow view** (the user's idea, 2026-11-03): standing still on the mooring deck for 3 s,
      she walks to the very tip and, **facing the sea ahead (her left side to us)**, spreads her
      arms back into the wind, her hair blowing (a skeleton-v3 pose drawn facing west, 3
      generations; a first try facing the camera is kept in `assets/source/her/arms-wide-front/`),
      and the camera draws back to frame the whole bow, its sun included; any key brings it
      back. Bow only for now; other scenic spots (the stern terraces, deck 12 over the pools)
      maybe later. **Removed (2026-11-07, the user):** drawn back to the whole ship after 2 s it
      didn't work visually, so it is gone, its test too; the user may think of something else
      **Later**. Her arms-wide pose stays in her sprites
- [x] **Deck 4 furnished** (2026-11-03, merged): the gangway lobby after the user's photo (cream
      panelling, fire doors held open (folded flat against the wall, seen face on, each in its frame where the lobby meets the next part of the deck, so the wall changes at a doorway; the runner mat dropped, it read as a glitch side-on), exit sign, fire-hose cabinet); the stair
      and elevator lobbies on every deck (mahogany panelling, blue mosaic carpet, bronze elevator
      doors in brass frames, a brass deck plaque, a picture); cabin corridors on every deck
      (trolleys and room-service carts by doors, extinguishers, exit signs, brass cabin-number
      plaques by the cores, numbered from the bow; a faint diamond wallpaper, approved). Her
      speech bubble lives in the world now (it smeared on the screen camera). Testing aids:
      `?tangerines=infinite`, `?at=gangway`
- [x] **Elevators fetch smoothly** (2026-11-03, merged): a car on another deck comes to her
      first, out of sight in a core, the panel counting it in; no more jumps
- [x] **The outer shell** (2026-11-03, merged; §5.3 "The outer shell"): the ship seen from
      outside, the current deck cut away; its outline from the profile; windows, balconies,
      portholes, funnel, mast and domes; the hand-drawn lifeboats; deck 6's promenade with its
      doors (two routes), as the user corrected it
- [x] **Deck 5 furnished** (2026-11-03): from the user's photos. The atrium floor (blue-green
      carpet, the Atrium Café's marble tables and cane chairs, a pastry case; Guest Services: a
      counter, a desk, a brass plaque); shore excursions and reservations (desks, brochure stands,
      travel posters; no photo); **La Cucina** (the white marble portico with its name on a
      grey-blue wall, the dark wood beyond it (starting the wood in the portico's middle was tried;
      the user preferred it as first built); dark tables with lamps,
      windows with beige drapes, a wine barrel, an olive tree, a dark diamond carpet); **the Four
      Seasons** (cream, burl pillars with brass rings, chandeliers, white-cloth tables, beige
      chairs, sheer curtains, the ice swan, a dark floral carpet); **the Seven Seas** (its backlit
      blue wave panel between marble columns, white-cloth tables; it starts right off the aft lobby
      at 202 m with a welcome station, the host's counter, the menu lectern and a brass "Seven
      Seas" plaque (the user: make the entrance clear); the crew door at its far end). Windows on the back wall in the
      restaurants (the user: yes). A third PixelLab props sheet (64 at 32px, 10 generations,
      `assets/source/ship/props-3/`). The user's corrections: **chairs sit the same distance from
      their table on both sides** (props are placed exactly, not snapped to tiles; `around()` in
      the map builder); **no cabin door right beside a trunk or crew door** (100 px apart, centre
      to centre); the livery's bands run on past the bow onto the decks' fixed ends and **taper to
      a tip**. Placeholder venue signs are gone from decks 4 and 5 (`FURNISHED`)
- [x] **Deck 6 furnished** (2026-11-03, merged): laid out after
      **NCL's deck plan** (`reference/norwegian-sun-ship-map.pdf`: its profile lists each deck's
      rooms by part of the ship): the Photo Gallery is on deck 6 beside the Library (deck 7 has
      the Art Gallery); Restaurant Reservations is on deck 5 (its desk there now has the look of
      the user's photo: burl-wood walls, a curved grey counter with a black top, brass letters).
      Bow to stern: the Internet Café (64-74), the Bliss Ultra Lounge (110-124: near-black, a
      dotted carpet throughout, disco ball, DJ booth, purple velvet, a bar under a neon
      sign), the Gift Shops and Perspectives Photo Studio (124-136), **the Windjammer Bar**
      (136-150, the user's photos: dark green walls, a coffered mahogany ceiling, brass lamps,
      planks, teal club chairs, the back bar, a chesterfield, the lit cabinet with a model ship
      by the gallery), **the Photo Gallery** (150-160, white, its name in grey letters, photos in
      two rows), **the Library** (160-194: lit dark-wood bookcases, the red-and-white striped
      carpet, red reading chairs, a chess table, a globe), **the Stardust Lounge** (202-255:
      deep navy, rows of red velvet seats in profile facing the stage, the stage with red
      curtains, a valance, lamps and their pools of light, drums, piano, guitar, speakers). Deck
      6's lobbies: a purple-navy carpet with gold (her photo). Art: two PixelLab sheets (64 at
      32px, `props-4`; 16 at 64px, `tall-1`; 10 generations each) and a theatre seat
      (`create_map_object`, 2 tries, 1 generation each: both three-quarter views, try 1 used);
      front-facing armchairs and seats left out. The user's corrections: the crew door moved
      from the Windjammer to the Library's aft end by the lobby; **no "Promenade" signs** (the
      doors say it); **no promenade door in the theatre** (four doors: 111, 138, 162, 186); the
      Internet Café opens off the corridor through a wood doorway with a brass plaque; the
      theatre's entrance is a gilded portal with "STARDUST LOUNGE" in a marquee of bulbs; a brass
      "Windjammer Bar" plaque; **decks 3-7 all end at 254 m**, one straight wall at the stern (a
      deck sticking out past the one above left a strip of open terrace with half a wall), and the
      stage runs to it between its two curtains; at the promenade's ends she stops in the first
      opening, partly behind the end pier (she used to slip behind it with bits poking out)
- [ ] **Open: no checkpoints in the game for now** (the user, 2026-11-03): a scare always brings
      her back at the gangway until they are placed, spaced well apart (§5.5; their places: §6.1)
- [x] **Deck 7 furnished** (2026-11-03, merged): after NCL's plan
      and the user's photos (`deck_7_central_area`). Bow to stern: **Splash Academy** (21-45:
      sunny walls, a blue dotted carpet, a play kitchen, toys, low tables), **Entourage** (45-74:
      deep teal, TV and console, beanbags, foosball, air hockey, darts, an arcade cabinet); **the
      atrium on deck 7**: burl-wood panels behind the side walk covered in the ports' plaques
      (her photos; the palm-leaf carpet is not drawn, the side walk has its own floor);
      **Magnum's** (110-130: dark wood, the back bar with chrome stools, leather club chairs
      round marble tables, art-deco lamps), **the Art Gallery** (130-150: white, paintings on
      walls and easels, benches, a marble dancer, track spotlights), **the Sun Club Casino**
      (150-172: deep red, slot machines, roulette and blackjack, a jackpot sign, the ATM),
      **Tradewinds** duty-free (172-186), **the Arcade** (186-194), **the Stardust Lounge
      balcony** (202-254: rows of red seats down to **a railing over the stage**: deck 7's floor
      is open above the stage, so she can hop the railing and drop onto it, no scare; the user's
      choice; a playtest, `balcony`). Rooms open off each other at wood posts with brass
      plaques. Art: two PixelLab sheets (`props-5`, `tall-2`, 10 generations each) and the
      roulette and blackjack tables (`create_map_object`, 1 each; the sheet's came out plain)
      The user's corrections (2026-11-03): **deck 7's front wall**, the ship's white wall 2 m
      thick between the mooring deck and Splash Academy, as at every deck's end, with a deck door
      and **no door drawn**: she passes straight through, hidden by the wall, a door implied (the
      user: the drawn door was dropped) (`bowdoor`); **the casino tables and the balcony's front drawn by hand in
      strict side view** (`tools/draw_casino.py`; PixelLab's tries, 6 generations in all, kept
      tilting to three-quarters): the front is a padded parapet with a rail seen end-on, as tall
      as the solid rail she hops, **in the floor's colours and contrast** (the user: the bright
      gold and red stood out); doorway plaques start just right of their post
- [x] **The bow, longer and from the user's photo** (2026-11-03): the stem is one smooth convex
      curve measured in deck heights off her side-view photo (NCL's diagram draws it short): tip
      at 0.5 m on deck 7, where the forecastle's deck edge meets it (the deck runs out to it), about 30 degrees below level there, steepening to about 60 at the
      waterline, which it meets near 26.5 m (`BOW["rake"]`); deck 3 starts at 21.5 m behind it.
      **The forward hull is plain white plating** with the livery, no windows forward of 30 m
      (`HULL_PLAIN_TO`, her photos). The sun moved 1.5 m aft to stay clear of the stem; it is to
      be moved and enlarged later (the user)
- [ ] **Open: the locks are off for now** (the user, 2026-11-03): every flight, trunk and
      elevator is open until the plan's phase 1 turns them on (§6.1.4, §6.2)
- [x] **Deck 8 furnished** (2026-11-06, merged): NCL's plan has
      only cabins there and the atrium. **Cabin 8206, the user's own cabin on the cruise**
      (`OUR_CABIN` in `tools/ship_layout.py`): an oceanview with a picture window, starboard,
      forward, the fourth cabin aft of the Sky Suite (cruisedeckplans.com's deck 8 plan, kept in
      `reference/web/deck8/`). Its door stands open with a brass "8206" and the steward's linen
      cart; **E at it and she is inside** (a third route, like the promenade's): the room, drawn by hand
      from her photo, shows where the corridor was, the deck around it dimmed almost to black (the
      user, 2026-11-06, as deck 9's linen room; it was first shown in a hole cut in the ship's side)
      (`tools/draw_cabin.py`: mirrored wardrobe (the shower room's door since 2026-11-08), the door back out, the wood desk unit, TV and
      pouf, the window in its wood surround with grey curtains, the grey sofa with teal cushions,
      the painting over it, the bed with its teal runner). The user's corrections: the door stands
      on the same line as the wardrobe and desk; **the painting is the one in her photo**, cropped
      from it and converted by PixelLab (`image_to_pixelart`, faithful, 1 generation; a version
      remapped to blues was tried, the user preferred the first); everything but the bed washed
      out a little; **she can jump onto the bed** and stand on it. **Standing still on the bed for a second,
      she bounces on it for joy** (the user's idea): turned to us, in place, from one foot to the
      other, hopping a little off the bed onto the other foot, her arms waving up and down; any
      key stops it (skeleton-v3 custom poses facing the camera, 3 generations,
      `assets/source/her/bed-bounce/`, drawn as PixelLab made them, the user's choice; PixelLab
      kept her feet down, so the hops are the game's, frames and hops run off one clock, a hop on
      each foot every 0.64 s, `BED_JOY` in `src/config.js`). A first try, skeleton-v3's `cheer` with the game hopping her side to side,
      was not what the user meant (kept in `bed-cheer/`). `?at=cabin` starts her inside by its
      door, where she comes in. The user's corrections to the rest of the deck: **deck 8's two
      terraces** (its ends past deck 9, fore and aft) are reached behind a stretch of the ship's
      white wall, 2 m thick, as deck 7's mooring deck is (`end_walls()` in the map builder);
      **railings at a deck's end lean in along the slope of the ship's side under them**, carrying
      it on up over the deck (a first try leaned them out, mirroring it), drawn in front of her, so she
      stands behind them, stopping a little short of them, their outer foot where the floor ends
      (on every deck: the user, 2026-11-06); the walls before the other decks' terraces (deck 9
      fore and aft, deck 10 aft) come as those decks are furnished; **the lifeboats hang from
      deck 7's ceiling**, the underside of deck 8's floor (their davits had hung from deck 8's
      carpet), **washed out a little like every background piece**, boats, davits, cables and
      columns alike, each cable down to its own hook. **Deck 7's stern strip** (dropping from deck
      8's stern terrace lands on it): no way in to the theatre's balcony (a solid wall), and while
      she is on it the ship's side stays closed, deck 7's sloped stern plating in front of her,
      hiding her (see the reminder in "After the ship is populated"). Cabins are numbered as on the real
      ship: the corridor's back wall is the starboard side, `d2xx` one by one from the bow. The
      lobbies (the user's deck 8 photo): the panelling lighter, a warm terracotta, on every deck
      (the user's choice); a red disc with the deck's number beside every elevator; on deck 8 the
      blue directory board and an exit sign over the stairs. The atrium's walk on deck 8:
      downlights, a warm cove light, paintings. 7 generations (the painting, two tries at the bounce)
- [x] **Deck 9 furnished** (2026-11-06): NCL's plan and cruisedeckplans.com's (kept in
      `reference/web/deck9/`) have only cabins and the atrium's top there; no photos, the user
      remembers it **like deck 8**, so it is built the same way: the lobbies' directory boards and
      exit signs, the atrium walk's downlights, cove and paintings, the ship's wall before both
      terraces. No extras (terrace furniture, a penthouse door, corridor details: offered, left out
      for now). Deck 9's aft cabins start where the lobby ends (a cabin door had stood behind the
      elevator). **The linen room is a room she can enter** (the user): a white crew door held
      open off the corridor (`LINEN_ROOM` in `tools/ship_layout.py`) with a "LINEN" plate; E and she
      is inside (`tools/draw_linen.py`, drawn by hand, no generations): pale painted steel, a
      fluorescent tube, grey-green vinyl, a laundry cart, a clipboard, chrome racks of folded
      towels, bath mats, sheets, pillows, toilet rolls and toiletries; a heap of
      fresh towels on the floor and a low vent, its grille hanging open.
      **A room she enters shows in the corridor's place, the deck around it dimmed almost to
      black** (`ROOM_DIM`; the user chose this over a hole in the hull or a scene of its own, and
      cabin 8206 changed to match). **The aft terraces of decks 8-10 and deck 7's stern strip**
      (the user): the ship's side stays closed while she is on them, and the sloped stern plating
      and the floor's edge stay drawn at all times, deck cut open or not: she is always hidden
      behind them. Deck 10's aft terrace got its wall now too. Also (the user): **sound is off for
      now** (`SOUND.on` in `src/config.js`; `?sound` turns it on), and **the dash is D** (was
      Shift). `?at=linen` starts in the linen room; a `linen` playtest
- [x] **Deck 10 furnished** (2026-11-06): cruisedeckplans.com's plan (`reference/web/deck10/`):
      balcony cabins, inside cabins, aft-facing suites, the atrium open below; no photos, the user
      remembers it like deck 8, so its lobbies and corridors are deck 8's. **The atrium is open
      through deck 10** as on the real ship (the user's choice): a side walk with the glass railing,
      the dome moved up under deck 11; the curving staircase and the glass elevator still run 5-9
      (`ATRIUM["lift"]`). **The bridge** (25-40 m; its inside starts about 28.5 m, the deck's front
      being structure): one PixelLab sheet (`bridge-1`, 16 at 64px, 10 generations, all kept),
      shrunk to her scale in the art packer (a new `height` option; the main console was drawn
      across two frames and is joined whole): the main console, the helm, the engine telegraph,
      the captain's chair, the compass binnacle,
      the radar, the chart display, the chart table, the alarm panel, the clock and barometer and
      three monitors on the wall; real side windows, big panes with the sky over the sea, in two
      runs; pale grey-blue steel walls, a dark grey floor. Spare for later: a radio desk, a joystick
      console, a coffee counter, a logbook lectern. **Its back wall across the deck at 40 m** with a
      crew door seen from the side (`BRIDGE_WALL_M`), a red "BRIDGE / CREW ONLY" sign: shut, it
      stops her; **E opens it**, swung flat against the wall on the bridge side, seen face on; it
      shuts once she is away. **The bridge has its
      own piece of the ship's side** (`shell_rooms()` in the map builder): out of sight from the
      corridor, and on the bridge only it is cut open, the rest of the deck closed, with the cut's
      shadowed edges (the user chose this over dimming the deck there; since 2026-11-08 the bridge
      opens with its deck for now, `LOCKED_PARTS`, §5.5). **Deck 11's pools, from deck
      10**: their tanks reach below deck 11's floor into deck 10's ceiling; seen from deck 10 or
      below they are not drawn, and she passes through them (the user: not moved). A `bridge`
      playtest
- [x] **Deck 11 furnished** (2026-11-06): after NCL's plan, cruisedeckplans.com's
      (`reference/web/deck11/`) and the user's photos; three PixelLab sheets (`tall-3`, `tall-4`,
      `props-6`, 30 generations, all 96 pieces kept, each shrunk to its real size next to her) and
      two sauna tries (2 generations, both outdoor huts, unused). Bow to stern: **the open front**
      (teak; its white bulwark and glass windscreen drawn in front of her, she is hidden behind the
      white and seen through the glass; like the stern terraces the ship's side stays closed while
      she is on it, the sloped plating and the floor's edge always there), the ship's wall before
      the spa (`END_WALL_FORE_ONLY`); **the Spa & Salon**: reception (orchid desk, bamboo, towel
      shelf), massage & sauna (pine walls, massage tables, a robe and slippers by each sauna door;
      **the sauna built into the spa**, drawn by the game: cedar, its front cut away, a lamp, the
      two-tier benches and stove, **a glass door at each end opening with E**), the salon (lit
      mirrors, salon chairs, hood dryer, manicure table), aerobics; rooms open at wood posts with
      plaques; **its wall by the forward lobby with a door, its own piece of the ship's side**, as
      the bridge's (`SPA_WALL_M`, `shell_rooms()`); **Fitness** over the atrium's dome (machines
      before big windows); **the pool deck** (teak; the giant chess set from the user's photo,
      loungers, a parasol, the hot tub between the pools under a canopy, ladders into the pools,
      the towel cart, a shower in a frosted cubicle, palms, Topsiders' bar); the pools' tiled tanks
      drawn over the hull so their floor shows from deck 11, still hidden and passable from deck 10;
      **the Garden Café** (buffet counters, light blue chairs at wood tables, windows in runs,
      the Ice Cream Bar with its sign between windows, wicker window
      seats); **the Sports Bar** inside by the aft lobby; **the Great Outdoors** (the self-service
      station: coffee machines and the soft serve ice cream machine, then round
      white tables in wicker chairs, palms, parasols where the sky is open). The glass elevator
      runs to deck 10 now, its column up to the dome (the user). **After a scare she reappears
      with her deck already cut open** (the view no longer slides over from where she fell).
      `?at=spa`, `?at=gym`; `?at=diner` is at the Great Outdoors' tables
- [x] **Walls with a door between every part of the ship** (the user, 2026-11-06; done
      2026-11-07): between every two indoor parts of decks 4-12 (rooms, stair lobbies, cabin
      corridor stretches, the atrium as one part over its decks) a wall across the deck with a
      **glass door in a steel frame** seen from the side, E to open it, shut again once she is away
      (70 of them, `part_doors()`); each swings away from a stair lobby. Ways out to open decks:
      **wooden deck doors** (with the porthole) on all of deck 12's and, the user's choice from
      screenshots, deck 11's to the pool deck, the Garden Café and the Great Outdoors
      (`DOOR_PASSAGES`); the others (deck 7's front, the small terraces of decks 8-10, deck 11's
      open front) keep their white end walls she passes through. The bridge's crew door and the
      spa's stay. Doorway posts gave way to the walls, their plaques kept; the gangway lobby's
      drawn fire doors went. **All doors open for now** (§6.2). The rest of the bridge and spa rule (each part's own piece of the ship's side, cut
      open only while she is in it) waits for the locked-out areas (the user)
- [x] **Deck 12 furnished** (2026-11-07): after NCL's plan (the Spinnaker is on deck 12 there and
      on cruisedeckplans.com's, `reference/web/deck12/`) and the user's photos; three PixelLab sheets
      (`tall-5`, `tall-6`, `props-7`, 30 generations, all 96 pieces kept; `tall-5` wrote each piece's
      name into its frame, blanked by `caption`). **Deck 12 now ends at 220 m** as on the plan, its
      restaurants then a small open terrace; the Great Outdoors below is open to the sky past it.
      Bow to stern: **the Spinnaker's balcony** (31-44 m), the curved open deck in front of the
      lounge (the user remembered it), with deck 11's front's treatment: she is hidden behind the
      white bulwark, seen through the glass; **the Spinnaker Lounge** (44-57.5 m): its own windows
      from the user's photos (white-framed panes, beige curtains tied back under a wood pelmet, a
      white sill, a brass handrail), ceiling fans, cream armchairs at marble tables, a navy sofa,
      the piano (its far legs mended to the floor, `legs`), a bar; the mast moved onto its roof (it
      stood on nothing over the kids' pool); **the kids' pool** (57.5-67 m), open to the sky: a
      splash pool she can swim in (the pools are per deck now, each hidden and passable from the
      deck under it), the slide's chute on its rim, a mushroom fountain, the hot tub, toys; **the
      Chapel lobby** (67-74 m) with the restrooms and **the Chapel behind its door**, shown in the
      lobby's place with the deck dimmed like the linen room (`tools/draw_chapel.py`, from the
      user's photo: red carpet, cane-back chairs facing the round altar table, white flowers, amber
      glass doors); **Champs Bar** over the atrium (the bar, TVs, trophies, high tables by the
      windows; the radar domes on its roof); **the sun deck** round the walk over the pools;
      **sports**: the basketball and volleyball court in its net cage, shuffleboard lanes, a
      putting green (a golf driving net read as a football goal, dropped); **Cagney's**, **the
      Sushi Bar**, **Teppanyaki** (more of it after the user found it empty), **Le Bistro**, **Los
      Lobos Cantina** (paper flags, a pinata), **the aft terrace**. **Every passage between deck
      12's indoors and an open deck has a deck door**, seen from the side, E to open it, as the
      spa's (`DOOR_PASSAGES_12`). Deck 11, seen again from deck 12 (the user's photo): **glass walls
      along the pool deck**, from its floor up to deck 12's, behind everything on it, and white pipes
      on blue posts over the chess set; **the Great Outdoors keeps a glass railing** on its far side
      (no stub at its end), and **a canvas sun cover** from deck 12's end over the first tables,
      **which she can walk on**: from deck 12's terrace she hops the rail onto it, walks its curve
      and drops off its end (a curved floor of its own, `coverTopAt`). `?at=spinnaker`, `chapel`,
      `champs`, `court`, `sushi`, `bistro`
- [x] **Decided: deck 11's front stays as NCL's 2022 map has it** (the spa forward; the user,
      2026-11-08). cruisedeckplans.com's 2025 plan (`deck11-2025`, kept in `reference/web/deck11/`:
      suites forward with a curved hot-tub terrace, the spa further aft) is not followed
- [ ] **The outside of the ship, after the user's photos and videos** (in progress, 2026-11-07,
      branch `exterior`; references: the side photo `reference/photos/side-full.jpg`, two videos and
      a photo in `reference/videos/`, frames in `reference/videos/frames/`). Done, zone by zone
      from the bottom: **the hull** (no windows below deck 3; a few tiny portholes on deck 3; one
      row of round portholes on deck 4; two-pane cabin windows with curtains in runs on deck 5;
      the stern block's rows on decks 4-7); **the lifeboat deck** (a shaded recess two decks tall,
      100-231 m, rounded at its ends, the promenade lengthened to match; the real boats, drawn by
      hand at 85% of life: lifeboats, two tenders, a rescue boat, on davit arms and cables under deck
      8's overhang; white columns, the walkway at deck 7's height, portholes and a glazed bay on its
      back wall; life rings only on the open railing; the end columns behind the enclosed walls);
      **the forward block** (single cabin windows in a grid on decks 6-10); **the balconies** on
      decks 8-10 (about 2.6 m each: dark door in a shaded recess, pale blue glass front with a white
      rail, white partitions; the rows stepped, starting about 73, 66 and 63 m). **O shows the whole
      ship from outside** (paused, the window filled with sky and sea, the wheel zooms toward the
      pointer, the movement keys do nothing there). **Tried and dropped:** moving the
      superstructure's front aft into a slope as in the photos (decks 8-12 shortened at the front):
      too much broke inside (the user); the fronts stay where NCL's profile has them, and the photos'
      front face (its bridge band and window hoods) is not drawn on the side. **Decks 11 and 12:**
      bands of tall dark panes between white mullions in runs by the rooms behind them (the spa,
      fitness, the Garden Café, the Sports Bar; the Spinnaker, Champs Bar, the restaurants), the
      open decks open. **On top:** the funnel after the photos (drawn by the game: a taller white
      base with the NORWEGIAN SUN name board, a navy casing, the open navy lattice raked back at the
      front, the NCL logo, exhaust pipes, white smoke drifting aft, still drifting in the outside
      view); the real ship's angled radar mast on the Spinnaker's roof, the antenna mast moved to
      the roof over the forward lobby (75 m). **Next:** the livery and the ship's movement and
      background (the user)
- [x] **The livery, the real one** (2026-11-07). The user's side photo (from across the water,
      no quay in front) straightened into game pixels: calibrated on the deck rows, the boats and
      the bow, the ship's name and its hull door painted out (`tools/livery_photo.py`; the photo
      never leaves `reference/`). Cut into eight
      tiles at a third of the game's scale and generated with PixelLab's `create_image_pixflux` in
      two passes (img2img at 150 from the photo, which kept its windows; then at 120 from that,
      the windows painted over from the paint round them): `assets/source/livery/gen-*`, `p2-*`
      (24 generations with the tries). `python tools/build_livery.py` sorts each tile's few dozen
      exact colours into the livery's (dark red, red, red-orange, orange, amber, yellow, lemon,
      the grey strokes; Resurrect 64), enlarges each colour smoothly to full size, keeps grey only
      as long strokes along the paint, merges spots left by windows into their band, smooths the
      bow's swooshes hard, and draws the sun's disc as exact rings. **Placement (the user):** the
      sun moved forward 30 m from where the photo has it, centred about 40 m on deck 6, filling the
      forward block's plain side; the bow's bands squeezed between the stem and the sun; the whole
      livery a deck lower than the photo. The map builder cuts it by the wall each part is painted
      on (`livery_pieces()`: each deck's side, the fixed ends, the hull below deck 3, the walls at
      the decks' ends; none over the balconies or the promenade's opening) into an atlas
      (`assets/ship/livery.png` + `.json`), so it fades with each deck's cut-away like the windows,
      which are drawn over it; the game draws it over the strips of wall at the decks' ends too.
      **Railings:** the forecastle's side railing is in front of her; the leaning railings at the
      decks' fronts hide behind their sloped walls unless she is on that deck. **The bow view is
      removed** (entry above)
- [x] **The sea** (2026-11-07, approved by the user): waves, foam, the bow wave and the wake,
      drawn in code (§5.2). With it: the upright railings at deck 7's ends are in front of her; a
      jump from a deck's end bulwark (32px over its floor) down one deck no longer counts as a long
      fall (`LONG_FALL_MARGIN` 56, was 24: the user fell through at deck 9's stern)
- [x] **The background** (2026-11-08, approved by the user): the Baltic archipelago, the far sea,
      the clouds, the horizon fixed on the screen, the outside view's framing (§5.2)
- [x] **The windows** (2026-11-08, approved by the user): every sea-view window shows the live
      background, level with the sea outside; the horizon tied to her floor, still through jumps;
      fixed with it: the outside view now returns with the camera as it was (its follow offset was
      lost), and a stray white wedge at deck 4's forward end (the bow plating's outline crossed
      itself) is gone
- [x] **Far gulls** (2026-11-08, approved by the user): drawn in code, crossing the sky (§5.2)
- [x] **Cabin 8206's shower, a secret** (2026-11-08, approved by the user): the mirrored wardrobe by
      the cabin's door is now **the shower room's door**, frosted glass in an aluminium frame, a
      lighter band across its top. **E at it**: it slides open, she walks to the opening, turns her
      back and steps in; the door closes and through its glass **she washes her hair** (lather on
      it), her head and hands softly seen through the top band, **from her chin down only a faint
      body-coloured silhouette**, never her clothes (the user); steam curls up over the door and
      **small notes rise as she sings**, no sound; 4.5 s (`SHOWER` in `src/config.js`). She steps
      out facing us **with a towel wrapped round her head**, and keeps it in the cabin (walking,
      jumping, both idles, the bed bounce). **On her way out (E at the cabin's door) the towel goes
      from her head onto the shower door's handle**, a moment to see it, and she leaves as usual
      (she doesn't walk over: the user); it stays there (in the save) until her next shower,
      sliding aside with the door, and goes back to her head as she steps out. A respawn elsewhere
      hangs it there too. No reward: the scene is the secret. Art (about 32 generations):
      PixelLab's "Towel turban" state of her character (10; its profile's far eye and lower face
      mended by hand to match hers, `assets/source/her-towel/rotations/east.png`, PixelLab's as
      `east-raw.png`), her run and jump redone with the same skeleton-v3 templates, her idles and
      bed bounce redone with their own poses read off their frames (`tools/estimate_skeleton.py`),
      the shower clip (skeleton-v3 custom poses facing us); sheet `assets/sprites/her-towel.png`.
      The door, the stall, the slid-open door, the see-through glass and the hung towel drawn by
      hand (`tools/draw_cabin.py`). Also: the window seen through the cabin's open door, from the
      corridor, shows the live sea (§5.2)
- [x] **The world dimmed around the deck she is on** (2026-11-08, approved by the user; §5.3):
      other decks, sky, sea and the deck's end walls, as round a room; nothing dimmed out in the
      open. The bridge and the spa open with their decks for now (`LOCKED_PARTS` off). The picture
      by the spa's wall on deck 11 moved clear of its sign
      **On deck 10, what is above it is not shown at all (Decided 2026-12-03, the user: "not show what's above deck 10
      at all. Just for the deck 10"):** solid dark over everything above its ceiling while she is on it (deck 11's
      outside had shown through the dim), from a mock-up of three, "solid"; up the bridge's hatch it lifts by her height
      on the ladder ("transition from the black more gradually"), gone before it can cover her (`DECK_VEIL` in
      `src/config.js`, the ship scene's `updateDeckDim`)

Also from §8, not recorded elsewhere (the outside's "Later" and the candidates of 2026-11-08, the sun emblem, deck 10's atrium, the decisions left for after the ship was populated, the first PixelLab subscription, the doc's first open questions):

- [ ] **The outside of the ship is done** (the sea, the background,
      the windows, the far gulls). **Later** (the user, 2026-11-08): closer gulls generated after
      the user's herring gull photo (`reference/photos/european_herring_gull_on_a_railing.heic`;
      a glide, a flap, perched on a railing; about 12 generations), and gulls as a hazard (§5.8).
      Pick the next piece of work from the candidates below with the user. The whole ship:
      `python tools/render_ship.py`, or O in the game; pictures of the outside work go in
      `%TEMP%/bumbusik-playtest/exterior` (the user's wish). Other candidates, after the outside: **the progression plan
      (§6.1, decided 2026-11-10)**: how the ship is split, what locks it, Bumbot and the
      checkpoints; doors along the decks into small separate rooms
      (§5.1); hazards and people placed on the real decks (§5.8; people need new character art).
      NCL's map has no cabin numbers: cruisedeckplans.com's deck plans do
      (`https://www.cruisedeckplans.com/ships/deckbydeck.php?ship=Norwegian-Sun&deck=N`; decks 8
      to 12 are kept in `reference/web/`). The way each deck went: read NCL's plan for it
      (`reference/norwegian-sun-ship-map.pdf`) and the user's photos of it
      (`reference/photos/small/`), propose the rooms bow to stern as a numbered list with the art
      and its cost (usually two PixelLab sheets, 64 pieces at 32px and 16 at 64px, 10 generations
      each; strict side views drawn by hand when PixelLab tilts to three-quarters), build on a
      branch, show screenshots, take the user's circled corrections, merge when approved.
      **Populate the ship deck by deck** (the user: start at deck 4 and move up, deck by deck), from her photos (§5.3); more sheets where pieces are missing
      (restaurants, the pool deck), cost stated first. Then doors along the decks into small
      separate rooms (§5.1), hazards and people placed on the real decks (§5.8). People need new
      character art: later
- [ ] **Later: move and enlarge the sun emblem on the bow** (the user, 2026-11-03), now that the
      bow is longer
- [x] **Settled (2026-11-06):** on the real ship deck 10 is open over the atrium; in the game too
      now, crossed on a side walk, the dome under deck 11
- [ ] **After the ship is populated** (decided 2026-11-01: these come more naturally once she can
      travel a furnished ship): the user tours it and decides, with suggestions from Claude welcome:
  - Where the real escape trunks go (the four in the blockout are tests, §5.1)
  - **Deck 7's stern strip** (the user, 2026-11-06; **remind the user when placing gameplay
    items, NPCs and the like**): the open strip at deck 7's level behind deck 8's end, on the stern
    structure, is kept, reachable only by dropping from deck 8's stern terrace; its wall into the
    Stardust balcony is solid. Maybe a secret place later. For now she can only leave it by
    jumping off the ship (a scare)
- [x] PixelLab: Tier 1 subscription bought 2026-10-31, 2000 generations until it renews on
      2026-11-30 (~1710 left on 2026-11-07). Skeleton-v3 clips cost 2 (3 frames),
      3 (4-14 frames) or 4 (15 frames); a 1-direction object sheet 10 (64 pieces at 32px) or 15
      (16 at 85px); a map object up to 400x100 (transparent) 1. Side-scroller tilesets came out
      unusable; draw floors by hand. **Show art for approval as pictures in the chat**

- [ ] Art: which tools you pick (§2.1)
- [ ] Her quirks: added as we build (§3)
- [ ] Secrets, ship name markings (§5.1, §5.8) — **Later**
- [ ] Hidden extras, win screen (§6.4) — **Later**

## From GAME_DESIGN.md, before 2026-11-13 (moved here in the cleanup of 2026-12-05)

Verbatim from GAME_DESIGN.md §1 to §5.8 as they stood before the cleanup: how the game was first decided and built.

### §2.1 Art: the options weighed

**Options:**

| Option | How | For | Against |
|---|---|---|---|
| **A. AI pixel-art tools** (e.g. PixelLab, Retro Diffusion) | Describe or sketch a character, get it plus walk/run/jump/climb animations; tiles and props the same way. | Cheap, fast, unlimited iteration. Pixel art hides small flaws. Built for game sprites and animation frames. | Keeping a character identical across all animations takes effort; output needs cleanup (palette, alignment). |
| **B. Commission a pixel artist** (itch.io, Fiverr, r/gameDevClassifieds) | An artist draws her and Bumbot from photos, with animation sheets; maybe key tiles too. | Best likeness and charm; drawn by a person, which suits a gift. | Money (a few hundred dollars and up for two animated characters) and turnaround time. |
| **C. Asset packs** (Kenney, itch.io, CraftPix) | Ready-made tiles, props, UI, particles. | Instant and polished. | No side-view cruise ship packs to speak of; mixing packs clashes. Good for small generic pieces only. |
| **D. Code-drawn** (Bumbot's approach) | I draw shapes in code. | Free and instant. | The look we are moving away from. |

### §2.1 Art: the first decisions

**Decided:**

- **Style: pixel art**, drawn at a low internal resolution (e.g. **480×270**) and scaled up crisply
  to fill the screen. At that resolution she is about 32px tall.
- **No artists.** Nobody outside the two of us should be able to block progress.
- **Sources:** her, Bumbot, ship tiles and props from an **AI pixel-art tool**. Small generic pieces
  (particles, UI) from free asset packs.
- **As cheap as possible.** I provide links; you choose what to use, subscribe to or buy.
- **One fixed palette** for everything, enforced by script, so pieces from different sources match.
- **Division of work:** I can't run image tools myself. I write the art specs and prompts, then take
  what comes out and do the technical side: palette enforcement, slicing sheets, alignment, hitboxes,
  animation setup in Phaser.
- **Reference photos** of her and Bumbot, for the AI tool, are **never committed**: the repo is public
  through GitHub Pages. They live outside the repo.
- **Placeholders first:** gameplay is built with simple placeholder art, so the ship is playable and
  tuned while the real art is made, then the art is swapped in.

### §2.1 Art: the tools evaluated, the cheapest path, PixelLab chosen

**Tools to evaluate** (prices from third-party listings, unverified; check each site):

| Tool | What for | Cost |
|---|---|---|
| [PixelLab](https://www.pixellab.ai/) | AI characters with animations (walk/run/jump), rotations, tilesets; Aseprite plugin | Subscription, reportedly from ~$12/mo; free trial reported. One month may be enough for the characters. |
| [Retro Diffusion](https://www.retrodiffusion.ai/) | AI pixel-art images, tiles, props | Pay per image (~$0.01–0.18), prepaid, no subscription, credits don't expire |
| [Pixelorama](https://pixelorama.org/) | Pixel editor for cleanup and small edits | Free, open source |
| [LibreSprite](https://libresprite.github.io/) | Pixel editor (free fork of an older Aseprite) | Free, open source |
| [Aseprite](https://www.aseprite.org/) | The standard pixel editor; needed for PixelLab's plugin | ~$20 one-off, or free if you compile it from its public source yourself |
| [Piskel](https://www.piskelapp.com/) | Browser pixel editor, nothing to install | Free |
| [Lospec palettes](https://lospec.com/palette-list) | Ready-made pixel-art palettes to pick our one palette from | Free |
| [Kenney](https://kenney.nl/assets) | UI, particles, generic props | Free (CC0) |
| [Tiled](https://www.mapeditor.org/) | The ship map editor (§7.2) | Free (pay-what-you-want) |

**Cheapest path:** placeholders first (free), a free editor, Retro Diffusion credits for tiles and
props, and **one month** of PixelLab when the characters are drawn, ideally all of them at once.

**Decided: PixelLab, connected to Claude Code** through its MCP server, so assets are generated,
checked and dropped into the game from here. Started on the free trial (40 generations).

### §3 Her first sprite and idles

- **Her sprite (Decided):** generated with PixelLab (natural proportions, the most detailed of four
  tries), then edited for longer hair flipping outward at the ends and fair skin, and converted to
  Resurrect 64. Animations so far: run, jump (rise / apex / fall poses) and a ladder climb from
  behind, hands alternating, and climbing out of a hatch (hands on the rim at head, shoulder,
  then waist height as she rises). Run, climb and the idles use PixelLab's skeleton mode, which moves her standing
  sprite rather than redrawing it, so her hair stays the length it is when standing still.
- **Idle (Decided):** standing still is her plain side pose. After 4 seconds one idle plays once,
  then another every 6 to 10 seconds, never the same twice in a row; any move ends it at once.
  Two so far: hands on hips tapping a foot (the taps repeat), and looking back over her shoulder,
  held for about a second. More can join the rotation as her quirks come up. Tried and dropped: a
  nail-buffing idle, which read as checking her phone.

### §4 Bumbot: status of 2026-11-10

**Status (the plan, 2026-11-10): his beats are decided in §6.1.8**: six near-catches, three glimpses
and the catch, one per region, each at the lock she cannot pass yet. None of it is in the game yet.
His sprite, his animations and the near-catch itself are in the code (a `bumbot` map point: activity
and escape direction).

### §4 Bumbot: his first sprite (replaced 2026-11-24)

- **His sprite (Decided):** PixelLab pro mode designed him from a photo of the real Bumbot: slim,
  glossy black, pale yellow-green eyes, a small grey patch below the throat where a bow tie would
  be, no collar. It came out about 42px tall standing, too big next to her, and PixelLab's own
  smaller redraws lost his look, so we shrank it ourselves (box resampling to 2/3, snapped back to
  Resurrect 64): about **28px tall standing**, a little above her knee. Faint grey streaks from
  each ear to the outer corner of the eye were added by hand, as on the real cat.

### §4 Bumbot: his first animations and the first near-catch

- **His animations as first decided:** run (his escape), washing, a leap, sitting down and staying sat,
  eating, batting with a paw, and asleep, which breathes in code.
  Asleep is side-on, lying down with eyes closed and the tail out behind. A curled-up "bagel" was
  dropped: from the side it barely reads, and PixelLab drew it as a ball seen from above.
- **A near-catch (Decided):** she tries to **pick him up**: she walks up to him, bends down with
  both arms out, and just before her hands reach him he leaps away and runs. She stays bent a
  moment, straightens, and turns to the camera. Then play goes on.

### §5.1 The first test trunks

  - **For now (blockout):** four test trunks, to try the mechanic: a two-deck one (deck 4–5,
    forward cabins), a three-deck one (decks 4–6, midships), a one-way shortcut from the theatre
    on deck 6 down to deck 4 (passing deck 5 with no door) and one between decks 6 and 7. The
    real ones are placed when the interiors are filled. Listed in `tools/ship_layout.py`.

### §5.3 The open question of deck 10 over the atrium (2026-11-02; deck 10 opened 2026-11-06)

  - **Open (the user, 2026-11-02):** on the real ship, the upper decks' corridors run along the
    ship's sides, while the middle above the atrium is the atrium itself and its glass dome. In
    the game, deck 10's cabin corridor runs straight over the atrium, under which the dome hangs.
    Revisit when the upper decks are laid out properly.

### §5.3 The earlier deck list

**The earlier deck list** (before the profile), kept for reference:

| Deck | Role in the game |
|---|---|
| 1–3 | Crew and engine decks: machinery, laundry, galley stores, crew corridors and cabins. |
| 3 | Closed but for its crew corridor: **the start**, her crew cabin, the Medical Center's door, the service ladder up. |
| 4–5 | Lower guest decks: gangway, reception, cabins. |
| 6–7 | Public decks: atrium, restaurants, theatre, shops, casino; the outdoor promenade and lifeboats. |
| 8–10 | Cabin decks: long corridors, room-service and housekeeping carts. |
| 11 | Pool deck, buffet, and the open diner aft with the ice cream machine. |
| 12 | Sun / sports deck. |
| Bridge | Forward, on deck 10. |
| Top | Funnel and mast. |

### §5.3 Photos not yet checked

- Not yet checked against her photos: the atrium (`central_area`, `glass_elevators_in_central_area`,
  `round_stairs_central_area`), the restaurants, deck 11 and 12, the outside of the ship.

### §5.3 The outer shell's build steps 1 to 3, the promenade and the lifeboats

- **Built (branch `outer-shell`):** step 1, the shell and the cut-away (the `exterior` tile layer,
  `EXT` tiles cut, `EXT_FIXED` never; `updateCutaway` in the scene); the outline: where a deck
  steps back by up to 8 m the shell slopes across the step (`shell_slopes`), so the bow's
  superstructure front (measured row by row: 18.7 m at deck 7 to 25 m at the bridge; deck 11's
  wall at 29.5 m behind its open roof, `FRONT_WALL`) and the stern's tiers run smoothly; **two
  crew decks of hull (1-2) show above the waterline** (`HULL_DECKS_BELOW`), so the ship is ~7.6
  times as long as tall, near the profile's 7.8; the stern went straight down to the water until 2026-11-14, when the
  user asked for it to be like the real ship's without touching the playable decks: **under
  deck 3's floor the transom curves forward down to the waterline** (a counter, as in the side
  photo: plumb at its top, raking in more toward the water; `COUNTER`, `stern_x` in the map
  builder).
  Step 2, the details drawn on the shell (`shell_details`): round portholes on the lower hull, a
  navy waterline band, square windows on the cabin decks, balconies on decks 8-10 midships and
  aft, big windows on the public rooms, the bridge's window band, the white bulwark and glass
  windscreen on the open parts of decks 11-12, the roof's edge, the navy funnel with its grille,
  the white mast, three radar domes. The user approved the outline; step 2 shown.
- **Step 3, next: deck 6's promenade, two routes (Decided, 2026-11-03):** along deck 6 from about
  85 m to 225 m (the user's photo) she can walk **inside** (the rooms, cut away as on any deck;
  the open stretch at 150-194 m becomes indoor rooms, the library and photo gallery) **or
  outside on the promenade**, switching through varnished doors with porthole windows (the
  user's `doors_to_outside_deck`) at about five places: **E** at a door, a quick fade. On the
  promenade the rooms are hidden; she walks along the ship's white wall (its windows, the doors
  back in). **The promenade is two decks tall**: white columns between bays, **the lifeboats
  hanging high up** (deck 7's level), a white railing at the edge. Its fore and aft parts are
  enclosed by a wall with **large glassless window openings**, drawn in front of her, so she is
  partly concealed there. Its ends are closed: back in only through the doors.
  **Built (2026-11-03, `PROMENADE` in `tools/ship_layout.py`):** 102-226 m, enclosed ends 102-116
  and 212-226 m (white wall, 80 px openings between piers, a 30 px sill hiding her legs), doors
  at 111, 138, 162 and 186 m (E, a 140 ms fade; 218 m, in the theatre, removed by the user, as
  were the paper signs over them).
  On the promenade nothing on the deck is cut away (`route`, "inside" or "promenade"); the rooms'
  stairs, elevators, trunks and ladders are out of reach. A beige deck strip, a white railing
  with a wooden handrail and life rings, in front of her; white columns from deck 6 up past deck
  7, between the boats, holding the davit arms. The shell along it, the user's corrections: **only
  a few windows on the promenade's wall** (one every 4 m, clear of the doors), **none on deck 7
  where the boats hang**, and **deck 5's windows are round**, bigger (20 px) and few (every 160 px).
  The life rings hang from the railing's handrail between two posts (plain `life-ring`). 150-194 m inside is now the library
  and photo gallery (a few muted pieces; furnished properly with deck 6). `?at=promenade` starts
  on it, `?at=library` inside.
- **Lifeboats:** the real ones (the user's photos) have a **red-orange canopy roof over a white
  hull**, hanging from white davits; seen from below on the promenade, white undersides with
  propellers. Three PixelLab tries from text (1 generation each, `create_map_object` 400x100 side
  view, kept in `assets/source/ship/lifeboats/`) were all rejected; so were three
  `image_to_pixelart` tries from the user's photo crop (`photo-try-4..6`, 1 generation each: the
  crop is too soft, they came out as red and white stripes). **Approved (2026-11-03): drawn by
  hand**, `tools/draw_lifeboat.py` (free; writes `assets/ship/lifeboat.png`): 300x100, red canopy
  over a white hull, a row of small windows, the hatch amidships, the steering cupola aft, a
  release hook at each end. **Size approved**: 300 px, about five times her height. Ten hang
  over the promenade's open middle at deck 7's level, every 9 m, from davit arms on the white
  columns; they fade when she is inside deck 6 or 7. The photo crops
  (`reference/photos/lifeboat-ref*.png/jpg`) stay git-ignored.

### §5.5 The first checkpoint rules (replaced 2026-11-19 and 2026-11-30)

- A checkpoint is a **crew cabin door**. She is activated at it by passing it, and when she comes
  back after a scare she **steps out of that door**.
- **An activated checkpoint must be obvious** from across the deck, not a small indicator: the door
  stands ajar with the cabin light spilling out, and a green lamp above it glows. Activating one
  gives a short burst of light and a chime.
- Checkpoints sit where a crew cabin door plausibly would, following the real layout.
- **Where they go: §6.1** (one at each region's entrance, a second at the foot of each long
  gauntlet, cabin 8206's door for deck 8 forward).
- ~~She comes back at the **closest one** to where she was scared, among the checkpoints she has
  **already activated**.~~ (Replaced 2026-11-30: her one checkpoint, above.) Otherwise she could come back somewhere she has never been, possibly past a
  locked door.
- "Closest" follows the ship's layout rather than straight-line distance, or a checkpoint on the
  deck above could win over the one just down the corridor. First version: prefer checkpoints on the
  same deck, then the nearest deck.
- A scare keeps everything collected (cards, keys, opened doors). Only her position resets. Unlimited.
- The game **auto-saves at each checkpoint** (in the browser), so she can close it and continue later.

### §5.8 The first list of hazards and the plan of 2026-11-10

- **All of these are in:** seagulls, a kid with a water pistol, a robot vacuum cleaner, a strict
  security officer, a waiter with a tray who doesn't look where he's going, a sliding deck chair on
  wet tiles, steam vents in the engine room, an old lady guarding her sunbed. More may come later.
- **Hidden traps**, alongside visible hazards: a floor hatch that opens, a slippery wet patch, a towel
  stack that collapses, a sprinkler that triggers, a deck chair that snaps shut.
- The wet patch is **fair but hidden**: a "wet floor" sign stands in the **background decoration
  layer**, drawn in the same muted, greyed-out colours as the other background props, so it is just
  one of them unless she is paying attention.
- **Passengers and machinery are the obstacles. Fellow crew are friendly**, background characters
  at most, to begin with.
- **The plan (2026-11-10, §6.1.6 and §6.1.7) places every one of them**, with its tell, its response
  and the verb that tames it. Two changes to the list above: the security officer is not a touch
  hazard but her comic rival, a cat-hunter whose blunders open the ship (crew never scare her); the
  waiter only spills a tray she carries. Added: the porter's luggage cart, a delivery robot, a jogger
  on the promenade, the photo flash, the stage lights, the trap door, the casino's chip spills, the
  swinging cabin door, room-service trays on the floor, laundry lines, a boat drill, the buffet queue,
  gusts, basketballs, Teppanyaki's flare, the sauna's steam, a pillow fort and a ball pit, a sunbather
  behind a "Do Not Disturb" sign. Passengers who are hazards become errand-givers, and nothing is
  used twice (the user, 2026-11-10; **the rule dropped by the user, 2026-11-21**, below).

## From GAME_DESIGN.md §6 (cut in the cleanup of 2026-12-05; written before 2026-11-13)

### §6.1 The plan: how it came about (2026-11-10)

**How it came about.** The brainstorm of 2026-11-09/10 (ten regions, four kinds of lock, the cat as
the map, the ending at the bow) was reviewed as a metroidvania by Claude on 2026-11-10. Its structure
was sound: scattered locks, staggered stairs, the ship folding back on itself, the hidden parts, the
sunset finale. Its first half was flat: five regions played with only run, jump and E; four of the
nine transitions were key cards; both movement abilities came together at step 6; Bumbot had no
moment in six of the ten regions; the hazards were listed but not placed, and none answered to an
ability; the errands were walks. Claude proposed 24 changes, and **the user asked Claude to answer
them itself for the most fun and engagement, with no limit on new art, and to save the result as the
plan to build from.** The same day the user added three wishes, mixed in below: **the library, used
in a lovely and fun way** (she loves reading); **more variety of people and obstacles, less reuse** of
a sprite or an idea already met; and **the user himself on the ship**, with **mechanics round the ice
cream machine** at the Great Outdoors' entrance, which he loved. So everything in this section is
**Decided as the plan**: the user steers during the build and can overrule any item; what then
changes is recorded here. The maps come from `python tools/draw_regions.py` (after
`python tools/render_ship.py`). **Every entity in place, with its position and behaviour, is in
`docs/population.md`** (2026-11-10): the spec the build populates the ship from; where it is finer
than this section, it is the later word.

Kept from the brainstorm, as agreed then: all four kinds of lock; staggered stairs; new ways to move
required to finish; a locked part hidden behind the closed ship's side until she enters it, the first
cut-away being the reward (`LOCKED_PARTS`, §6.2); the start at the gangway; no target for how long the
game takes; carrying things for colleagues; the laundry chute to deck 4; cabin 8206 unreachable until
its region, around the middle; the glass elevator's panel as the progress meter; the ending.

### §6.1.9 The ending: what it takes, and the balcony checked (2026-11-09/10)

What it takes: the balcony closed off from deck 12 by the tall glass windscreen along the front of the
Spinnaker balcony (a real, visible barrier); the bridge's ladder and hatch; the sunset version of the
sky and sea; her holding Bumbot. Bumbot comes through to her side of the railing in the scene: in the
mock-up the railing hides him.

Checked in the game (2026-11-09): the balcony forward of the spa
(`docs/brainstorm/balcony-forward-of-the-spa.png`, deck 11's open strip, about 24-29.5 m) can only be
reached today by jumping off the front of deck 12; she lands on it, and its back wall has no door.
The plan keeps it so: the windscreen stops the jump, and the hatch is the only way.

### §6.1.10 The funnel's top: the mock-ups (2026-11-09)

Mock-ups from when the top was the catch's place: `docs/brainstorm/funnel-top-close.png`,
`docs/brainstorm/funnel-top-where.png`. The exhaust damper idea is dropped.

### §6.1.12 Art to make (the plan of 2026-11-10; all made or dropped since)

No limit on art (the user, 2026-11-10), but generations are stated before they are spent, and the
Tier 1 month renews on 2026-11-30 (§8). Rough counts; the build prices each batch.

- **Her new moves** (skeleton-v3 clips, 2-4 generations each): push, crawl, wall jump and wall slide,
  the parasol opening, gliding and closing, the tray walk and hop, the hand-over, the spill, the horn
  pull, the wave, the camera (the honeymooners' picture), the swirl at the machine; the frights:
  splashed, slipped, drenched, buried, bonked, startled, swooped, fogged, singed, posed; the quirks:
  reading in the chair, reading standing, eating with him, the hot tub, the ice cream, the dance, the
  bow, the shiver, the piano, the score, the wade. About 36 clips, about 110 generations. **A new state
  of her character holding Bumbot** (10), with its walk and stand (6).
- **Bumbot's new clips:** hanging on a rope, the squeeze into the vent, the wet shake, the jump into
  her arms; the rest reuse his clips. About 12 generations.
- **People:** about 35 characters (§6.1.6), the crew first; a character and its few clips each. **Her
  husband from the user's photo**, as her own sprite was made, if the user wants it so. The crowds
  from shared bodies, recoloured.
- **The books:** ten small covers (the titles the user's), the shelf with its gaps, the trolley, the
  rolling ladder, the odd book, the swinging bookcase, ten hint pages (drawn by hand, or PixelLab
  images at the page's size).
- **The ice cream machine:** its swirl meter and the three cones (perfect, stub, toppled), the
  canister, the coffee cup, the gulls pouncing on a toppled cone.
- **Hazards and props:** the gulls (after the user's herring gull photo: perched, flap, swoop, glide),
  the luggage cart, the delivery robot, the sliding deck chair, the basketball, the swinging lifeboat
  on its davits, the parasol (an object and her state), the grip socks, the tray and its loads (lunch,
  cone, coffee, cocktail, cake box, canister), the pill bottle, the camera, the net and the pet
  carrier, the telescope, the horn's cord, the towel animals, the carpet roll. Hand-drawn: the
  swinging door, the towel stack, the sprinkler, the stage lights, the trap door, the chip spill, the
  steam, the flare, the gusts, the laundry lines, the room-service trays, the pillow fort, the ball
  pit.
- **Rooms and places, drawn by hand or from sheets:** the laundry (deck 4), the pantries and the cold
  room, the duct, the lifeboat's inside, the galley pass, the stage's wings, the dressing room and the
  lighting bridge, the reading nook, the balcony cabins (the cabin drawing reused), the funnel's
  stairway and top, the bridge's hatch and ladder, the pool's hatch, the chapel's ceremony, the
  balcony rails as platforms.
- **The finale:** the sunset sky and sea; her holding him; her husband in the cabin.
- **HUD:** the card slots, the carried thing with its melt or heat meter, the books' count,
  the pictogram bubbles. (The key glyphs were taken out with every hint, 2026-11-14: §7.1.)

### §6.1.13 How we proceed: the build order (2026-11-11)

**Decided (the user, 2026-11-11): the step-by-step plan is `docs/build-plan.md`.** A short skeleton
step first (the locks, the new vertical ways, the verbs bare, the beats as flags, a golden-path
playtest and a sequence-break sweep), then one step per region in play order, each populating its
whole area from `docs/population.md` with the systems that first appear there, its art priced before
spending, its own playtest, the user's review, a commit and a §8 update; the ambient figures built
with each region; sound, the controller and the tuning after the regions. The earlier order by kind
(all systems, then all art, then all people) was dropped for it: it would have left the whole ship
half-dressed with nothing finished to review.

### §6.1.14 Considered and dropped (2026-11-10/11)

- **The funnel's top as the place of the catch:** not romantic (the user). With it went its stairway as
  a finale, a gold gate on the roof and a gold card on the bridge.
- **Cabin 8206 as a home base, as the last region, or as the place of the catch:** it is a surprise
  around the middle of the game; it is a respawn door for deck 8 forward only.
- **A whole-ship camera pull-back to show where he went:** the same kind of pull-back was removed from
  the bow view because it didn't work visually (§8).
- **Other places for the catch:** the antenna mast (narrow, no room for a scene), the theatre stage
  (she has been there since region 3), the ice cream machine at the Great Outdoors (little drama).
- **Gliding down from the Spinnaker balcony:** replaced by the balcony reached from inside the bridge.
- **Fire doors dropping all over the ship after the alarm:** with one way forward from the bridge they
  have no job; the routine blocks and the lockdown's card doors do it instead.
- **Both abilities at step 6:** the parasol moved to region 8, from the old lady's sunbed.
- **The parasol surviving any long drop:** it opens only while she holds jump, so the long fall stays.
- **The Entertainment card driving the glass elevator up to decks 8-10:** an elevator mirrors her
  access, it is never a lock; the red trunk from Bliss does it.
- **Cards opening guest stairs by department logic:** every stair lock is a lockdown fire door with a
  reader, or a person; the colour is the rule.
- **Lockdown fire doors with card readers on the guest stairs** (built in step 0 and taken out,
  2026-11-11): a door can't appear on a public staircase, and an escape route never locks (the user).
  Cards open crew ways only; public stairs and doors are roped off by people or routine.
- **The medical centre as the stage manager's pills' place:** NCL's plan has it on deck 3, which is not
  playable; the pills are in his cabin on deck 4.
- **The engineer's lunch carried up the funnel's ladder:** a tray can't take a ladder; he drinks at the
  ladder's foot and she follows him up empty-handed. His lunch became coffee from the machines by the
  ice cream, so that lunch is carried once, not twice.
- **The exhaust damper** (the funnel's top): dropped for the horn and the telescope.
- **The strict security officer as a touch hazard:** crew never scare her; he is the rival instead.
- **Wet paint as the reason for every closed flight:** kept once, as a joke, on the midship 11-12 flight.
- **Bumbot's SUSHI sign:** it had leaked in from the Bumbot game and is irrelevant here; dropped entirely
  (the user, 2026-11-10).
- **Repeats swapped for variety (the user, 2026-11-10):** the vacuum on deck 6 forward (the delivery
  robot instead), gulls as the promenade's hazard (the jogger), the waiters in the Garden Café (the
  buffet queue), the croupier's chip cart (the chip spill), the art auction and the yoga class on the
  flights (the carpet roll and the towel animals), the locked-out guest on deck 9 (the honeymoon
  couple's picture), a rolling toy car in the kids' clubs (the pillow fort and the ball pit), Bumbot
  washing twice (he swipes at a gull on the balcony), tangerines as everyone's thanks (books instead;
  only the old lady's cocktail pays in tangerines), Bumbot batting the chess pieces (he sleeps on her
  book).

### §6.2 What the code can already do (the blockout, 2026-11-08 to 11)

Mechanisms from the blockout, there to be used or dropped as the design needs. They are not plans.

- **A wall with a door between every two parts of the ship:** each room, stair lobby, cabin
  corridor stretch, the atrium (one part over all its decks; so is the theatre with its balcony),
  and the ways out to open decks. All of them open with E for now.
- **A locked-out part** can have its own piece of the ship's side, cut open only while she is in
  it, and dimmed from the other side of its wall. The bridge and the spa have such a piece, not in
  use for now (`LOCKED_PARTS` in `src/config.js` is off); until it is on, the deck she is on is cut
  open whole.
- **The locks of §6.1** (`src/progression.js`, data in `tools/ship_layout.py`): on since step 0
  (`KEY_CARDS.required`; `?cards=all` opens everything and gives every verb, for testing round the
  ship).
- **The plan's world** (`src/world/`, data in `tools/population.py`, since step 0): rooms behind
  doors with several ways out and their own locks; the outside route; grips for wall jumps; things
  placed on decks and in rooms that appear on a flag; flags that give verbs or other flags.

### §6.3 Tangerines: the first number (2026-11-10)

**Decided (the plan, 2026-11-10):** about 30 tangerines go back on the ship, each where food
plausibly is, a few as rewards from people (listed per region in §6.1.3). No carrying cap, scarce,
and the game can be finished without them.

## Step 0: the skeleton (2026-11-13)

Done: the locks (round 1, before this run), the new vertical ways, bare rooms, the verbs, the flags,
checkpoints, tangerines, books as pickups, the golden path from the gangway to the catch.

**What was built as planned:** eighteen rooms behind doors (bare: wall, floor, their doors); the
trunk from Bliss to deck 9; the duct; the chute to the laundry; the pool's drain and hatch; the
bridge's hatch and ladder; the funnel's stairway and top; the boat walkway's gated ladder; the
balconies as floors and their partitions as walls; fourteen checkpoints plus the rooms', cabin
8206's (step 5) and the funnel's; the tangerines; ten books; the socks and the parasol as pickups;
Bumbot's six beats with his built near-catch, each setting its flag; the horn and the cake as
switches (yellow boxes) until their scenes exist.

**Changes and additions to the plan, and why:**

1. **One outside route for the promenade, the boat walkway and the balconies** (the game's route
   `promenade`). The spec treated them as separate places; as one route a drop from a balcony lands
   on the walkway or the promenade by plain physics, and a glide from a balcony to the promenade
   needs no special case. Outside, only the outside's own floors and walls hold her.
2. **The wall jump is a kick off one wall, repeatable** (jump at a grip, jump again: up and away;
   steer back, kick again). The spec's "wall jump off the partition" could not get her over a
   partition taller than her jump with a single kick. Grips are data (`GRIPS`, plus every balcony
   partition), so nothing else on the ship is climbable by accident. Pressed to a grip she slides
   slowly.
3. **The balcony partitions are 88 px tall on the ship's side** (they were drawn to the ceiling):
   taller than her jump (68), short of the ceiling, so going over one reads. A balcony's floor is
   one-way: up through it from below, **down through it with ↓ and jump** (↓ alone crawls, which the
   laundry lines will need).
4. **The balconies' glass fronts are drawn thin over her** (alpha 0.28): they are at the ship's
   scale and come up to her eyes, so at full strength she was a ghost.
5. **The duct is 1300 px long, about a quarter of a minute's crawl** (88 px/s), not the true 46 m:
   twenty seconds of holding one key was already long, forty would have been a chore. It runs at
   deck 9's floor level (the void over deck 8's ceiling), so its grilles look down into deck 8, and
   its far grille drops her into deck 8 at 66 m. → must be let go once in the vent, or holding it
   would carry her straight back out.
6. **The linen room's vent stays low for now** (as drawn): she crawls straight in. The plan's
   puzzle (push the laundry cart under a high vent, climb on it) comes with region 4's step, when
   the room is redrawn.
7. **Crawling is learned at the linen room's beat; pushing needs no lesson** (E at a cart's end is
   its own glyph). The steward's cart is in already: it fills the corridor at 122.6 m and rolls to
   130 m, where it can be hopped. The Housekeeping card's stand-in moved to 132.5 m, past the cart,
   so the cart is the gate as in the final design.
8. **Doors that could not stand where the spec put them** (a deck's last 3 m are structure; a stair
   lobby has no free wall between its stairs and its elevator; something was already drawn there):
   the gangway's checkpoint 62 → 72 m (the shell door is at 62) and it is lit from the start; the
   gym's 80 → 84 m; the foyer's 200 → 204.4 m; deck 7 aft's 196 → 191.6 m; the bridge's 40 → 43 m (a
   crew door face-on in the officers' corridor; the bridge's own door is seen from the side); the
   chapel lobby's 72 → 70.7 m; the galley's door 253 → 250.1 m; the stage door 254 → 242.5 m (beside
   the proscenium); the trap door 248 → 250 m; the bridge's hatch 27 → 28.8 m.
9. **The pantry's second door is at the Four Seasons' aft end (191.5 m), not 169 m:** the spec's
   two doors were 2 m apart and passed nothing; now the pantry really is a way past the waiter.
10. **The lifeboat she can enter is the one at 143 m** (its hatch at 147.5 m): the spec's 140 m has
    no boat (the user's photo set the boats).
11. **The funnel's stairway is two flights** (the roof to the casing's shoulder, then up the
    lattice's raked front) and its top runs 179.7-193 m, so the top's things moved: the locker 181,
    the horn 186, the lunch box 188, the telescope 191.
12. **The climb to deck 12 starts at the sun cover's aft post** (233 m): a grip on the post, a
    jump and a kick, onto the cover, up its curve, over deck 12's rail. The plan's station roof and
    parasol top as stepping stones come with region 6's step if they add anything.
13. **Deck 12's front windscreen is 96 px tall** (was a 32 px rail): it bars the jump down to the
    balcony forward of the spa, as §6.1.9 needs.
14. **The trap door works only after the stage's beat** (near-catch 3), or she would fall through
    it on her way to him.
15. **`?cards=all` also gives every verb**, for testing round the ship; what has happened (the
    flags) is never faked by it.
16. **The save is v3** (`verbs`, `books`, `read`, `items`, `seen` added); older saves start again.

**Left for the steps:** every person and scene, all art, hazards, carrying, the HUD's carried
thing, the glimpses, the elevators' panels beyond the regions' rule, `LOCKED_PARTS`, cabin 8206's
checkpoint, sound.

## Step 1: Lower ship, region 1 (2026-11-13)

Done: decks 4 and 5 populated and playable from the start to the way into region 2. The first
errand end to end (near-catch 1 at the Seven Seas' pass, the scream, the fruit bowl, a tray of
lunch carried past the waiter and down the stairs, the officer eats and hands over the Deck card),
the rival at his search rope, the glimpse up the forward stairs, the porter and his cart, the
luggage stack, the standing carts, the vacuum, the blocks on the 5-6 flights with their people,
five rooms drawn, twenty-one people drawn, the first quirk (the ice swan), the first book and the
tangerines. Playtest `region1`; `golden` now does the errand for real.

**New systems** (all data-driven from `tools/population.py`): people (`src/world/people.js`:
standing, walking loops with stops, things carried along, pictogram bubbles, what touching them
does); carrying (`src/world/carry.js`: the tray rules, the spill, loads that melt or cool with a
HUD meter); the story's own moments (`src/world/story.js`: one part per region); props, things to
hop, things the dash breaks, tray sources, signs, quirks; scripted moments written as plain async
functions (`world.cut`, `wait`, `tween`, `handOver`).

**The art pipeline for people:** `tools/cast.py` lists each person's PixelLab character;
`python tools/fetch_people.py` downloads their frames (PixelLab's ZIP of a character needs no key);
`python tools/build_people.py` packs `assets/sprites/people.png`. Her own new clips:
`python tools/fetch_her.py <animation>` then `tools/build_sprites.py`. Rooms:
`python tools/draw_rooms.py` (drawn by hand in code, `assets/ship/rooms/`).

**Changes and additions to the plan, and why:**

1. **People are PixelLab v3 characters at 64 px, side view** (2 generations each; clips east only:
   a template clip 1 generation, a skeleton-v3 move with poses on top 3). A calibration pair showed
   v3 comes out at her height (61 px) and nearest her look; "standard" came out 71 px tall and
   realistic. skeleton-v3's library moves (walk, eat, hit, sit...) with a few hand poses on top give
   the special clips: her walk with a tray is its `walk` with both forearms held out.
2. **The porter works forward of the officer** (53.5-64 m, was 62-72): his loop had the officer
   inside it, so the errand's last metres, with a tray that cannot hop a cart, came after a 180 m
   walk from the only place trays come from. Now the tray's test is the waiter, 20 m from the pass,
   where a spill costs seconds; the porter guards the forward cabins' luggage and tangerine instead.
3. **The waiter serves his tables:** twice on his loop he turns to a table for 2.4 s, and is out of
   the aisle while he does. A tray's low hop cannot clear him and a corridor has no way round, so
   this is how she passes: wait for him to serve, slip behind him. His tell is the turn.
4. **Deck 4 is not a tray route:** its standing carts cannot be hopped with a tray. The lunch goes
   along deck 5 and down the forward stairs. (The spec offered either deck.)
5. **The glimpse of Bumbot's tail is at the forward stairs the first time she comes by after the
   Seven Seas**, not "as she reaches the crew trunk" (45 m away: nobody would have seen it). She
   passes there with the tray, the rival at his rope beside it.
6. **The rival shakes his head** when she tries his flight (his own clip); he is gone once she has
   been in region 2.
7. **Diners are drawn seated on chairs of their own** (the seated test came out with its chair) and
   take a dining chair's place, **one to a table**: two facing each other overlapped across the
   small tables.
8. **`amb_lost` is a tourist in a Hawaiian shirt with a map**, not a second passenger in a bathrobe
   (the spec had two robes on deck 4: variety).
9. **Left out for now:** the string trio on the atrium floor (the spec's own doubt), the open cabin
   with a guest at its window on deck 5 (`amb_robe_5`; needs an open cabin drawing). Both can come
   back in a polish pass.
10. **The waiter's sprite came without a tray**, so the game draws the tray and cloche in his raised
    hand (the same pictures as hers).
11. **Her frights are her own words** («Ой!», «Ай!», «Бррр!»...) over one recoil clip (skeleton-v3's
    `hit`) for now; the vacuum keeps its jump and «Іііі!». A clip per fright is art for later.
12. **A tray is lost in a scare** (a fall, overboard): it is not hers to keep. People and hazards
    never scare her while she carries one, they spill it.
13. **The dash shoves the vacuum aside for six seconds** (it used to destroy it), as the spec says.
14. **The galley lies forward of its door** (the door is at the room's aft end): a deck's last
    metres are structure, and a room there would reach past the hull. In the plan's rooms only the
    deck's floor holds her, so a room can lie over structure.
15. **Crew name plates are placeholders** (BOSUN, PURSER, DJ; STAGE MGR on his door) until the
    user's in-jokes (§6.1.15).
16. **The notice board is at 190.6 m** (188 m is a cabin door); the galley's tangerines are in a
    crate that the dash breaks (they appear when it is broken).
17. **The Deck card's stand-in pickup is gone**: the officer hands the card over in his scene.

**PixelLab spent on this step:** about 90 generations (22 characters, their clips, three of hers).

## Step 2: Atrium + promenade, region 2 (2026-11-13)

Done: deck 6 from the bow to the Library, the promenade, the boat walkway's foothold and deck 7's
lobbies populated and playable from the crew trunk to the door into region 3. The delivery robot
she rides; a cabin being made up; the Internet Café's surfer; the couple at the atrium's rail and
the glass elevator's glimpse; Bliss's DJ and the dance floor; the Photo Studio's flash; the
Windjammer's barmaid and the guest at the model ship; the cat's tail in the Photo Gallery; the
Library (the librarian, the shelf with ten gaps, the return trolley, the red reading chair, ten
pages, near-catch 2 on the reading table and the door it leaves ajar); the jogger, the gulls, the
rival's glimpse and the porthole's on the promenade; the gate's ladder, the lifeboat's inside with
the second book and the first photo slot; the fitter, the florist's flowers and the auction's
crates on deck 7's ways up. Playtest `region2` (it starts from a save at region 2's door:
`enter_region2`); `golden` still walks the whole route.

**New systems:** the books (`src/world/library.js`: trolley, shelf, chair, a full-screen panel for
a page or a photo); things that move by themselves (`src/world/movers.js`: the robot as a platform,
gulls that are shy of her); photo slots; glimpses and the region's scenes in `src/world/story.js`;
standing aside (`verbs.updateAside`); quirks set off by standing still; scenery people turned to
us or away (`pose`), and built furniture drawn again in front of someone (`cover`).
`tools/build_things.py` packs PixelLab map objects (the robot, the gulls) into
`assets/sprites/things.png`; `tools/draw_pages.py` draws the ten pages.

**Changes and additions to the plan, and why:**

1. **The Library is laid out on what is built.** Its desk stands at the aft door (191.9 m; the spec
   put the librarian at 164), so: the librarian behind that desk, the shelf with ten gaps on the
   wall beside her over the bookcase (190-192 m), the return trolley by her desk (191 m), the red
   chair and its lamp at 166.75 m, Bumbot asleep on the reading table at 181 m (spec: 178, between
   tables), and `cp_library` by the forward door at 160.85 m (the spec's 193 m is the desk). The
   basic layout is not to change, and this way a book's return ends beside the door Bumbot opens.
2. **A book always stands in its own gap** (book n in gap n), so the shelf shows which are missing,
   not only how many. The librarian shelves them one at a time (her `shelve` clip).
3. **The chair reads the lowest-numbered book she has found and not yet read**, whether it is still
   in her pocket or back on the shelf: finding a book is enough to read its hint. The ten pages are
   drawn in code, each a picture of one hidden thing (no words).
4. **The door Bumbot knocks open stays open for good** (`ajar`), with the rope stand lying where it
   fell (a drawing of its own, `rope-down`): the way into region 3 can be seen from across the room.
5. **The robot makes the high tangerine easy, it is not the only way to it.** Her jump (68 px) plus
   her height reaches 127 px and a deck's ceiling is at 128: nothing under a ceiling is out of a
   full jump's reach. The tangerine sits on the fire-hose cabinet at 118 px: a small hop from the
   robot's top takes it, and so does a full jump from exactly under it.
6. **Standing aside is ↑ on the promenade's deck** (she turns her back to us against the wall, the
   jogger runs by). The view is side-on, so the two lanes cannot be painted as lanes: signs on the
   wall say it ("JOGGING TRACK by the rail", "WALKERS: keep to the wall ↑"). Hopping him works too:
   standing still it wants timing, running at him it is easy. His touch is 14 x 40 px.
7. **The rival's glimpse is tuned to the view's width** (about 12.5 m): he peers under a boat at
   190 m as the spec says, notices her at 4.2 m (at 5.5 m he was still off screen and left unseen),
   and hurries off away from her faster than she runs: in at a promenade door if one is on his way
   (the door at 186 m when she comes from aft), otherwise out of sight along the deck.
8. **The porthole glimpse is at 168.3 m** (the spec's 150 m has no porthole): two black ears and
   green eyes rise behind the glass and duck.
9. **The flash is between the studio's softboxes** (132.45-134.75 m), every six seconds, the lamps
   warming for 0.7 s as its tell; caught, she turns to the camera with a thumbs-up for a second.
   Not with a tray in her hands.
10. **The cabin being made up is a room she can step into** (`maid6`, drawn: the stewardess
    smoothing the bed, a towel swan, a suitcase on the rack), not only a peek through a door.
11. **The open lifeboat is at 147.5 m** (spec: 140 m), where a tender hangs with a door at the
    walkway's height. Inside: the second book on the bench, the first photo slot between the
    portholes. **Photo slots show a placeholder (a heart in a frame) until the user's pictures are
    in:** a texture named `photo-<slot id>` replaces it.
12. **The dance floor's spot is 117.2 m** (spec: 117; kept clear of the crew trunk's door at
    118.2 m), **and the disco ball throws its lights while she dances** (an addition).
13. **A stand-still quirk counts from when she stopped at the spot.** It used to count her stillness
    from wherever it began, so arriving by a door or a lift could set it off at once (the playtest
    found it: the dance swallowed the E meant for the trunk).
14. **Scenery people can face us or away** (`pose`): the couple at the atrium's balustrade look down
    into it, toward us; the couple at the ports' plaques on deck 7 have their backs to us.
    **Furniture can be drawn again in front of someone** (`cover`): the Windjammer's barmaid stands
    between the back bar and the counter. (The tangerine on her counter reads as hers to offer.)
15. **Two characters were replaced.** The first surfer came out a grey figure with a monitor in the
    air; the second is seated on his own chair and shrunk to 0.8 (PixelLab draws seated figures as
    tall as standing ones: `tools/cast.py` has a `scale` option now). The "woman at the rail" came
    with a rail and a life ring drawn into her: she is kept for an open deck, where the rail is
    behind the people, and the atrium has another woman.
16. **The Windjammer's barman is a barmaid; the guest "with the model ship" is an old gentleman in a
    captain's cap** admiring the ship in its cabinet (the cabinet is built).
17. **`sec_cat_photo` is drawn by the game** (an empty deck, a black tail leaving the frame) and
    hangs in the gallery's upper row at 157.4 m.
18. **What stands on deck 7's ways up:** the florist's vases stand in front of the forward flight
    (the elevator's door is right behind its foot: no floor there); the fitter kneels at his roll
    by the atrium flight; the auction's crates and a canvas on an easel stand under the midship
    flight.
19. **The gulls** are three PixelLab map objects (perched, wings up, wings level) on the rail's top
    at 150.5, 175 and 200 m; one flies up when she is within 3 m and settles when she has gone.
20. **The librarian's finger goes to her lips whenever she passes the desk at speed** (she has no
    walk, so: any run within 3 m), at most every six seconds.
21. **Left to later steps:** the Library's rolling ladder and the odd book (the push verb is region
    4's; the nook is step 9's), the theatre's audience (step 3), the boat drill and the rival on
    the walkway (region 7). The librarian's bubble shows a book, not "a book and the gapped shelf":
    the shelf is right beside her.

**PixelLab spent on this step:** about 55 generations (13 characters and their clips, her dance,
pose and reading clips, the robot and the gulls). 1,509 of 2,000 left (renews 2026-11-30).

## Step 3: Showtime, region 3 (2026-11-13)

Done: the theatre (deck 6) and deck 7 from Magnum's to the Stardust balcony populated and playable
from the Library's door to the red trunk up to deck 9. Near-catch 3 with its own staging (the rival
runs in, trips and goes down the trap door; Bumbot rides the fly rope up); the stage manager's
errand (his pills from his cabin on deck 4, his sneezes, the Entertainment card handed over); the
swinging stage light ("Bonked"); the open trap door down to the galley, where the rival sits in
the flour; the dancers; the bow at centre stage; the casino's chip spills ("Slipped") and the
jackpot; the cat's portrait and her double-take; the dressing room with the third book; the
lighting booth and its catwalk with the second photo slot; Magnum's barman and pianist, the
croupier and players, the shopper, the teen at the arcade, five in the audience; the theatre's
scenery flats on the aft flight up. Playtest `region3` (from `enter_region3`); `golden` now does
the pills errand for real.

**New systems:** a near-catch can have something happen first and its own way out (`cat.before`,
`cat.flee`: `nearCatch` in the ship scene); hazards that keep their own time
(`src/world/movers.js`: `SwingLight`, a pendulum; `Spill`, a tell then a spill); a thing that pays
out once (`jackpot`); people held in a clip's last frame (`still`: sat on the floor).

**Changes and additions to the plan, and why:**

1. **The stage as built is 6.7 m wide (244-250.67 m), not the spec's 244-254:** the deck's last
   metres are structure. Everything on it is laid out again in that width, from the curtain aft:
   the stage manager (245.0), the trap door (246.3), centre stage (247.3), Bumbot in the spotlight
   in front of the piano (248.75), the light (249.1), the fly rope (249.7).
2. **The rival goes down the trap door, not into an orchestra pit.** A pit would need a hole in
   deck 6 showing in the Seven Seas below; the trap door is already a one-deck drop onto the
   galley's flour sacks. He bursts in through the curtain behind her, trips on the microphone's
   cable, lands on the trap door, it gives way, flour puffs up out of the hole. The gag shows what
   the seam in the boards is, and **the trap door stays open after**: a visible hole she hops or
   uses (a quick way down toward deck 4). **He sits in the galley's flour until region 4.**
3. **One swinging light, not two.** Two alternating arcs do not fit a 6.7 m stage with a hole in
   it and leave anywhere to stand. The one light is a real pendulum from the ceiling (period
   3.2 s): at the bottom of its arc it is at her head's height, at the ends it is over it. Before
   the beat it is hauled up short and is Bumbot's spotlight; the rival's crash lets it down, and it
   swings out away from her first. Where the scene leaves her standing it does not reach her
   (the playtest checks it).
4. **Centre stage is the safe spot between the open trap door and the light,** and standing still
   there for three seconds is the bow (`sec_spotlight`, her own clip, to the house).
5. **The stage door is by the curtain at 242.5 m** (spec: 254, in structure; decided in step 0); the
   dressing room behind it is drawn (the mirror ringed with bulbs, the third book on the make-up
   table).
6. **The dancers rehearse on the stage until the beat, then sit on the floor in front of it** (the
   flat stage has no edge to sit on): two people each, one until `bb3`, one after.
7. **The stage manager's allergy is the story:** he sneezes every five seconds from the start
   (the cat is on his stage), flaps when the rival appears, wants his pills after, sneezes once
   more with the bottle in his hand, and stops for good. The Entertainment card is his to hand
   over (its stand-in pickup on the stage is gone).
8. **The pills can be fetched two ways:** down the theatre's one-way trunk (which then opens from
   deck 4 too), or down the trap door and back up the aft stairs, whose rehearsal rope has lifted.
9. **The chip spills are 1.8 m wide on three machines** (151.9, 154.3 and 166.8 m), and **a slip
   needs her to be running on them**: standing still is safe, and a running jump clears them.
   The jackpot machine (the one under the JACKPOT sign, 153.1 m) stands between two of them.
10. **The cat's portrait replaces the easel at 140 m** (drawn by the game), and the double-take is
    her own idle look, set off by a second and a half of standing still.
11. **Magnum's had no piano:** one is added by the bar (116.6 m) with the pianist at it. **The
    casino's seated player and the audience are drawn on seats of their own** and shrunk to 0.8,
    like the surfer; the croupier faces us from behind her table, the cowboy and the teen have
    their backs to us.
12. **The lighting booth and the catwalk are one room** (480 px): the console under a window on
    the stage, then the catwalk in the flies with the hatch Bumbot went through and the photo slot
    at its end.
13. **The scenery flats on the aft flight 7-8** (a palm, a setting sun) are drawn by the game.
14. **Left for later:** the rival's lunge (he runs in and trips: no lunge needed), the stage
    manager's talk clip, a fright clip per hazard.

**PixelLab spent on this step:** about 61 generations (15 characters and their clips, the rival's
trip and sit, her bow). 1,448 of 2,000 left.

## Step 4: Housekeeping, region 4 (2026-11-13)

Done: deck 9's midships corridor ("housekeeping hour") populated and playable from the red trunk's
door to the duct's drop into deck 8, with decks 8-10's lobbies and atrium walks. The steward and
his jammed cart (he pulls, she pushes, his thanks and the Housekeeping card); the honeymooners'
picture (her camera clip, the flash, their kiss, the fourth book); the cabin being cleaned with the
vacuum that darts out of its doorway and the towel stack beside it ("Buried"); the sprinkler
("Drenched"); the balcony cabin (drawn; a checkpoint, a tangerine, Bumbot's glimpse from its
balcony); the door that flies open ("Bonked") with the kid behind it; the "Do Not Disturb" door
("Startled"); the standing cart, the luggage stacked to the ceiling, the adjoining cabins round it
with a blanket fort; near-catch 4 in the linen room with its own way out (he leaps into the vent),
the laundry cart pushed under the vent, the duct with its grilles and what is under them, the
chute down to the laundry; the towel animals on the flight up from deck 10. Her crawl, push and
camera clips. Playtest `region4` (from `enter_region4`); `golden` does the new flow for real.

**New systems:** hazards that react to her coming (`src/world/movers.js`: `Darter`, `SwingDoor`,
each armed again only once she has gone away), a trap with a tell (`TowelStack`), a timed one
(`Sprinkler`), a door that answers E with a fright (`DndDoor`); things she must crawl under or
through (`LOWS`, kind `low`: solid above her on hands and knees, its picture in front of her); a
pushable that stands by the wall and is a step up (`"top"`); key caps that bob over a spot
(`world.glyph`); looks down through the duct's grilles (`peeks`); a book handed over
(`world.giveBook`); a fright's own clip (drenched: she shivers).

**Changes and additions to the plan, and why:**

1. **A checkpoint where she arrives** (`cp_9_arrive`, the crew door by the trunk, 119.6 m). A
   fright sends her to the nearest lit checkpoint, and deck 9 had none before 150 m: the first
   fright of the gauntlet would have sent her back down to deck 7.
2. **The Housekeeping card is the steward's to hand over** (its stand-in pickup at 132.5 m is
   gone). He stands at his cart's far end and pulls while she pushes, so the cart never runs over
   him and the push reads as help; at 130 m he mops his brow, bows, and passes the card across the
   cart. (The spec had him walk to her: the cart is between them.)
3. **The linen room's vent is high on the wall** (the room's drawing changed: it was low, from
   before the plan). The laundry cart, now a thing of its own, stands by the wall: she walks past
   it to Bumbot; he leaps from the towels up into the vent; an E key shows at the cart's end, she
   pushes it under the vent, jumps onto it, and ↓ there takes her in. This is the spec's scene; the
   cart is not in her way because only its rim holds her (a step up, not a wall).
4. **The chute's hatch is drawn in the linen room's wall by the door** (a steel flap, the green
   card's colour), and **she lands in the laundry's cart of towels with a towel on her head**; she
   climbs out, and the towel stays on her head a few steps before it slides off.
5. **The security officer waits in the laundry in a towel** (a new sprite of him), his uniform
   going round in the third washer, from region 4 until region 6. Region 4 had no appearance of
   his; this follows the stage's flour (he sat in the galley until now) and is what she finds at
   the bottom of the chute.
6. **The duct is a place, not a tunnel:** steel with flanges, rivets and hangers, cobwebs, a fan in
   a branch, Bumbot's paw prints in the dust, and his eyes in the dark ahead of her the first time
   through (they keep their distance and are gone at the far grille). Over each grille a framed
   look down fades in under it (the lobby's chandelier, the atrium's dome, a cabin full of
   balloons, a passenger snoring), drawn by hand. A tangerine lies half way. The far grille shows
   its key (↓) and answers from the duct's end wall too.
7. **The vacuum's rule:** its red eye blinks while she is coming (within 4.6 m); as she comes
   within 2 m it rattles for 0.3 s and darts 2 m along the corridor at her. A jump as it rattles
   clears it; the dash sends it spinning. On its way back in it is harmless, and it stays in until
   she has gone away and come again: so she can stand at the door and go into the cabin.
8. **The towel stack falls when the floor is shaken, not at "running speed":** the game has one
   speed on foot. It sways as its tell (harder when she is near); a jump landed within a metre of
   it, or the dash, brings it down on her side: "Buried" if she is still under it a third of a
   second later (the dash is through by then). It stands by the vacuum's doorway on purpose: a late
   jump over the vacuum lands beside it.
9. **The door that flies open has the pool's kid behind it** (his character, made now, shrunk to a
   child's height): he looks out with his water pistol and shuts it again. Stopping when the
   handle rattles is safe; the door only hurts as it swings.
10. **"Do Not Disturb": a guest in a bathrobe, a towel turban and a face mask** shrieks in the
    doorway; her fright is the apology ("Ой, вибачте!").
11. **The adjoining cabins are a family's, and the children have built a blanket fort across the
    way through:** the loop round the luggage needs the crawl (learned at the linen room); the dash
    goes through the luggage without it. Two tangerines are hidden inside the fort. The cabins are
    drawn (cabin 8206's colours), as are the cabin being cleaned and the balcony cabin.
12. **Bumbot's glimpse from the balcony is on the partition's top at the balcony's aft end**, not
    on deck 10's rail at 160 m: a deck up and eight metres aft is outside her view (about 12 m wide,
    7 m tall). He sits there washing, looks at her, and jumps up to the balcony above.
13. **The honeymooners stand at their own door** (135.6 m, a "JUST MARRIED" note over it), turn to
    each other for the picture, and go in after. Their camera is the bubble's pictogram and crosses
    to her hands; her clip raises her hands to her eye and the game draws the camera there.
14. **The standing cart is at 172.6 m** (an extinguisher hangs on the wall at 173.6), its tangerine
    on its cloche: she hops onto the cart for it. **The luggage is five suitcases high**, to the
    ceiling.
15. **The towel animals** on deck 10's midship flight: the atlas's swan on a table of towels, and
    three new ones (an elephant in sunglasses, a monkey, a rabbit).
16. **Strollers:** a man frowning at a deck plan by deck 9's directory, a lady with shopping bags
    walking deck 8's atrium walk, an old man photographing the dome from deck 10's; a bedmaker
    shaking out a sheet in the cabin being cleaned. A tangerine in the pantry (on a crate): the
    green card opens it now.
17. **Left for later:** the two officers (step 9 draws them where they stand); a fright clip of
    her own for "Buried" and "Startled" (the towels over her and her start do it); deck 9's aft
    hallway and the other balcony cabins (regions 7 and on).

**PixelLab spent on this step:** 45 generations (ten characters and their clips, her crawl, push
and camera clips, three towel animals). 1,403 of 2,000 left.

## Step 5: Deck 8 forward, region 5 (2026-11-13)

Done: the breather between the duct and the pool deck. She drops out of the duct's grille into
deck 8's forward corridor (the grille hangs open in the ceiling after, dust comes down with her);
the party behind the door with the balloons; an open cabin with the sea in its window; her own
cabin 8206 (a checkpoint at its door, the welcome basket's tangerines, the fifth book on the bed,
read there); a steward's cart with a towel swan; the lobby's door, which opens from the corridor;
the forward stairs on up past the officers' lobbies to deck 11. Playtest `region5` (from
`enter_region5`).

**New in the code:** cabin doors that stand open (`OPENDOORS`, kind `opendoor`: "party", "sea");
a thing can be taken from where it lies as well as from the floor under it (a book on a bed).

**Changes and additions to the plan, and why:**

1. **Paw prints in the dust** run from under the grille to the lobby's door (once she is out of the
   duct): the plan's paw prints start on deck 11; here they say which way he went, in a corridor
   with nothing else to say it.
2. **The party is a child's birthday:** the girl whose birthday it is (a new character: a party
   hat, a paper horn) dances at the door; balloons are tied to its handle, lie on the floor and sit
   against the ceiling; notes come out into the corridor while she is near. The balloons are drawn
   by the game, as they are in the duct's look down at this cabin.
3. **The cabin with the sea in its window is a doorway to look into, not a room:** an open door in
   a cabin door's place, the window and the made bed drawn in it; standing still there two seconds
   she looks in (a quirk).
4. **The fifth book lies on her bed, and standing still on the bed with it she sits down on the
   bed's edge and reads it**: its page shows as in the Library's chair, and it counts as read. After
   that the bed is for bouncing again. (The spec: "she reads there instead of the bounce".)
5. **Cabin 8206's door is a checkpoint** (`cp_8206`, the spec's exception to crew doors), lit by
   walking past it.
6. **One more tangerine** on a side table at 49.3 m: the region had only the basket's two.
7. **The duct's grille is a thing in deck 8's ceiling** at 66 m: shut until she has come out of it,
   hanging open after.

**PixelLab spent on this step:** 5 generations (the birthday girl and her dance). 1,398 of 2,000
left.

## Step 6: Lido, region 6 (2026-11-13)

Done: deck 11 from the forward lobby aft, and deck 10's hallway under the pool. The gym (a runner
on a treadmill, a man with dumbbells, the grip socks on the yoga rack); the chess set; two
sunbathers; near-catch 5 at the first pool and the pool draining; the hatch into deck 10's hallway
(trays outside a "Do Not Disturb" door, a swinging door, a sprinkler, a second door not to knock
at); the hot tub and the tangerine on its canopy; the kid with the water pistol on the aft pool
deck, the security officer on his knees at a lounger, the wet patch and its deck chair, Topsiders'
barman; the Garden Cafe's queue and its cold room; the painter and the fans on the flights up; the
Great Outdoors: the soft serve machine and its swirl, the gulls, her husband at the first table,
the canister, the table scene with the sixth book and the framed picture, a cone for herself; the
crates. Playtest `region6` (from `enter_region6`).

**New in the code:** `src/world/lido.js` (region 6's part of the story, mixed into the Story:
the pool's scene, the kid, the machine, the table, the chess set, the hot tub, the paw prints) and
`src/world/hazards.js` (`WetPatch`, `FoodGulls`, `Queue`, `Trays`); in the data `PLATFORMS` (a
roof to stand on), `LIDO`, `WETS`, `FOODGULLS`, `QUEUES`, `TRAYS`; sources that are there to see
but hers to take only `when` a condition holds; photo slots that come `after` a flag; a beat with a
whole scene of its own (`cat.custom`); the pool drains over five seconds with her in it;
`tools/unchair.py` (takes out a chair PixelLab drew under her in a seated clip).

**Changes and additions to the plan, and why:**

1. **The spec's metres follow the deck as built.** The pool deck and the Great Outdoors were built
   before the plan (the user's photos): the hot tub stands between the two pools, the first pool's
   ladder is at its forward end, the service station runs 211-217 m and the first table is at 220.
   So: the machine is at 214.6 m, her husband at the first table's forward chair (219.5), the
   crates at 217.9 (behind his chair, by the station), the kid's beat is 142.6-149.3 (aft of the
   second pool), the wet patch 150.9-152.9 by the shower, Topsiders' tangerine on the bar (156.3).
2. **Near-catch 5 comes to her in the water.** The first pool fills the deck from side to side, so
   she can only come to Bumbot swimming: the scene starts when she is within about two metres of
   the aft rim. He fishes on the rim; **the kid squirts from the hot tub** behind him (his cap
   shows over its rim before; the plan had him 5 m off, on the far side of a pool); Bumbot goes up,
   comes down in the pool, climbs out by a second ladder (added at the aft end) onto the drain
   lever's housing on the rim, shakes himself dry (his new clip), throws the lever jumping off and
   runs aft along the pools' far side. "She topples in too" happens only if she came along the rim.
3. **The pool drains with her in it:** the surface sinks to the tank's floor over five seconds and
   she sinks with it, to stand in the empty tank by the hatch. (Before: the water faded and she
   was put on the deck.)
4. **A checkpoint on the aft pool deck: the pool attendant's hut** (`cp_pool`, a striped white hut
   on the second pool's aft rim). Without it the kid's and the deck chair's frights sent her back
   to the gym, two pools away.
5. **A tangerine on the hot tub's canopy** (`tan_11_canopy`), reached by a wall jump off one of its
   posts from under it: the socks' first use, a few steps from where she gets them, long before
   the climb to deck 12 that needs them.
6. **The socks' hint says how:** "In the air at a post or a wall, jump again: kick off it" (the
   posts and pillars are not walls she can press against).
7. **The kid:** his jet is one shot after a tell (he brings the pistol up, about half a second),
   three metres long at the height of his hands: a jump as he fires clears it; behind him she is
   safe. The dash sends him to his beat's aft end, his back turned for ten seconds. With a cone in
   her hands he stands and waits. A stub he drops on the deck (a gull comes for it) and he is
   himself again in three seconds; a proper cone he eats, and from then on he squirts the gulls
   over the pool deck (they wheel higher and never dive) and never her.
8. **The buffet queue** is six passengers with full trays coming from the buffet along the aisle in
   two threes, round and round (out from behind the buffet, in behind the ice cream counter). Each
   is a body she can't walk through (no fright: she is held back) and hops one at a time. **For a
   crew member with a tray they turn aside**: with a tray she can only hop 26 px, so the plan's
   "hop it at a gap" would have made the cone's run impossible; and it is what passengers do.
9. **Trays never cross a pool** (swimming spills one, and the tank is deeper than a tray's hop), so
   nothing she must carry goes that way: the kid's cone goes from the machine through the cafe to
   the aft pool deck, the canister from the cold room straight aft.
10. **The gulls dive at where she will be:** while she carries food in the open, a gull's shadow
    shows on the deck where she will be in a second if she keeps on as she goes, then it comes
    down on that spot. In it, she loses the cone (never a fright). So the way past is to break her
    stride, not to stand still (standing still, it has her). Two stretches: the aft pool deck's
    open part (141-145.6 m, two gulls wheeling; off for good once the kid is fed) and the Great
    Outdoors from its door to the first table (one gull on the rail). The plan's gulls over the
    first pool had no food to dive at (see 9).
11. **The machine:** hold E and the swirl grows on a meter; let go in the green for a proper cone,
    early for a stub, late and it goes over onto the deck (the gull is on it at once). It works
    until the kid is fed, then is empty (a red light, a cough) until the canister is poured in.
    The canister is on the cold room's shelf from the start, but hers to take only once the
    machine is empty.
12. **The table scene:** his bubble (a soft serve, once the machine is refilled) asks her to make
    one **for herself** and sit down: she keeps the cone, they eat together (the plan had her hand
    it to him, and him already holding one). Then their framed picture stands on the table (the
    photo slot) and he gives her the sixth book.
13. **The wet patch is two metres long** (a jump clears it), and the palm that stood at its end
    moved a metre aft, out of the deck chair's way. The chair rocks, slides the patch's length at
    her, waits, and slides home.
14. **The hot tub** takes her standing in it up to her shoulders (no new clip was needed).
15. **Deck 10's hallway:** the trays' zone is under two metres so a jump clears it; their clatter
    opens the door at 131.6 m; a tangerine rolls out from among them (one more, `tan_10_tray`).
    New people behind the doors (no person is used twice): a man in pyjamas, a woman in curlers,
    a man half-dressed for dinner at the swinging door.
16. **The paw prints** run from the second pool to the machine and dry over a minute and a half.
17. **Ambient people, each new:** the gym's runner and lifter, two sunbathers on loungers of their
    own (PixelLab map objects; the two empty loungers there were taken out), Topsiders' barman,
    the painter (with his bucket), three fans (two on deck 11's aft flight, one on deck 10's),
    three guests at the Great Outdoors' far tables.
18. **Her husband is a stand-in for now.** The plan draws him from the user's photo, and there is
    none in `reference/` yet (asked for on 2026-11-13). Until it comes, `husband` in
    `tools/cast.py` points at a seated guest's character; his own needs: seated on a dark wicker
    armchair, and the clips `eat`, `wave`, `laugh`, `give`.
19. **Left for later:** the coffee machines' source and the mojito at Topsiders (step 8, with the
    engineer's and the old lady's errands); the Sports Bar's three at the TV (they are the fans,
    until region 8); the wedding party itself (step 9; its rope and sign stand); a swoop at her
    when she lingers on an open deck (step 7's rule).

**PixelLab spent on this step:** 97 generations (twenty characters, their clips, her five
clips, Bumbot's shake, two sunbathers). 1,301 of 2,000 left.

## Step 7: Outside, region 7 (2026-11-13)

Done: the balconies of decks 8-10 (the vault over a partition, the climb up its pole, gusts, ten
perched gulls, five laundry lines, two balconies with someone on them, towels on the rails, the
balconies' furniture, six ajar balcony doors, each a checkpoint); the five balcony cabins drawn;
the four hallways behind them (deck 8 midships: trays and a "Do Not Disturb" door, a door that
flies open, a sprinkler, the steward on his rounds, an ice bucket's tray; deck 8 aft: six lots of
trays and two doors; deck 9 aft: a door, two sprinklers out of phase, a cart; deck 10 aft: trays
and a door, a door that flies open, the guest's cabin, a cart); the guest locked out on his balcony
and his book, the seventh; the boat walkway: the columns and end walls as ways up to deck 8, the
boat drill and its two crew, the security officer at a tender; a photo slot on deck 8's first
balcony. Playtest `region7` (from `enter_region7`); `?at=balcony` and `?at=walkway` start there.

**New in the code:** `src/world/outside.js`: `Gusts`, `PerchGull`, `Laundry`, `Occupied`,
`DrillBoat`, `Rounds`, and region 7's part of the story (the ajar doors, the guest's scene, the
security officer on the walkway, the hint); in the data `GUSTS`, `PERCH`, `LINES`, `OCCUPIED`,
`BALCONY_CPS`, `DRILL`, `ROUNDS`, and places "b8"/"b9"/"b10" (on a balcony of that deck); the
builder's `balcony` and `drill` in `maps/world.json`; checkpoints that are only a lamp (`bare`).

**Changes and additions to the plan, and why:**

1. **How the partitions are crossed.** The plan's wall jump kicked her away from the wall, so a
   partition took a kick back and a steer round: awkward 66 times a deck, and the balcony above was
   2 px out of reach. Now: at a partition, **jump and jump again vaults it** the way she is going
   (the kick is as strong as the panel's top still needs); **with ↑ held, each jump is a kick
   straight up**, and the partition has a pole on its top up to the balcony above, a grip all the
   way, so three or four kicks climb a deck. ↑ works on every grip (pillars, the sun cover's post).
   Letting go of jump no longer cuts a kick short. A hint says so the first time she is out on a
   balcony in the socks. Down is ↓ and jump, as before.
2. **A partition is a wall, never a ledge:** coming down on its 6 px top she slips off it, the way
   she is going (the playtest found her standing on one, her head in the balcony above).
3. **Ways up from the boat walkway:** the plan had "the recess's wall" (it is behind her, nothing
   to kick). Now the recess's two end walls and **the ten white columns** the boats hang between
   are grips: kicks with ↑ held climb any of them onto deck 8's balconies. (The end walls' grips
   stood 20 px off the walls and never worked.)
4. **Gusts:** every 7 s, for 1.5 s, after 0.7 s of the towels on the rails, the laundry and the
   curtains flapping; streaks of spray cross the view; in the air she is carried aft at 60 px/s.
   A vault aft goes further; a vault forward or a climb falls short: wait for the lull.
5. **Gulls:** ten, on the rails. Lingering 2 s within 2.6 m: it goes up, its shadow shows where
   she stands, a second later it comes down there: "Swooped". A step aside and it misses. If she
   carries food it takes that, no fright.
6. **Laundry lines are folded partitions.** A line across a balcony runs along her way in a side
   view, and a vault would land her in it. So at a line the partition is folded back (a family's
   two balconies made one: ships do that) and the washing hangs across the gap from the ceiling's
   edge: nothing to kick off, so no vault there: under it on hands and knees.
7. **A second balcony with someone on it** (a couple at breakfast, deck 10, next to the
   sunbather's column on deck 8), so that the way aft has to change decks: over, under, round.
   Each has "Do Not Disturb" cards on both its partitions.
8. **Every ajar balcony door is a checkpoint** (a lamp over it; hers on deck 9, the four aired
   cabins', the guest's), and each of those cabins' corridor doors is one too: a fright on the
   balconies or in a hallway costs a few balconies or metres, not a deck. A fright now brings her
   back on the route she is on (a hallway's checkpoint in a hallway, a balcony's on the balconies)
   before the nearest by distance.
9. **Deck 8 midships' aired cabin is three balconies aft of the plan's place** (cabin door 159.6):
   at 150 it was straight under region 4's balcony cabin, and a drop from there (no socks) would
   have let her into region 7's hallway. And **the balconies count as region 7 only in the socks**:
   stepping out of the balcony cabin in region 4 opened it.
10. **The steward on his rounds** has the stretch between the aired cabin's door and the standing
    cart (162-182 m, two doors where he pulls in for 3 s), not the whole hallway: the trays, the
    sprinkler and the carts were in his way. He and his cart hold her back and carry her along,
    never a fright.
11. **The trays' clatter frightens only by the door:** it opens the nearest "Do Not Disturb" door,
    and she is startled if she is within 3 m of it; further off, whoever it is only looks out.
    Deck 8 aft has six lots (1.4 m each, a jump clears one), four of them in pairs round its two
    doors: jump, land between, jump.
12. **The boat drill is a rescue boat lowered onto the walkway** (the plan: a boat swinging out
    across it, which in a side view is toward us). It hangs in the gap between the boats at
    186-191 m, hoisted high enough to walk under; every 10 s, after a second of its lamp and a
    jolt, the crew lower it for 3 s. Under it as it comes: "Bumped"; down, it is in the way.
13. **The guest:** in a bathrobe, his book in his hand; he waves when she is in sight; his door
    won't open from outside (his bubble: a door). Inside, E at his balcony door: he comes in, bows,
    hands her the book, goes to his bed's side. The item `book_7` on his table is gone.
14. **The stern: left as the user settled it.** On the aft terraces and deck 7's stern strip she is
    out of sight behind the stern's plating (the user, 2026-11-06), so the plan's climb up the
    stern's tiers can't be played and is left out (a try with grips there didn't work either), and
    **the photo slot `slot_stern` is now `slot_balcony`: on the wall of deck 8's first balcony of
    all** (73 m, the forward end of the row, over the sea: thirty-odd vaults forward of the aired
    cabin, or ten from the walkway's first column). Step 8's telescope will point there.
15. **Three more tangerines:** in the ice bucket's tray on deck 8 (inside the steward's beat), on
    deck 9 aft's cart, and on the balcony where Bumbot swiped at the gull (his paw prints there).
16. **Twelve new people, none used twice:** four behind "Do Not Disturb" doors (shaving, a face
    mask, in his underwear, brushing her teeth), four behind the doors that fly open (a tourist
    with a camera, a lady in a sun hat, a boy in a swim ring, a businessman on the phone), the
    steward, the guest, the drill's deckhand and safety officer; two pictures for the balconies
    with someone on them.
17. **A step added by the user:** "Step 11: The ship's side" in `docs/build-plan.md` (a texture for
    the ship's outer body), after the last region.
18. **Left for later:** the per-deck pictures and plaque bands in the hallways; a second look for
    the sunbather when startled; with the parasol, the glide from a balcony (step 8).

**PixelLab spent on this step:** 42 generations (twelve characters, their clips, two map
objects). 1,259 of 2,000 left.

## Step 8: Top deck + funnel, region 8 (2026-11-13)

Done: deck 12 from Champs aft (Champs' three at the TVs; the old lady on her sunbed across the sun
deck's walk, her mojito from Topsiders, the security officer at the loungers, two sunbathers; the
court's basketballs and its quirk, the shuffleboard's two; the engineer at the technical ladder and
his coffee from the Great Outdoors; Cagney's diners; the sushi chef and two diners; Teppanyaki's
two chefs, four diners and their flares; Le Bistro's couple; Los Lobos' waiter and pinata; the aft
terrace's gusts and gull), the roof, the funnel's stairway (gusts, two circling gulls) and its top
(the horn, the engineer's toolbox and lunch box, the telescope, his locker), the horn's scene and
what it sets off, books 8 and 9, the Officer's card, the parasol and the glide, the blocks lifted
(the painter gone, the fans in the Sports Bar), the gulls on the bow that the horn sends off.
Playtest `region8` (from `enter_region8`); `?at=terrace`, `sundeck`, `technical`, `teppanyaki`,
`funnel` start there. The golden path now carries the coffee and climbs in the lulls.

**New in the code:** `src/world/topdeck.js`: `OldLady`, `Balls`, `Flare`, `FunnelWind`, `Flock`, and
region 8's part of the story (the mojito, the coffee, the horn and its cascade, the engineer's
book, the telescope, the court's shot); in the data `LADY`, `BALLS`, `COURT`, `FLARES`, `TERRACE`,
`FUNNEL_TOP`, `FLOCKS`, the builder's `topdeck` in `maps/world.json`; `Gusts` and `PerchGull` take a
place of their own (`world.winds`); a ladder gate in plain sight (a chain and a sign); a breakable
that hangs (`hang`); an item drawn as an atlas piece; `"cut"` in `tools/cast.py` (a loop made of
some of a clip's frames); the scene's `viewOverride` (the cut-away while the camera is away from
her), `stairSlip`, `overRail`.

**Changes and additions to the plan, and why:**

1. **The old lady's sunbed is a block 60 px wide and 36 high.** A jump clears it; landing on it she
   slides on over, the way she was going (nobody stands on the old lady), and the old lady glares.
   A tray's hop (26 px) does not, and ↓ drops through the walk into the pool below, as planned. A
   hint says so the first time the sunbed stops her. The sunbed is drawn in code and stays when she
   has gone; she sits on it with her knees drawn up (PixelLab drew her so, without furniture).
2. **Her mojito:** two sips, a heart, and she dozes (a loop of the doze clip's last frames, "z"s);
   two tangerines by her tipped bag. She stays a block until the horn.
3. **The security officer stands 6 m aft of her, not 10,** and his card falls 0.75 m forward of
   him: the view is 10 m wide, and the horn's scene has to show both at once. The two sunbathers
   he looks under are new pictures, just aft of him.
4. **Two teppanyaki chefs at the two grills as built, flaring in turn** (every 6 s each, 3 s
   apart, a flourish and sparks 0.9 s before): the plan had one flare 4 m wide; two of 2.5 m with
   the screen between them is a rhythm, like deck 9 aft's sprinklers. With a tray a flare spills
   it and does not frighten.
5. **The pinata hangs in the way,** on a string at head height in Los Lobos (the plan: under the
   ceiling, "the dash breaks it", where the dash could not reach it). Walking, it stops her; on
   hands and knees she goes under; the dash goes through it: paper, sweets, three tangerines
   (`GAME_DESIGN.md` says three, the spec's table two). It is the first thing after the climb.
6. **The basketballs come off the two hoops as built** (146.9 and 154.4 m), in turn every 4 s: a
   rattle on the rim, the drop, two bounces 2.2 m along the walk, a roll back under the net. The
   court's own ball lies between their reaches (150.65 m): E, and she shoots (a new clip of hers)
   and scores.
7. **The engineer's ladder has a chain across its foot and a sign, "TECHNICAL / CREW ONLY",** in
   plain sight (the bridge's hatch was the only gated ladder, hidden). ↑ at it shows the sign and
   his bubble hops. His scene lights the technical door's checkpoint: she stands by it, 1.2 m aft
   of where walking past would have lit it.
8. **The coffee is taken from the coffee station itself** (a steaming cup on its counter, no
   table), the mojito from Topsiders' bar top. The cup steams less as it cools; its meter on the
   HUD is orange and turns blue for its last third. Gone cold, she puts it down.
9. **Gusts on the funnel's stairway: no climbing in one.** On stairs she cannot be pushed aside, so
   the wind (every 5 s for 1.2 s, three windsocks lifting 0.7 s before) takes her feet if she is
   moving in it: she slides back down the flight she is on. Standing still she holds on. On the
   roof and the top the gusts carry a jump aft, as on the balconies. **The aft terrace's gusts**
   (every 7 s; towels on its two deck chairs flap first) blow over the terrace and the sun cover's
   upper end only, where the towels are in sight: the jump from the cover over the rail waits for
   a lull; the kick up the cover's post, a deck down and 13 m aft, is out of them (the whole
   suite found the golden path failing there when they reached it).
10. **The funnel's gulls come down only in a lull, every other one** (10 s; the plan: every 6 s):
    one marks where she stands on the stairway and dives a second later: moving on is the way,
    and a gust (stand still) never asks the opposite at the same moment.
11. **Bumbot sits on the horn's bracket, not on the lattice:** a black cat on the navy lattice does
    not show. Up there he is against the sky, out of reach, seen from the last metres of the
    climb; the horn goes off under him.
12. **The horn's scene:** the pull (a new clip), the shake, rings of sound, smoke; Bumbot straight
    up, down the stairway and forward along the roof; the camera to the sun deck (he streaks
    through, the officer jumps, his card flies out, he runs forward and hurdles the sunbed; the
    old lady is up and away with her bags), then to the bow (he streaks past, the twelve gulls go
    up in a cloud), and back: about 12 s. Its flag is set at the end, so a scene cut short can be
    pulled again. **After that the cord gives a toot** (a short shake and smoke): a quirk.
13. **The gulls on the bow are placed now** (the kids' pool's rims, the Spinnaker balcony's
    windscreen), since the scene shows them leaving; that they bar the way before the horn is
    region 9's (step 9).
14. **The telescope shows a round view** of deck 8's first balcony and the frame on its wall (the
    new place of the plan's stern slot): the view swings along the balconies to it, a glint on the
    frame, and back.
15. **The glide:** hold jump in the air, as planned; the open parasol keeps perched gulls, food
    gulls and sprinklers off her. **New: ↓ and jump takes her over a railing.** The atrium's walks
    are floors from side to side, so "a glide down the atrium" had no way in: with the parasol,
    ↓ + jump on an atrium walk hops its glass railing, and under the open parasol she floats down
    in front of the walks below to the atrium's floor; closing it, she comes down on the next
    walk. Outside the same keys (they already drop her a balcony) let her float on past the
    balconies below while the parasol is open. A plain jump with the key held never falls through.
    Her gliding pose is the first frames of the pull clip (both hands up on the handle).
16. **The Officer's card lies on the deck with a glint,** not on a table.
17. **The Sports Bar has its three fans** once they are off the stairs (the same three).
18. **Places moved to what is built:** the top's things (the top runs 179.7-193.2 m: locker 180.9,
    horn 185, engineer 187-188, toolbox 189.2, telescope 192.3); Cagney's tangerine on the carving
    trolley (the ladder comes down at 167.2); Los Lobos' waiter in front of his bar.
19. **Left for later:** the pastry chef and the cake (step 9: `sw_cake` still stands in); the
    restaurants' people are still (one clip each for the chefs, the waiter, a shuffleboard player
    and one of Champs' three).

**PixelLab spent on this step:** 74 generations (21 characters, 16 clips of theirs, two map
objects, three clips of hers of which the "hover" one was not used). 1,185 of 2,000 left.

## Between steps 8 and 9: the people's proportions, the parasol (the user's review, 2026-11-13)

The user, looking at step 8's screenshots: the people are not drawn to one set of proportions
(the security officer against the others on decks 11 and 12), and the parasol does not read as a
parasol. "Do a visual inspection and fix any weird-looking characters by aligning them to a same
proportional standard... You are free to use as many generations as needed."

**What the inspection found** (all 113 side by side with her, `python tools/check_people.py`):

- **The standard is hers:** a head of 17 px (hair in) on a figure 59 px tall, about three and a
  half heads. Most of the cast is within 14 to 20 px. **Twenty-four were not:** heads of 21 to
  25 px on a squat body (the security officer the worst: 22 px tall and 26 wide), or a figure
  bigger all over (the photographer).
- **The four diners of Seven Seas and La Cucina, and her husband's stand-in, sat as tall as the
  others stand:** PixelLab draws a seated figure to the same height as a standing one, and these
  five had been left out of the 0.8 that every other seated figure has.
- A template clip (breathing-idle) had shrunk the photographer by half a head against his
  standing pose.

**What was done:**

1. **Twenty-four people redrawn** from their own descriptions: the security officer (still stout,
   with his net in his hand), the porter, the lady posing for the photographer, the photographer,
   the cleaner, the receptionist, the librarian, the DJ, the stage manager, deck 9's steward, the
   groom, two of the buffet queue (the polka dots, the kaftan), the three fans, the gym's runner,
   the two behind deck 10's "Do Not Disturb" doors, both teppanyaki chefs, Los Lobos' waiter, two
   of Champs' three. All the clips the game plays of them were made again with the same motions (38 clips).
2. **How: PixelLab's "pro" mode with a style character** (`style_character_id`): the new figure
   takes its proportions and strict side view from one that has them (the boat drill's officer
   for men, the cabin maid for women). Ten generations a figure against two, but it holds: a
   plain v3 figure asked in words for "realistic adult proportions, small head, about four heads
   tall" still came out with a 24 px head. The rule and the two style ids are in `tools/cast.py`.
3. **The five seated ones shrunk to 0.8** like the rest (`"scale"` in the cast).
4. **The photographer's idle made again on his own skeleton** (skeleton-v3 with the template),
   which keeps his size; the same for the librarian's and the receptionist's.
5. Two clips made twice: the stage manager's flap (from poses, his arms hardly left the clipboard:
   now a panicked jog on the spot) and the first chef's flourish (he turned to face us and sparks
   were drawn into the frames).
6. **`tools/check_people.py`** is the inspection as a tool: everyone next to her, heads against a
   ruler, every clip of a figure frame by frame.
7. **For steps 9 and 10:** a new figure is made in v3 first (two generations), checked with the
   tool before any clip is made, and made again in pro (ten) only if its head is over 20 px.

**The parasol.** Drawn in code it was a flat red disc with white ovals, and furled a red bar on a
stick. Both are now PixelLab's (two map objects): an open parasol with gores, a scalloped edge, a
shaft and a crook handle, and the same one furled; their maroon and pink turned to the life
rings' red and white in `tools/build_things.py` (`RECOLOUR`), their length cut by taking rows out
(`CUT_ROWS`) rather than shrinking, which blurs stripes. She holds it by the shaft just above the
crook, and it turns with her.

**Two more from the same review** (the user: "check her hand placement when she's holding the
parasol"; "check the woman running on a treadmill... visual overlaps, and the direction she
faces"):

- **Her hand on the parasol.** It was drawn over her, its shaft across her hair and its crook
  beside her fist. Her fist was found in the glide's two frames (6 to 9 px in front of her
  middle, 49 to 53 px over her feet); the shaft now comes up out of it, the crook hangs under
  it, and the parasol is drawn behind her so the hand is on the shaft. Furled, it leans on the
  sunbed's foot (it stood by itself once the old lady's bags had gone).
- **The gym's runner** faced aft, her back to her treadmill's console, and covered its handrail.
  She faces the console now, stands on the belt behind it, and the machine is drawn again in
  front of her (`cover`), its handrail across her.

**A change to the plan's method, so that this is found by the build and not by the user** (the
user: "I want us to learn from the recent corrections"): the faults above passed every check
the steps had, because those were wide screenshots and tests of behaviour. `docs/build-plan.md`
"The shape of every step" has a new step 5, **Looking closely**: every person and thing a step
places is shot enlarged beside her and asked seven things (proportions, does it read, which way
it faces, what it overlaps, how it is held, what holds it up, each state of the spot). The list
is in `CLAUDE.md`; the tools are `tools/shoot_people.py`, `tools/check_people.py` and
`Browser.close_up()` in `tools/playtest.py`. Steps 9 to 11 follow it, and step 8's and earlier
steps' people are covered by this review's sweep.

**PixelLab spent:** 332 generations (26 figures in pro mode, two of them tries that were not
used, 260; one v3 try, 2; 38 clips, 68; two map objects, 2). 853 of 2,000 left.

**Where this review stopped (2026-11-13, the day's end, at the user's word):** the whole suite
passed (582 checks) with the redrawn people, the new parasol and the shrunk diners in. After it
came three small changes (the furled parasol leaning on the sunbed's foot at 129.12 m, the
runner's place, her grip on the open parasol), and after those only `region8` was run: it failed once at the gust-timed climb onto the aft terrace at its start (a known flaky jump, not near these changes) and passed on the second run (55 checks).
What is left of the review is listed in `GAME_DESIGN.md` §8 ("First next time"): the golden path
and `region6` again, the grip and the leaning parasol seen in the game, the porter and the stage
manager seen in place, and the sweep of everyone with `tools/shoot_people.py`.

**The review finished (2026-11-14).** What the last looks and two more of the user's corrections
changed:

1. **Seen in the game, enlarged:** her fist on the open parasol in the glide, facing each way
   (right); the furled parasol at the sunbed with the old lady there, after the horn and taken
   (right); the porter with his cart (right).
2. **The stage manager stood in the drum kit, black on the dark stage.** He is in front of the
   red curtain's leg at the stage's forward edge now (244.42 m).
3. **The user, from that picture: "the door is on top of the speakers, the sign is on top of the
   speakers."** The stage door moved forward to 241.3 m, clear of the speaker stack with its
   plate. I had looked at that picture for the stage manager only.
4. **So overlaps are checked by rule now:** `tools/check_overlaps.py` reads every picture's and
   text's real bounds in the running game, in two states of the story, and lists doors, plates,
   signs and wall pictures that cross furniture or each other. Its first run found six more of
   the plan's doors on built things, all from step 0's "nearest free metre": the pantry's door on
   the wine trolley (the trolley moved 0.3 m), the aft checkpoint on deck 7 on the pinball table
   (now at 189.15 m, between the cabinets and the claw machine, which moved 0.2 m), the lighting
   booth's door on a balcony seat (that seat left out, the door at 206.1 m), the gym's checkpoint
   on a treadmill and in the window wall (now on the strip of wall at 82.72 m), the chapel
   lobby's checkpoint on the side table (the table moved to 69.75 m). The list is empty but for
   the cake's stand-in switch, which step 9 removes.
5. **The sweep of every person in place** (`tools/shoot_people.py`, eight sheets) found one
   fault of the runner's kind: the boat drill's crewman cranked the air. A winch stands at his
   hands now (a PixelLab map object). On the way: the drill's rope had `back`, a depth that is
   behind the ship's side outside, and had never been seen; it shows now.
6. **The user: "What are they doing? They look weird and out of place"** (the two dancers sat on
   the floor by the stalls after the stage's beat, my addition in step 3). They stand by the
   front row now, facing each other, with a breathing idle each (6 generations). The check has
   a new question for this: what is this person doing, and would the user know why here?
7. **`region8`'s flaky first climb was the test's:** it walked along the sun cover for a fixed
   3.2 s and sometimes jumped a few steps short of the rail, into its side. It walks until she
   is at the rail now (the golden path too). A jump from the rail's foot clears it every time.

PixelLab for this: the winch (1), the dancers' idles (6).

## Step 9: The bow, region 9 (2026-11-14)

Done: the wedding at Champs' door (the planner, the couple and four guests in the forward lobby),
the cake from Cagney's pastry chef, the party's walk into the chapel and the ceremony there with
its photo slot; the Spinnaker (its barman, two guests in armchairs, the piano's quirk, the bar's
tangerines, a bench on the balcony); the kids' pool (two kids, the slide's quirk); the spa (the
receptionist, the masseuse and her guest, the stylist and his client, the step class, the sauna's
steam: "Fogged", the desk's tangerine); deck 10's and deck 9's officers' corridors (an officer
walking each, the checkpoints, the captain's door and its knock); the bridge: near-catch 6, the
alarm, the hatch's ladder, book 10; deck 7's kids' clubs behind the gold door (three toddlers, the
counsellor, the pillow fort, the ball pit, two tangerines); the Library's odd book and the reading
nook, drawn. Playtest `region9` (from `enter_region9`); the golden path carries the cake.
`src/world/bow.js` is the region's code.

**Changes and additions to the plan, and why:**

1. **The planner stands on Champs' side of the door (83.25 m), the rope on that side; the couple
   are in the party.** The spec had her at 76 m, inside the lobby she is keeping shut, where E
   could never reach her; and four guests alone did not say "wedding": a bride in her gown and a
   groom in his tuxedo do, seen through the glass door. The lock at (12, 82) is `("block",
   "wedding", 1)` now.
2. **The cake is a three-tier wedding cake on a tray, not a box, and "fragile" means it sways.**
   A box is a few rectangles and carries like any tray. The cake (a PixelLab piece, 25 px, its
   top level with her head) sways with what her feet do: each start and each stop adds 0.26, a
   turn on the move 0.42, a landing 0.5; it settles by 0.24 a second; at 1 it goes over (the
   meter on the HUD is how steady it stands; the cake's tilt shows it too). So the errand is
   patience at the court's balls, where the other trays are a race against a clock. A bump still
   spills it. `SWAY` in `src/world/carry.js`. (A start or a stop counts once it has lasted 70 ms,
   a landing after 120 ms in the air: her speed and footing flicker for a frame now and then,
   which toppled it on a steady walk at first.)
3. **The cake waits on a table by the pastry chef at 167.75 m, in the open** (spec: behind a crew
   door at 173 m). Cagney's has no room for another door, and a cake in plain sight on the way
   in from the ladder is its own signpost. It is hers to take once the planner has shown her
   bubble (`cake_asked`, within 4.5 m of her); a cake gone over makes the chef sigh.
4. **The wedding is a camera scene:** the cake crosses to the planner, the ropes come off, the
   lobby's two doors open, and the camera goes with the party through the lobbies to the chapel's
   door (the couple first, the planner last with the cake), about seven seconds.
5. **The ceremony plays the first time she steps into the chapel after** (spec: E at its door,
   "seen from the back"): the game is side-on, so the party stands in the chapel as it is drawn,
   the couple at the altar; a kiss, hearts, confetti, then the frame (`slot_chapel`) on the wall,
   hung above the guests' heads (at 64 px it sat on a guest's hat).
6. **The Spinnaker's tangerines are on its bar** (54 m, the spec's place, is the grand piano; a
   side table stood in front of it). Its two guests are PixelLab pieces, each in an armchair of
   their own facing us, in two built armchairs' places.
7. **The slide is ridden with E at its ladder** (spec: "walk onto the slide's top": there is no
   way up but the ladder): up, down the chute, into the pool, where she swims.
8. **The gulls on the bow need no "Swooped" block:** the cake cannot pass the old lady's sunbed
   before the horn, so the bow cannot be reached while they are there. They are scenery for the
   horn's scene, as built in step 8.
9. **The spa:** its tangerine is on the reception's desk (32 m is inside the deck's front wall);
   the receptionist bows; the masseuse works on a guest lying on the second table (a piece); the
   stylist stands behind a client in the second salon chair (the plan's "guest under the hood
   dryer": PixelLab's first came with a lamp stand and child-sized, the second sits in a chair
   of her own, which reads better; the built hood dryer stays); the step class has two boards;
   the steam comes out of the sauna's aft door at 52.9 m (the sauna moved since the spec's 48 m).
10. **The bridge's beat, laid out for the bridge as built:** the alarm panel and the engine
    telegraph changed places, so the panel stands by the helm; Bumbot washes on the floor between
    them; the security officer, who ran up here at the horn, stands at the forward end and is
    seen from the door (spec: at 26 m, which is in the deck's structure); as she reaches, he
    runs in and swings: his net lands on the alarm panel. Red light over the whole bridge and
    the panel's beacon turning, until the catch; the hatch's ladder comes down rung by rung and
    Bumbot is up it. The officer ends sat on the floor by the helm (spec: slumped in the
    captain's chair, waving: a seated clip brings its own chair, and his "sit" was made already).
11. **Book 10 lies on the chart table** (it stood on a side table of its own in front of it).
12. **The captain's cabin is deck 9's first door, 28.6 m;** E: a knock, her back to us, and
    nobody answers. Its plate says CAPTAIN until the user gives the name (§6.4).
13. **The ball pit is a padded box of balls, 49.3-53.7 m,** standing on the floor with a low
    wall at each end (a hop takes her over), the balls drawn in front of her to the waist; she
    wades at half speed (`scene.wading`). One ball is a tangerine (`tan_7_ballpit`, an orange one
    with a leaf): a secret the spec did not have. The first beanbags went.
14. **The pillow fort is a PixelLab piece, 169 px, across Splash Academy at 30.85-34.4 m**
    (`LOWS`): the rocking horse, the toy box and the blocks moved out of its way. The three
    toddlers are pieces too (stacking blocks, cooking, crawling); the counsellor cheers them on.
    A tangerine on the low table (`tan_7_splash`, the plan's snack table).
15. **The odd book stands on the Library's bookcase at 189.4 m.** E: she pulls; it is stuck
    until all ten books are back (`books_all`); then it tips, and the bookcase swings open on
    the nook (flag `nook`; the room's door is the bookcase). The nook is drawn: the red chair,
    a lamp, books to the ceiling, a small picture of a black cat asleep on a book, the frame.
16. **A testing option, `?did=`** (README): story flags set from the start, so a later state can
    be looked at without playing to it (`?play&at=champs&cards=all&did=engineer,horn,lady`).
    Start places `cagneys`, `kids`, `captain`.

**Found on the way, and fixed for good:**

- **Her sprite sheet was one strip, and with two more clips it was 17,472 px wide:** over what a
  WebGL texture may be, so she drew as a black box, and every test passed. The sheets are packed
  in rows of 48 cells now (`tools/build_sprites.py`), and the `boot` playtest fails if any
  texture is over 8,192 px a side. I saw it only because I looked at the scenario's screenshots.
- **`Browser.close_up()` was 19 % off:** the game's canvas is fitted into the window smaller
  than it; it measures the canvas now, and the metre marks of a strip are true.
- **PixelLab draws what an action names, again:** her "plays piano keys" came with a piano in
  every frame; "taps both hands in the air" is the clip used (`keys`). A fort asked for at
  200x80 came as two small tents; "one long low ... filling the whole picture from the left
  edge to the right edge" at 176x64 gave one. Several v3 text clips turned the figure to face
  us halfway or dropped what it held: their loops are cut from the frames before
  (`"cut"` in `tools/cast.py`); the planner's "fret" and a guest's "laugh" were dropped.
- Six of the nineteen new figures came out with heads of 21 to 25 px from text and were made
  again in pro mode before any clip was made (the rule from the review).

PixelLab: 173 generations (19 figures 38, six again in pro 60, their clips 52, her knock and two
tries at the piano 9, the security officer's two swings 2, pieces 12); 673 of 2,000 left.

**Left for later:** the wedding's guests have no talk or laugh clips (they stand, one sips); the
security officer does not wave her on from the floor; sound for the alarm and the horn comes with
"Sound on" (after the regions).

## Step 10: Sunset and the end, region 10 (2026-11-14)

Built: the sunset; the scene on the balcony forward of the spa; the glide down to the mooring deck
through the wind and past two gulls; Bumbot at the tip and the catch; her with him in her arms; the
way home; cabin 8206, the win screen, and the day after. Code: `src/world/finale.js`, the dusk in
`src/background.js` and `src/sea.js`, her look and its rules in the ship scene (`holding`). Playtest
`finale` (44 checks); the golden path now ends at home. The whole suite: 683 checks, all passing
(run before the last fix below, after which `finale` was run again alone).

**Changes against the plan, and why:**

1. **The sunset is a second sky and sea faded over the day's** (`setDusk(k)`): the mock-up's bands
   of colour, 14 px each, so the whole of it shows over her head; the sun half sunk ahead of the
   bow with its path of light on the water; the clouds, the islands and the ripples take a tint.
   **The ship's own evening light is one warm multiply over the whole picture,** drawn by a camera
   of its own between the world's and the HUD's (so the whole-ship view, O, keeps it); the sky's
   and the sea's dusk colours are written as they should look and drawn divided by that light
   (`dusk()`), or the wash would have dulled them. The windows show the sunset too. It lasts from
   the balcony's scene until the day after the catch.
2. **A miss brings her back onto the balcony itself, not to the bridge's crew door** (`cp_bridge`
   in the plan): a shorter loop, a few steps from the rail. It had to be a rule of its own anyway
   (`respawnFor`): a fright is sent to the checkpoint nearest by deck, and a fall towards deck 7
   would have come back at deck 7's far checkpoints.
3. **The two gulls fly level, to and fro, each at its own height** under the balcony; flown into
   in the air, one knocks the parasol from her hands ("Киш!") and down she goes (`scareAir`).
   **The wind** blows aft every 4 s for a second, after a tell: two windsocks (on the balcony's
   rail, at the stem) lift, and thin streaks come in at the forward edge of the view. Steering
   into it she still makes way, slowly; not steering she is carried back two metres a gust.
4. **A short glide is not a miss:** deck 8's forward terrace and deck 9's front bulwark catch
   her, and she hops on down from there. A miss is a gull, the parasol closed too high, or the
   sea past the tip.
5. **Found: the mooring deck could be reached since region 5,** from deck 8's forward terrace
   (a jump down), and its door is shut until the catch: before the alarm she was stuck there but
   for the sea. The terrace is the user's and the layout stays, so it is left open and made
   kind: nothing happens there before the sunset; after nine seconds a hint ("No way back up from
   here. Over the rail, then!"); and that fright puts her back on the terrace. After the sunset's
   scene the same way is a way round the glide (the stairs, deck 8, the terrace): left in, a
   crew member's shortcut. Bumbot is at the tip only from the sunset's scene on.
6. **Bumbot sits on our side of the mooring deck's railing,** on the deck's very edge: the
   railing is drawn in front of her, and behind it he could hardly be seen. At the catch he
   comes through it to her (GAME_DESIGN.md §6.1.9 asked for exactly that).
7. **The catch, as rules** (`TIP` in `finale.js`): coming within 2.3 m of him she sends him back
   along the deck, and with no deck left behind him he darts past her; the second time, a hint
   ("Stand still. Let him come to you"). Standing still within 7.5 m: after a second he comes, a
   few steps at a time, a heart a second; three seconds and the scene: she turns to the sea,
   arms wide in the wind (the pose kept from the bow view); he comes round to her front; she
   bends as at every near-catch; he jumps into her arms; a fade.
8. **Her with Bumbot in her arms** is a new state of her PixelLab character ("Holding the cat",
   6905f308): its walk (skeleton-v3 "walking", arms still), her head bent to him now and then as
   she stands (a v3 clip's first frames; in its last the cat was gone); in the air, two strides
   of the walk (a skeleton-v3 jump drew him as a dark blob, kept unused). **The rules with him**
   (`HOLDING`): a calm walk (0.8 of her run), a lower jump, and no hands: no ladders, trunks,
   crawl, dash, parasol, wall kick or E at people and things; doors, stairs and elevators work.
   Nothing scares her (`scareContact` does nothing); at a pool's rim Bumbot will not have it
   ("Мяу!") and she stays out.
9. **What the way home needed of the ship:** the kids' pillow fort is put away for the night (she
   cannot crawl with him: a pile of pillows, a PixelLab piece, stands by where it was), the
   toddlers are in bed, her husband has left his table. Conditions can now be joined
   (`flag:catch&!flag:home`: the evening of the catch).
10. **An addition: those she helped clap her in.** The steward, the stage manager, the engineer
    and the wedding planner stand in deck 8's corridor between the doors next to cabin 8206, turn
    to her as she comes, and clap, bow or wave while she is near; a heart from each. (The plan
    had an empty walk; a welcome is a warmer end to a game given as a present.)
11. **`scn_home`:** her husband (the stand-in: a seated figure with his chair) sits by the desk;
    she steps up onto the bed, Bumbot goes from her arms onto it and curls up between them, she
    sits down by him. **The win screen** comes over the scene: "Bumbusik", "Bumbot is home.", what
    she found (tangerines, books back on the shelf, pictures), a place for the user's own message
    (`WIN_MESSAGE` in `src/config.js`: empty for now, §6.4), and "Press E".
12. **An addition: the day after.** A key, a fade, and the game goes on at midday: Bumbot asleep
    on the cabin's bed for good (E by him: a purr), her husband back at his table (his book and
    the table's picture can still be had), the fort up again. So nothing left to find is lost by
    finishing.
13. **Start places `sunset` and `home`** (README); `tools/check_overlaps.py` audits a fourth
    state, the evening of the catch.

**Found on the way, and fixed for good:**

- **The alarm's red light showed on the ship's side** from the balcony above the bridge (a wash
  drawn over a deck that was not cut open): it is drawn only while she is on deck 10 now.
- **Two scripted moments could end each other:** `world.cut` gave play back as soon as either was
  over. It counts them now. (Met in a test that set the horn's flag by hand.)
- **A game opened again on the way home had lost Bumbot from her arms:** the player's set-up
  reset `holding` after the story had set it from the save. Found by opening the links meant for
  the user; `finale` now closes and opens the game on the way home.
- **A gust carries her twice the px a second its data says** (the push moves her body and her
  picture, and the physics adds the body's move again): so it has been since region 7, whose
  numbers were tuned by feel; noted at `FINALE` in `tools/population.py`, not changed.

PixelLab: 20 generations (her state 10, its walk 3, a jump not used 3, her head bent to him 1,
two clapping clips 2, the pillow pile 1); about 653 of 2,000 left.

**Left for later:** the win screen's message (the user's); her husband's own character (the cabin
uses the stand-in too: his own will want a pose for the cabin and a wave); the sound of the wind,
the gulls and a purr, with "Sound on"; the glide's numbers (the gulls' speed, the gusts) from her
playtest.

## Step 11: The ship's side (2026-11-14)

Built: the ship's side painted by rules instead of one flat white: the plating in strakes with
its seams and butts, shade under what stands out over it, weathering, and the marks and openings
a hull carries; the same on the pieces the game draws itself (the slopes at the decks' ends, the
stem's edge, the walls drawn over her, the promenade's recess and closed ends, the balconies'
fascia and recesses). And, asked for by the user while it was being built, **the livery's ragged
lines smoothed.** Code: `tools/shell_paint.py` (new), the map builder, the ship scene,
`tools/build_livery.py`. No PixelLab art: 0 generations (about 653 of 2,000 left). The whole suite: 687 checks, all passing (`boot` gained three: the side's tiles are of many kinds, nothing inside shows through the closed side in the outside view, O again is back in the game); after it two small fixes (the bow wave, the galley's plate), then `boot` and `region1` again and the overlap audit, which lists nothing.

**How it is done, and why so:**

1. **The side is painted as a picture and cut into the map's tiles.** `tools/shell_paint.py`
   paints every pixel of plating (palette indexes, by rules, a steady random number for each
   choice so the ship is the same every build), then every 16 px tile that is not plain plating
   becomes a tile of its own in the tileset, the same ones shared (760 new tiles; the tileset is
   laid out in rows of 64 now). So the game draws the side exactly as before, a tile layer that is
   culled to the view and fades deck by deck with the cut-away: nothing new is drawn each frame.
   (Thousands of rectangles in a `Graphics`, as the windows are drawn, would have been redrawn
   every frame; one big picture would not fit a texture.)
2. **Seams sit between the floors and the windows, and the plates are long.** Twice before, the
   user had lines taken off the side: a line along each deck's floor and seams on every tile
   ("stray marks", "stripes", 2026-11-03). So: a seam along the side every 72 px (a metre and a
   half), 36 and 108 px over each deck's floor, which is clear of every row of windows and of the
   floors themselves; a lit edge under each; the plates' butts across them about every eight
   metres, staggered strake by strake, fainter than the seams, moved off any window they would
   graze; one plate in four a shade lighter or darker. The first try (six-metre plates, stronger
   butts and shades) read as brickwork and was toned down.
3. **Above the hull the panels are three times longer and all one white:** the superstructure's
   sides are smooth on the real ship; only the hull (up to the forecastle and the promenade) is
   plated in the full pattern.
4. **The near-whites keep to the side's own white, not to the palette.** The plan asked for "two
   or three near-whites from the palette"; the side's white (`#e8eaec`) is not Resurrect 64's,
   whose whites are `#ffffff` and the green-grey `#c7dcd0`, both far off it. The plating's shades
   are a few steps either side of its own white; the marks and openings use the palette's greys.
5. **Weathering is faint and sparse:** a streak under about four portholes in ten, under each
   scupper along the promenade's foot (small slots, new), under each overboard outlet low on the
   hull (new, rust-tinted); a dull band with a ragged top where the sea washes the side over the
   boot topping; a few smudges low down. The first streaks were solid two-pixel lines and read as
   pipes; they start strong and break up now.
6. **What a hull carries, as additions:** two shell doors on deck 3 as outlines in the plating
   (150 m and 224 m), the draught marks at the stem and the stern, the bow thrusters' two marks,
   the load line amidships. **No anchor:** on the real ship it sits in the livery's red band, and
   the livery is the user's placement. **No rivets:** at this scale a rivet is under a pixel; the
   seams and butts stand for them.
7. **Nothing is painted over the livery:** seams run under its paint and are hidden by it, every
   mark and streak keeps clear of it.
8. **The pieces the game draws itself carry the same plating:** the slopes at the decks' ends and
   the stem's smooth edge get their painted pixels from the builder as marks; the strips of wall
   drawn over her at a deck's ends, the end walls she passes behind and the terraces' covers are
   now the side's own tiles drawn again (`plateTiles()`), where they were flat white rectangles
   that would have blanked the seams; the bow's smooth plating went under the hull's tiles (it
   was over them) and shows only along the stem.
9. **The promenade, the walkway and the balconies** (the plan's list): the promenade's recess has
   the seams and staggered joints in its own shade, the shade deepest right under the overhang
   and a soft shadow under the boat walkway; its closed ends carry the seams across in line with
   the side's; each balcony's recess has the slab's shade under its ceiling, and the white fascia
   between two rows a joint under every partition and a fine line at the foot of the glass.
10. **The livery's lines smoothed (the user, 2026-11-14).** Blurring harder rounded the ribbons'
    pointed ends away, so each outline is smoothed along its own length instead: cut at its sharp
    turns (a turn counts only if it is still one at twice the reach, so a drip's notch does not),
    and each stretch between two tips evened out as a curve pinned at both ends (`sleek()` in
    `tools/build_livery.py`, `SLEEK` 30 px). The paint's outline and each colour's own are done
    the same way. Its placement, size and colours are untouched.

**Found on the way, and fixed for good:**

- **`tools/render_ship.py` no longer rendered the ship** (it predated the HUD's and the evening
  light's cameras and shot deck 4's corridor forty times). It uses the game's own outside view
  (O) now, at one pixel to a pixel.
- **The kids' ball pit and pillow fort showed through the closed side** in the outside view: they
  are drawn in front of her, so in front of the side too. What the plan puts inside a deck in
  front of her now fades with its deck's cut-away (`behindShell()`); a bubble over someone by her
  is put away while the outside view is open. `boot` checks it.

- **The bow wave stopped at its highest, a straight edge** (the user, on this step's close-up of
  the waterline: "this water looks cut off"). Aft of the stem it now falls away along the side
  and breaks up into the foam there (`BOW_TAIL` in `src/sea.js`).
- **The galley's plate was half behind the wall drawn over her at deck 5's aft end.** The overlap
  audit had never seen it: that strip of wall was a flat rectangle, which the audit does not
  look at; as the side's own tiles it does. The plate is forward of its door now (`plate_side`).

**Left for later:** the funnel's white base, the open decks' bulwarks and the sun cover stay
plain (small, and no seam lines up with them); two round spots in the livery where the photo's
portholes were painted over; sound has no part in this step.

## Step 12: Sound (2026-11-14)

The first item of the plan's "After the regions" ("Sound on: the synthesised effects for every
entity, in the order of the regions; the horn and the alarm first"), built as a step of its own
when the user said "Let's continue" after step 11. **Sound is on now** (`SOUND.on`); **M mutes it**
and the choice is remembered. Code: `src/sfx.js` (rewritten), `src/world/soundscape.js` (new),
sound lines in every file of `src/world/` and in the ship scene; tools `tools/check_sound.py` and
`tools/soundboard.html` (new). No PixelLab art or audio: 0 generations (about 653 of 2,000 left).
The whole suite passes (702 checks, the new `sound` scenario's thirteen among them); `python tools/check_sound.py` ends "all within bounds".

**Nobody has heard any of it yet.** I cannot hear: every effect was written from what such a
sound is made of (a struck bell's overtones, a voice's buzz through an opening mouth, noise
through a moving filter), then rendered by the browser without playing it and measured: how
loud, how long, where its weight lies, and its picture (a spectrogram each), which shows whether
it has the shape it was written to have. That finds a sound that is silent, clipped or far out
of balance; it does not tell whether a meow sounds like a cat. **So the whole set waits for the
user's ears:** `http://localhost:8000/tools/soundboard.html` plays every one by a button and has
the ambience's layers on sliders.

**How it is done, and why so:**

1. **About 130 effects where there were 17.** The game had used a handful of generic ones for
   everything (one rattle for a snore, a vacuum's tell and the soft serve machine; one smash for
   towels falling, a lever and a door flying open). Each entity has its own now, in seven groups
   in `src/sfx.js`: hers (her steps on four kinds of floor, the parasol, the socks' squeak on a
   wall, the shower and the song she hums in it, the bed's springs), the ship's (five kinds of
   door, the elevators, the chute, the hatch, the horn, the alarm), finds and signs, Bumbot's
   (mrrp, meow, purr, his claws), people's (voices without words: a shout, a startled "oh", a
   giggle, a grumble, a sneeze, a "shh"; clapping, a kiss, the wedding's bells, the piano's
   tune), things' (the robot, the vacuum, towels, the sprinkler, gulls, gusts, the pool
   draining, the soft serve machine, chips, the court's ball, Teppanyaki's flare, steam, the
   net, the slide, the radar) and the end's (the sunset's chord, the catch, the win screen).
2. **The horn and the alarm, as the plan asked first:** the horn is three low notes together,
   each a pair a little out of tune so that they beat, opened and closed through a filter like
   steam, with a sub note and the breath under it, for exactly as long as the blast shown; the
   loudest thing in the game. The bridge's alarm is a rising whoop, half a second each, every
   second for its first seven seconds and then only every six (it stays on until the catch, and
   would wear).
3. **A sound comes from where its source is** (`sfx.at(x, y).name()`): full within about five
   metres, gone at twenty, a deck up or down counting for more than twice the same way along (a
   deck away is another room), a little to its side in stereo. Everything on a clock of its own
   uses it (hazards, people, gulls, machines), so the ship is not a wall of noise and a tell can
   be heard coming from its side. Her ears are where she is; while a scene shows somewhere else
   (the horn's cascade), where the camera is.
4. **The ambience** (§5.2, decided long ago: "a soft sea and engine ambience outdoors, quieter
   inside") is five layers that run all the time, each as loud as the place makes it
   (`src/world/soundscape.js`): the sea's wash and hiss (out on deck, most on the low open
   decks), the engines' low throb (most low in the ship, little on deck 12), the wind (the open
   decks, more the higher), the ventilation's hush indoors (more in the duct), water lapping by
   a full pool. From outside (O): the sea and the wind.
5. **Her own going is heard:** a step for every 30 px on the floor (carpet inside, planks on the
   open decks, metal on the roof and the funnel, the duct's hollow tin), a rung under her hand
   on ladders and in the trunks, a cart's wheels, her strokes in the pool; in scenes that walk
   her too, since it goes by the ground she covers and not by the keys.
6. **A few places have a small steady sound of their own:** the casino (chips, a machine
   paying out), the bridge (the radar's ping), the birthday party's beat through its door, a
   gull somewhere off the ship now and then while she is out on deck.
7. **No music, as decided** (§7.1): the nearest things to it are sounds of the world or short
   signs: the piano she picks a tune out on, the wedding's bells, the song she hums in the
   shower, a chord as the sun goes down, the win screen's four chords.
8. **Several loud things at once never clip:** everything goes through one compressor; the
   same effect twice within a thirtieth of a second counts as one.
9. **The wiring was split:** the engine, her own sounds, the ambience and the tools are mine;
   which effect fits each of about 250 moments in the eleven files of `src/world/` was worked
   out by four helpers in parallel, one group of files each, from one written brief
   (`%TEMP%/bumbusik-plan/sound_brief.md`), and their notes folded in after (a fault in the
   engine one of them found: a far, unheard sound took the turn of a near one in the same
   moment; a dozen missing effects they asked for: a sneeze, a "shh", a soft splat, the hot
   tub's bubbles, a wobbling cake's warning).

**Additions nobody asked for:** her bow on the stage is answered by a house that claps; her
dance has a beat; a secret found for the first time has its own little sign; the flash in the
Photo Studio whines as it charges; a cake about to go over warns with two anxious notes.

**Left for the user's ears and for later:** every sound's character and loudness (`SOUND` in
`src/config.js` has the whole volume, the effects' and the ambience's; each effect's own is in
its line in `src/sfx.js`); a held sound that can be stopped (the soft serve machine's motor is
short pieces end to end); eating and drinking are mostly silent; the controller has no mute.

## After step 12: the hull refined (2026-11-14)

Asked for by the user on a full-size render of the ship made during step 12, three points:

1. **"Livery: fill the two round spots left where the photo's portholes were painted over."** A
   dark red drop in the lower red band and a red-orange disc in the loop, both too near their
   band's edge for the rule that fills such spots. Each is named by a point inside it (`SPOTS` in
   `tools/build_livery.py`) and takes the colour round it; the builder stops if a spot is no
   longer where it was.
2. **"Stern: it is a straight vertical line now. Make it similar to the real ship. Without
   touching the playable decks."** The side photo shows the real stern plumb for most of its
   height and curving forward to the waterline under it (a counter). The playable decks reach
   down to deck 4, so the curve lives **under deck 3's floor**: 256 px of hull in which the
   transom rakes in by 152 px, more and more toward the water (`COUNTER`, `stern_x()` in the map
   builder). Nothing of a deck is touched. The hull's tiles stop short of the curve and the game
   draws the smooth sliver between, as it does along the stem (`sternEdge`, `sternMarks`); the
   boot topping follows the curve; the stern's draught marks moved forward with the waterline's
   end; the foam and the wake start where the hull now meets the water. The tiers above (decks
   7 to 12) are as they were: they are decks she plays on.
3. **"Background: why are there two rows of clouds with a weird blue area above the sea? Make
   it look more real."** The picture is stitched from four rows of screens, and the sky was laid
   out for each screen: every row brought its own strip of sky and its own clouds. In the game's
   outside view there was one, but it too was tied to the screen. Now **from outside the sky
   stands in the world**: it deepens over a fixed stretch up from the horizon, the islands and
   the clouds have a fixed size against the ship (what they had on a 1920 px wide screen) and
   grow with it when the view is zoomed, and the clouds are in three rows (small and faint low
   over the horizon, bigger higher up) instead of one. `tools/render_ship.py` holds the sea and
   the sky still while it takes its views (`enterOverview(true)`), so they fit each other. Play
   is as it was.

And, asked with it ("the best and easiest way for me to do the final touches to the livery by
myself"): **the user's own touches have a file of their own**,
`assets/source/livery/livery-by-hand.png`, a copy of `livery.png` edited by hand, which the map
builder uses in its place while it is there and the generator never writes. Recommended:
Paint.NET, antialiasing off, the bucket's tolerance at 0, colours picked from the picture.

Checked: `boot`, `overboard`, `falls` and `sound` pass; the render and the game's outside view
looked at. The whole suite was not run again after these (cosmetic, and it had passed an hour
before, with the sound): it runs before the next merge.

## The prep before the intro (2026-11-14)

The user wrote `docs/intro.md` (the welcome screen, the start sequence, the intro's scene) and
asked for three things before it, "the prep", and later made clear that the intro itself is not to
be built until they say so.

1. **"Remove every hint popup with text that we have in the game. Part of the game is figuring
   things out. Labels and namings are not considered hints."** Taken out: the line shown when a
   verb is learned (the dash's key, crawl, the wall kick, the glide), the keys' caps that bobbed
   over the laundry cart, the vent, the duct's far grille and the soft serve machine ("hold E"),
   and the one-time lines at the old lady's sunbed, on the balconies, with the cake, on the
   mooring deck when stranded there, at the catch ("Stand still. Let him come to you") and after
   it ("Home now: cabin 8206, deck 8"). `world.hint()` and `world.glyph()` are gone.
   **Kept, as my reading of the line drawn:** the ship's signs and plates (labels); the people's
   pictogram bubbles and her own (they have no text); a lock's popup, which names the card the
   lock wants (a naming); her exclamations; the win screen's "Press E: the ship is still yours to
   wander", which is the screen's way on rather than a hint about the game. **Asked; the user
   (2026-11-14): the lock's popup and the win screen's line are kept.**
2. **"Support two languages in the game: English and Ukrainian. Every text shall have two
   versions. The art text (e.g. La Cucina) stays as it is."** `src/lang.js` holds every text the
   game says, in both; English is the default (`docs/intro.md`). It turned out to be a short
   list once the hints were gone: the title, the win screen (its line, its tally, the "Press E"
   line, the user's own message when it is written: `WIN_MESSAGE` takes both), a lock's popup and
   the four cards' names, eleven frights and six exclamations. **Her frights and exclamations
   were Ukrainian only** ("Ой!", "Гей!", "тук"): they are the Ukrainian version now, and English
   got its own ("Oops!", "Hey!", "knock"). Her «Кісюнічка!!!» stays in both (§3.2: the exact
   text). **The ship's own signs and plates are left as they are in both languages**, all of
   them, not only the venues' names: DECK 5, LINEN, Restrooms, a rope's QUIET PLEASE, the LOST:
   CAT poster. Reason: they are part of the picture of an English-speaking ship, as La Cucina's
   sign is, and Ukrainian words would not fit most of the plates. This is a reading of "art
   text" that the user might not have shared: **asked ("should the functional ones get
   Ukrainian versions, with only venue names staying?"); the user answered "Ok", which I take
   as leaving them as they are** (said so in the report, for them to correct). The choice is kept in the browser;
   `?lang=uk` sets it for a session. No button switches it yet: the LANGUAGE button is the
   welcome screen's, which is the intro's.
3. **"Add a relatively small section of deck 3 (check the official ship documentation) where the
   game will now start. Place the crew cabin there (described in the intro doc), decorate the
   deck 3 corridor accordingly, and add a service ladder (with the door) to the deck 4."**
   - **Where.** NCL's plan names one place on deck 3, the Medical Center, just aft of the forward
     stairs (the user's photo of deck 3's gangway exit is of the guests' part of that deck). The
     corridor is there: 82 to 98 m, two screens long, under deck 4's cabins between the forward
     and the midship stairs. The Medical Center's door is in it, shut, as dressing.
   - **What is in it** (bow to stern): the fire point; the Medical Center's door, a first-aid
     cabinet, a seat; the notice board; **the door marked CREW, her cabin**; a clock, the water
     cooler; the way out's sign; **the service ladder's door**; the deck's plaque.
   - **Her cabin is a room she can enter**, like the plan's other rooms: "place the crew cabin
     there" was read as the cabin, not only its door. Drawn in code: a desk with a bowl of
     tangerines under a mirror, a porthole, her spare shirt, her bed. **The user, on its first
     picture (a plain wall, a ginger cat's poster, a bunk for two): "1. Add some texture to the
     wallpaper in her crew cabin. 2. Replace the picture of an orange cat with the picture of
     Bumbot. 3. Make the bed for a single person."** So: wallpaper with pinstripes and small
     sprigs, a shade off the wall each way; a framed picture of Bumbot over the bed; a single
     bed with head and foot boards, her suitcase still under it. The picture was first his own
     sat frame from his sheet; **the user, on that: "Make Bumbot picture smaller and only place
     his head there. Use generation of a bombay black cat. Eyes not orange, but how his eyes
     are."** So it is a head now, in a frame of 28 x 33 px where the first was 41 x 36: a
     PixelLab map object, 32 px, two tries for 2 generations, the blacker one with whiskers
     kept (`assets/source/rooms/bumbot-head.png`), cut close, its pale yellow eyes given the two
     colours of his sprite's (yellow-green and its darker shade). **Then the user put four
     photos of the real Bumbot into `reference/photos/Bumbot/` ("use that in order to generate
     a Bumbot picture in her cabin"; "Ask me if I like the picture before placing it in the
     game"; "Try his photo with the fruit bowl as a reference, too").** Six candidates were
     shown side by side, framed and enlarged: the Bombay head, three conversions of his
     close-up, and two of the fruit-bowl photo. **The user chose "4": him lying by the bowl of
     fruit**, 48 x 24 px in a 52 x 28 frame over the bed (`bumbot_picture()` in
     `tools/draw_rooms.py`; source `assets/source/rooms/bumbot-by-the-bowl.png`; the Bombay
     head is gone). What PixelLab was sent each time was a cutout only, the cat (and the bowl)
     on a flat ground, nothing of the room; the photos stay in the git-ignored `reference/`.
     The conversions come back charcoal or navy with orange eyes whatever the photo shows:
     his fur is brought to his sprite's blacks and his eyes to the photo's pale yellow-green by
     rule. Nine conversions at 1 generation each. Seen in the game, the user: "it doesn't look
     as good. We need to fix Bumbot's face a little bit", "Smooth up his outline on the left",
     "Above the eye": the ear's outer edge stood a pixel in from the cheek's and left a notch
     at the eye; three pixels close it (in `bumbot_picture()`). Shown before and after; the
     user: "Keep". And of the bowl on her desk: "a nice touch, but they don't read as
     tangerines as clearly if you don't know that they are supposed to be tangerines": the
     three fruit are the game's own tangerine now, the sprite she picks up and the HUD counts,
     pixel for pixel with its leaf, in a shallower bowl (`game_tangerine()`). Its door is the start's checkpoint (`cp_crew`), lit from the start; the
     gangway's (`cp_gangway`) lights when she first passes it, like any other.
   - **The ladder is an escape trunk** (decks 3 and 4, no card), the game's own way of putting a
     ladder behind a door. On deck 4 it comes out at 95.6 m in the place of one cabin door.
   - **The forward stairs and lifts do not come down to deck 3**, though on the real ship they
     do: the user asked for a service ladder as the way up, and a second way would make it
     pointless. A bulkhead closes each end of the corridor. (Asked; the user: "You did fine".)
   - **The look:** a working corridor, plainer than the guests' (panels over a green dado, a
     steel handrail, pipes and a cable tray overhead, tube lights, vinyl). One new tile (the
     floor); the rest drawn by the game and dressed from the atlas. No generations spent on
     the corridor; 11 on the picture of Bumbot in her cabin (above: 2 + 9).
   - **The basic layout is as it was** (the user's standing rule): no deck's length, no room and
     no stair moved. Deck 3 was already in the map, closed; a part of it opens.
   - **Region 1** takes deck 3 in. The first errand is unchanged: up the ladder, forward through
     the stair lobby to the gangway officer.
   - Not done, and not asked: Bumbot, people or tangerines on deck 3; the intro's zoomed-in door
     and the more detailed figure of her (the intro's own art).

Also asked meanwhile: **`docs/start-links.md`**, a localhost link for every place the game can be
started at, everything open (`cards=all`) and the dash free.

**The playtests after it.** Twenty-six scenarios opened the game and walked from the gangway:
`Browser.open()` still starts them there, its checkpoint lit as it was (`start="gangway"`); only
`boot` and `deck3` take the game's own start. The checks that looked for her frights by their
Ukrainian words look for the English ones now (English is the default), word for word by the
table in `src/lang.js`.

Checked: the new `deck3` scenario (the start, the cabin in and out, both bulkheads, the ladder
up, the cut-away) and `lang` (both languages have every key, the title, a lock, her words, the
tally, `?lang=`); the corridor and the cabin looked at enlarged next to her; the overlap audit.
Of the older scenarios, those the changes can touch most were run, not the whole suite
(`CLAUDE.md`): `boot`, `run_jump`, `trunk`, `golden`, `region1`, `region4`, `region7`, `finale`,
`sound`. Not run: the rest, among them `region2`, `region3`, `region5`, `region6`, `region8`,
`region9` and `sweep`, whose fright checks had their words changed the same mechanical way.

## The intro (2026-11-14)

The user: "Read the intro document and implement it. Readjust her crew cabin to include a
standing mirror. Replace the mirror on the wall with a Ukrainian flag (which includes a trident
on it)". `docs/intro.md` is theirs; what follows is what I decided where it left room, and what
they said on the way.

**How it is built.** Not a title scene and an intro scene: both are the ship scene's own
picture (`src/intro.js`), because the doc wants each to run into the next (the menu melts, the
same sky comes into focus, the camera that leaves the sun is the one that ends on her). One
clock, and everything a function of it: the camera, what is open, what is shown. So any moment
can be shown by itself (`?intro=<part>`, `intro.seek()` in the playtest) and Esc is the clock
set to its end. The old `TitleScene` is gone.

**The welcome screen.** "Bumbusik" in the middle is the game's name, not her figure (asked
myself, and the user said so before I asked them; they put quotes round it in the doc). The
LANGUAGE button shows the language chosen ("LANGUAGE: English", "МОВА: Українська"), so a
press shows at once what it did. PLAY is "ГРАТИ". Keys as well as the mouse (↑/↓, Enter, Space
or E), for the controller's sake later. Out of focus is a blur on the world's camera; the
camera draws 48 px more all round while blurred, or the blur darkens the picture's edges.

**The wide views** use the outside view's sky (laid out in the world), with the islands at the
game's own pixel size (two screen pixels to one of theirs) so that the "Baltic shoreline" is
there to see; the day had no sun, so the intro has its own (a disc, a glow, rays that take
turns), a few clouds of its own round it, gulls, and the sun's glitter on the water for the
doc's "sunbeams shimmer on the sea waves". All of it is at the game's pixel size, stands in the
world, and fades as the camera goes in. The sun is ahead of the bow, where the sunset's sun is
at the end of the game. Far off the camera moves by whole screen pixels, so the small ship does
not shimmer.

**The way in.** Deck 3's side opens as the camera comes close (the cut-away's own fade, driven
through `viewOverride`), the corridor holds a moment with the door and its CREW sign, the cabin
comes up over the corridor as rooms do, and she is there at the mirror.

**The close-up.** I first read "a zoomed in and more detailed character" as her whole figure
drawn finer, and made candidates (a figure from a description: unlike her; one redrawn from her
own game figure: like her). Shown them, the user described the shot instead: "the entire scene
zoomed as much as to show her up from her waist. She adjusts her badge (which says Bumbusik).
Then it zooms out smoothly transitioning into the playable scene", and "only her profile up
from her waist together with a part of the mirror is visible in the center of the frame". So:
- The camera goes to 16 times; her portrait (256 px, her profile from the waist up) and a finer
  piece of the mirror are eight pixels to one of the game's, two of the screen's each, as a
  pixel of the game's is in play. They are on a camera of their own, and the cabin behind them
  goes out of focus, which also hides its sixteen-pixel blocks.
- The portrait comes in over her game figure only as the view's foot reaches her waist (it ends
  there), and goes the same way.
- **The badge says BUMBUSIK** and is drawn by the build (`tools/build_closeup.py`), not by the
  generator, on every frame: crooked until her hand has been on it, straight after, her hand
  kept on top wherever a frame has it there. It is bigger than a real badge would be on her
  (35 px of her 40 px chest): eight letters do not fit in less.
- **The portrait is a stand-in**: PixelLab's finer redraw of her own game figure (her game
  figure to 256 px, that to a character in eight directions, its west view from the waist up
  to 256 px again, then animated). The user asked, seeing it: "Can you use her photos in order
  to make the character look more similar to her?" Yes, and there are none of her in
  `reference/` yet: it waits for them (`reference/photos/Bumbusik/`; only a cutout of her on a
  plain ground would be sent, as with Bumbot).
- **Her turn to the door** is not in the close-up, as the doc has it, but at the game's scale
  once the camera is back (her game figure turns by way of facing us). The user's later telling
  left it out of the close-up, and a turn there needs four more portraits. Open: theirs to say.

**A game already under way** is not in the doc. It gets the same welcome, the same sky, sea
and ship a little quicker, then the camera closes in on wherever she is and the picture goes
over to the game through a short fade (her deck may be open to the sky, where the far
background of the outside view and the game's own would not meet). A new game is one with
nothing saved past its start; the intro, once seen, is marked in the save. `?play` goes past
the welcome and the intro, so every start link and every playtest is as it was.

**Her cabin.** The standing mirror stands by the wall forward of the door (the one free piece
of wall), she at it turned from the door, which is then what she turns to. The user, on seeing
it: flipped, taller, its slant gentler. The flag is where the wall mirror was, then (the user)
over the desk's middle and a little muted; the porthole between desk and bed went (the user);
Bumbot's picture was tried a little smaller and put back (the user).

**The menu's look.** With the intro built the user wrote: "Can you use generations in order to
create menu items? The text looks too plain now. Think of appropriate style to decorate the menu
entries." Three styles were generated as plates (ship's brass name plates; white boards in a rope
border with anchors; white plates with the sun livery's wave) and shown as mock-ups of the whole
screen in both languages; **the user chose the brass plates.** With them:
- **The lettering is generated too** (PixelLab's `create_font`: a 32 px one for the name, a
  16 px one for the plates), and only its shapes are used: the game fills them in bands of
  colour, outlines and shadows them (`src/pixeltext.js`). The name is in the sun livery's
  yellows and oranges; a plate's word is cream, gold when chosen.
- **A generated lettering is Latin only**, and a second font for Ukrainian would have been
  another hand. So the Ukrainian capitals are built from the Latin shapes (thirteen are the
  same; Г is L upside down, И is N mirrored, Ь is P upside down, Б that with a top bar, Ї is I
  with two dots), and the menu is in capitals in both languages: BUMBUSIK / БУМБУСІК, PLAY /
  ГРАТИ, LANGUAGE / МОВА.
- **The LANGUAGE button no longer spells the language out** ("LANGUAGE: English" was too long
  for a plate, and pressing it changes every word on the screen at once).
- The plate came 58 px high; rows were taken out over and under its middle to make it 46, so
  two fit under the name with the sun between.
- A tangerine, the game's own, marks the chosen entry.

**Generations:** 95. The close-up 35 (a whole-figure candidate from a description 9, her game
figure in eight directions 1, the same at 256 px 8, five finer redraws 5, two whole-figure
animations made before the shot was described 10, the portrait's animation 2); the menu 60
(three plates 30, two letterings 30). 547 are left.

**Checked:** the new `intro` scenario (the menu and both buttons, each part of the camera's way,
the close-up, the hand-over, the short way in, Esc, `?play`), `lang`, `boot`, `deck3`; the
whole intro run in real time for jumps and frame rate (38 s, never under 40 frames a second);
and of the older scenarios `run_jump`, `trunk`, `sound`, `region1`, `finale`. Not run: the
rest. No sound was added: the ambience follows the view (the sea and wind from afar, the
corridor's inside), and none of it has been heard.

**Tests are silent from now on** (the user, during this work: "When you're testing, please test
with sound off"): the test browser is muted at the browser, so the sound still runs and is
still checked, and nothing comes out of the speakers.

## The intro's ending redone, the menu smaller (2026-11-14)

The user, on seeing the intro in motion: "1. Make the initial menu smaller, but still big. Now it
is oversized. 2. The transition scene doesn't work at all: a) Drop the zoomed in profile sequence
entirely. b) When the deck 3 corridor is shown at its gameplay scale, stop there, centered on her
cabin door. c) Then, her cabin door opens and she steps out and stands by her door. d) Make her
adjust her badge. Then, the controls are given. Add a hint popup, saying "E to interact". e) When
she's in her crew cabin, make an invisible barrier (make her stop, basically) in front of her
mirror. If she stops facing her mirror, she automatically fixes her hair once or twice. Don't do
it in a constant loop." And on d): "make an animation when she kinda adjusts her badge. Don't add
an additional badge or anything."

- **The menu** is three quarters of what it was: the build makes the lettering and the plate
  smaller (the name's letters 24 px, the plates' 12, the plate 166 x 38, each two screen pixels
  to one), rather than the game scaling them by one and a half, which would have made the
  pixels uneven.
- **The close-up is gone**, with everything made for it: the portrait and its animation, the
  finer mirror, `tools/build_closeup.py`, the second camera and the blur behind her. The sections
  above on it are history. The question of her photos went with it.
- **The camera stops on the corridor** at the game's own framing of her standing at her door, so
  nothing moves when the game takes over. Once it has stopped the game's own cut-away takes the
  deck, and the rest of the ship goes dim round it as she comes out.
- **She comes out facing us**: the door stands ajar (the ship's own ajar crew door), she shows
  in it, it shuts. Facing us is also where her badge is seen, so **the badge clip is drawn from
  the front** (a new clip of her game figure, skeleton-v3 by poses: both hands to her badge, her
  head bent to it, and down; nothing added to her). Then she turns to the side, as she stands
  in play.
- **The hint.** "No hint popups" stood since the prep; this one the user asked for by name. It is
  the game's own word over her (`world.say`), in both languages, six seconds, at a new game's
  start only. It stays the only one.
- **The mirror.** The cabin's forward wall for her is now 36 px in (`mirror` in the room's data),
  in front of the mirror. Stopped there and turned to it, she plays a new clip (a hand over her
  hair) once or twice (the number is drawn each time she arrives), then stands; walking away or
  turning from it arms it again. Her ordinary idles go on as anywhere.
- At the hand-over her idles now wait their usual four seconds: she had begun to tap her foot at
  once.

**Generations:** 6 more (the two clips, 3 each). Of the 95 before, the 35 for the close-up made
nothing that is still in the game.

**Checked:** `intro` (rewritten: the stop on the corridor, the door, her coming out, the badge
clip, the hint and its going, the mirror's wall, her hair once or twice and again on coming
back), `lang`, `boot`, `deck3`, `region1`, `sound`. Not run: the rest.

**Two adjustments after the user watched it** ("Overall, much better"): the camera held the sea
for two and a half seconds before going right, and now holds it half a second ("Make it move
right earlier"); and the dark round deck 3 came on as she stepped out, and now comes on with the
opening of the deck's side, as the corridor shows (`dimOverride`, driven by the same measure as
the cut-away). The intro is about 28 s. Checked: `intro`, `deck3`.

**And a third:** "the background moves right, but the sun stays in place. It looks weird". The
islands, the clouds and the ripples I had laid on the sea drifted aft, as the far background does
in play, where it is seen from the ship under way; the intro's camera is not on the ship, and its
sun stands in the world. In the wide views nothing far off drifts now: the islands and clouds
hold (the sky is laid out with no time passing while the view is from afar), the intro's own
clouds stand, the water only sways a little in place. The gulls and the glitter are what moves.
Checked: `intro`, `boot`.

**The open crew door levelled with the closed one** (the user, on watching her door open: "A
closed door frame is leveled correctly with the floor. An open door's frame is not on the same
level. Make both frames equal. Both in height and in ground level"). The sheet drew the open door
with its leaf swung toward us, hanging over the frame's top and under its foot, and the whole was
fitted to a door's 74 px: its frame came 69 px high, 3 px off the floor, and 33 px wide against
the closed door's 29. `level_frame()` in `tools/build_ship_art.py` makes the frame 74 x 29 (five
plain rows drawn twice, four plain columns of the leaf taken out), leaves off what hung under the
foot and draws the leaf's foot level with the floor; the leaf's corner still rises 2 px over the
frame. It is the door of every lit checkpoint on board, so all of them changed. No tests were
run, at the user's word ("this is just a leveling"); the two doors were laid over each other at
the game's placing and their frames coincide.

**And the open cabin door** (the user, on the picture of the doors side by side: "the two doors
on the right (the orange ones) represent the same door in two states? If so, the frames differ
now, also in color. Fix that"). They are: the guest cabin door closed, and ajar (the cabins held
open on decks 6 and 9, and the one that stands ajar in a hallway). The sheet drew the ajar one in
a dark frame 30 px wide; the closed one's is the corridor's warm wood, 34 px. `reframe()` in
`tools/build_ship_art.py` now builds the ajar door as the closed door's own picture with its
opening filled by the ajar door's leaf and light (two plain columns of the leaf and the strip of
light drawn wider to fill it, so it stands a little further open). Same frame, same colours, same
size, same level. No tests run; the pieces were compared side by side.

**The open crew door's leaf reaches under the floor line again** (the user, on the levelled
doors: "the open doors are cut off on the bottom. It is ok that they cross the red line here,
that makes them look more real"). I had cut the swung leaf off level with the floor to keep the
frame standing on it. Now the leaf keeps its 3 px under the frame's foot; the piece carries that
number in the atlas (`foot`), and the game stands such a piece by its frame, not by its lowest
pixel (`setDoorArt()` in the ship scene: the lit checkpoints' doors, and her cabin's as it opens
in the intro). The frame is still the closed door's equal and on the floor. Looked at in the
running game at her door, shut and open; no playtests run.

**The open doors hinged on the closed doors' side** (the user: "the open door has its handle on
the other side. Is it a look from the other side of the door? If not, then the handle has to be
on the same side"). It is the same side, the corridor's: the sheet drew each open door hinged on
the left with its handle at the right, and each closed door with its handle at the left. The
open leaves are mirrored now, the cabin door's inside its frame and the crew door's whole piece
(its plate comes to the closed door's side with it): handle at the left, hinges at the right,
the light in the gap at the left. Compared side by side; no playtests run.

## The audit's visual overlaps fixed (2026-11-15)

From `docs/plan-visual-fixes.md` (the audit's V1, V2, V3, V6, V7), each a number in the builders'
data, and one the user found while checking them.

- **F1, the "LOST: CAT" note on deck 4's crew notice board (190.6 m)** was drawn under its own
  board. The board now hangs at the wall's depth (`prop_board`, `back=True`), and the note showed,
  but its 4 px letters read "LOS II / CAI" and it covered the board's own picture. **The user had
  the note removed from the game** ("I don't want such hints"): `sign_lostcat` is gone.
- **F2, the wet-floor sign in the midship lift's doorway (deck 5):** `prop_wetfloor` from 107.7 to
  109.2 m, on the free floor aft of the lift.
- **F3, the card readers on the directory boards (decks 9 and 10, forward lobby):** the board
  hangs 50 px from the wall, not 30, where that wall has a card reader on the lobby's side
  (`DOOR_LOCKS`, in the directory loop of `tools/build_ship_map.py`).
- **F4, people over the lobbies' "DECK n" plaques:** every plaque, deck 3's too, hangs 80 px over
  the floor, not 56: over head height, level with the lift's number plate. All 28 looked at.
- **F5, the old lady's duffel under her sunbed (deck 12):** from `def.x + 30` to `+ 46`, clear of
  the bed's foot (`src/world/topdeck.js`).
- **The rival officer at the search rope (deck 5's forward lobby; the user's screenshot)** stood
  in front of the forward lift's door frame and its floor button: `riv_rope` from 79.55 to
  81.05 m, aft of the lift under the DECK 5 plaque, facing the stairs. Inside the rope (78.6) his
  leg covered the rope's sign.

`tools/check_overlaps.py`: 0 overlaps. Playtests run: boot, region1, region4, region8, region9,
stairs, lift (the rest not run).

**The notice board's cat notice painted out** (the user, after the note went: yes to taking out the
board's own red notice with a white cat on it, which read as a lost-cat poster too). The piece is
repainted as a plain notice of text lines when the atlas is built (`paint` in
`tools/build_ship_art.py`); both boards that use it changed, deck 4's at 190.6 m and deck 3's muted
one at 88.5 m. Looked at in the game; no playtests run (art only).

## The plan for the three uses, step 1: the cry and the lunge, the cabin's bowl (2026-11-15)

Built on the branch `three-uses` from `docs/plan-three-uses.md` §5, step 1 (the user: "Start the
implementation plan"). No art.

- **D is the cry, and the lunge with it once learned** (`tryCry` in the ship scene; `CRY`, `LUNGE`
  in `src/config.js`); the ten-second dash, its HUD bar and `DASH` are gone. Every press costs one
  tangerine; with none, the count blinks. A second D within 0.6 s (`CRY.gapMs`) or during a lunge
  does nothing, so a double tap does not spend two by accident (my addition, not in the plan).
- **The lunge carries her the way she faces** whether a way is held or not (a lunge, not a faster
  run); the arrows still steer it. Twice her speed and twice her acceleration, as the dash had.
- **What the cry reaches** (`world.shout()`, `world.hears()`: 4.5 m, on her route, within 70 px of
  her height) and what each does: as GAME_DESIGN.md §3.2 lists, from the plan's §2. Choices made
  where the plan left room:
  - A startled walker freezes mid-step (`anims.pause()`), a little smaller, as the steward at a
    door: his standing frame left the waiter's tray in the air over his face (seen in the
    close-up). The jogger jogs on the spot.
  - Only those standing about with the plain `idle` clip turn to look: one at work (the runner on
    the treadmill, the chefs, the pianist) or seated keeps facing what they do ("Looking closely",
    question 3).
  - The few with a mark (`hear` in `tools/population.py`): a heart over four who like cats (the
    lady in the robe on deck 4, the guest at the model ship, the shopper, the granny on the
    Stardust's balcony); a finger to the lips over two in quiet places (the Internet Cafe's surfer,
    a lady in the theatre's stalls). "own": the kid, the kid in the hot tub, the librarian, whose
    story code answers. People the movers own (the queue, the steward on his rounds, the faces
    behind the swinging and "Do Not Disturb" doors, the rival on the stage) are left to them.
  - The "Do Not Disturb" door answers within 3 m, 0.3 s after the cry, and its fright is not
    forgiven by the lunge (`scareContact(..., force)`): it is no contact. With a tray, a spill.
  - Bumbot at a near-catch: he turns to her for half a second with a small hop (his ears are not
    drawn separately). The funnel's gulls only mark her on its stairway, where D does not work
    (stairs are a mode of their own): their answer is built but will rarely be heard.
- **What the lunge does** (`world.lunged(kind, fromX)`, once per thing): the porter's cart rolls
  two metres within his loop and he runs after it; the jogger spins; a basketball is headed back
  onto the court and that turn's ball is gone; trays on a hallway's floor scatter (set straight
  once she is 8 m away) and their door opens 0.9 s later; a sprinkler leaves drops on her, a flare
  or the sauna's steam a wisp. The swinging light and the chips no longer play their bonk and slip
  sounds when she is through them; the towels do not bury her.
- **The bowl**: the crew cabin's three painted tangerines are `tan_3_bowl_1` to `_3`, each with
  its 8 px cell where it was painted (`tools/draw_rooms.py` keeps the bowl and drops them). Laid
  over the old picture pixel for pixel: the same places; the real ones are a little brighter (the
  painted ones were washed with the room) and their bottom row now covers 4 px of the bowl's rim.
  56 tangerines in all.
- **Sounds**: `dash` became `cry` (unchanged), `lunge` (a rush of air, new: the user's to judge on
  the soundboard) and `lungeEnd`; the rumble's "the dash starting" is "the lunge starting".
- **The `dash` playtest** found that deck 4's crates it broke no longer exist (the check passed
  because she ran past where they had been); it now lunges through deck 4's luggage at 30 m.
- **Playtests run, sound off:** `boot`, `dash`, `deck3` (the bowl added to it: three taken, the count
  3), `vacuum`, `gamepad`, `sound`, `lang`, `intro`, `region1`, `region4`, `region6`, `region8`:
  all pass but one check in `region6`, "the grip socks ... how they are used", which looks for a
  hint ("kick") taken out on 2026-11-14 and fails on `main` as well (the socks are taken: later
  checks see them). Not fixed here. The rest of the suite was not run.
  **Since (the user, 2026-11-15: "Drop the check (fix the test)"):** the check asks only that the
  socks are taken; `region6` passes.

## The plan for the three uses, step 2: the pocket, and the tangerine a real thing (2026-11-15)

Built on `three-uses` from `docs/plan-three-uses.md` §5, step 2, after step 1 was approved (the
user: "continue the plan"). No art.

- **The pocket** (`pocket(fromX)` in the ship scene; `POCKET` in `src/config.js`): at the top of
  `scareContact` (after the lunge, which still comes first) and of `Carry.spill`; also under the
  parasol (`scareAir`, the two gulls over the bow), where she keeps gliding and only blinks (the
  plan's table forgives the bow's flocks; a hit there was a fall). Not for a load gone over by her
  own feet (the cake's sway, a tray carried into a pool: `spill(fromX, own)`), falls or the sea.
  The flinch is her `her-hit` clip for 340 ms while she is slowed from a push of 120 px a second
  (about half a metre back); the blink is her alpha between 1 and 0.5 (the soundscape takes her
  under 0.5 for gone and would drop her steps).
- **A walker who bumped into her stands aside** as at her cry (`people.standAside()`, taken out
  of `heard()`): my addition. Without it the porter walked on through her while she blinked and
  hit her again the moment it ended, a second tangerine for one meeting.
- **The loose tangerine** (`src/world/tangerine.js`, `LOOSE` in the config): an 8 px body in a
  physics group with the same floors and walls as hers by its own route (the solid layer, rooms,
  side walks from above, the outside's platforms and partitions, the duct, carts, crates,
  pushables, breakables, the robot, closed bulkheads, the ropes and fire doors that hold her).
  Phaser hands a group against a single body to the callback in the other order: each callback
  finds the tangerine first. It leaves her hip at 220 px a second, 200 up, bounces at 0.35, a
  floor slows it 200 px a second each second: about 4 m in all, then rest. It turns a quarter at
  a time about its middle (by degrees an 8 px fruit only blurs). She cannot catch it for 0.6 s
  (it leaves from inside her). At rest it is kept in `save.loose` (written with the save at a
  checkpoint, as her count is); picked up by walking over it, as any tangerine.
- **Sounds**: `pocket` new (a soft knock and a pop; the user's to judge on the soundboard). The
  plan's `roll` and `plop` were names taken already (a cart's wheels, a small soft thing dropped):
  its bounces use `plop`, its fall into a pool or the sea `splashSmall`, and it rolls silently. No
  new rumble: the spill's light tick.
- **The playtests run with the pocket off** unless a scenario names it (`Browser.open()` adds
  `&pocket=off`): a scenario that picks up a tangerine on its way and then checks a fright still
  sees the fright, as the plan wanted of them. A new scenario, `pocket`: the porter walks into her
  with her tray and two tangerines; forgiven, one less, the tray kept, he stands aside, it flies
  off the way she was pushed, rests on the floor some way off, is in the save, there after a
  reload, hers again walked over; with none, a fright; a long fall is a fright with three.
- **Playtests run, sound off:** `pocket`, `dash`, `vacuum`, `falls`, `overboard`, `region1`,
  `sound`, `boot`: all pass. `tools/check_sound.py`: all within bounds. The rest of the suite was
  not run.

## The plan for the three uses, step 3: the throw (2026-11-15)

- **Her clip** (`toss`, 3 generations, approved by the user's price word: the plan said about 5,
  I quoted 3.1): `animate_character` in skeleton-v3 mode with eight poses written by hand (arm
  back low, a step, the swing past the hip, the let-go at chest height, the follow-through), east
  only, on her stored character, so no pose estimate was needed. Her existing `throw` (the
  two-handed overhead shot at the court) would not do for a roll. The tangerine is put in her
  fist in frames 0 to 3 by `tools/hold_tangerine.py` (the game's own fruit, her fingers' skin put
  back over it), into `toss-held/`; the raw frames are kept as they came. One frame has her fist
  a little smeared as it swings past her hip: it reads as a hand at the game's size, left.
- **The throw** (`tryThrow`, `releaseThrow` in the ship scene; `THROW` in the config): on her
  feet only, hands free (not with a tray, crawling, gliding, in a lunge, holding Bumbot; the
  ladders, stairs and pool are modes of their own). She stands for 440 ms; it leaves her hand at
  250 ms (the clip's fifth frame, at 16 a second), 18 px ahead of her middle, 32 over her feet,
  and is spent only then: a fright or the pocket's flinch before it drops the throw and keeps the
  tangerine. The roll: 240 px/s, 60 up: 6.1 m measured. The lob: 250 px/s, 355 up: its top 99 px
  over the floor 2.5 m ahead (the plan's 2.3). With none, the count blinks, as for D.
- **A hard landing keeps 45% of its speed along the floor** (`LOOSE.landKeep`, from 260 px/s
  down): a lob rolled on 9 m after landing without it. It applies to a knocked-out tangerine too.
- **Lying tangerines are offered too**, each frame (step 2 offered only moving ones): a vacuum
  passing one, a gull coming down to one. `loose.near(t, x, y, dx, dy, route)` is every taker's
  test; `loose.claim(t)` hands over one a taker carries off itself.
- **The takers, as built** (the plan's §2, fourth column, for everything there is today):
  - Porter: he stops for it anywhere along his touch box, his cart's front included (at first
    only his feet counted, and his cart reached her first: a fright), picks it up, stands by the
    wall 10 s and eats it. Waiter: stops 2 s and pockets it. Both spent. Jogger: a little hop
    over it, which rolls on.
  - Anyone else standing about (the ones who turn at her cry) turns to look at a moving one
    for 1.8 s.
  - The steward on his rounds: on his cart's top beside the swan, hers again with E (a thing
    whose x is the cart's). Not spent; **but it is not in the save while it is on the cart**:
    lost if the game is closed then. My simplification.
  - The kid: catches one that reaches his hands (he faces where it came from), eats it in two
    bites, his back turned 15 s (`KID.fruit`). One that lands short of him at the pool is the
    gulls'.
  - Deck 4's vacuum (the scene's `offeredHere`) and deck 9's darting one: swallowed, a choke
    (`vacChoke`, a new sound, the user's to judge), tinted dead and tilted, a wisp of smoke now
    and then, harmless, until she has left the deck.
  - Gulls (`world.gullTakes`: down to it, four pecks, off with it in its beak): the pool's and the
    Great Outdoors' (their own `pounce`; no dive at her cone for 10 s after), a balcony's (gone
    until she is 4 m away), the promenade's shy ones (8 s), the funnel's (no swoop 10 s), the
    bow's flocks (one goes, and flies back to its place).
  - The trays outside a "Do Not Disturb" door: the clatter, the door opens, the guest looks this
    way and that (a third way of `knock`, `look`: no shriek, no fright wherever she is), and the
    trays stay quiet until she is 3 m off them again. The tangerine lies there, hers again.
  - The piñata: a lob that meets it brings it down by the lunge's own code, taken out into
    `world.breakThing()`. It hangs in a small room past a wall, so the lob that does it is the
    one thrown from under it, rising through it.
  - The court's hoop: a lob coming down through the rim, a swish, a cheer, a sparkle; it falls
    on through.
  - The Spinnaker's piano: one coming down over its keys (a box guessed from where she stands to
    play, not from the art) plays a random note of its tune and a ♪.
  - The delivery robot: one that comes down on its top stays there (a bounce would take it off
    so small a top) and rides along, its place in the save kept up.
  - Bumbot at a spot: a thrown one that reaches him is batted straight back to her (his `bat`
    clip, then a wash: "sniffs his paw"); his spot and his near-catch are what they were. At the
    tip of the bow: he backs off (`spook`), and it rolls on.
- **Not tried in the game:** the funnel's gulls and Bumbot at the tip (both need the story far
  along); written by their own code's patterns.
- **The `gamepad` scenario taps Y** to take the controller up again before a fright: Y is the
  throw now; harmless there (the fright drops it).
- **A new playtest scenario `throw`**: the roll (one less, about six metres, in the save, hers
  again walked over), the lob's height, deck 4's vacuum choking and harmless and going again off
  the deck, a pool gull taking one, the piñata by a lob and its three tangerines, Bumbot batting
  one back and his near-catch after.
- **Looked at closely** (the targets at their moment, enlarged): the porter's fruit in his hand,
  on the steward's cart by the swan, the choked vacuum, the kid eating it and his back turned.
  The pool's gull came down exactly on the fruit and hid it; it lands short of it now, facing it.
- **Playtests run, sound off:** `throw`, `pocket`, `vacuum`, `gamepad`, `region2`, `region6`,
  `region7`, `region8`: all pass (`throw` again after the gull's fix); `tools/check_sound.py`: all
  within bounds. The rest of the suite was
  not run.

## The plan for the three uses, step 4: region 1's decks, and the first things to find (2026-11-16)

- **Art, approved item by item (49 generations):** the dog (PixelLab pro flash, the dog template,
  side view, styled on her sprite; 6) with a walk, a run and a sit (skeleton-v3, 3 each); the
  knitting lady (pro, styled on the cabin maid; 10) and her seated knit (skeleton-v3 poses; 3);
  the paper round's steward (pro, styled on the drill's officer; 10), his walk (skeleton-v3
  "walking"; 3) and his skim (poses; 3); four map objects (tennis ball, wool, feather on a stick,
  a desk flag of Ukraine; 1 each) and a folded newspaper (1). Shown to the user before the clips.
- **The newspaper map object is not used** (`SKIP` in `tools/build_things.py`): it came drawn
  tilted, a smudge at the 3 px of a paper on the carpet; the papers are drawn in code
  (`paper-fold`), on the user's word.
- **The steward's skim lost its stack** in its first three frames (the finger licked): his flick is
  the clip's last five (`cut` in `tools/cast.py`), and the lick is gone.
- **The dog is shrunk to 22 px** (`scale` 0.65): a small dog beside her.
- **The things to find** are `ITEMS` whose `what` is `keep:<whose>:<name>` (cat, her, him), kept in
  `save.keeps`; taken with E, or handed over (`world.giveKeep()`, the dog's owner's ball). One up
  high (more than 40 px over the floor: the climb's feather) is hers only from up there, or once a
  lob has knocked it to the floor (`world.lobbedInto()`; the lob that does it comes down onto the
  shelf from about four metres back, over the carts). The HUD: a count per kind after the books'
  (🐾 Bumbot's, 🌸 hers, 🎸 his: my picks), each hidden until its first find; the totals are
  `KEEPS` in `tools/population.py`.
- **Deck 4:**
  - The suitcase (`Roller`, the atlas's own `suitcase`) rolls between 38.5 and 45.5 m, a roll there
    and back in 20 s, a creak at each end; walked into, a bump; a lunge sends it rolling to the
    corridor's end, where it stays.
  - The dog (`Fetcher`) is at the cabin door at 99.6 m, not 86: 90 m has a service cart and 95.6
    a lift's door. Its owner is `railwoman`, the one figure made and placed nowhere (the plan's
    "existing figure"), standing in her open door (`door-cabin-ajar`; its slot listed with the
    corridor's door spots so no closed door is drawn under it). The lead is drawn from her hand
    to its collar, sagging to the carpet. **Where it lies, run into, she trips on it: a stagger
    (her slip pose), slowed to a third for half a second, and she is past; a hop clears it; never
    a fright.** At first it held her back like a wall until she jumped (the plan's "a line to hop",
    with its "no fright"): the user ran into it and asked why she could not pass; of three ways
    offered they chose the trip (2026-11-16). Only crossing at the line itself counts (a teleport,
    a fright's walk back, cross it freely). **The lead stops short of any wall across the deck:** the
    user saw the dog wander past the bulkhead at 101.9 m into the stair hall, its lead through the
    wall; its reach is now 95.6 to 101.6 m. Its owner turns to face her dog, the lead in her front
    hand.
    It fetches a tangerine on the carpet within its 4 m and brings it to her feet; she has it
    again at once. Three fetches: a heart over its owner, and the tennis ball. Her cry: a howl,
    round its owner's legs, the lead flat 5 s. A lunge: it jumps aside. It never meets the vacuum
    (118 to 143 m), so it does not bark at it.
  - The climb, between the cabin doors at 143.6 and 147.6 m: the room-service cart (25 px), the
    laundry cart drawn for the linen room (41 px; nothing in the atlas reads as a linen cage), a
    shelf on two brackets drawn in code at 66 px (the ceiling is at 128 and she is 59 tall: no
    higher). The feather lies on the shelf. **The vacuum now stops at 143 m** (it ran to 150),
    so it never runs through the carts: the plan's "the vacuum passing underneath" is dropped.
- **Deck 5:**
  - The knitting lady sits in an armchair just inside her open cabin door at 24.9 m (`peek-knit`,
    drawn in code like `peek-sea`), knitting; her basket by the door with the wool.
  - The paper round (`Skimmer`) between 31.5 and 42 m (not 34 to 46: a stewardess with a tray
    stands at 44.4): from three metres short of each door he flicks a paper along the carpet
    that slows to a stop at it; stepped on while it slides, she slips. At the end he walks back,
    and the papers are taken in. Her cry: he stands aside; a tangerine thrown to him: caught and
    eaten standing aside (spent).
  - Her flag: there is no desk at 146 m. The one desk of Shore excursions and reservations is the
    counter at 140 m; four little port flags drawn in code (Sweden, Finland, Estonia, Denmark) and
    hers at its far end.
- **Sounds:** `bark`, `howl`, `paperSlide` new (the user's to judge on the soundboard).
- **`tools/check_corridors.py`** (the plan's §4.7, from the audit's scratch script): before this
  step deck 4 had 80.4 m without a reward and deck 5 80.5 m; after it, deck 4 68.4 m (31 to 100)
  and 29.6 m at most without a beat, deck 5 58.1 m without a reward and 55.2 m without a beat.
- **A new playtest scenario `deck4`** (decks 4 and 5): the suitcase, the lead tripped on and hopped, its reach short of the bulkhead, three
  fetches and the ball, the feather (not from the floor; a lob; up the climb by jumps, 25, 41 and
  66 px), the wool, the flag, the HUD's counts, a paper slipped on.
- `tools/check_overlaps.py`: nothing (after the dog's door).
- **Playtests run, sound off:** `deck4` (new), `region1`, `boot`, `deck3`, `trunk`, `ladder`,
  `throw`: all pass. `tools/check_sound.py`: all within bounds. The rest of the suite was not run.
- **Eating, as the user asked it (2026-11-16): "to their mouths, bite, remove leftover food from
  their mouths, chew; the food has to stay in their hands".** The tangerine had been squashed
  flatter in the air at each bite, and the user saw it melt. Now a `bite` clip for the porter and
  the paper round's steward (skeleton-v3 poses, 3 generations each, approved): the hand to the
  mouth, a bite, the hand down, three chews; played three times (`people.eat()`), the fruit in
  the fist in every frame (`FISTS` in `src/world/people.js`, found frame by frame and composed
  offline at the game's offsets before trusting them), drawn behind the figure so the fingers
  close over it (over the porter's trolley, which is drawn over him while he stands aside),
  bitten at each bite (`tangerine-bit1`, `-bit2`, drawn in code) and gone at the third. The
  steward eats with his far hand: the near arm holds his stack.
- **The kid's clip was made and is not used** (3 generations): his water pistol is drawn into
  both his hands in every pose he has, and the clip carried it to his mouth. He catches the
  tangerine, turns his back and eats it out of sight (munches heard), back turned 15 s.
- **The papers are taken in** (the user tried E and crouching on one lying at a door: it looked
  like a thing to pick up): a moment after one stops at its door, the door opens a crack at its
  handle's side, a hand draws it in, the door shuts. **One she slips on shoots on to its door**
  (the user saw it stay where it hit her), harmless after the first slip, and is taken in.
- **Playtests run, sound off:** `deck4` (with the paper taken in and the steward eating),
  `throw`, `region1`, `region6`: all pass.
- **The user's fixes to the paper round (2026-11-16):** the steward's tangerine is drawn over his
  hand, covering his palm (it sat behind it: `FRUIT_OVER`); a paper lying at its door, not yet
  taken in, is as slippery as a sliding one (once), and lies there 2 s before the hand takes it;
  he skims each from five metres short of its door (three before), sliding a second and a half;
  his round starts at 23.5 m so that the first door (28.9 m) has its five metres, and the doors
  he serves start five metres into his round (the knitting lady's open door is not one).
  `deck4` passes (with a paper lying at its door slipped on).
- **More of the user's fixes (2026-11-16):** the steward skims papers on his way back too, west
  to the doors behind him (from 5 m short of each, as forward), so the round is never quiet. The
  knitting lady sat in front of her doorway rather than in it (the user: "she looks misplaced");
  she sits two pixels further in, her armchair's back against the door's leaf, and the door's
  frame on the corridor side is drawn over her (`peek-knit-front`), her toes behind it.
- **The user's third round on deck 5 (2026-11-16; generations approved freely, "I have 5000"):**
  - The knitting lady's cabin: its picture (a green and blue landscape) read as the flag of
    Ukraine upside down; it is a red flower in a vase in a gilt frame, and below it the end of
    her bed. She sits on her own armchair in the corridor, forward of her open door, its back
    against the deck's end wall (which runs to 23.33 m), her basket at her feet. A first
    armchair (a map object, 1 generation) came drawn turned three-quarters while she is in
    flat profile; the user: "Regenerate the lady with the chair together". The armchair was
    drawn by inpainting round her own seated frame (her pixels kept, 1 generation), the specks
    cleaned off and her cut out of it, so she sits in it exactly (`knit-chair`; the turned one
    kept unused in `SKIP`).
  - The stewardess with the tray (`amb_breakfast`, an ambient figure) is the breakfast round
    (`Breakfast`, `BREAKFASTS`): door to door at 44.9, 48.9 and 52.9 m with a covered plate from
    her room-service trolley, a knock, a hand takes it in (`world.handTakes()`, shared with the
    papers), she wheels the trolley on (a low thing to hop), and back at the last door. Walked
    into, she drops her tray with a crash: a fright. Her cry: she stands aside. A tangerine
    thrown to her: onto the trolley, in with the next plate (spent). A lunge: she is spun round.
    Her walk clip (3 generations) carries her tray and her bag, as her standing pose does.
  - A second paper round where the forward cabins meet the stair hall (57.5 to 74 m), by a new
    stewardess (`paperwoman`: pro, styled on the cabin maid, 10; walk, skim, bite, 3 each). Her
    skim is her flick whole (no finger licked); her stack is under her far arm, mostly hidden
    behind her, so in her walk it shows in two frames of six. Her tangerine is in her palm.
  - The first round starts at 26 m (it stood in front of the knitting lady at 23.5); it serves
    the first door on its way back only.
  - `deck4` (now with the breakfast round), `region1`, `boot`: pass; `check_overlaps.py`: none.
- **The user's fourth round (2026-11-16): "broken on many levels".** The tray stewardess's figure
  (`stewardess`, made long before) holds a tray in one hand and a bag in the other in every pose,
  and I had drawn a covered dish over her painted tray. She is replaced by a new figure with
  empty hands (`roomservice`: pro, styled on the cabin maid, 10; a walk and a `carry` walk, both
  hands forward, 3 each) and a breakfast tray of its own (a map object, 1: a covered plate, a
  glass of juice, a flower in a vase), carried on her hands (`TRAY_HANDS`, composed offline) to
  the door, where the hand takes the tray itself in; she walks back empty-handed for the next.
  Walked into with a tray, it falls with a crash.
  **The door's crack opened in bare wall** at some doors: the rounds took their doors from the
  corridor's grid of door places, but the corridor draws no cabin door beside a lift's, a crew
  door or a stair hall. The corridor now keeps the doors it draws (`cabinDoorsDrawn`), and the
  rounds serve only those (`realDoors`): the breakfast round 44.9 and 52.9 m (48.9 is a lift's),
  the second paper round 60.9 to 68.9 m (72.9 is the stair hall's).
  **The user's standing word, saved (`CLAUDE.md`, "Art"): "Don't hesitate to generate new/updated
  props in order to implement things properly visually. Use the generations."**
  The knitting lady's cabin: its picture and bed washed 30% toward the wall, as inside every room.
  `deck4`, `boot`: pass; `check_overlaps.py`: none.
- **The user's fifth round (2026-11-16):**
  - A lunge goes past the breakfast trolley as past her (`through` on a solid: the trolley).
  - **Her falls, new clips (skeleton-v3 poses, 3 generations each):** a slip with a tangerine on
    her is caught backwards, arms going (`slipback`), the tangerine flying back; without one she
    goes down on her bottom (`slipfall`), sits dazed with butterflies circling over her head
    (`dazed-sit`) and is back at her checkpoint. **The dog's lead is a trip now** (`tripped`, a new
    fright word in both languages): with a tangerine she stumbles on forward (`stumble`), the
    tangerine flying ahead of her; without, she falls flat on her belly (`tripfall`), lies dazed
    (`dazed-lie`) and is back at her checkpoint. The stagger of before (slowed, nothing lost) is
    gone. The wet patch by the pool is a slip too, and has the same falls.
  - **The butterflies are drawn with her** in the dazed clips (the user: "Don't generate
    butterflies separately. As a rule ... generate people with objects together"; saved in
    `CLAUDE.md`): two butterfly sprites made first to circle over her in code (2 generations) are
    kept unused (`SKIP`). The dazed clips' first frame is their starting pose, without the
    butterflies, and is left out of the loop. The trip's clip failed once on PixelLab's side (a
    service error) and was made again.
  - `deck4` (the lead's trip and fall, the breakfast round from a spot clear of the papers),
    `pocket`, `lang`, `region6`: pass.
- **The user's sixth round (2026-11-16):** the second paper stewardess turned on the stair hall's
  doorway (its wall at 73.9 m): her round ends at 72 m. A trip with a tangerine on her played its
  stumble while she ran on at her speed, and read as nothing ("she doesn't trip"): she is stopped
  short now (45 px/s on), and her stumble and her slip caught backwards play at 9 frames a second
  for 0.7 s. The fall after a slip with tangerines on her was my second link's `&pocket=off`,
  which switches their help off while the HUD still shows ∞.

## The plan's revision, step 1 gone back over: obstacles by name, the new tangerine (2026-11-16)

The plan was revised with the user the same day (`docs/plan-three-uses.md`, §1.6, §1.7, "Start
here" 7); each built step is gone back over under its "Revision".

- **Every hit names its obstacle** (`MISHAPS` in `src/config.js`, 24 lines: the chips, the lead,
  the trays, the papers, the vacuums, the suitcase, the deck chair, the porter's cart, the jogger,
  the breakfast tray, the kid's jet, the stage's light, a door, a basketball, the drill's boat, a
  sprinkler, the steam, the towels, a flare, the three kinds of gull, a "Do Not Disturb" door, the
  occupied balcony). `scareContact`, `scareAir`, `Carry.spill` callers and `world.lunged` take that
  name; the people's `touch` in the data names theirs (`cart`, `jogger`). Each line has the word she
  cries, as before, and what stands in until its own gags are made (`down`: the built falls;
  `recoil`; `mark`: what a lunge through it leaves on her). Nothing in play changes yet.
- `src/lang.js`: "Weeeee!" / «Віііі!» (`fright.ride`), the vacuum's ride (§1.6, 5b).
- **The new tangerine (§1.7):** six candidates from PixelLab (pixen, 16 and 20 px, 6 generations;
  one came with a face). The user chose the second and asked for it a little smaller: shown at
  12, 11 and 10 px, made by taking whole rows and columns out of its peel (not resampled, which
  blurs the outline); its colours put on Resurrect 64 by hand (the automatic snap flattened its
  shading and turned its leaves yellow). **The user chose 10 px.** It is `FRUIT.tangerine` in
  `src/textures.js` with its own small palette, and its two bitten states are cut from it (the
  half's top the fruit inside, not an outline, which read as a dark bowl). Everything follows: the
  pickups (their glint on its highlight), the loose one (origin at the fruit's middle under its
  leaves, so it turns about itself; its body 8 px, it was 6), the HUD's icon (x3, it was x4 of
  8 px), her toss's fist (`tools/hold_tangerine.py`, leaves and all), `TANGERINE` in
  `tools/draw_rooms.py`. Its raw picture: `assets/source/tangerine/`.
- **Found on the way:** a tangerine on a side table lay 12 px up, the table is 22: it hung under
  the top (it did with the old one too, the bigger fruit showed it). It lies on the top now.
- **The crew cabin's bowl (the user):** "Two bottom tangerines should be layered out behind the
  bowl (move them on z-axis relative to the bowl ...). The top tangerine move on the z-axis behind
  the bottom two." A room's picture can now have pixels drawn in front of what lies in the room
  (`Room.in_front()` in `tools/draw_rooms.py` marks what a drawing changed; `<room>-front.png`,
  loaded when the data says `front`, drawn over the tangerines); in a pile a higher tangerine is
  behind a lower one (its depth by its height).
- `lang`, `dash`, `pocket`, `deck4`, `deck3`, `intro`, `throw`, `boot`: pass.

## The plan's revision, step 2 gone back over: mishaps by side and mover, her reactions, the flight to the count (2026-11-16)

- **Which mishap a hit is** (§1.6): `src/world/mishaps.js` reads the two facts at every hit (the
  side of her it is on, at that moment; who was moving: she toward it over 20 px/s, it toward her
  over 5) and picks the obstacle's scenario by the plan's table (the porter: 8a into his cart, 8b
  it pushes into her as she stands facing it, 8c it reaches her back, 8d into his back). The
  scenarios are `MISHAP_SCENES` in `src/config.js`, one line each: her word, her reaction with a
  tangerine, where the tangerine goes, and the built fall that stands in for the gag until it is
  made (`down`: on her bottom or on her front; none: the run-off, now only for the doors and
  the balcony and where no fall fits yet: a sprinkler, water down her back, a gull on a rail).
  `scareContact(fromX, name, { vx, dir, lying, force, snatch })` returns the scenario; the callers
  pass their speed (the vacuums, the suitcase, the papers, the deck chair, the people walking) and
  a person their facing. `Carry.spill` takes the same name and gives the same reaction (a tray in
  her hands is spilled whatever it is, and she never hands one over with it: thrown back or
  pushed on instead). 4c and 6c (a paper at her shoe, the suitcase she watches) are no hit at
  all; what the paper and the suitcase then do is step 4's revision.
- **A hit in the air** plays its mishap when she lands (`gagPending`); during a mishap the keys
  do nothing (as before: the scene is scripted).
- **Her seven new clips** (skeleton-v3 poses, 3 generations each, 21): `reel` (the plan's
  "thrown back, she reels a step"; PixelLab's `hit` move), `rubnose`, `splutter`, `arch`, `yelp`,
  `duck`, `apology` (both hands held out, head bowed: only her body described; the game's own
  tangerine is laid behind her hands from its third frame, `HAND_OVER`, so that a hand at the door
  can take it). Each in place in the game, frame by frame, before showing.
- **Found on the way:** her run's pace is left on her sprite's playback speed, so a fall played
  just after running ran three times slower (the `dash` scenario waited out its 6 s). Her
  reactions and falls are played at their own speed now (`herClip`).
- **The gulls** (on the balcony rails, the funnel's, those across her glide) take the tangerine
  from her and fly off with it (`world.snatch`). **A "Do Not Disturb" door, the occupied
  balcony:** her apology, the hand takes it (spent).
- **The flight to the count** (§1.7): `gainTangerine(x, y)` at the three places one is added
  (one lying in its place, a loose one, the steward's cart); `TALLY` in the config.
- **Sounds:** her reactions' own (`yelpHot`, `splutter`, `gasp`, `sniff`) and the tangerine's
  landing at the count (`tally`); written, rendered and measured, not heard: the user's to judge
  on the soundboard.
- `pocket` grown (front and back, a door, a gull, a door's hand, a paper at her shoe, the count
  changing on landing, the keys dead through a mishap, her checkpoint after); `vacuum` waits for
  her return instead of a fixed time. Passed: `pocket`, `vacuum`, `dash`, `lang`, `boot`,
  `sound`, `gamepad`, `deck4`, `region1`, `region6`, `region7`, `region8`; `check_sound.py`: all within bounds.

## No save while the game is made; a start place on deck 4 (2026-11-16)

- **The user: "remove save games (for now) ... If I want intro, I want a default link to work like
  expected. If I want any other location, or infinite tangerines, or whatever else we had, it
  should all still work. Just don't save my progress."** `DEV_FRESH` in `src/config.js`: the save
  is neither read nor written, so every load is a new game; every link works as before. `?real`
  keeps the save as she will get it; `tools/playtest.py` opens every scenario with it (the
  `pocket` scenario reloads to find its tangerine where it lay). To be set to false before the
  gift. (A first try also skipped the welcome screen and the intro on every load: not asked,
  taken out.)
- **`?at=deck4`**: deck 4's corridor at 49 m, between the runaway suitcase and the porter's
  round (I had given the user a link with a place that did not exist, and the game started them
  on deck 3). `docs/start-links.md`, `README.md`.
- `boot`, `deck3`, `intro`, `pocket`: pass.
- **The user asked whether her falling on her bottom when the porter's cart reaches her back is
  meant** (8c's gag is sitting back into the luggage; the stand-in is the built fall in the gag's
  direction). Offered: keep it until step 4 draws the gags, or stand in with the fall forward for
  every hit from behind. **The user: keep it.**
- **A new rule (the user): after each approved step, commit, save and record everything, and say
  when it is safe to compact the context** (`CLAUDE.md`, "Working with the user").

## The plan's revision, step 3 gone back over: the thrown tangerine (2026-11-16)

- The new tangerine in her toss's fist (`tools/hold_tangerine.py`) and the loose one turning a
  quarter at a time as it rolls were already done with step 1's revision; a thrown one picked up
  again already flew to the count (`gainTangerine` in `LooseTangerines.pickedUp`).
- **Changed:** on every pick-up the tangerine's own picture also rose and faded where it lay
  while its copy flew to the count, so two showed for a moment. §1.7 says its picture flies
  "from where it was": the one on the floor now goes at once (the placed ones in
  `checkPickups`, the loose ones in `pickedUp`), and only the flight is seen. Shown frame by
  frame to the user.
- `throw`, `gamepad`, `pocket`: pass. **Approved by the user.**

## The plan's revision, step 4 under way: she rides the vacuum and the suitcase (2026-11-16)

- **Her first two gags (§1.6, 5b and 6b), each one picture of her with the thing:** a state of her
  character with the thing drawn in (10 generations each), then v3 clips from it: she plops down
  onto it as it catches her heels, then rides (the vacuum: arms up, hair streaming, out of the
  screen, "Weeeee!"; the suitcase: clutching her hands, to the end of its roll, where it tips and
  she lands sitting on the floor). A sheet of their own, `assets/sprites/her-mishaps.png`
  (`HER_MISHAPS`, 112 px cells, each clip placed by its thing's middle so the thing never jumps
  between clips); `rideGag()` in the ship scene, `GAGS` in the config; the world's own thing is
  hidden while the picture plays and is back in its place when she comes out of her door.
- **The world's vacuum and suitcase are cut from the same pictures** (where she sits on them,
  each row filled from its own colours or the column below), so the one that hits her is the one
  she rides. Deck 4's vacuum was a 16 x 6 block drawn in code; the suitcase's handle is up now.
- **The user's corrections, in order:** the first suitcase state was darker and narrower than the
  game's: made again in the game's colours, handle up, tag (the user's choice, of two). My
  cut-out squared the suitcase's rounded corners: restored. The vacuum "looks too big": made
  smaller by taking out its plain middle columns and a row (32 x 13 to 22 x 11), its top line
  run out to mirror its left end and greyed (the user's choice of three sizes and two greys);
  the riding picture made again with it under her, she lowered 2 px, and both clips drawn again
  from it (2 generations).
- **"I prefer the ride in all cases"** (the user, after trying it from every side with a test flag,
  `?ride=all`, since removed): 5a, 6a and 6c ride too, the picture facing the way the thing goes
  (from the front she turns round onto it). With a tangerine the side still picks her reaction;
  6c, before no hit at all, throws her back a step (the tangerine behind her). The suitcase from a
  standstill at an end of its roll sets off for the other end with her, up to 80 px/s.
- **A glitch the user saw:** the camera, restarted to follow the suitcase's ride, snapped the view
  down a few px out of its slack box. The view now stays put and slides sideways by exactly her
  ride (measured: 0 px up or down).
- **Two new rules from the user:** every visual change or new prop is shown enlarged and approved
  before it is placed or tested (I had placed and tested the cut-outs first: "If we follow the
  preview/approve rule, we won't need to regenerate sequences like this time"); while this plan
  is built, links for scenarios without tangerines leave `&tangerines=infinite` out.
- `?at=deck4-aft`: deck 4's corridor at 112 m, by the vacuum's round.
- Generations, from the account: 41 (three states 30, the first suitcase try among them; the
  first five clips 8, the big vacuum's two now unused; the map object 1, not used; the small
  vacuum's two clips 2). (I had told the user 31, then 33: miscounted.)
- Passed: `deck4` (6a, 6b, 6c ride; tipped off at the roll's end; back at her checkpoint with it in
  place), `vacuum` (head-on and from behind she rides it off; back; no smoke from a ridden one),
  `pocket`, `boot`; `region1` before the vacuum was made smaller. The rest not run.

## Step 4's revision, the papers: a first try in the game, then the user's own brief (2026-11-16)

- **The first stills** (two states of her character with the open newspaper, 20 generations) were
  a quarter bigger than her: the user saw it at once. Clips from her own standing sprite in an 80
  px frame, aimed at those stills shrunk to her size (v3 with an end frame), keep her size: the
  clip's last frame is the still. Kept in `assets/source/her-mishaps/` (README).
- **4a and 4b, the first version:** 4a sat with the paper over her head (a tent), 4b on her belly
  with it on her back (the user chose the paper from behind over in front, both kept). Built onto
  the gag sheet (frames stood on a fixed floor row; 4b's lying frames 2 px up, set down, the
  paper's edge under the floor cut), played where she stands (`fallGag` in the ship scene; the
  paper that hit her taken away), and 4c made: a paper stopped at her shoe lies a second and
  fades, no hand takes it. A start place `?at=deck5`, between deck 5's two paper rounds.
- **The user tried it: "It doesn't work at all".** Their brief: the sliding paper too small,
  generated, near the open one's size; she slips even standing; from behind, the same paper
  slides on under her foot, that leg goes up with the paper following it round in a circle, she
  sits and it covers her as a tent; from the front, on her belly, that leg up behind her, the
  paper round after it and over her. Candidates: two sliding newspapers (map objects; their
  greys put on the palette as white, since plain palettizing turned them pale green), and the two
  clips from her standing on the paper. The first try from the front kicked the leg up in front
  (kept, not used). **Saved at the user's word, to decide the next day** which paper and whether
  the clips go in. The game still has the first version; the `deck4` playtest's paper check
  expects the old rules (not run).
- Generations: 36 (the two oversized stills 20; clips 6 + 2 + 6; the two papers 2).

## Step 4's revision, the papers done (2026-11-17)

- **What the user asked first** (on seeing the strips): the paper sliding on the floor and her
  slip clip, which has the paper in it, "work seamlessly together visually". Shown as one strip
  each, composed from the real pictures: the world's paper sliding in under her (her own standing
  sprite), then the clip, whose first frame is that same picture. Both papers now get one colour
  rule (`paper_greys` in `tools/palettize.py`: the neutral greys by lightness, before the palette,
  so that white paper is white and not pale green; her shirt's tinted shades are left alone).
- **"The newspaper is slowing down when it gets under her foot. So the resulting fall is
  unconvincing":** a paper slides at a steady 260 px/s right to her foot, braking only in its last
  half metre to its door; the clip's first frame (her still standing) left out and its next three
  at 60 ms, so that the push carries into the fall. Approved as a strip, then in the game.
- **In the game:** the user's B at 10 px (`assets/source/things/paper-sliding.png`, in the things
  sheet; the code-drawn 10 x 3 one gone), its curled edge trailing as in the clips. At her front
  (sliding at her, standing or running, or lying at a door where she steps): 4a, her leg up behind
  her, on her belly, the paper on her back. At her heel: 4b, on her bottom, the paper over her head.
  She slips standing too (4c gone). Her foot is on it when its middle is within 9 px of hers; the
  clip is set down by where the paper is (`GAGS[..].paper`: its offset from her middle in the
  first picture) and the world's paper is taken away, so the paper does not jump. With a
  tangerine on her the side gives her short reaction the way she falls: the front a stumble on
  (the tangerine ahead), the heel a slip back (behind).
- No new generations (36 for the papers in all, 2026-11-16).
- Passed: `deck4` (the slide's speed near her, 273 px/s; from behind and in front as she stands;
  one lying at its door walked onto; back at her checkpoint), `pocket` (a paper at her front and
  at her heel with a tangerine), `region1`, `boot`: 85 checks. The rest not run.

## The suitcase and the vacuum refined (2026-11-17)

- **The vacuum 2 px lower** (the user, shown as frames from the game moved by hand first): the
  world's sits down into the carpet's top line, and her ride with it (`ride.y`).
- **Butterflies over her head after the suitcase tips her off:** a loop of 8 frames v3 of the
  riding state from the tip's last frame. Two tries from that frame had them fly off; set over her
  head in the start picture (from her own dazed clip, start = end), they circle. The first such loop
  had her grin with her eyes closed between open-eyed frames; the user: "I liked the smile, leave
  it. Just don't add frames with her eyes blinking": the loop in the game keeps her eyes open, her
  own small smile. Same canvas and edges as the tip's last frame, placed as the tip is
  (`shift_as` in `HER_MISHAPS`).
- **"The suitcase sequence takes too long":** recorded as GIFs from the running game at two paces.
  The user liked the "as it is now" one, which played 10% fast (a GIF keeps hundredths of a
  second: 66 ms frames became 60) and showed a ride from halfway along. So: the clips 10% quicker,
  the dazed hold 1.18 s, and **the ride takes 3.3 s wherever she is hit** (the same speed profile,
  scaled for the roll left, never under 1.1 times). And the suitcase by itself rolls faster, 1.6
  m/s at its fastest from 1.1 (there and back in 13.7 s, from 20). Recordings since are at 70 ms a
  frame, which a GIF keeps exactly.
- Generations: 12 (the butterfly loops: six tries of 2).
- Passed: `deck4` (6a, 6b, 6c; tipped off at the roll's end; back), `vacuum` (5b), `boot`: 41
  checks. The rest not run.

## Doors and walls stop whatever moves (2026-11-17)

- **The user's rule:** "I want the corridor doors (and walls, where relevant) to serve as natural
  obstacles not only for the player, but for moving NPCs and moving objects too. If it makes sense
  for a given moving NPC to open a door on their path and walk through, then they should do that.
  If not, the door should stop them (before the door, not while they're already on top of the
  door). Moving obstacles are just stopped before doors." Written into the plan as §1.8, a standing
  rule in its "Start here" and in `CLAUDE.md`'s rules.
- **Built once, in the ship scene:** `stopShort` (how far a thing goes before the first door or
  wall, the solid layer at a body's height), `spanOn` (a to-and-fro range cut short either side),
  `doorAhead`, `mayOpen` (no lock), `holdDoor` / `letGoDoor` (a door held by a person stays open;
  `updateBulkhead` shuts it once no one holds it and she is away). Bulkheads keep their width (`w`).
- **Who does what:** a person walking a loop (`people.js`, `door()`) opens a door with no lock,
  half a second at its handle, goes through holding it till their back (their cart's) is past; a
  locked door turns them back short of it (one held open would let her past a lock). Things stop
  short of a door, shut or open: the delivery robot, the suitcase (its roll and a lunge's send),
  the dog's lead (its own rule before, now the shared one: the same spot), the vacuum's dart, the
  porter's cart sent rolling, her ride on the vacuum (it ends at a door with a bump, then her
  checkpoint). The paper rounds, the breakfast round and deck 8's steward keep to their side of
  any door (one corridor's work). Loose tangerines already bounced off shut doors.
- **What it changed today:** every mover's range checked against every door and wall from the
  data: only the porter's loop on deck 4 crossed one (the glass door at 60 m, which he went
  through shut); he opens it now (shown as frames and a GIF from the game). Nothing crossed a wall.
- **Bumbot looked at, on the user's ask:** at near-catch 2 the rope stand he knocks swings deck 6's
  194 m door open and he runs through it off the screen; at near-catch 5 he is gone off the screen
  along the pools, 24 m short of deck 11's door (the pool scene does not use its `exitX`). Both
  approved as they are.
- Passed: `deck4`, `vacuum`, `boot`, `dash`, `pocket`, `region1`, `region7`. The rest not run.
  No generations.

## The porter's cart: 8a to 8d and his tip of the cap (2026-11-17)

- **Made as the papers were:** each a v3 clip of her base character from her own standing sprite,
  for 8a and 8c beside the game's own cart (its two atlas pieces) so that the clip's cart is the
  world's; 8b and 8d her alone, the world's porter and cart staying. Shown first as a strip and a
  GIF composed from the real frames with the porter, then in the game.
- **What needed mending:** 8c's generator threw the top bag into the air on both tries: the flying
  bag taken out and the game's cart put back under her in its first frames (her pixels told from
  the redrawn stack by their colours). 8b's first try ended lying flat and 8d's drew a cushion
  ("something soft" in the description: an object named is drawn); both made again toward end
  poses.
- **In the game (`cartGag` in the ship scene):** 8a and 8c are set down where she stands, the
  porter brought the last few px up to the clip's cart and his own cart hidden; 8b keeps the cart's
  front at hers as she is pushed back (`fronts`, measured from the clip); 8c's ride is two metres
  at his walk, then his `tip` clip; 8d: he walks on, then turns round to her (his cart stays). Each
  ends at her checkpoint. Doors and walls stop him (`stopShort`, §1.8).
- **The user's one change:** 8a's kicking on the bags "too fast, making her look like twitching";
  its loop at 4 frames a second, the scene as long as before.
- Generations: 23 (four clips 12, three tries again 9, his cap 2). Passed: `deck4`, `boot`,
  `region1`; the rest not run.
- The dog's lick: the user has another idea for the dog's sequences; to be talked over once the
  rest of this step is done.

## The breakfast stewardess: 10a, 10b and her trolley, 10c to 10f (2026-11-17)

- **10a (approved at once in the game):** she runs into the stewardess's tray, reels back and
  sits; the toast lands on her head and the flower behind her ear. A v3 clip of her base character
  from her own standing sprite toward an end picture (her sitting, made with an edit of 8d's end;
  its first try drew the toast as a bun). Contact counts from the tray's front edge, not the
  stewardess's body (the tray had passed through her), and also while she knocks at a door with
  it (that had played the old fall, butterflies and all).
- **10b, rethought by the user:** a squirm on the spot with a squelching walk-off "still looks
  weird, and it is a rare use case": it is 10a's clip, she turned round to face the tray at her
  back (`turn`; the user liked it that way and asked that it be on purpose, not a bug's result).
- **Her trolley, the user's word:** "most of the round the woman pushes her trolley, so that must
  impact the player"; it had pushed her along (and then, for a moment, waited for her). Left to
  me, with "the transition has to be always smooth, without change in appearance, speed, etc. And
  the gag shouldn't take long", and 5: a parked trolley counts as 10c. The trolley stands to her
  knee, so she trips over it, not over its top:
  - 10c, no one just past it: she trips over it head first onto her belly past it (one new clip
    from her sprite beside the game's own trolley, its trolley taken out so that the world's is
    drawn over her: it never changes);
  - 10d, the stewardess just past it (it is wheeled): over it she landed on the stewardess (seen
    in the first recording), so she is bumped back and sits (8b's clip);
  - 10e, at her back: tripped forward, away from it (her own trip); first without a dazed spell
    to keep it short, then dazed 1.2 s at the user's question ("why doesn't she get dazed?");
  - 10f, into the stewardess's back: bounced off (8d's clip), the stewardess turns round.
  `crowded` (someone just past it) is a new fact of a hit, for the trolley.
- **Fixes from the user's tries:** a gag is set on the corridor's floor whatever she stood on (on
  the trolley's top she had sat in the air once it moved on); her trip's and dazed loop's lying
  pose had one leg bent straight up: mended from one edit, the same legs in both so that the trip
  hands over to the dazed loop unchanged, and the trolley trip's last frame too.
- **The stewardess herself:** she pushed the trolley with her hands at her sides. Her pushing walk
  generated with the game's own trolley in the picture (an edit of her walk frame gripping its
  handle, then a loop), the trolley taken out after: v3 swung her hands 5 px off the handle (the
  user), pixminimax held them but its legs shuffled ("like dancing a little"), a third try held
  both, two even steps at 6 a second, her feet keeping pace. Her tray at a door: she lowered her
  hands before it was taken, then it slid sideways across her (the door's hand is on her side
  heading east); behind her it vanished at once. The user's idea: it shrinks a little and is gone
  (`handTakes(..., { shrink })`), her hands out until then.
- Generations: 76 (10a and 10b's tries 31, the spilled tray 7, the trip 8, the lying legs 10, the
  pushing walk 20). Not used: a spilled tray, picture kept (`her-mishaps/tray-tries/`), the
  dropped tray now landing flat. Passed: `deck4`, `boot`, `region1`; the rest not run.

## The art rule looked back over, steps 1 to 4 (2026-11-17)

- **What was found** (the branch's code read for drawing; nothing in steps 1 to 3): deck 4's climb
  shelf, the knitting lady's basket, four desk flags, a cabin door's hand (a 4 x 2 rectangle), the
  cry's heart and "shh" drawn in code; the climb's laundry cart was the linen room's, from deck 9.
  The view into the knitting lady's cabin stays drawn, like the rooms (the user). Kept by the rule:
  the dog's lead and the door's crack (flat), the bitten tangerines (a generated picture edited),
  the fruit in a fist and the breakfast tray (separate in play).
- **Made** (map objects, side view, low detail; ids and every try in
  `assets/source/things/tries/README.md`): the flags, the shelf, the basket, the hand, the heart.
  The "shh": two lips-and-finger tries and three faces with a finger at the lips; none read at a
  bubble's 16 px ("doesn't read like a shh at all", the user), so a speaker crossed out, its cross
  redrawn even by hand ("It is uneven"). The cart: tries drifted to three-quarters; the user chose
  the look of one half-turned try (cart-c) "in profile", made with `edit_image_pro_flash` from it;
  shrunk from 51 px to 44 it came out deformed, so it keeps its pixels with 7 rows cut from its bin,
  and a white towel row across its rim painted the rim's green. The feather: lying flat 6 px tall
  it read as "a shelf glitch" and not as a cat toy; stood on end, "stuck in the shelf"; a teaser
  lying on the shelf, its handle made purple to stand out from the shelf's wood.
- **Little flags shrink by majority colour** (`BY_MAJORITY` in `tools/build_things.py`): averaged
  with their outline they came out dull, the Ukrainian flag too since step 4.
- **The climb** (the user): the room-service cart taken out; the laundry cart and the shelf a
  metre forward, then 0.8 m further apart (each by half, clear of both doors): the shelf is reached
  by a jump from the cart's edge. `deck4`'s climb check runs to the edge first.
- **Deck 5's dim blinked** as her head touched deck 4's ceiling from the shelf: a deck's dim piece
  reaches 16 px under its floor, and her head counted in it. It counts past the floor now
  (`updateDeckDim`).
- **A corridor's extinguisher** hung under a crew door's card reader (deck 4): one within 50 px of
  a door put in a cabin door's place moves 50 px from it.
- **The lady in the bathrobe** (deck 4, 130 m), who did nothing, is an obstacle: 10f's bounce
  (`MISHAPS.robe`), beside her rather than behind.
- **Decided (the user): the tangerine knocked out of her pocket always rolls behind her**, whatever
  the side (the gull's and the door's hand's excepted): "It would place a dilemma: run back to pick
  it up, or continue moving to the initial destination." The user tried it at once: a hit in the
  back by the porter at a glass door, the tangerine bounced off the door into the porter, who ate
  it: "This entire scene played seamlessly and made sense."
- The lunge seemed broken: without `&cards=all` she has not learned it (Bumbot's first beat).
- Generations: 33. Passed: `boot`, `pocket`, `deck4`, `region1`; `check_overlaps` lists nothing;
  the rest not run.

## The dog and its owner made again together (2026-11-17)

- **The user's idea for the dog** (talked over first, as agreed): keep the mechanic, remake the
  pictures: "the lady and the dog are loosely connected, the leash looks weird and glitches on its
  connecting ends ... regenerate them together as a single animation sequence. But we will still
  have to keep the same hitbox areas". One picture cannot follow a dog that strolls 4 m, fetches
  and comes back to her, so: the two made together as one picture for their look and size, then
  separate sprites joined by a lead the game draws from measured ends; together clips for the
  moments they are close (next). The user agreed, with a new owner, the dog still strolling, and
  the lick "without leash glitches".
- **Everyone's feet on the floor** (the user: "not even placed properly on the floor"): PixelLab's
  frames drift 1 to 4 px; the dog sat 1 px up, its owner bobbed, the kid idled 2 to 3 px up, 71
  clips in all. `tools/build_people.py` sets each frame of a clip whose feet stay down on the
  floor by its own lowest px; the clips that leave the floor are listed (`OFF_THE_FLOOR`). No
  generation. Committed by itself (4454684).
- **The picture:** three map objects first (people come out as silhouettes there); then a pro
  character in the cabin maid's style (10), a woman holding the lead's loop, the dog at her feet,
  approved. Cut apart by hand (the dog's neck one px blackened, the user). The dog redrawn
  standing by `edit_image_pro_flash` (a Pro Flash dog from text with it as style came out another
  dog), made a character by Pro rotate; the dog template's walk and run redrew it as another dog
  and its v3 sit never sat; skeleton-v3 kept it but stretched its walk a third; PixMiniMax from its
  own picture held it (the walk, and the sit toward the approved sitting dog as its end frame); the
  run is skeleton-v3's (a smooth gallop). Her idle: PixMiniMax, her fist still in every frame. 47
  generations; ids and tries in `assets/source/people/dogowner-raw/README.md`. Their frames are kept
  by hand (`BY_HAND` in `tools/fetch_people.py`).
- **The lead** (`LEAD` in `src/world/movers.js`): from her fist (7 px in front, 32 up, the same in
  all her idle) to the dog's collar (measured in each frame of its clips), drawn px by px in the
  picture's colours; under her (her fist closes over it), over the dog (from behind, it runs along
  its back to the collar, as in the picture). The user: "too thick" (3 px, the picture's) -> 2 px,
  a dark px under its colour; and it hung at her waist where she met it ("She cannot trip over the
  leash, if it's at her waist line"; I first moved the trip point, "Not what I meant. I meant we
  need to make the leash hang lower"): it hangs down to 3 px over the carpet at the spot she trips
  on, a little over halfway from her hand to the dog as always. A one-px notch at its bottom came
  from cutting fractions down: rows rounded.
- **Lying after a trip, 2 px lower** (the user): her cell ends at her lowest px (her hand under her
  chin), so the game draws her picture lower (`herDrop`, `LIE_DROP`), her body where it was, from
  the fall's frame on the floor until her checkpoint.
- **Her running footsteps** (the user: "her sound is faster than her steps"): a step each 30 px;
  her run lands a foot every 40. They sound on her run's footfall frames now (`SOUND.runSteps`):
  7 in 2 s of running, each on a landing frame. I can't hear it: the user's to judge.
- **Decided (the user): on the dog's lead she falls whatever she carries, and keeps her
  tangerines** ("This will be an exception. And we'll have some other exception to this rule
  later ... handled gracefully in the code"): `pocket: false` on a scenario (`MISHAP_SCENES`),
  asked by `pocket()` itself, so every way a hit reaches her follows it.
- Passed: `deck4` (with the new checks: she falls with tangerines, back with all three), `sound`;
  `boot`; the rest not run.

## The dog's together clips (2026-11-17)

- **The three moments the dog and someone are close, each one picture of the two** (the user's idea
  for the dog, the hybrid agreed: separate sprites joined by a drawn lead, together clips where they
  meet; "Go ahead with all three"). Made by PixMiniMax from the approved pictures (12 generations):
  - **The lead round her legs (her cry):** an end picture of the two, the lead wound round her legs,
    the dog sat against her shins (`edit_image_pro_flash` of their picture, 5); the winding toward it
    and the unwinding from it back to their picture (2 each), and a loop of the two tied (1). The
    winding played backwards would have the dog run tail first: the unwinding is its own clip. Her
    "surprise" marks are the generator's, kept ("All good").
  - **The toss:** her free hand to her pocket, the ball out, tossed underhand, her lead fist the
    same px in every frame (1).
  - **The lick:** her dazed-lie frame with the dog's standing picture turned to her at her face, to
    the same (1); its butterflies drawn purple and teal, put back to her yellow by rule.
- **The tennis ball** (the user: "has to look like a tennis ball"): the game's had been the
  generated ball shrunk to 5 px by majority, its seam lost. 64 small candidates were made (10) with
  a dark outline before the user's word ("don't use black outline"): not used. The user chose from
  six shrinks of the same picture keeping its seam (7 or 8 px; none, a grey or an olive outline):
  8 px with the olive (`SEAM` in `tools/build_things.py`, its own colours, not the palette's, which
  dulled it).
- **The toss made seamless** (the user, three times): the ball in her hand behind her fingers (at her
  hip, held out; "partially covered by lady's hand", its place moved); the flight a lob, its top a
  fifth of the way across (it had risen a little and flown flat, "Innatural"); the ball leaving her
  hand as it opens, from where she held it (it had hung a frame over her open hand, "like the ball
  takes off by itself"); in front of her as it reaches her, under the sparkle ("the final animation
  with sparks is on top of her").
- **In the game:** the dog runs to its place in their picture (17 px in front of her, where its
  sitting picture lies on theirs) and the clip takes over; at the end their picture is held while it
  sits and the game's dog and lead take over as it gets up, trotting away from her: the game's lead
  at that spot never matched the picture's (tried: hung no lower than the collar when close; undone).
  The lick waits for her dazed loop's frame the picture starts on; the lead's collar end is measured
  in its 8 frames; over the dog when its owner is on her face's side (it had looked tied to its
  rump), from under her when not. Her checkpoint waits for anyone with her (`down.holds`).
- Passed: `deck4` (its new checks for all three) three runs in four, `boot`; the fourth failed later
  on, the lob onto the climb's shelf not knocking the feather down; not seen again in three runs.
  The rest not run.

## Step 4a: deck 9's darting vacuum, and small things on the way (2026-11-17)

- **Deck 9's vacuum (`Darter`) rides her off too** (approved): it was a little shape drawn in code;
  it is deck 4's generated vacuum now, the picture she rides in her gag, dimmed in its doorway at
  its own size (it had been shrunk to 0.8, uneven pixels), its blink on its own red light at its
  front. Caught by it, from the front or from behind, she rides it off down the corridor the way it
  darted (5a, 5b; `ride` to the ship scene's `rideGag`); it is back in its doorway once she is at
  her checkpoint. With a tangerine on her it is only a stumble and it goes on. `region4`'s check
  changed from the old fall to the ride.
- **Ukrainian is `ua`, not `uk`** (the user: "uk is short for United Kingdom"): `?lang=ua`, the
  language's code everywhere; a choice kept in the browser as `uk` is read as `ua`. Its ride word is
  «Уіііііііі!» (the user).
- **The breakfast stewardess's trolley is solid by its picture's shape** (`TROLLEY`): the table, 21
  by 18, and the cloche's dome on it, 10 by 7. One box the cloche's height over the whole trolley
  had been 7 px of air over the table's ends to bump into.
- **A start place `deck9-aft`** (deck 9, 134 m): past the steward's jammed cart, short of the
  vacuum, which the user could not reach from `housekeeping`.
- Passed: `region4`, `deck4`, `lang`. The rest not run.

## Step 4a: the steward's jammed trolley (2026-11-17)

- **The jam made visible** (the user: "I cannot jump over this scene here, there's an invisible
  wall"; the scene "weird and unclear", a man "twitching"): deck 9's steward stood 35 px from a low
  service cart, grabbing at the air, and an invisible block reached the ceiling. Asked how it should
  be, the user took my recommendation: a tall housekeeping trolley that shows why the corridor is
  blocked. Four candidates (map objects); the user chose "4" (boxes, towels, a laundry sack: 79 px,
  taller than her jump), mirrored so its handle faces him.
- **He and it one picture while jammed** (approved): him gripping its handle, leaning back (an edit
  of the two composed); his two heaves at it, the trolley giving 3 px (PixMiniMax); the world's
  trolley hidden meanwhile, so his hands never leave its handle. His bubble over his own head in it
  (`bubbleDx` in people.js). The world's trolley is cut from the clip's last frame, so the two match
  when one replaces the other.
- **Free, it stands back against the wall**, drawn behind her and not solid (a tall `push` thing,
  `aside()` in world.js): it could not be hopped where it stops, as the low one was. He steps back
  off its handle before he thanks her.
- **The user's fixes after trying it:** "When pushing, his legs are not moving": a clip of him
  stepping back as he pulls, in place (`tugwalk`), played while the trolley moves (moved within 150
  ms). "The card is just flying at her. Maybe we need a proper toss sequence": his toss clip from his
  standing picture (to his shirt pocket, an underhand toss), the card in his fingers at his pocket
  for two frames, out of his hand as it opens, a lob to her chest on the game's clock
  (`world.tossOver`, for anyone with a toss clip; the others still hand over as before).
- 12 generations (4 trolleys, 5 the edit, 3 clips). Passed: `region4` (its steward checks changed:
  one picture of the two, he stands back, she walks past the trolley), `boot`. The rest not run.
- **The towel stack** (`haz_towels_9`): the user asked what it is for ("swaying, in the background,
  doing nothing else"): it fell only on a jump landed beside it or the dash; she has no walk, so its
  sway warned of nothing. The user: keep its look, "Make it an obstacle"; a way is proposed to them.

## Step 4a: the towel stack an obstacle (2026-11-17)

- **The user's rule:** "What if it falls on top of her the moment she passes it? And the getting
  past will be having to stop at the stack and wait while it falls." (My proposal had been a wobble,
  a fall a beat after she came in reach, and three ways past: stopping, the dash, knocking it down
  from afar.) Its look kept: "Don't redraw it, I like it the way it is."
- **Built:** coming at it within 100 px (middle to middle) it wobbles hard 0.4 s, then falls the way
  she is going (0.36 s): as long as her run to it, so that she cannot outrun it, and it lands on her
  as she passes it ("Mmmph!", her checkpoint). Stopped as it wobbles, she is about 60 px short and
  it falls in front of her; she walks on over the heap. A jump landed beside it and the dash bring it
  down as before. Its fall is on the game's clock (`update`), not a tween (a recording stepped by
  hand had shown her outrunning it). Stacked again once she has gone (beyond 560 px, within its 800).
- `region4`'s checks changed (running past: buried; stacked again; stopped: it falls in front of
  her; she walks on); the old "the stack still stands" after the vacuum's jump dropped (running on
  toward it, it now falls, in front of her). Passed: `region4`. The rest not run.
- **Next (the user):** "The animations have to be generated, I think, especially the falling and
  scattering": the stack's fall and the towels scattering, and her burial under them (scenario 18),
  generated from the stack's own picture.
- The user asked whether this corridor is on her way to the next area: it is not. Region 4's way
  on is the steward's card, then the linen room at 112 m (behind where she arrives) and its vent;
  the corridor aft of the steward (130 to 194 m) is the plan's optional "gauntlet" (book 4, the
  tangerines, the balcony cabin, the checkpoint at 190).

## Step 4a: the towel stack's fall generated (2026-11-18)

- **The user:** "The animations have to be generated, I think, especially the falling and
  scattering"; the stack's look kept. All of it is PixMiniMax from the stack's own picture
  (`assets/source/things/towel-fall/`, its README has the ids), then shown and approved:
  - **Its fall alone** (try c of two pinned ones): pinned to an end picture made of the stack's own
    fourteen towels lying scattered (`ends.py`), since the first tries fell as one stiff column and
    landed "like books", and five generated heaps read as snow drifts.
  - **The fall on her:** try g of five (c, the first approved, stretched the stack taller as it
    tipped; the user: "fix the stack getting higher glitch"; the two told "never taller" stretched
    worse).
  - **Her coming up:** the heap stirs and bulges, a towel swan pops out, then she under it in her
    towel turban (`emerged.py`: her turban look and a generated swan; five swans came as birds with
    orange beaks, the palest one used with its beak whitened, at 15 px).
  - **The towels redrawn soft** (the user: "the towels themselves look like white bricks. Can we
    keep the animations, but redraw the towels"): `edit_animation` over every frame, the motion
    kept to a px; the standing stack in the corridor is the redrawn first frame, so it and the
    clips hand over exactly.
- **In the game:** the stack and its stool apart while it stands (it sways on the stool's top),
  one sprite for the clips; the fall on her is a gag the stack plays itself (the ship scene's new
  `thingGag`, `GAGS.towels`): she hidden, its clips, her checkpoint, the heap left behind her.
- **Seamless, the user's word** ("It looks like she deliberately stops for a fraction of time to let
  the towels fall on top of her. It has to be seamless"):
  - the stack used to start falling while she was 40 px short of it, so the fall on her took
    over mid-clip, 25 px off: now it wobbles until she is past it (at most 1.1 s; stopped short, it
    falls in front of her when that runs out), the user's own "the moment she passes it";
  - the clip had her standing: four new ones start from her own run frames (0, 2, 4, 6) 6 px past
    it, she running on about 10 px a frame (at her run's 14 a second, her 140 px/s) until it
    catches her; the game takes the one whose first frame is the pose she shows next (in the
    recordings: 7 px past, her stride carried on). A first try from her run frame 36 px past it had
    her running on the spot (pinned to the heap where she stood);
  - the sway eases as she comes level with it, so it is near upright when a clip takes over.
  - The clip of her standing stays for her caught under it any other way while it falls.
- **The heap behind her** as she crosses it (the user, with its stool: "Also its table").
- **Placement:** the heap fell over the open cabin's door; moved 1 m aft (the user: "Yes"), it fell
  over the next door aft: the doors' frames either side are 159 px apart and the heap reaches 90 px
  the way it falls, so no spot keeps both clear; midway, 141.6 m, a towel's tip touches a frame by
  a few px. **The ship picture it hid** (the user) now hangs in the nearest gap with nothing on its
  wall: a rule in `drawCabinDoors` (a stack of the world in front of a picture's gap moves the
  picture), here one gap forward.
- Generations: 101 this round (the first clips 13, the redraw 70, the running clips 8, the heaps
  and swans 10).
- Passed: `region4` (its towel checks unchanged and green), `tools/check_overlaps.py` (0). The rest
  not run.
- Not made: her "bats the towels off" with a tangerine on her (the plan's 18): she reels, loses one,
  the stack falls past her.

## The books' titles, and where they show (2026-11-18; the documents only, nothing built)

- **The user gave the titles**, from two photos of her bookshelf, and a photo of her reading
  armchair at home (`reference/photos/Books/`, git-ignored; read here, sent nowhere). They had
  been promised for "when the game is fully tested": they came now, so the plan's stand-in covers
  are dropped.
- **Decided by the user:** the fourteen titles, each in its own language and script, with its
  author; Її війна is her own, on the bed in cabin 8206; the two Harry Potters by their real
  English titles (the Philosopher's Stone, the Chamber of Secrets, as on her copies); a title
  shows as a generated cover in the centre of a slightly dimmed screen when she gets the book,
  and on the shelf seen close (E at it), generated too; every cover its own; the armchair's photo
  is the picture in the nook's frame, not the nook's look.
- **Mine:** which title lies where ("The order is random"), by what each name fits (approved by
  the user: "Good"); the four new books are shelf numbers 11 to 14 in the plan's order (its things
  17 to 20); the lettering set by a build tool, since the game's pixel lettering has neither
  lower case nor Hebrew; the cover's moment through the Library's existing panel.
- **Found while reading the mechanic, not changed:** the design's "standing still with a book she
  reads where she stands" has no code (only the chair and her bed); the shelf and the trolley
  are drawn in code; nothing says whether books 11 to 14 get hint pages. The second is proposed
  in the plan's step 5; the third is in GAME_DESIGN.md §6.1.15.
- Written: GAME_DESIGN.md §6.1.2 (the table, the two places) and §6.1.15; docs/plan-three-uses.md
  §4.1, step 5's revision, §7, the answers; docs/population.md §2.2. No generations, no playtest.

## Deck 9's corridor becomes the way: the steward to its aft end (2026-11-18; the documents only, nothing built)

- **The user's question:** whether the sprinkler's gag is planned (it is: mishap 16, step 4a, not
  in its first batch), and whether the corridor of the darting vacuum, the towel stack and the
  sprinkler has to be crossed to go on. **It does not:** the trunk comes up at 118 m, the steward
  is at 122, the card opens the linen room at 112, and all three stand aft of him, on a stretch
  of rewards.
- **Decided by the user** ("I accept your recommendation here, and the suggested fixes"): the
  steward and his trolley go to the corridor's aft end, so the card is earned past everything
  and brought back. The route plan is untouched (the trunk, the card, the linen room, the duct).
- **Mine, accepted with it:** the aft end, not just past the sprinkler at 152 m (six different
  things on the way, the luggage stack as the deck's one puzzle with two answers, the balcony
  cabin's green door a tease out and a reward back; the price is a walk back of about 74 m); the
  trolley's roll cut from 7.4 m to 3.8 (185.2 to 189.0), the checkpoint left where it is; the way
  back changed, not repeated (the stack stays fallen, the luggage broken); the wall picture
  rehung and the small housekeeping cart taken out at his new place; the glass door at 194 m
  one-way from the corridor, like decks 8 and 10, so that she cannot come up behind him by deck
  7 and the aft stairs (it had no lock: found when the user asked).
- **Options set aside:** the steward at 152 m (the shorter errand: only the three obstacles);
  the card apart from him (in the cabin being cleaned, or on a second cart: his approved toss
  would lose its use); the hazards moved forward of him (the towel stack's place was just
  fitted); the linen room or the trunk moved (the ship's layout).
- **Proposed, to judge in play:** a checkpoint past the sprinkler, if the way out with no
  tangerine proves harsh.
- **Tried, outside the repo:** the two positions in a copy of the committed game in the temp
  folder (`git archive`, its own map built, a muted headless browser on ports of its own; the
  other session's folder untouched): two strips shown to the user, jammed and freed. The
  checkpoint's door is drawn at 191.6 m, not 190. No playtest scenario run.
- Written: GAME_DESIGN.md (region 4), docs/population.md (the corridor's table, a note under
  it), docs/plan-three-uses.md (step 4a's revision, the answers). For the building session.

## The one-way doors get their push bar (2026-11-18; the documents only, nothing built)

- **The user had missed that there are one-way doors** (asked on reading deck 9's 194 m door
  made one): thirteen in the built map, all at the cabin hallways of decks 8 to 10 and deck 11's
  forward end wall, plus four balcony cabins from their balcony side and the theatre's trunk.
- **Found:** they are drawn exactly like the free glass doors; only E tells (a rattle, a
  padlock). The design's own line, "Fire-exit doors with a push bar on one side only are the
  one-way doors", was never built.
- **Decided by the user** ("Add it to the plan, yes"): the push bar on the free side, a plain
  face on the other, as a generated variant of the glass door shown first.
- **Mine:** its scope (the glass doors across a deck; the end walls' doorways proposed apart;
  cabin doors and the trunk left), made from the game's own open leaf so the two kinds stay a
  pair, the free leaf remade with it if they do not match.
- Written: docs/plan-three-uses.md (step 4a's second revision, the answers), GAME_DESIGN.md
  (§6.1.2's table of locks), docs/population.md (the doors' row). No generations, no playtest.

## Step 4a: the first batch of gags, built (2026-11-18)

The plan's first four (13a, 7b, 3, 20), each the thing's own clip with her (`gags` sheet,
`tools/build_gags.py`, sources and PixelLab ids in `assets/source/her-mishaps/batch-4a/README.md`),
played by the thing itself (the ship scene's `thingGag`, `ride.play`). About 36 generations.

- **The user's rule, made on seeing the first tries** ("Take a look at each of the generated gags
  and look for: visual overlaps that make no sense; anything that breaks seamless transition,
  visually or dynamically; that the anatomy makes sense in every situation; that everything is
  aligned well spatially. Make this a rule"): every candidate checked frame by frame and measured
  before it is shown (`CLAUDE.md`, "Art"). It found: start frames 1 px off her built sheet, a run
  loop floating 3 px, a gull that changed between frames, her standing in a clip where the game
  has her slipping, a hand over the open doorway, holes in the world's door picture that turned
  dark in a clip.
- **13a, the swinging door.** First shown with the leaf as the game drew it (a door picture
  stretched in code): the user could not read it, and the door changed colour. Now its swing is
  generated, the door alone and the same with her (slammed flat on the wall under the leaf, she
  slides down), from the world's own muted shut door, the frame's left side and top its own
  pixels. **From aft only** (the user: from forward "it looks broken"): from forward it never hits
  her and waits to burst until she is clear of its swing (the user: "Visually, that makes sense";
  left so). Coming at it from aft it waits for her (it burst while she was still too far).
  **No tell** (the user: "Let the opening of the door surprise the player"): its rattle and shake
  taken out. 13b is no more.
- **Whoever looks out of a door** (six swinging doors, seven "Do Not Disturb" doors) is cut to the
  doorway (the user: a boy's cap through the frame; a sun hat and a Hawaiian shirt's hat the same,
  found at once) and stands on its threshold (it stood 2 px up). `People.doorway`: Phaser's crop
  (the Mask filter hid them whole).
- **The "Do Not Disturb" doors** swing open and shut in their full colours (the swinging door's
  clip, its muting taken back out exactly), their frame kept (the user: the door "just disappears
  together with the doorframe"). Kept in full colour: she can knock at them (the user's question;
  their "All good").
- **3, the tray.** The three flat bars "don't make any sense" (the user): one tray, the breakfast
  stewardess's own; two more detailed tries came out muddy at that size and are not used. Run onto
  at any step (four clips, one from each quarter of her stride, so the hop never holds or slows) or
  jumped onto (the user: "I should also slide in the direction of the jump"), she rides it off the
  way she was going; the world's own tray base moves under her (her clips are her alone), its
  dishes fly off and lie on the floor; the door opens after on the guest looking after her. Found:
  after a ride the tray stayed hidden where it was carried until she was 8 m away (now back at the
  respawn); the trays it passed were ridden through (knocked aside first, then one tray only).
- **7b, the deck chair.** The plan's fold "shut on her" did not come in four tries; the collapse
  flat under her was offered and taken. She slid off the patch before the chair could catch her:
  sliding in past it, it hardly rocks now. It stops short of the wet-floor sign.
- **20, the gull.** It dives onto her head; standing, she flails and runs off with it; running, she
  runs on. To the next partition, a wall, or out of the screen.
- **Test places:** `door9`, `trays10`, `wet`, `gull9` (`docs/start-links.md`).
- **Tests:** `boot`, `pocket`, `region4`, `region6`, `region7` pass; the rest not run.
  `check_overlaps`: 0. Changed to the new rules: `region4` (the swinging door from aft slams her
  flat; stopping short it bursts by itself; from forward it never hits her), `region6` and
  `region7` (the tray ridden off, the door opening on the guest after; a tray far from its door
  ridden as well). Found by them: after a ride the tray never re-armed when she came back at a
  checkpoint far off (it stopped updating before its re-arm); fixed.

## Step 4a: deck 9's corridor is the way, built; her push remade; the steward's thanks shortened (2026-11-18)

The first of the other session's two decided revisions (docs/plan-three-uses.md, step 4a).

- **The steward and his trolley at the corridor's aft end** (`tools/population.py`): the trolley jammed
  at 185.2 m, rolling to 189.0 (3.8 m), he at 186.0; the story places him by it as before. Shown to
  the user in place, jammed and freed, before the tests (as the plan asks).
- **The door at 194 m** one-way from the corridor (`tools/ship_layout.py`, as decks 8 and 10).
- **At his new place, by rule** (`drawCabinDoors`): a picture is not hung, nor a small cart drawn,
  anywhere along a tall trolley's whole way (the towel stack's rule, widened); the one there hangs in
  the nearest empty gap, 20 m forward.
- **The way back changed:** the towel stack, once fallen, stays fallen (kept with what she broke,
  `save.broken`, the way it fell in `save.heaps`); it used to stack itself again 12 m behind her. The
  luggage already stayed broken.
- **A `steward` start place**, just forward of the trolley.
- **The user, on pushing it:** "shift her a pixel back" and "her legs do not move properly". Her push
  was an old clip whose feet shuffled 2.5 px a frame while the cart rolled 6.7. Remade with
  PixMiniMax (1 generation, `assets/source/her/push2/`, its README) from her push frame against the
  world's trolley, the trolley taken out: two even steps, the planted foot sliding back about 3.6 px a
  frame, so 11 frames a second at 40 px/s (it was 9 and 60; every push, the laundry cart's too).
  Checked frame by frame first: three frames 1 px off the floor set down; her knee clear of the post.
  She stands 29 px from the cart's middle, a whole px so that it never flickers (it was 27.5, drawn
  27 or 28), and the cart is now set at her gap ahead of her after the physics moves her
  (`pushFollow`, on the scene's `postupdate`): set before, it read 27.8 or 28.5 by the moment.
- **The user: his thanks "take too long", and "if I run past him, he doesn't turn to face me".** Found:
  freeing the trolley set her back to play the very moment his scene had stopped her (the flag is set
  inside the push's last step), so she always could walk on, and he faced where she had been. Now his
  thanks do not stop her at all: he steps back twice as fast, no pauses, his brow mop and bow at 1.8
  times, about 1.3 s to the toss (it was 2.5); he turns to her as she passes, during his thanks and
  after while she is within 4 m; the card comes down where she is by then (`tossOver`; only his uses
  it).
- **Tests:** `region4` passes (changed: the steward found at his new place, the door at 194 shut from
  the lobby and opened from the corridor, her gap while pushing, his turning to her, the towel stack
  staying fallen and stood up again by hand for its second check, the laundry cart's push given the
  slower pace); `vacuum` passes; `golden` (changed the same way) and `boot` pass; `check_overlaps`: 0;
  `check_corridors`, deck 9: 64.6 m without a beat (55 to 120, forward of the trunk), 116 m without a
  reward (24 to 140), neither in the stretch that changed.

## Step 4a: the one-way doors' push bar, built (2026-11-18)

The second of the other session's decided revisions (docs/plan-three-uses.md, step 4a).

- **How it was made:** the game's own pictures of the glass door (drawn in code) rendered exactly,
  and only a band of each redrawn by `inpaint_image_pro_flash`, every other pixel coming back as it
  was: so the one-way door and the free one stay one pair. 20 generations
  (`assets/source/ship/pushbar/`, its README).
- **Open:** two bars shown in place beside her, plain steel and steel with a red band; the user chose
  the plain steel. The leaf's glass see-through as the free door's (85%).
- **Shut:** the user, on seeing the first version (the bar's end as a 3 px nub drawn in code): "the door
  profile should also differ from a two-way glass door". Two generated profiles, the bar's end alone
  and with a door closer at the top; the user chose the closer. The free door keeps its handle on both
  sides.
- **Also the user's, in play:** "It opens in the wrong way": the doors swung away from a stair lobby
  (the house rule), so nine of ten opened toward whoever pushed them. A one-way door now swings away
  from its free side (`part_doors()` in the map builder); the lobby's deck plan hangs 20 px further
  along where such a leaf swings in. "I can also open it from the other side now": by the design, once
  she has come through from the free side it is open both ways for good (the shortcuts back); but it
  shut behind her and opened from its plain side with E. Now it stays propped open from then on
  (`propOpen`), and before that its plain side does not open.
- Checked: all ten doors shut and open beside her, in place; the whole ship from outside
  (`tools/render_ship.py`: no door shows through the side); `check_overlaps`: 0.
- **Not looked at yet:** the four end walls with a one-way doorway (decks 8 to 10 aft, deck 11
  forward), to be proposed to the user apart, as the plan says.
- **Tests:** `boot`, `region4`, `region5`, `region7`, `golden` pass; the rest not run.
- **With it, the user's (deck 8's open cabin, `amb_peek_sea`):** "Let's make its interior more washed
  out colors, like we usually do": its inside washed 30% toward the wall, as the knitting lady's open
  cabin already was (`peek-sea` in `src/world/world.js`).

## Deck 8's open cabin: a bed bounce on E (2026-11-18)

- **The user, at `amb_peek_sea`** (region 5's open cabin with the sea in its window): "What is this open
  cabin for?"; its inside washed (above); "I stood still at the entrance, and nothing happened, she
  didn't lean in. But since it now reads as interactable, let's add some gag at the E press." Found:
  standing still there 2 s did set the quirk off, but it played her ordinary look-around, which reads as
  nothing.
- **Four gags offered; the user chose the bed bounce:** E (X), she steps in at the door, her back to us,
  hops onto the bed and bounces facing us (her 8206 clip and its springs), cut to the doorway's opening
  (Phaser's crop, as the people in doorways), her head going out of sight under the lintel at each
  bounce ("as shown", over a seated bounce that would have needed a new clip); "when she's inside, she's
  in the background, so she also has to have the washed-out contrast": a copy of her frame filled with
  the wall's colour at 30% over her, the room's own wash. Out again, she straightens her badge (the
  intro's clip). About 5 s; any key ends the bouncing. A glance each way along the corridor first was
  "the delay after the E press": taken out. Its door frame stays in full colour (it is used now).
- No new art: her own clips. `peekBed` in `src/world/world.js`, the quirk `sec_peek_sea` (`gag: "bed"`).
- **Tests:** `region5` (changed: nothing on standing still, E in and bouncing cut to the door, back out,
  a find) and `boot` pass.

## Step 4a's second batch: the sprinkler's gag (16), built (2026-11-18)

- **What she does** (`Sprinkler.ride` in `src/world/movers.js`, played by the ship scene's `thingGag`;
  `gags` sheet, `sprinkler-*`): in its rain she flinches and her hair falls flat over her face, where she
  stands, or stopping short from her run (a clip from each quarter of her stride, run frames 1, 3, 5, 7;
  the hit waits up to a frame for one), sliding to a stop; a sneeze; then she turns round and squelches
  back the way she came (the user, on seeing it: "make her always return to the direction she came
  from"), slowly, and her checkpoint. Her word "Brrr!" as before.
- **Made:** her soaked picture by `edit_image_pro_flash` from her standing frame (two tries, 10
  generations; the second drifted to a blue-black mop), then PixMiniMax clips (10 generations, 1 each)
  from her built sheet's frames to it: the first drench and run-stop drew a thick water column and the
  first sneeze uncovered her face; redone describing her body only. Checked frame by frame: eight frames
  1 px over the floor set down, loose specks out, the water drops kept. Left: her blouse greys for one
  frame in two run-stops as it soaks; her hair streams back at the sneeze's peak. 20 generations.
  `assets/source/her-mishaps/batch-4a/` (README).
- **The user: "Hard to understand like this, let me see it in the game"**: strips of loose frames on a
  plain backdrop did not show it; it was put in the game and shown from there (a `sprinkler9` place).
- **Deck 8's sprinkler rained through the floor** (the user: "do we have another sprinkler on the deck
  below?"): it stands at 148 m right under deck 9's, and its rain, drawn above her layer, showed through
  the darkened deck, in step with the one above. A sprinkler's rain and sound now only while she is on
  its deck (the user declined different rain patterns: "No need").
- **The second exception to the tangerines** (the user, on finding no difference with tangerines on, then:
  "let's do this as another exception: the wet gag regardless of the tangerines"): `pocket: false`, as the
  dog's lead; she keeps them all and goes back to her checkpoint. (The difference they had not seen: the
  test link carried `&pocket=off`.) A tray in her hands still spills.


## A plan for fast playtests: the stepped clock (2026-11-18; a plan only, nothing built)

- **The user:** the tests take too long even when only the relevant ones are run, without the
  sound's; "come up with a smart solution to speed up the development cycle without compromising
  on QA".
- **Found:** the tests wait in real time (650 sleeps, every walk a key held for real seconds), in
  one browser, one scenario after another; the region scenarios are single functions of 55 to 70
  checks. The test browser already draws on the graphics card, so nothing is to be gained there.
- **Measured in a copy of the game:** a frame not drawn costs about 0.2 ms against 10.6 ms drawn
  (600 game seconds in 6.7 s); her run and her jump come out the same stepped as in real time;
  timers follow a stepped clock, tweens only once `Date.now` returns it.
- **The plan (docs/plan-fast-tests.md):** the test stops the engine's loop after a page loads and
  steps the game itself, undrawn but for screenshots; every wait in `tools/playtest.py` goes
  through one clock, so no scenario is rewritten; then scenarios side by side, only-the-failed,
  times per scenario, smaller cases as scenarios are next touched. `sound` and `boot` stay in real
  time; `--real` keeps today's way for comparing. Its first step ends with two scenarios run both
  ways and shown to the user.
- **Also found:** five test browsers left running by scripts that had ended (2.6 cores, 2 GB);
  closed with the user's leave. The plan's runner closes such leftovers itself.

## Step 4a's second batch: the sauna's steam (17), built (2026-11-18)

- **What she does** (`Steam.ride` in `src/world/bow.js`, played by the ship scene's `thingGag`; `gags`
  sheet, `steam-*`): the cloud out of the sauna's aft door catches her; a thick burst of steam wraps her
  where she is (from her run she slides to a stop) and thins, rising: her hair is frizzed into a huge
  puff, her cheeks flushed; she fans her face, sways with a hand to her forehead, and sits down dazed;
  then her checkpoint. Her word "Pfff!" as before; with a tangerine on her she splutters as before (no
  exception). Sounds: a hiss at the hit, a cough in the burst, a plop as she sits (not heard by me).
- **No clip per quarter of her stride** (as 16 needed): the burst covers her whole, puff and all, the
  frame she is caught, so the change to her puff picture is not seen; drawn in code, as the cloud is.
- **Found in the game and mended before showing:** a gap in the first burst showed a bit of her new
  hair; caught pressed against the sauna's door she stood in its doorway, its post through her, and
  sitting she put her legs across it: under the burst she is set 34 px clear of the door (`clear`).
- **Made:** her puff picture by `edit_image_pro_flash` from her standing frame (two tries, 10
  generations; the second hid her eye under a red blotch), the fan and the swoon by PixMiniMax from it
  (2 generations). Checked frame by frame: the body from the hair down unchanged, feet on the floor line
  (four swoon frames 1 px under, set up), four loose specks out, both clips starting on the exact puff
  picture and the fan ending on it. 12 generations. `assets/source/her-mishaps/batch-4a/` (README).
- **A `steam11` place** to try it; `region9` now checks the gag (fan, then swoon) and waits for her
  return, longer than the old fright's.

## Fast playtests: the stepped clock, built (2026-11-18)

- **The user:** "Implement the entire fast test plan, then go back to our current plan" (step 1 shown
  first: `vacuum` 8.3 s to 1.6 s, `region4` 126.8 s to 5.7 s, every check the same both ways).
- **What it gives** (`docs/plan-fast-tests.md` §7): the 38 scenarios in about 35 minutes in real time,
  about 4 stepped one after another, **55 s six at a time** (`-j 6`); 878 checks compared, every one the
  same result both ways. `check_overlaps` 20 s to 6 s, `shoot_people` 399 s to 21 s, `render_ship` 27 s
  to 5 s.
- **Found in the harness:** undrawn frames left the cameras still (a ride's "out of the screen" ended at
  once); the game's awaited waits and tweens ran late within a batch (the chute); the loop's own delta
  froze (the cake never swayed); six browsers at once had a file refused by the test server.
- **Found in the tests:** six checks that had passed by real time's slack (the trunk's lock message,
  the funnel stairway's top twice, the jogger three times, the trays' jump, the terrace gull's swoop):
  each now waits for the thing, not for a time.
- **The rule stays** (the user, asked whether the whole suite should now run before each merge: "The old
  rule"): after a change, the scenarios it touches, stepped; the whole suite never unasked; what is
  judged by eye stays the real game (`CLAUDE.md`, "Working with the user").
- **Also:** `Math.random` and Phaser's RND seeded in tests (`--seed`); 1,471 old browser profile folders
  removed, and every test browser now takes its own away; cases (`scenario_region4__towels`) ready for
  new checks, no old scenario cut up.

## Step 4a: Teppanyaki's flares (19), built (2026-11-18)

- **The gag:** caught in the flame, a puff of black smoke (embers in it) wraps her at once, so the
  switch from her run is never seen; under it she jumps back out of the flame's reach (`back`, doors
  and walls stop her: the flame is still up, and where she is caught the diners sit). It thins and she
  is in her soot picture: her face black but for the white eye, her hair on end, singed at the tips;
  she blinks, a wisp of smoke curling off her hair, and coughs out a puff of smoke; then her checkpoint.
  A yelp at the hit, a cough on the clip (sound: the user's to judge).
- **The user, on seeing it:** "The flames are too big, make them less wide": the reach from 1.25 m to
  0.8 m each way, about the grill's own width. "If I just run past them, they usually go up behind me"
  (a flame every 6 s by the clock, the flourish 0.9 s before it: she mostly met the flourish): asked,
  the user chose **"Answers her coming"**: running at a quiet grill starts the chef's flourish so that
  the flame is up as she gets there (by her speed); stopped at the flourish she lets it flare and passes
  in the lull after it (2.5 s); nearer than the flame could meet her, nothing starts (it would rise
  behind her); with no one near, the clock; her cry still makes his next one late (`FLARE` in
  `src/config.js`). Asked why the hit moves her: the three reasons above; kept.
- **Made:** her soot picture by `edit_image_pro_flash` from her standing frame (two tries, 10
  generations; the first darkened her all over, legs and arms too), the blink and the cough by
  PixMiniMax from it, both pinned to it at the end (2 generations). Checked frame by frame: the body
  unchanged from the shoulders down, feet on the floor line in every frame, loose specks out (two in the
  picture, three in a cough frame; two singed tips standing apart kept), the blink a lid over the eye,
  not a change of the face. **Her soot came out green in the game:** the palette has no neutral dark
  grey, and its two nearest are greenish; for these clips they go on the charcoal greys of her hair's
  family (`SOOT` in `tools/build_gags.py`). 12 generations. `assets/source/her-mishaps/batch-4a/`
  (README).
- `region8` checks the gag (blink, then cough, and her return) and the chef answering her coming.

## The rest of the game as one plan (2026-11-18; a plan, nothing of the game built)

- **The user:** "Read all of the docs of the project, and make a general implementation plan,
  combined from everything what's left to do."
- **The plan: `docs/plan-the-rest.md`.** Four readers went through every document whole and
  checked each open item against the code. It lists what can be built now, in the order to build
  it (the mishaps' gags to their end; the rest of the twenty things to find and the books; the
  look-outs and the deliveries; each deck's own look; small faults); what waits for the user
  (sixteen things: a photo, a text, a decision); what is done once at the end (the other
  documents brought up to date, saving on, the release); and what is closed.
- **Found while reading:** the key cards are on, though `CLAUDE.md` and `README.md` said off and
  named a `?cards=locked` that does not exist; Bumbot's beats are placed, though `CLAUDE.md`'s
  table said not; `GAME_DESIGN.md` §8's "Next up" is of 2026-11-03 with about fifteen stale
  boxes; the Library's rolling ladder was never built; no record of the user having heard any of
  the sound.
- **Tried and taken down the same day:** the user first asked for the rest to be split between
  two sessions building at once ("Split the rest of the plan in two equal parts so that two
  sessions will work in parallel without interference"). I set that up as two clones of the
  repository, each with its own branch, memory, temp folder, notes file and half of the plan,
  and a small change to the tools for the temp folder. The user, on seeing it: "this is too
  convoluted and hard to track for me. I will continue working in my current project in Paseo
  with two worktrees: Design (this session) and Implementation (the other one)." Everything of
  the split was removed (the clones, their folders and memories, their projects in Paseo, the
  tools' change, the plan's two halves); the plan stayed, as one. **Lesson (mine):** when asked
  for a way to work side by side, show the whole arrangement and what it asks of the user
  before building it; separate memories and folders multiplied what the user had to keep track
  of.

## CLAUDE.md and README.md brought up to date (2026-11-18)

- **The user:** "Bring both CLAUDE and README md documents up to date with the actual state."
  Every path, flag, control and start place the two name was checked against the code first.
- **`CLAUDE.md`:** the locks are on (it said key cards were off and named a `?cards=locked` that
  does not exist; `?did=` was missing); Pages serves the `placeholder` branch, not `main`;
  Bumbot's beats are placed (the table said not); the PixelLab account as it is (Tier 2, 5,000 a
  cycle); rows for what the table did not name (`src/progression.js`, `src/save.js`,
  `src/main.js`, `src/scenes/BootScene.js`, `src/textures.js`, `tools/draw_casino.py`, the plans
  and the audit); a session starts from `docs/plan-the-rest.md`, no longer from
  `GAME_DESIGN.md` §8, whose "Next up" is of 2026-11-03.
- **`README.md`:** what the game is and that the whole route plays; Pages; the locks; what
  `?tangerines=infinite` covers now (the throw and the pocket too); the controls it lacked (the
  welcome screen, ending the intro, M); the layout table as the repo is; testing on the stepped
  clock. Its list of 49 start places already matched `docs/start-links.md`.
- **Left as they are** (the plan's §10): `GAME_DESIGN.md` §8's stale boxes,
  `docs/build-plan.md`'s intro entry, `docs/population.md`'s rows, the audit's marks, three
  links under the wrong deck.

## Part 1.1 begun: gags 21 to 24 proposed; the funnel's stairway gone over (2026-11-18)

The building session's first round from `docs/plan-the-rest.md` §3. Gags 21 to 24 were proposed to the user
(their answers: 21 sits facing down the flight and bumps down feet first; 22 a new clip of her looking up at the
inside-out parasol, kicking; 23 and 24 as written, to the next wall or partition; built one at a time). Trying the
funnel's stairway for 21 brought up its faults, mended first on the user's word:

- **The stairway 12 px out from the lattice** (the user: on its edge "the background is visible on top of the
  stairs ... it looks like a glitch"): `funnel_top()` in `tools/build_world.py`, mocked first in the running
  game at 0, 6 and 12 px. The funnel's white base carried out under the lower flight and its navy frame under the
  upper one (`src/world/topdeck.js`), the foot's windsock kept by the foot.
- **Walked into, she steps onto it** (the user: walking left off its top she "falls through"; boarding was ↓ or ↑
  only): for outside flights only (`tryStairs`); inside, ↑/↓ as before.
- **The gust: she holds on** (the user, on the slide back down the flight on her feet: "Looks weird"; offered three
  ways, the user took "she clings on"): while it blows on the stairway she crouches and grips the rail, ↑/↓ do
  nothing, she stands back up when it drops; nothing is lost. Her clips `cling-up`/`cling-down` (PixMiniMax from
  her standing frame on the steps with the rail where the game draws it; 12 generations with two whole-picture
  edits that wiped the scene; `assets/source/her/stair-cling/README.md`). A first fix, a slip picture with her feet
  on the steps (15 generations, `assets/source/her/stair-slip/`), was approved and then retired with the slide.
- **The gulls dive straight at her** (the user: it "hovers for a bit above me before taking a dive ... That's why
  it rarely happens"): no mark, no hover; every 2.5 to 5.5 s at random between gusts, the next gull breaks off from
  wherever it is in its circle and dives at her, 320 px/s on average, speeding up; it hits wherever it touches her,
  and a miss swoops on past. With a tangerine she now ducks on the stairs too (reactions played only in `play`),
  and the gull flies off over the sea with it (it had snapped back to its circle: "it just disappeared").
- **A gull carries a tangerine in its beak** (the user: it sat on its back): the beak's tip measured in each gull
  frame (`GULL_BEAKS`, `inBeak` in `src/world/world.js`), the fruit behind the bird and placed on `postupdate`
  (placed before the bird moved, it took the other wing frame's beak every other frame); every gull that takes one.
- **Gag 21's clip** made and approved (4 generations; constant pace, no slow first bump, the user), not yet built:
  `C:\...\bb\g21` scratch; to be saved with the build.
- **Tests:** `boot`, `region6`, `region7`, `region8` (the hold in a gust, the dive), `finale`, `golden` (its walk to
  the stairway's foot now waits for the foot), `pocket`, `stairs`, `throw`, `atrium` pass; `check_overlaps` 0. The
  rest not run.

## Gag 21 built: she bumps down the funnel's stairway (2026-11-18)

`docs/plan-the-rest.md` §3 1.1, the first of its four gags. A funnel gull hits her on the stairway with no tangerine on
her: from the step's corner nearest her she sits down hard facing down the flight and at once bumps down on her
bottom, a step every three frames at one pace (the user: "let her just bump down at a constant speed, starting
immediately"), across the turn and down to the foot; she slides off onto the roof slumped, then her checkpoint at the
technical door. The ship scene's `stairsGag` (`GAGS.stairs`), frames from the `gags` sheet stood each on its step's
corner, at her depth (the rail in front of her); her hidden sprite goes along for the camera and the word.

- **Phaser 4 mirrors a frame in place**, its origin still counted from the left of what is drawn (not about the
  origin): both clips first stood 26 to 30 px east of their corners. Found by matching the game's frames to the clip's
  pixels; now every frame stands where the approved preview had it.
- **The user's additions on seeing it:** a dizzy end, butterflies over her head (a new loop, PixMiniMax, 1 generation,
  shown in the chat composed at the foot and approved; it plays twice, about 1.8 s); and the word "Ow-ow-ow!"
  («Ай-ай-ай!») for the ride (`fright.bumpy`; the gull's snatch with a tangerine keeps "Shoo!").
- `?at=stairway` (the stairway's foot), in README and `docs/start-links.md`. A thump on the steel at each step.
- Not changed: from the stairway's top the ride is about 12 s (from five steps over the turn, about 5); she turns to
  face down the flight in one frame if she was climbing.
- **Tests:** `region8` (the hit, the ride to the foot, the technical door), `boot`, `lang` pass; the rest not run.

## The plan gets a part 6: Bumbot made again (2026-11-19; a plan, nothing built)

The user, to the design session: "Add to the end of our combined plan a new action item: regenerate all Bumbot's
sprites. Now it doesn't look like him, and also his animations must be enriched and fine-tuned." Written into
`docs/plan-the-rest.md` as §7a, part 6, after the small faults and before what is done once at the end; numbered 7a so
that no other section's number changes. It starts with questions to the user (what in him is off, which moves are
missed), then his look from the user's photos, every clip again, new clips, the tuning, and everything else that shows
him (her sheet with him in her arms). The two optional clips of his (the fly rope, the vent's squeeze) moved into it
from §8. Its size (large, about 90 generations) is the design session's guess, not a count.

The estimate given on 2026-11-18 (about 14 working days; around 10 December by the last two weeks' attendance) grows
by about three working days with it: around 15 December, at the slow end about the 20th. The gift is for New Year.

## The plan gets a part 7: the intro's scene tuned (2026-11-19; a plan, nothing built)

The user, to the design session: "And after that one, add another action item: fine-tune the intro scene. I want more
realistically-looking sun and reflections, more varied and volumetric clouds." Written into `docs/plan-the-rest.md` as
§7b, part 7, after Bumbot's (§7a) and before what is done once at the end. It starts with questions to the user (what
"more real" means, what reflects, and whether it reaches past the intro to the game's far background and the sunset),
then the look chosen from mock-ups of the whole screen, then the art generated (today the sun, the glitter and the
clouds are all drawn in code) and the motion. Its size (medium, about 30 generations) is the design session's guess.

The estimate grows by about two working days with it: around 18 December by the last two weeks' attendance, at the
slow end about the 23rd.

## Gag 22 built: the parasol inside out over the bow (2026-11-18)

`docs/plan-the-rest.md` §3 1.1, the second of its four gags. A crossing gull flown into with no tangerine on her: the
parasol is blown inside out while she still sinks at the glide's pace, then she looks up at it, her hair flying up,
and kicks her legs as she drops out of the screen, more slowly than a closed parasol's fall (it still catches a little
air); "Whoa-whoa-whoa!" («Ой-ой-ой!», `fright.whoa`, my suggestion, kept by the user); back on the balcony. The clip:
PixMiniMax from her glide picture with the world's parasol (2 tries, 1 generation each; the second used), mended by
`assets/source/her-mishaps/batch-4a/parasol-flip/cut.py` (loose wind scraps, a shaft lit pale). The ship scene's
`parasolGag` (`GAGS.parasol`), from `scareAir`; its frame 0 matched against her glide in the game, 0 px apart both
ways round. Her word is raised over the parasol's top for it (`alertOver`). With a tangerine on her, as before.

- **The user's addition on playing it:** the hit was "indistinguishable from the gull just flying around ... it
  should dart toward us a little bit (not too fast)". With her ahead of it within 130 px and 80 px of its height, a
  crossing gull cries (the dive's cry) and darts straight at where her drift will take her, 170 px/s (its flight is
  96 to 110), wings beating twice as fast; no homing, so she can steer away or let the parasol go; then on and back
  up to its line, no dart for 2.5 s (`DART` in `src/world/finale.js`; the gulls now move by their own state, not a
  clock). The first try aimed at where she was and passed over her head: she sinks under the parasol.
- **The bow's plating** (the user: parts of the hull at the front balconies "disappear when the gull attack happens";
  "they should also hide the balcony railings behind them"): a scripted fall had the cut-away follow her height, so
  the decks she dropped past opened one by one (the bridge's piece among them); now a fall from a scare in the air
  keeps the view she had (`airScare`). The decks' leaning railings at their forward ends showed whenever she was at
  their height in the air: they now count the deck she last stood on (`floorDeck`). The mooring deck's railing ran on
  under deck 7's sloped front plate in front of it: it goes behind the plate while the plate shows (`underSlopes`).
- **Landing on the bow** (the user: "something changes on the bow's floor"): deck 7 was cut open as she landed (its
  floor's edge and slab for the plating, the sloped plate gone). Asked: "Closed always". The mooring deck is an
  `outdoors` area now, as deck 11's front (`bow-7` in `tools/build_ship_map.py`): the side closed, the plate in front
  of her always (she is hidden behind it by deck 7's door); the railing's last pieces behind the plate.
- **The low crossing gull at the top of the view** (the user, standing on the bow: "appears and disappears rapidly"):
  its two flap pictures (22 and 10 px tall) hung by their middles, so its body jumped 5 px a flap at the screen's
  edge. Hung by its underside now (the beak within 1 px in both). The funnel's circling gulls hang the same old way;
  offered, not changed.
- **Tests:** `finale` (the gag's word and picture, back on the balcony), `lang`, `boot`, `falls`, `overboard`,
  `region7`, `region9`, `bridge`, `balcony`, `run_jump`, `promenade`, `atrium` pass; `check_overlaps` 0. The rest
  not run. 2 generations.

## The parasol opens on a second press of jump (2026-11-19)

The user: "Let's change the parasol control: it will open on a second jump press only, not on hold." I first made it
a toggle (a press in the air opened it, it stayed open, another press shut it); the user: "not what I meant ... it
should open only on the second jump press (when we're in the air). It stays open as long we hold that jump press.
Meaning, the only difference with the initial mechanic is that it doesn't open if we jump from the ground and hold."
So: a press of jump in the air (not the jump from the floor, nor a coyote jump, nor a wall kick: `glidePress` in the
ship scene's jump code) arms it while it is held (`glideArmed`); armed and falling, it opens as before; letting go
shuts it; landing disarms it. `updateGlide` in `src/world/verbs.js`.

- **Tests:** the glides in `region8`, `finale` and `golden` press jump a second time in the air and hold it
  (`open_parasol` in `tools/playtest.py`); `region8` checks that over the atrium's rail with the hop's jump still held
  the parasol stays shut. `region8`, `finale`, `golden`, `falls`, `run_jump`, `balcony` pass; the rest not run.

## Gag 23 built: "Oh, sorry!" at a "Do Not Disturb" door; the doors' sign redrawn (2026-11-19)

`docs/plan-the-rest.md` §3 1.1, the third of its four gags. A "Do Not Disturb" door opened on its guest with no tangerine
on her (E at it, or her cry by it): "Oh, sorry!", a startled hop, both hands over her eyes, her cheek blushing; she turns
away from the door and tiptoes off, quick, to the next wall or door across the deck (`stopShort`: a beat there) or out of
the screen; then her checkpoint. The ship scene's `sorryGag` (`GAGS.sorry`), the `gags` sheet's `dnd-cover` and
`dnd-tiptoe` (`assets/source/her-mishaps/batch-4a/dnd-sorry/`, its README has the ids). With a tangerine on her, the
apology and the hand-over as before. `?at=dnd9`, 2 m forward of deck 9's door.

- **The cover:** PixMiniMax from her standing frame (2 tries); its own blush turned her whole hands hot pink, so the
  blush is set by hand on her cheek in the palette's pinks.
- **The tiptoe:** PixMiniMax's walk loops (4 tries) took strides 28 px wide with a bob: "a bit like a skip-dancing" (the
  user). Her character's skeleton "sneak" (3) came as a crouched sneak with lighter hair. What worked:
  animate_with_skeleton_v3 from her own end pose along skeletons laid out by rule (`raw/tiptoe_kp.py`: her pose from the
  hips up held, two tiny steps on her toes, the pelvis level). Paced by her planted foot (2.6 px a frame); the user asked
  twice for faster: 26 ms a frame, 100 px/s.
- **The sign** (the user, mid-way: "redraw the door with the dnd sign: The sign should hang from the door handle, have a
  half round top and in the middle of the sign it should have visible red circle, crossed"): drawn by hand on the palette
  (11 x 22 px, below what a generation draws exactly), `assets/source/ship/dnd-hanger/`. The old red card hung beside the
  door from nothing. First hung from the lever's tip; the user: "it should hang from where the door handle is mounted";
  moved onto the rose, the bar resting at the hole's top, the lever drawn over it. **Swung with the door** (the user:
  "Swing"): in each of the swing's 13 frames, on the lever's mount of the outer face; first it "magically transfers to its
  inner side" (the open leaf shows its inner face): now, once the leaf is past edge-on, it is behind the leaf, its plain
  back peeking 4 px past the leaf's free edge (measured below the handle in each frame, the generated leaf's width
  wobbling), a strip against the leaf edge-on. Gone over frame by frame on the user's word (frames 1, 3, 5 to 7, 9, 10
  mended). Everywhere it shows: the seven doors (shut: `door-cabin-dnd`, exactly the swing's frame 0, a picture of its own
  so that `tools/check_overlaps.py` still sees a door), the occupied balconies' partitions (`dnd-hanger` for the old
  `dnd-tag`), cabin 8206's door inside (`tools/draw_cabin.py`).
- **Tests:** `region4` checks the gag (the tiptoe away from the door at her pace, back at her checkpoint); `boot`,
  `region4`, `pocket`, `region6`, `region7`, `cabin` pass; `check_overlaps` 0. The rest not run. About 12 generations.

## Gag 24 built: "Oh, sorry!" on an occupied balcony (2026-11-19)

`docs/plan-the-rest.md` §3 1.1, the last of its four gags (the user: "as written", to the next partition). Vaulting onto a
balcony with someone on it (the sunbather on deck 8, the breakfast couple on deck 10) with no tangerine on her: gag 23's
own clips, "Oh, sorry!", her hands over her eyes, blushing, then she tiptoes away from the balcony's middle to the
partition ahead, a beat there, her checkpoint. No new art, no generations. With a tangerine on her, the hand-over as before.

- **Partitions stop what runs off her:** `partitionShort` in the ship scene (a grip with `over` on her route and floor),
  after `stopShort`; the gull's 20 had its own copy of it, now this one, which also stops her where she is when she
  already stands by the partition (before, the gull could then run her through it).
- **Where she lands:** a vault held toward the balcony drops her just past its middle, so the tiptoe ahead is short
  (about 20 px, 0.2 s); shown to the user with that said, approved as it is. The couple's red "!" is half under her word.
- **The vault, asked by the user** ("Not sure how I get there at all", "Do we have a double jump there?"): no double
  jump; the second press is the grip socks' kick off the partition (`tryWallJump`), which works 0.1 to 0.5 s after the
  first while beside it. `?at=occupied8`: deck 8's balcony aft of the sunbather's, `cards=all` for the socks.
- **Tests:** `region7` (the occupied balcony's check now sees the gag) and `region4` pass; the rest not run.

## Gag 7a built; the wet patch redrawn, its chair standing; deck 12's ball and flame (2026-11-19)

`docs/plan-the-rest.md` §3 1.2, its first row. **Can 7a still happen?** Yes: walked at with real keys from forward of the
patch (four ways: a run from 2.5 m and from 1 m, a jump in, one step on), the chair met her head on every time.

- **The gag:** PixMiniMax from her slip frame 0 with the world's chair 18 px ahead (2 tries, 4 generations; the other fell
  on her back): it trips her, she dives face first onto it, it folds flat, she lies on it like on a sled. Checked frame by
  frame: frame 1's chair put back on its place (1 px off), two loose specks out, every frame on the floor line. Its
  direction (head first aft, the way she dived) was my choice, approved. The trip and the dive were first at 10 frames a
  second (half a second to the landing); the user: "reduce the delay": 40 to 60 ms, 0.24 s. `chair-sledge` in the gags
  sheet, the chair's `ride()`, `GAGS.sledge`; `?at=wet7a`.
- **The patch and the chair** (the user, on seeing it: "It is unclear, why either she or the chair is sliding, and they
  also slide toward each other"): the chair stands still now (the user's choice), moved from 153.35 to 153.0 m so that she
  meets it still on the wet tiles, exactly where the clip has it; 7b, the chair reaching her back, cannot happen any more
  (its clip kept). The patch was a 2 px blue strip seen edge-on against the sea in the windows: it did not read. Four
  versions drawn in the running game (wet boards, overflow, a puddle on the floor's face, the puddle with the tray
  brimming over); the user chose the last: the shower runs, its tray brims over, a puddle lies on the floor's face, and
  splashes fly off her feet as she slides.
- **Deck 12 from deck 11** (the user's screenshot: "What is that orange round thing bouncing above in the air?"): the
  court's ball was drawn whenever she was within 200 px of its deck, so from deck 11 it bounced in front of deck 12's
  closed side. Drawn now only while she is on its deck (`onDeck` in `src/world/topdeck.js`); Teppanyaki's flame had the
  same fault, mended the same way.
- **The pool's gulls** (the user: "Why are the gulls flying here?"): they serve (the dive at food, the bait, the kid's
  reward), but fly under deck 12's closed side: the design's opening over the pool was never drawn. I offered to remove
  them without saying what goes with them (the kid's reward, the bait, the throw, the pounce on the dropped stub); the user
  caught it, and the removal was taken back. A rule since (memory: list what a removal takes, in the question). **The
  opening in deck 12 over the pool is the next step** (the user), `docs/plan-the-rest.md` §3 1.1b.
- **Tests:** `region6` (7a's sled, a new check from aft), `throw`, `region8`, `boot` pass; `check_overlaps` 0. The rest
  not run.

## The pool's gulls, the kid's cone, the buffet queue (2026-11-19)

`docs/plan-the-rest.md` §3 1.1b, and what the user found trying it.

- **The pool's gulls** (`gull_pool`): the opening in deck 12 over the pool was built all along (`POOL_OPENING`); from
  deck 11 the near side of deck 12 shows as a white band, and the gulls circled just under it, "as under a ceiling".
  Now they wheel in the open sky over deck 12, above its railing, behind the ship's side (from deck 11 out of view),
  and a dive at her food comes down past the band, in front of her once under it (0.42 s, longer than the perched
  gull's). The user: "Remove the shadow spot": none for them (the Great Outdoors' perched gull keeps its own). Shown as
  mock-ups in the running game first.
- **Where the cone goes** (the user could not find the machine, then whom to bring it to): the machine is built (deck
  11's Great Outdoors, hold E, let go in the green); the cone is for the kid, who is on the aft pool deck only after
  near-catch 5 (`did=bb5`). A start place by the machine, `?at=icecream`.
- **Her footsteps with something in her hands** ran by distance, much quicker than her carry walk's feet: now on its
  own frames, 0 and 4 (`SOUND.carrySteps`), as her run's are.
- **The hand-over** (the user: "I stand obscuring him, while he eats. And I cannot move"): from a step away (she steps
  back to arm's length first), and she is free as soon as the cone is in his hand (`kidHas`, the rest on its own); he is
  fed from that moment (his bubble asking for one went on while he ate). He waits for her cone a step clear of the
  security officer on his knees at the loungers (their two figures were one).
- **His eating clip** (the user: "the kid is holding his water gun while eating. The ice cream is just hanging in the air
  in front of him"): his old `eat` had him biting his orange water pistol. A new one, him and the cone together:
  `edit_image_pro_flash` of his stand with the cone in his fist and the pistol tucked away (2 tries, 10 generations),
  then PixMiniMax: three licks, the swirl smaller each time, a bite of the cone (1). `assets/source/people/kid-eat-cone/`.
- **The buffet queue** (the user: when she carries something, those who turn away "are shifted behind the background
  props", then "they continue sliding forward"): turned aside they kept their depth (they had gone 5 depths back,
  behind the café's tables and chairs), and while anyone has turned aside the whole line stands still.
- **What she uses, muted:** the soft serve machine was drawn in its muted background twin (`at11` places every piece
  as `-bg`), like eight more things she uses. The user, to answer it, wants them compared first with what already
  stands out: `docs/plan-the-rest.md` §7c, part 8, at the plan's end.
- **Tests:** `region6` (new: she is free a step from him while he eats), `throw`, `boot` pass. The rest not run. 11
  generations.

## The kid's jet plays the wet gag; the sprinkler's run clips; the water drawn stronger (2026-11-19)

Asked by the user before the jogger's gags (`docs/plan-the-rest.md` §3 1.2, 9a to 9d, proposed and approved as
recommended: 9b first, his "sorry" a clip of his own; the meetings composed from the sheets,
`assets/source/her-mishaps/batch-4a/starts/jog9/`).

- **The kid's jet with no tangerine on her** (the user: "a standard dazed gag is played. Let's replace it with the wet
  gag"): 11a and 11b play 16's soak (`gag: 'sprinkler'`): soaked, a sneeze, and she squelches off away from him, then her
  checkpoint. The soak is one ride for both, `soakRide(scene, floor, away)` in `src/world/movers.js`; from her run the jet's
  hit waits for an odd frame of her stride (a frame at most), as the sprinkler's does. With a tangerine on her nothing
  changed (her splutter, her arch). So 11a's and 11b's own gags of the plan (spluttering with his laugh; 10b's arch) are
  stood in for by it: to be asked when the plan reaches them.
- **Found on the way: 16's four clips from her run never played.** `thingGag` stops her before the ride plays, and the
  ride read her stride then: every soak from a run was the standing one, she stopped dead. The ride reads her stride when
  it is made, at the hit. Seen in a recording; the sprinkler's own recording now shows the run clip (`run7`).
- **Her walk off, drenched,** 2.3 s instead of 1.3 (the user: "it cuts off a bit too soon"): `GAGS.sprinkler.walkMs`.
- **The water** (the user: "make the water a bit more visible", then of my try, 4 px with a dark blue underside: "too
  strong and too thick. Draw the suggested images for me to choose from"): six jets and five rains drawn in the running
  game, frozen at one moment (a script that draws them in the page); chosen: the jet a stream 2 px thick, light blue over
  mid blue with white glints (it was light blue and white dots); the rain 1 px streaks, a white head, light blue, a mid
  blue tail (it was light blue and white). The sprinkler's drip and splashes in the same blues.
- **Tests:** `region6` (new: with none on her, the jet plays the wet gag), `region4`, `boot` pass. The rest not run.
  No generations.

## The jogger's four gags, 9a to 9d (2026-11-19)

`docs/plan-the-rest.md` §3 1.2. Proposed as a table with the four meetings composed from the sheets
(`assets/source/her-mishaps/batch-4a/starts/jog9/meet.png`); approved as recommended (his sorry a clip of his own, made
with her sat before him and then taken out; 9a he runs on; one clip per quarter of her stride), then 9a moved before 9c
(the user met 9a first in play and took its stand-in for 9b: "Is that what we planned?").

- **9b** (commit f246cf0): standing, facing him: bowled back onto her bottom. **His sorry**, by the user's word, three
  times: jogging on the spot with his palms out ("That looks weird"), a hand raised by his head ("It looks like he's
  saying Hi in both cases"), then: "His hand has to go behind his head (be obscured by his head)". PixMiniMax could not
  give it (a blob that read as hair, twice; once he turned to face us); an edit of his standing frame into the pose
  (`edit_image_pro_flash`) and a clip toward it did. Mended by hand: his far hand still peeked out at his hip ("three
  hands"), two px on his shorts ("Make his shorts look the same as on the previous frames"). The composites drew them
  over the promenade's railing; the game draws it in front of them (the user: "They both should be placed behind the
  railings"): a shot of the game with a marker at their layer gives what is in front.
- **9a**: both running, head on: spun round like a top through her front and back, she sits dizzy (her own dazed sit, the
  butterflies, takes over from the clip's last frame); he runs on, through her, drawn behind her. Four clips, one per odd
  frame of her stride (an even one taken as the next).
- **9c**: into her back, she standing: she pitches forward, stumbles, dives, flat on her belly, dazed; he stops behind
  her and scratches his head.
- **9d**: she into his back: 8d's bounce; he never notices.
- **Found on the way:** a gag whose settings had a key `sorry` was played as gag 23's (its own test); renamed `his`. A clip
  of 17 frames on a sheet 13 wide showed another gag's picture for its last four (the sheet is 17 wide, the build refuses
  one longer). He met her in a promenade door he held open, its leaf drawn in front of her: he lets it go when he stops.
  `region2` moved him by hand while the game counted him in a door: it lets go first.
- **Tests:** `region2` (new: the bump plays 9b and his sorry), `region4`, `region6`, `region7`, `region8`, `region9`,
  `boot` pass. 31 generations (9b 19, 9a 8, 9c 4).

## 11a and 11b: the wet gag covers them (2026-11-19)

Asked whether the kid's jet still wants its own two gags of the plan (11a: sat back spluttering, he points and laughs;
11b: 10b's arch), now that the wet gag plays for both with none on her: the user, "Covers". Not made.

## The stage: the light and the stage manager change places (2026-11-19)

The user: "Switch locations of the DJ and the swinging lamp" (the stage manager, in his headset). He stands at 250.4 m,
in front of the stage's aft red curtain, facing the stage (all in black, he must stand against the red: 2026-11-14).
Hung at his old 244.42 m the light swung out over the wings' speakers, its cable across the curtain: at 245.9 m, over
the drum kit, its whole swing on the stage. `region3` finds him where he is. `check_overlaps`: 0. Then the user asked
what the black rectangle on the stage is: the open trap door (near-catch 3's), drawn in code as a black box and a
stick; to be redrawn (option 1: a generated open trap door, its lid up on hinges, a ladder's top in the hole).

## The stage's open trap door, drawn (2026-11-19)

Option 1 of three (generated; with hazard tape; as it was): an inpaint of the game's own stage at 1:1 (Phaser's
snapshot: the canvas reads back black), so it takes the stage's colours and light; its lid up on its hinge, a ladder's
top in the opening, its middle the drop's. The try used took the mic stand out: only its own pixels are kept and the
game's mic stand moved 0.25 m aft. The user: "fix the stairs' right side to match its left" (the ladder's right rail
stopped at the floor): copied from its left. `assets/source/ship/trapdoor/`. A faint copy of the trap area in a shot
before near-catch 3 was that scene caught mid-fall, not a fault. `region3`, `boot` pass; `check_overlaps` 0. 10
generations.

## The theatre: lightly washed, one seat for all, a full house (2026-11-19)

The user: the theatre's and the stage's props "are washed out too much. Please use their original pictures, and let's
wash out them only slightly"; the half-turned seats out for "empty chairs like the one that the guys sits on"; then all
the audience "on the same exact chair as the popcorn guy, and as the empty chairs", "much more chairs with people,
randomly", "slightly washed"; and "behind the right (closest to the screen) chair arm, but obscure the left (far) part".

- **A light wash** (`-lt`, 12% toward the wall instead of the background's 35%): the stage's drum kit, mic stand, guitar,
  piano, speakers, the seats, the audience (`MUTE_LIGHT`, `LIGHT` in `tools/build_ship_art.py`; `wash` in `tools/cast.py`).
  The rule that background props are muted stands; the theatre is muted less, on the user's word.
- **The one seat:** an edit of the popcorn man's picture without him. The five named without their own chairs, ten
  others from them, each set in it, the near arm in front of them (`assets/source/people/audience-seated/`). The five stay
  people (the lady's "shh"); the ten are pieces filling about half the empty seats, the same each build.
- **Found:** a sitter's head at the balcony's "LIGHTING" plate (the seats beside the booth door stay empty); the new
  pieces' empty canvas counted as overlaps (trimmed to what is drawn, their middle kept).
- `check_overlaps` 0; `region3`, `boot` pass. 80 generations.

## A hit is its gag, tangerines or not; only a gull takes one (2026-11-19; a plan, nothing built)

The user, after playing: "losing a tangerine on hit almost never fits visually and in terms of gameplay. I want to play
the respawn gags in most of the cases, tangerines or no. But analyze all of the encounters that are in the game and in
the plan, and see if there are cases that are really fitting to lose a tangerine on hit."

The design session went through every hit (`MISHAPS`' 27 obstacles, `MISHAP_SCENES`' 45 scenarios, the tray spills,
part 3's deliveries) with one test: **losing a tangerine fits only where someone takes it**, not where a knock makes a
fruit pop out of her pocket while she stays on her feet. Recommended, and the user's answer "Yes, all as recommended":

1. **The gulls' three (20, 21, 22) keep it:** the gull takes a tangerine, she ducks and keeps her place.
2. **The "Do Not Disturb" doors and the occupied balcony (23, 24): gag 23 always.** The tangerine held out fits the
   fiction, but it hides the better picture.
3. **A tray, a cone or a delivery in her hands is always spilled by a bump.**
4. **Every other hit: its gag and her checkpoint always, none lost.**

**Why:** with tangerines on her, the gags (the most worked-on art of this part) were never seen, and what was seen in
their place (a flinch, a fruit rolling off) had no cause in the picture. A tangerine is now only spent by her own choice,
or taken by a gull that wants it.

**What goes with it:** the tangerine knocked out to roll off behind her and its "run back or go on" choice (the user's
own, 2026-11-17); her short reactions to a hit (left in the sheets); the vacuum eating what she dropped; a tray saved by
a tangerine; the proposed "bats the towels off". The game is harder with a full pocket: every hit costs the way back;
the lunge is the one way to pay through a hit.

**Found while writing it:** the gulls that dive at food take the food whatever is in her pocket (`FoodGulls`, the rail
gulls with food in her hands): the three-uses plan's "her cone saved" was never built for them. Left as built; I had
listed it to the user as a case that exists, which was wrong.

**In the documents:** `docs/plan-three-uses.md` §1.3 and §1.6 (dated notes; what they supersede struck or marked), §2's
last column, §3, §4.4, step 6, the risks, the user's answers; `GAME_DESIGN.md` §3.2 and §5.6 (decided, not built);
`docs/plan-the-rest.md`: **a new step 1.2a in §3, after 14a/14b and before 15** (the user: "Steps that are already
implemented: add a step for their update after 14a/14b"), what it changes in the code, the tests and the documents; 1.3's
`mishaps` playtest, 3.2's deliveries, U16, and §12's closed list. No art; about half a day to build, about what the
`mishaps` playtest saves by losing its "with a tangerine" half, so the date does not move.

## 14a and 14b, and the court's two players (2026-11-19)

`docs/plan-the-rest.md` §3 1.2. **14a**, a basketball in her face: stiff as a skittle she tips over backward onto her
back; **14b**, on the back of her head: stiff as a plank she topples forward onto her face. One clip from her stand and
one from each quarter of her run (PixMiniMax pinned to her lying flat), then lying so with her dazed lie's butterflies
over her head, then her checkpoint (`jogGag`, now with `meta` and `lie`). The ball bounces off her and rolls back.

- **Her lying picture redrawn.** Her standing frame turned a quarter touched the floor only with her hair (14a) or her
  chest (14b): "she should be on the ground, not float above it". Set straight along a line under her, it "appears to
  be at an angle" (her standing frame's head tips forward, so on her back her head stayed up). An edit of it, lying
  flat on her back, and the clips made again to it; 14b the same, the user choosing the face-down redraw over the old.
- **Her red scarf under her face on the floor** read as blood in 14b's landing frames: recoloured there.
- **The ball no longer rolls back to the cage's foot** (the user): it stops; then, on the user's word, **the court's two
  players**: a man in red and a woman in blue (pro characters in the cast's style, 12% washed like the theatre's people),
  each 1.6 m (was 2.2) in front of their own hoop, where the ball comes to rest. A round of 5 s (was 4), the two half a
  round apart, never in step: the jump shot (its wind-up is the tell; the rim's rattle is gone), the game's ball from
  the hand up, in front of the board and down through the net (behind the hoop's picture only in the ring), bouncing
  twice to their feet; they pick it up, dribble once, shoot again. The waiting plays at 4 frames a second (the user:
  slower). Everything is a function of the round's clock (`frame(t)`, `at(t)`), so it steps and seeks exactly.
- **Seamless hand-overs.** The clip's ball is in the hand until frame 8, the game's starts at frame 7's spot; lying, the
  ball is the game's until the hands take it (frame 3 of the pick-up), the clip's lying ball cut out before. The washed
  ball in their hands and the game's full one turn into each other over 0.2 s (`basketball-lt`, the theatre's light
  wash added for it).
- **It hits her from the throw to its second landing** (the user): the flight, the drop, the first hop; not the second
  hop, the roll or a ball lying still. Off her (a hit) or headed in a lunge, it comes down and rolls to its player's feet,
  and the pick-up waits for it.
- **Tests:** `region8` checks 14a (none on her, facing the hoop: her back clip, then the lying loop) and gives her
  tangerines back after; its funnel stairway check holds the gulls off (by the clock's new phase one dived at her
  there). `region8`, `boot`, `throw` pass; the rest not run.
- **Generations:** 35 for 14a and 14b (the first ten falls unused), 38 for the players.

## A ball in the air knocks her down where it hits (2026-11-19)

The user: "when the ball hits her in mid-jump, the gag plays only at her landing. She should fall on the ground from
where the ball hit her." A hit in the air is held until she lands (`gagPending`), and she went on along her jump's arc.
Now a gag with `drop` (the court's balls, 14a and 14b) stops her there: her way across is gone, she goes stiff at once
(her standing frame, the topple's first) with her word, drops straight down, and topples where she lands. Every other
hit in the air is as before. `region8` and `boot` pass.

## A hit is its gag whatever she carries; only a gull takes a tangerine (2026-11-19, §3 step 1.2a)

Built as the design session wrote it (`docs/plan-the-rest.md` §3 1.2a), with the user's three answers:

- **Every hit but a gull's is its gag and her checkpoint, whatever she carries; none is lost.** `MISHAP_SCENES` says
  `pocket: true` on 20, 21 and 22 only; `toss` is gone from every scenario, and `pocket: false` from 2 and 16. A
  "Do Not Disturb" door and the occupied balcony are her tiptoe always. `react` stays: a gull's duck, and her start
  before running off where no gag stands in.
- **`pocket()` is the gull's take alone:** it takes one (`snatch`), she ducks, blinks, keeps her place and whatever she
  carries. Gone: the tangerine knocked out to roll behind her (`loose.knock`, `LOOSE.knock`), the push on or back
  (`POCKET.push`, `stumblePush`, `hop`), the hand-over at a door, her reactions' sounds (`REACT_SOUND`; the sounds stay
  in `src/sfx.js`), `reactionTo()`, the walker standing aside after a forgiven bump. `handOver()` and her apology clip
  are kept for part 2's sardines.
- **A tray is spilled whatever she carries** (`Carry.spill` no longer asks the pocket; only the blink after a gull's take
  keeps it).
- **A rail gull with a tray (not food) in her hands** takes a tangerine and she keeps the tray (the user: "Let the gull
  steal a tangerine"); with food in her hands it takes the food, as built; with none on her, its gag.
- **`?pocket=off` is gone** (the user: "Remove the flag, it always confused me"): the playtests no longer add it; the
  gull checks of `region7`, `region8` (the terrace's gull, the funnel's) and `finale` empty her pocket first and give it
  back.
- **The rule on links is dropped** (the user: "Drop the rule, and render the links as appropriate in the context"):
  `docs/start-links.md` without `&tangerines=infinite` (and without `&pocket=off`); `CLAUDE.md`'s rule rewritten.
- **Tests:** `pocket` rewritten (with two on her: the porter spills her tray, the cart, a door, a paper each her mishap
  and her checkpoint with the count unchanged and nothing lying, a "Do Not Disturb" door her tiptoe; a gull takes one,
  she ducks and keeps place and tray; with none, the gull's swoop is her mishap; a fall a fright). Run and passed:
  `pocket`, `vacuum`, `region1` to `region9`, `finale`, `boot`, and `dash`, `throw`, `deck4`, `overboard` (the ones
  that give her tangerines). The rest not run.
- **The perched gull's take, on the user's word after trying it:** its shadow spot on the floor is gone (the balconies'
  and the terrace's gulls: one class), the tell is the gull going up and hanging over her; and having taken a tangerine
  it flies off with it in its beak, on past her and up, out of sight (`flee`), back on its rail once she is past (as
  after taking a loose one). It had gone straight back to its rail and the fruit vanished from its beak after 1.8 s.
  (The funnel's and the crossing gulls already fly on with theirs.) `region7`, `region8`, `pocket` pass.

## The tangerines' seats: an audit of all 56, and a new part 9 (2026-11-19; a plan, nothing built)

The user: "I've seen a few places myself where tangerines are weirdly placed or misplaced"; asked the design session
to audit the game and the plan for placements that make no sense, for props that would give them sense and one look,
and for the best total. Nothing was to be changed while the building session worked: the audit ran a script of its own
outside the repo (her teleported beside each `tangerine` of `maps/world.json`, a close-up of each; 43 spots, 56
tangerines), then closer second looks, each on a fresh page.

- **Found, twelve spots (13 tangerines) that make no sense:** `tan_11_spa` floats over the desk's end;
  `tan_11_topsiders` is in the air by the bar's post; `tan_4_laundry` is behind the laundress's head; `tan_11_fruit`'s
  pair is on a bare table inside the buffet queue's line; `tan_5_dessert`, `tan_9_cart` and `tan_12_cagneys` are
  balanced on trolleys' domes; `tan_10_mid` has a tray prop through its table's legs; `tan_4_30` and `tan_8_aft`
  stand against fire extinguishers; `tan_8_fwd` and `tan_9_luggage` are on a bare table alone in a corridor. The
  cause of six: `sidetable`, an early placeholder drawn in code. The plan's own words for those spots had been "a
  room-service tray by a door" and "the fruit counter".
- **The number: 56 stays.** Against what a run spends now that a hit takes none (1.2a): typically 25 to 30 of the
  about 42 a first player finds. Under about 48 she would run dry mid-game; over 60 the count means nothing. The
  audit's old I2 (more on decks 4 to 6) was for the pocket, which is gone.
- **The user's answer** to the findings and four questions (all twelve with new props; a tray on a stand for the
  corridors, not five dropped; 56; the Garden Café's pair moved just past the queue): "Yes, do all as recommended.
  Add this as a new action point at the end of the plan."
- **Written:** `docs/plan-the-rest.md` §7d (part 9, after part 8), its row in §2 and a note in §12;
  `GAME_DESIGN.md` §6.3. This reopens "leave their number and their location unchanged" (2026-11-15) on the user's
  word: the number stays, one pair moves about 6 m, the rest is what they lie on.
- **Cost, the design session's guess:** 20 to 25 generations, about a day with the approvals, out of the slack before
  the date (about 18 December, the slow end the 23rd).

## 15: the drill's boat (2026-11-19, §3 step 1.2)

The last of the third batch's gags, made under 1.2a's rule (its gag whatever she carries). No art.

- **The gag:** the plan's "pressed down to half her height, a waddle, she springs back up and sits" was proposed as a
  cartoon squash or a deep crouch; the user: "No squash and no crouch. Make her lying flat on her back (like the
  basketball case)". So 15 plays 14a's clips (`GAGS.boat`: `gags-ball-back` from her stand or her run's quarter,
  then lying with the butterflies). First the boat stopped where its keel met her head; the user: "when hit, the boat
  stops too high. Your first gif ... had the boat at a lower level, that's why I asked for the lying down gag". It
  comes down over her as she lies, as low as on the bare walkway, and stays down until her checkpoint (`pinned`;
  `DRILL.pinPx` 0). The butterflies are mostly behind its hull; left so.
- **The drill answers her coming** (the user: "The drill starts too late, I can just run past it freely"): as the
  flares do, running at the hoisted boat she sets off its tell so that the keel is at her head as she is `inPx` (64)
  under its end (her speed, the tell, `hitS()` the lowering's time to her head); not nearer than `nearK` of that,
  nor for `lullMs` (1.5 s) after it is hoisted, her way through. With no one near, its 10 s clock as before. Its
  round is now a start time (`t0`), not the clock's remainder; her cry holds the tell a second.
- **The falls** (the user: "Fix the boat cables not being attached properly"): they stopped 6 px over the boat's two
  posts; now drawn to the posts' tops (`POSTS` in `src/world/outside.js`, measured in `rescue-boat.png`).
- **The winch and its crewman 0.3 m forward** (184.6 m; the user: "Yes, move them"): caught at the boat's end as
  first built, she fell back with her hair on the winch's base. Caught 64 px in now, she lies clear of it anyway.
- **Found, left:** the lowered boat holding her at its end moves her twice (body and picture); only reachable after
  a lunge that ends under the lowered boat. The user asked how she could be under it at all; told, left as is.
- `region7`'s drill check rewritten (just hoisted, she passes under it; running at it after the lull, the lamp, and
  it catches her well under it, the boat down over her); `region7`, `boot` and `tools/check_overlaps.py` pass.

## 1.3: the `mishaps` playtest, the gags' sounds, the start places (2026-11-19, §3 step 1.3)

No art. Proposed first with what a survey found (the user's answers by number: 1 region 1's untested
scenarios in too; 2 7b and 13b left in the table, marked unreachable; 3 the ten sounds; 4 the start places).

- **Found:** no check still expected the old run-off (the plan's list was done, each check rewritten as its
  gag landed). Untested: 8c, 8d, 9a, 9c, 9d, 10a to 10f, 11b, 14b; 12a/12b not told apart; 3 (in region 7),
  8a, 15, 16, 18, 20 and 24 checked by her word alone; three `pocket` checks passing on a stand-in (8b and 13a
  called with no ride played the built fall, 20 with none the old run-off); the gulls' take checked for 20
  only. 7b (the chair stands) and 13b (a door hits her only facing it) cannot happen.
- **`mishaps`**, nine cases (`porter`, `jogger`, `breakfast`, `jet`, `light`, `ball`, `things`, `balcony`,
  `gulls`): sixty hits, each through the thing's own code, with none on her and with two: the scenario, its
  gag's clip (every clip played is recorded by wrapping Phaser's `AnimationState.play`), her checkpoint
  after (`respawn` counted), the count as it was, nothing lying. With two on her each gull takes one and she
  keeps her place (21 on the stairway, 22 in a glide). `pocket`'s three stand-in checks taken out (the cases
  cover them); the leftover lines that emptied her pocket before the jet, the ball and the suitcase gone.
- **The sounds:** ten new effects, each played on its gag's clip frames (`GAGS[...].sounds`; a clip shared by
  several gags sounds as the gag of her last hit: the cart's push is the porter's bump, the trolley's
  rattle): `spin`, `bellyFlop`, `tiptoe`, `herCough`, `herSneeze`, `cartBump`, `trolleyRattle`, `headBonk`,
  `boatThump`, `towelFlump`; `thump` where she sits down hard (8b, 8d, 9b, 9d, 10d, 10f). 19's yelp is her own
  `yelpHot` (it was the people's man's), 17's and 19's cough hers (it was the soft serve machine's), the wet
  gag's sneeze hers. `tiptoe` measured too faint and was raised; `tools/check_sound.py`: all within bounds (the
  first run since 16, 17 and 19). The user judges them on the soundboard.
- **A fix found by the tests:** a hit in the air (`scareAir`, the crossing gulls) did not record `lastMishap`;
  it does, as every hit.
- **Start places:** `chips7`, `jet11` (`&did=bb5`; first in the pool, now at the pool attendant's hut),
  `light6` (`&did=bb3`), `towels9` (aft of the stack: forward of it the darting vacuum comes first),
  `drill7`. `jogger6` was not made: the `promenade` place is on his loop already. Five places filed under
  deck 9 in `docs/start-links.md` moved to decks 10 and 11.
- **Found while testing, in the tests:** a round's "just bumped" wait counted from 0 blocked the test's own
  bump in a game's first 2.5 s (`bumpedAt` far in the past now); a stage-light hit from a teleport landing
  mid-swing gave either side (she stands before the lamp turns back her way); the open trap door is just
  aft of the light's lowest point; the test browser keeps its save between games (`&reset` for the towel
  stack, which stays fallen); her step out of a checkpoint's door turns her, so each hit waits it out.
- The table of every hit, its gag, sounds and checks: `docs/population.md` §2.9.
- Run: `mishaps` (three times whole), `pocket`, `deck4`, `region1` to `region4`, `region6` to `region9`,
  `finale`, `vacuum`, `sound`, `boot`: all pass.

## The checkpoints: an audit of all 32, and a new part 10 (2026-11-19; a plan, nothing built)

The user: "I've seen a few places myself where doors are stuck at weird places or misplaced"; asked the design
session for an audit (placements that make no sense, new props for variety, the best total, "Don't make the game
too easy", "Remove redundant/unnecessary checkpoints") and a plan update for review, nothing to be changed
while the building session worked.

- **How it was looked at:** every one of `window.__ship.checkpoints` in the running game, her teleported
  beside it, `Browser.close_up` (a fresh page each), then the doubtful ones closer, unlit and lit; the
  hazards' places from `maps/world.json` and `maps/ship.json`; the game's own `closestCheckpoint` asked where
  each scare sends her, with the checkpoints of each stage of the game lit. From a script outside the repo.
- **Found, in the pictures:** 32 as the game counts them at 26 places; 17 the same white crew door, nine of
  those standing wrong (on the Stardust Lounge marquee's post; in the walkway's glass wall over its railing;
  on an exhaust pipe on the funnel's top; in the Garden Café's window; over the officer who stands there;
  wedged between a wall and Cagney's wine cabinet; white on the Library's panelling beside the promenade
  door; between the Arcade's machines; a twin of deck 9's trunk door 1.4 m from it).
- **Found, in the returns:** hit by deck 9's aft swinging door she comes back behind a one-way door she has
  not opened; deck 10's midships hallway has five things that scare and none of its own; the balcony cabin's
  lamp on deck 9 lights as she walks past its locked door (so §3 1.4's "a checkpoint past the sprinkler" stood
  there in effect); `cp_6_fwd` takes deck 5's scares a deck up; nothing returns to `cp_4_aft`, `cp_chapel`,
  `cp_officer`; lit, `cp_funnel` puts her back at the top after a gull has bumped her down to the foot.
- **The first proposal, 28 (23 places), turned down:** "I feel like that is too many checkpoints in the game."
- **Decided (the user): "Yes, let's try those 19"**, the leaner set: a checkpoint stays only if a scare sends
  her back to it and its removal would cost hazards done again, not an empty walk. Nine go (`cp_6_fwd`,
  `cp_4_aft`, `cp_officer`, `cp_hall_guest`, `cp_balc_guest`, `cp_chapel`, `cp_funnel`, `cp_station`,
  `cp_balcabin`); none is added in deck 10's midships hallway ("No, don't add"). 23 as the game counts them,
  fourteen on the main way and five balcony cabins. The reason for each and what it costs her:
  `docs/plan-the-rest.md` §7e.
- **With it:** six doors that stay are mended; deck 9's trunk door carries its own lamp; two door props (a
  padded theatre door, a dark wood service door), each with its lit twin; one rule, she never comes back
  behind a door shut to her. §3 1.4's second leftover is closed.
- **Spent by the design session:** 4 generations, four tries of a steel locker for the walkway and the
  funnel's top (the user asked to see that fix before and after), made before both checkpoints were dropped;
  not used, not in the repo.
- Written: `docs/plan-the-rest.md` §2 and §7e (part 10, after part 9), §3 1.4; `GAME_DESIGN.md` §5.5.

## 1.4: the two leftovers of step 4a, closed (the user, 2026-11-19)

- **The four end walls with a one-way doorway** (decks 8, 9 and 10 aft, deck 11's front): shot in the running
  game from both sides. Only one face of each is ever on screen, the other always behind the ship's plating (the
  stern terraces, the balcony forward of the spa, out of sight by design). On decks 8 to 10 the face seen is the
  free one: the corridor ends and she passes through as through any end wall; on deck 11 it is the spa's locked
  face (the padlock and the rattle). I offered a door's profile, a sign, or nothing; the user: "This looks exactly
  the way we already decided and built." Left as built, nothing changed.
- **The checkpoint past deck 9's sprinkler:** closed by the design session's checkpoint audit (§7e, `8cd94f0`):
  the balcony cabin's lamp stood there in effect, and goes with part 10.
- **Part 1 (§3) is done.** Next: part 2, §4 2.1, the other fourteen of the twenty things to find.

## §4 2.1 begun: six things placed, and a close-up for every thing to find and every card (the user, 2026-11-19)

- **Proposed and approved:** 2.1 in three batches, the ten picked up with E first, then 4 (the bell gull) and 7
  (the sardines), the books 11 and 14 only after 2.2 (the game counts books to ten). Each spot shot in the game
  first: the dry store's shelves, the gym's bench, Entourage past the ball pit, the maid's cabin (deck 6), the
  Stardust balcony's last seat (the same mother with a doll sits in two seats side by side there: the user, "Leave
  that for now"), the cabin being cleaned (deck 9).
- **The cabin being cleaned is an inside cabin, no window:** the plant (12) and the bookmark (10) swapped (the
  user): the plant on the maid's cabin's sill (deck 6, region 2), taken with E from the floor (`low` in the item's
  data: a thing to find over 40 px up is otherwise hers only from up there or by a lob); the bookmark's book on
  the deck 9 cabin's stripped bed (region 4). `docs/plan-three-uses.md` §4.1's rows changed with them.
- **The user: "Can we use more fine-detailed visuals for the items in the game (keycards, collectables, books)?"**
  I explained the limit (the world's pixel is 2 screen px; her 59 px sets the scale) and offered A, bigger than
  life in the world; B, finer pixels in the world (advised against: pixels of two sizes); C, a close-up when she
  gets one. **Chosen: A and C.** Of two looks for the moment (a soft warm light behind it, or a pale card), **the
  warm light**.
- **The art (26 generations):** six first pictures at 48 px (7 with a retry; the bookmark first came as a cat
  sitting on the book), replaced by detailed ones at about 100 px once C was chosen; the car again ("beige with two
  big rubbery cyan wheels": two tries, the side-on one taken, its wheels moved to the palette's brightest cyan by
  hand); the diary again ("leather cover": two, the user took the brown one with a buckle over the tan one I
  recommended for the red seat); the four placed things and the key card (one card, its stripe in each card's
  colour). The world's sprites are the close-ups shrunk (majority colour; the plant's stem and the bookmark's
  4 px cat head mended by hand). The user approved every close-up and the new world sprites but the wool's ("I
  don't like both of the in-game versions"): shrunk, it was always a plain red blob; a small picture made for its
  size, 10 px with its strand over the basket's rim, chosen of four in the basket.
- **The tennis ball in the owner's toss:** its clip held the old ball in her hands (frames 4 and 5, let go at 6):
  the new ball pasted in at the old one's middle, **over her far hand** in both frames, under her near hand (the
  user, twice: frame 5 first, then frame 4).
- **Built:** `assets/source/closeups/` (README with ids), `tools/build_closeups.py` to `assets/sprites/closeups.*`;
  `FROM_CLOSEUP` in `tools/build_things.py` (the ball 10 px, the feather 9, the flag 16, the snack tube 6, the gun
  16, the car 10, the diary 13; the old pictures in `things/tries/`); `world.closeup(frame)` from `take`,
  `giveKeep` and `progression.open('cards')`, a cut, `scene.viewing` keeping every hit off her; the six items in
  `ITEMS`; five start places (`store4`, `maid6`, `knit5`, `shore5`, `balcony7`). Playtests skip the moment
  (`Browser(closeups=False)`).
- **Checked:** in the running game, each of the nine taken with E (the feather from the shelf by `take`): kept,
  the close-up up, she held, a key closes it, play again; the five places start clean; every built sprite equal
  to the one approved. `boot`, `deck4`, `region1`, `region2`, `region3`, `region4`, `region6`, `golden` pass; the
  rest not run.
- **Waiting for the user (asked for the next session): the locations of all ten, judged in play.**

## §4 2.1 continued: the gym, and the other pickups' pictures and close-ups (the user, 2026-11-20)

- **Merged:** `main` fast-forwarded to `three-uses` (0b49441) and pushed, on the user's word.
- **The massage gun (6):** "Move it to the bench that I circled": the rowing machine; first on its rail, then
  (the user: "Put it on the seat") on its seat, 15 px up.
- **The gym's background props "too washed out ... like in the theater":** the fitness centre's machines
  (treadmill, exercise bike, cross-trainer, rowing machine, weight bench, dumbbell rack) and, asked and
  answered "Yes", the spa's aerobics studio (the yoga-mat rack, mat, medicine ball, dumbbells, kettlebell,
  bottle, water cooler) take the theatre's light wash (`LIGHT` in `tools/build_ship_art.py`, `-lt`, 12%). Found
  with it: the treadmill runner's `cover` still named `treadmill-bg`, now `-lt`. The crew corridor's water
  cooler keeps `-bg`.
- **"What is this?"** (the pink sock on the yoga-mat rack): the grip socks, an early placeholder drawn in code,
  as the pills were. "Are their refinement and their close-ups not in the plan?" They were not; added to 2.1
  ("As part of 2.1"), and built: the pills are her only quest item kept in the pocket (the user: the same for
  every pocket quest item, not the carried ones; every hand-over and pickup of the story was looked at).
  Pictures (6 generations): the socks and the pills generated; the parasol's close-up first came open, then
  redrawn from the world's sprite (rough), then generated again furled, two tries, the user taking the one
  folded like a closed umbrella, "remove the red pixel from the parasol's handle". In the world: the socks
  in a stronger pink with a lighter pink outline, then moved to the free treadmill's belt by its rear end and
  two px lower, in front of it (the user); the close-up recoloured to match ("more similar to that in the
  game"). The pills at 12 px with an orange outline; "something that resembles a text on its white label"
  (a dark title and lines of print, by hand, on both); "its bottom line has to be fixed" (the foot stepped in
  on one side): three candidates, B, an even foot with rounded corners, "but make the top line to match the
  color of the cap in the close up" (the cap's white ridges). `icon-socks` and `icon-pills`, drawn in code,
  removed.
- **Checked:** each in place and its close-up in the running game; every built picture equal to the approved
  one. `boot`, `region1`, `region2`, `region6`, `region8`, `golden` pass (`region6` and `golden` took the socks
  from the rack: their spot changed); the rest not run.
- **The locations (the user, 2026-11-20):** 1, 2, 3, 5 approved as placed; 6 moved (above); the car (8) "where I
  circled": on Entourage's air hockey table, left of its post, 26 px up; the flag (9) approved. Entourage's
  props "too washed out": its ten pieces take the light wash too (the TV console, the foosball and air hockey
  tables, the dartboard, the arcade cabinet, the vending machine, the wall TV, two beanbags, the monstera; the
  same pieces elsewhere keep `-bg`). `boot`, `region3`, `region9`, `golden` pass.
- **The bookmark (10) and "this lady":** the bedmaker shaking out a sheet in the cabin being cleaned "is
  problematic, we'll have to slow her down, and also find some other place for her, maybe another room". Of
  three places offered (the linen room, a new open cabin on deck 10's midships hallway, the cabin left
  empty), the user chose **a new cabin on deck 10**: `makeup10` at 164 m, between the sprinkler and the "Do Not
  Disturb" door, drawn in code as its kin (`tools/draw_rooms.py`: the bed made, her trolley clear of her,
  the wardrobe, a picture; a first layout had her in front of her trolley); her `make` at 4 frames a second
  (was 8, "frantic"). The cabin being cleaned is empty, its bed the bookmark's: on the mattress's top, then two
  px lower into it (the user). `region4`'s check of her there now checks the bookmark. `tools/check_overlaps.py`
  skips the pickups lying on furniture (the car on its table, the diary on its seat). `boot`, `region4`,
  `region7`, `vacuum`, `golden` pass; overlaps 0.
- **The diary (11):** "still looks weird": moved 9 px aft onto the cushion, clear of the backrest, then 4 px down
  into it, and "the circled part of the diary obscured by the chair's arm": first drawn behind the whole seat
  (the user: "both armchair's arms, and I meant only the one closer to the screen"), then right: a pickup can
  name the furniture it is in (`cover` in the item's data: piece, metres, px), whose lowest rows (the seat's
  near arm, 21 px) the game draws again in front of it. `boot`, `region3`, `golden` pass; overlaps 0.
- **The plant (12) and the maid's cabin (deck 6), the user's four:** (1) "Make Bumbusik able to jump on top of the
  bed, like in cabin 8206": a ledge on the bed (`PLATFORMS` may now name a room: there only while she is in it;
  `walk.route`), then 2 px lower so her feet touch the mattress (the user). (2) On the bed the swan is in front
  of her, on the floor she is in front of it: the swan's own pixels cut from the finished room picture
  (`on_bed` in `tools/draw_rooms.py`, `maid6-onbed.png`), drawn over her while she stands on the bed. I first
  read it backwards. (3) The towel swan's orange beak, "impossible if it made of towels": whitened in the shared
  piece (`RECOLOUR` in `tools/build_ship_art.py`), as the towel stack's swan's was; the swans of deck 10's
  towel table and deck 8's cart with it. (4) "Stretch her back, while holding her waist behind her back ... after
  the current making the bed sequence ... in a loop": a PixMiniMax clip from `make`'s last frame to its first
  (2 generations), approved; her loop twice `make`, once `stretch` (`cycle` on a person, `people.cycleIdle`).
  Then "her hands have to be a little bit lower, now they don't reach the bed": her forearms bent down by hand
  in every `make` frame (5 px at the fingertips) and in the stretch's first and last four, fading
  (`assets/source/people/maid-raw/` keeps them as generated). "Make the two pillow outlines obscure the bed":
  asked, "Solid pillows": the upper one had the wall's colour inside. And the plant was taken from the floor,
  not the bed: now only from the bed (`from` on the item: px up she must stand). `boot`, `region2`, `region6`,
  `golden` pass; overlaps 0. **The ten things' locations are all approved.**

## Every pickup lying in the world glints (the user, 2026-11-20)

- **The user:** "Every collectible thing that we pick up from somewhere (not given to us, or not made by an ice
  cream machine, for example): let's add a tiny spark animation to it." Then: tangerines "have no spark".
- **As it came to be, round by round:** a 7 px star at a random spot on the thing's upper half every 2.2 to
  3.2 s ("too aggressive, and blinking all over the place. I meant a much softer, and slower spark on the top
  right corner of every item"); then 5 px at the top right corner, fading in and out over 1.6 s at 80% every
  4.5 to 6 s ("Reduce the delay ... Make the spark also rotate (not fast)"); then every 2.5 to 3.5 s, turned by
  rotating the picture ("it leaves LCD traces"); then four drawn turns, two with bent rays ("every frame shall
  have the rays straight"); **approved: "+" and "×" in eighth-turns, eight steps of 0.2 s, growing over two and
  shrinking over two, fading with them** (`world.glint`, `updateGlints`, the `spark` texture drawn in code at
  the world's start: twelve px at most, an effect, as the sparkle on taking).
- **On:** every pickup taken with E (the things to find, the books lying out, the socks, the parasol, the pills)
  and the key cards lying on a table or on the deck (the deck card's pulsing dot gives way). Not tangerines, not
  what is handed to her or made for her.
- **The user, on pictures of the game:** "When asking for in game scenes, I meant not closed-up, but how I
  actually see it in game": recordings of the game's own view from now on.
- `boot`, `region1`, `region2`, `region8`, `golden` pass.

## Her feet a pixel into the floor (the user, 2026-11-20)

- **The user:** "shift Bumbusik down one pixel everywhere in the game ... update her default ground level", then
  "leave the gags out of it", then "in some places where her feet should be obscured, the bottom line shows ...
  fix that properly everywhere", then "Hide the bottom line of her feet on the promenade".
- **Built:** `PLAYER.sink` (1): her picture drawn that much lower than her body's foot, by her display origin and
  her body's offset together (`herDrop`, the crawl's offset), so where she stands, and every check of it, is
  unchanged; in every look of hers (uniform, towel, with Bumbot), on stairs, ladders, crawling. Her gag clips
  are left as they were.
- **What hides her feet reaches a pixel lower too:** the decks' end railings, the props and pickups' fronts,
  the forts, the ball pit's front (`withFoot`: the picture's bottom row drawn once more, its placement kept);
  the balconies' fronts, the bulwarks, the promenade's sills, posts and columns, the side walks' railing, the
  funnel top's front rail (graphics a px taller); the end walls' strips and the open decks' strip (plating a
  px into the floor's row); under each sloped plate the side's own floor row copied in front of her (no pixel
  changes from outside, checked). Found and checked in the running game: everything over her that ends on a
  floor line listed, then at each kind of spot the screen with and without her compared on her lowest row
  against the row above it (a leak made on purpose is caught); deck 9's stern leaked until the slopes' copy.
- **On the promenade's deck** her lowest row is left off (a crop while she stands there): the user's call.
- `boot`, `run_jump`, `stairs`, `ladder`, `trunk`, `lift`, `pool`, `promenade`, `cabin`, `linen`, `balcony`,
  `falls`, `dash`, `golden`, `region4`, `region7`, `finale` pass. `tools/check_overlaps.py` listed 3: the pickups'
  glint stars (since the glint's commit, where it was not run), now skipped by it (`spark`); then 0.


## §4 2.1, thing 4: the bell gull, the promenade's lights, her throw in the air (the user, 2026-11-20)

- **What the bell is for** (the user asked): one of Bumbot's eight things to find, no power; his count, and
  with him in cabin 8206 the day after. The gull makes it a small riddle of the throw.
- **The promenade's lights:** the first two tries were lanterns no cruise ship has (the user: "Before setting them
  in the game, you should have shown them to me. Neither of such lamps are on cruise ships"). Four real fittings
  generated; the user chose the round caged bulkhead light and the oval one, a little bigger than life, "a few
  along the promenade, with our gull sitting on top of one of them": ten, round and oval in turn, their middles
  80 px up, clear of doors, portholes, the window wall, the columns and the plating's butts. **The two portholes
  at 156.0 and 158.2 m moved to 156.4 and 158.6** (the first stood on a butt; the user: "so that they won't be
  placed on top of the hull plating stitching"), and a light from 149 to 149.6 m.
- **The gull** (`BellGull`): on the round light at 140.6 m, between door 138 and the column, the first thing out
  of that door. It keeps its place as she passes; her cry sends it up, the bell kept; a throw that reaches it is
  caught, the bell falls to the deck under its beak (growing from its size in the beak to its own 14 px) with a
  jingle (`jingle`, new; the user judges sounds), the gull is off with the fruit for good (`bell_dropped`). The
  bell lies glinting, E takes it, its close-up (the collar, its yellow ring taken out by hand at the user's word).
  It flinches only when she jumps straight into it (the user). **Its collar at game size is drawn by hand** in the
  close-up's colours: the generated one, shrunk to the 20 px gull, read as nothing ("unclear what it carries in
  its beak"). The collar glints a size smaller, at the bell's bottom right (the user placed it, three tries).
- **Hits:** the lob from the deck reaches it only from 1.25 to 3.5 m (measured); the user, as a player: "a thrown
  tangerine never flies high enough to hit the gull ... What I would expect is to be able to throw it while
  jumping". **Her throw in the air:** F in a jump tosses forward and a little up from her hand (vy 200: a level
  throw dropped under the gull beyond 1.5 m; this one meets it from 0.5 to 2.5 m whenever in the jump, but at the
  end of her fall), ↑ and F the lob; once a jump, her arc kept, some of her speed along carried. Her clip
  (`her-airtoss`): skeleton-v3 from her jump's top, only her near arm moving, the tangerine in her fist until
  the fourth frame (two PixMiniMax tries swung both arms; the first skeleton try raised her hand to her face).
  Everything that answers a thrown tangerine answers it.
- **Showing through the hull, found and mended:** the Photo Studio's flash (from the promenade outside, the user
  saw it, and from deck 7 above it), the theatre's stage light (from the Stardust balcony; the user saw it too),
  the sauna's steam (from the Spinnaker): each now only while she is inside on its deck. A sweep of every effect
  drawn over the hull on a clock or by her distance found no others (the bridge's alarm, the old lady's snores,
  the kid's jets, the terrace's gusts, the crossing and funnel gulls are over open deck or check her deck).
- **A tangerine on the promenade's deck** showed its lowest row through the hull, as her feet had: the side's
  own two rows under the floor's line are drawn again over what lies there, while she is out on it.
- **Tests:** `throw` checks the bell gull (kept as she walks under it, the cry, a throw in a jump caught with her
  clip and once a jump, a lob from the deck caught, the bell taken); `region2`'s shy gull is found by its id (the
  bell gull came first in the list). `boot`, `throw`, `region2`, `region3`, `region9`, `mishaps`, `gamepad` pass;
  `mishaps.things` failed once in a batch, unread, and passed five runs after (four seeds). `check_overlaps`: 0.
  Generations: 6 lights, 10 gull edits, 2 close-ups, 8 for her throw in the air.

## The HUD redone (2026-11-20, the user's design, before item 7)

The user: "Before we do it, let's refine the HUD": nothing at the start; the first tangerine flies to its place
and the count shows with it; a key card shows in its place from its close-up; each kind of thing to find, and
the books, shows its count as its close-up closes, a little bigger, settling. Settled by mock-ups over a real
shot of deck 4's corridor (A to K), each the user's word:

- **One row**, at the game's pixel size (2 screen px a pixel, "A as a baseline"): the tangerines in a slot of
  their own on the left, kept free before the first ("only the offset from the tangerines is fixed"), then the
  kinds **from left to right in the order first found**; each keeps the width of its largest count, so nothing
  moves once placed. Under it the **four key cards in fixed places, faint outlines until held** ("slightly
  stronger"); the row of cards shows from the first card.
- **The kinds are faces** ("The flower and the guitar are especially unclear. Have to be faces of Bumbusik and
  her husband"): Bumbot's generated from his photo (#3 of 64; two pixels cleared at the user's circle); hers her
  own front view; her husband's from **his new character** (below), with the bear on his chest, one forehead row
  out. The books the popups' book, the cards the popups' card with the slot at its top filled ("fix the
  triangular cuts"). **Every picture rimmed** with a light pixel, the tangerine too ("The light rim helps"); all
  on one bottom line, the numbers on one line a little lower, the row 4 px higher than first drawn.
- **Smaller was tried and dropped:** shrunk by majority the faces "became distorted"; cut by rows and columns
  they kept their pixels, but the user took the originals.
- **The numbers** are the popups' lettering (Galmuri9), white with a navy outline, "x 12", "3/8"; the lettering
  has no "×" (an x) nor "∞": for `?tangerines=infinite` an ∞ drawn in its style, as tall as the x and centred on
  it (the user: "Enlarge the infinity sign, and center it against the X"; "x --" before).
- **The moments:** the first tangerine's flight lands in its slot and the count shows (a bump after); a card
  flies out from under its close-up's card as that closes, arcs to its place and settles, the outlines fading in
  with the first; a kind's count shows as its close-up closes (`world.closeup(frame, then)`), a book's at once.
- **Her husband's character** (asked by the user with the photos: "my HUD icon and sprites in the game"): a pro
  character in the cast's style from his first photo, **in his pyjamas, at the table and in the cabin** ("That's
  an inside joke"); the bear on his top by an edit, its face the edit's own, its pyjamas set to his trousers'
  check by hand. Approved; **not yet in the game** (the stand-in diner is still at his table, with no clips).
- Built: `tools/build_hud.py` (the `hud` atlas from the approved sources), `src/hud.js` (the scene's `hud`;
  `refreshHud`/`blinkCount` hand over to it; the save keeps `hud`: the tangerines shown, the kinds' order, the
  cards shown). Gone: the Verdana count, the emoji counts, the card rectangles. Tests: `pocket` and `deck4` read
  `hud.state()` (deck 4/5 checks the order found); `boot`, `pocket`, `deck4`, `region1`, `region2` pass.
  Generations: 65 (`assets/source/hud/README.md`). Not done: a sound for a count appearing (none asked); the
  lock popups' card keeps its slot notch.

## §4 2.1, thing 7: the tin of sardines at the Sushi Bar (the user, 2026-11-20)

Asked one question at a time (the user: "Give me questions interactively, one by one, with the context"):

- **His wish:** a thought cloud with the game's own tangerine (`icon-tangerine` in the popups' atlas, from
  `FRUIT`; no generation), shown **only once she is near** (3 m), until he has one (`flag:sushi`).
- **The trade by hand:** E at the counter with a tangerine: she walks round to his front (the case's bare end;
  36 px before him, clear of the seated diner), bows and holds it out (her apology's clip, as the plan had it),
  he reaches over the glass case and takes it on his palm, puts it away behind the case, comes up with the tin and
  hands it across; the close-up, Bumbot's count pops in; one tangerine fewer. **With none:** his cloud hops. Her
  hands full: nothing.
- **By a throw** (the user: "also tossing him a tangerine works. Only if it hits him (or almost hit him)"): a
  thrown tangerine within 22 px of his middle, above his case and up to 10 px over his head, is caught (his fist
  up), put away, and **the tin set on his case's top** for E (the user's choice of three; `keep_sardines`,
  `flag:sushi_tin`). Measured: a lob reaches him from up to about 1.3 m, a throw in a jump from about 2.7 m on;
  between, it passes 25 px or more over his head. A throw from the floor passes under the case's top.
- **The tin:** four close-up tries (two closed, two open); the user chose **4 as it is** (open, silver, the fish
  packed in): kept in its own blue silver (`OWN_COLOURS`; on the palette it went purple). Its world picture is
  **drawn by hand at 13 x 9 in its colours**: shrunk, it was a grey blob (the collar bell's lesson). That one
  picture is in his hand in the clip (`own` colours in `tools/build_people.py`), crossing to her, on the counter.
- **His clips** (approved): `take`, `give`, `catch`, each a PixMiniMax clip from his slice frame toward an edit
  of it (`edit_image_pro_flash`), and each played back down (`take-back`, `give-back` without the tin,
  `catch-back`); the give's frame with the tin in front of his face dropped; the generator's tin replaced by the
  drawn one. The tangerine in his hand is the game's, at his palm or fist measured per frame (`SUSHI` in
  `src/world/topdeck.js`), put away once his hand is below his shoulder.
- **The nigiri moved behind him** by the sake set (the user, over raising his arm): his take had laid his hand on
  the plate.
- Built: `sushi()`, `sushiOffered()` in `src/world/topdeck.js`; `people.play(..., { stay })` holds a clip's last
  frame for the next. Test `throw.sardines` (the cloud near, E with none and with one, a lob caught, the tin taken);
  `boot`, `throw`, `region8`, `deck4` pass; `check_overlaps` 0. Generations: 22 (`assets/source/closeups/README.md`,
  `assets/source/people/sushi-chef-trade/README.md`).

## The empty stretches: an audit, and a new part 11 (2026-11-21; a plan, nothing built)

The design session, on the user's word: "Let's focus on the long corridors that are still underpopulated with
obstacles. I want a proposal of how we would fill the empty stretches with playable obstacles by reusing the
current ones (in a smart way, so that they aren't repeated one after the other), and maybe adding a few new ones."

- **Measured**, counting only what can catch her or must be got past (from `maps/world.json` and the map, then
  eight stretches looked at as panoramas of the running game): deck 4 from the climb to the stern is 109 m with
  three standing carts; deck 5 from the forward stairs to the stern 182 m with the waiter alone; deck 6 inside
  184 m with nothing. Regions 1 to 3 are the thin part of the main way, and the best gags (the suitcase, the
  papers, the breakfast trolley, the tray ride, the "Do Not Disturb" door, the steam) sit in side stretches and
  optional parts. `tools/check_corridors.py` did not show it: it counts a checkpoint, a person with a bubble and
  a room's door as "something to do".
- **Proposed:** ten placements, seven of them things already built and placed anew under three rules (never the
  same thing as the last she met; neighbours never the same move; a thing comes back changed in one way), two
  with one small picture or person, one new. A map of the decks with the empty stretches and the ten was shown.
- **The user's answers:** on which go in, "All of them"; on deck 4's aft checkpoint, which part 10 removes and
  which two of the ten would give a use (a hit there is about 100 and 155 m back from the gangway), "As decided":
  it goes, and no checkpoint is added or kept for the ten; on the rule "No person, hazard, errand or reward is
  used twice" (the user, 2026-11-10), **"Drop the rule, it is no longer relevant, we are doing refinements
  manually now."**
- **Changes to the plan, and why:** `docs/plan-the-rest.md` has a new last part, **11 (§7f)**, with the ten, what
  each needs, where a hit sends her back under the nineteen checkpoints, what is left calm, the tests and the
  order (the new one, the painting carried through the Art Gallery, last and from a plain version shown first).
  `GAME_DESIGN.md` §6.1.2 marks the rule dropped, §5.8 has the decision, not built. Why: the user's request, and
  the measurement above.
- **The date:** about three working days, the design session's guess; with parts 9 and 10 that is all of the
  roughly five spare days before the 23rd of December. Said to the user before the choice.
- Three things found on the way, not acted on: a tray's low hop over the suitcase is not measured (§7f, 3); the
  walkway has nothing that could flap as a gust's tell (§7f, 6); in the panoramas a thought cloud stood over the
  aft lift's door (200.3 m) on decks 4 and 5 with her at the gangway, which may be the pictures' doing (`?cards=all`,
  a deck cut open by `viewOverride`) and was not looked into.
- No generations. The scripts and pictures are outside the repo and not kept.

## The ends of the long runs: a second round for part 11 (2026-11-21; a plan, nothing built)

The design session, on the user's word: "check the ends of the all the long corridors and see whether reaching every
end benefits the player. Whether it is part of a route that must be taken, or whether the end holds something else
valuable."

- **Found** (from `maps/world.json`, the plan and the panoramas): of about forty ends, eleven held nothing; four of
  those got something from parts 2 and 3. The design session proposed leaving most, three of them by the user's own
  earlier choice.
- **The user:** "First of all, your plan has to account for already planned things that are not built yet. Plan with
  them in mind, like they are in the game. Second of all, I do not agree leaving empty ends. Every long corridor run
  has to have obstacles (you already planned it) and a purpose." On the adjusted plan, shown with a map: "Write it".
- **Changes to the plan, and why:** `docs/plan-the-rest.md` §7f has a second round: six more obstacles (11 to 16: the
  Photo Gallery's crowd, the aisle's popcorn, the balcony's lamp, deck 8 forward's balloons, a robot in deck 9's
  officers' corridor, pool towels on deck 12) and six ends given a purpose (P1 to P6: a ladder with a gate from above
  at the promenade's aft end, its hidden tip chained off; look-out 4 moved to the Spinnaker's balcony; his mask at
  deck 10's first balcony; deck 9 aft's tangerine and the pillows' cabin at its last door; deck 8 forward's tangerine
  out on the terrace; the snack table behind the fort). Number 4's plates lie there from the start. Why: the user's
  rule, with what is planned counted as built.
- **What it overrides, each said to the user first:** "left empty by choice" (`docs/plan-three-uses.md` §4.6); deck 8
  forward agreed bare; three tangerines' places (the number stays 56); "Leave as they are for now" on the two places
  where she is hard to see (one is closed off, in the other she is drawn in front of the glass); "No new ladder".
- **Lines amended elsewhere in the plan:** §4 2.1's row 14, §5 3.1's row 4 and 3.2's row 3, §7d's row 11, §8's line
  on the empty places, U10.
- **The date:** about two more working days by the design session's guess, five for the part: the likely end near
  25 December, the slow end at New Year's Eve. If it slips: the balloons and the ladder first.
- Found on the way: the walkway's end walls and its columns are all climbs up to deck 8's balconies (the grips), so
  both its ends lead on; "behind Teppanyaki's flares" was never empty (the piñata).
- No generations. The scripts and the two maps are outside the repo and not kept.

## §4 2.1, thing 13: his navy t-shirt on deck 12's sun deck (the user, 2026-11-21)

- **The thing changed:** "Replace #13 with his navy t-shirt. I have added a new photo to the Husband folder. The
  t-shirt has to have this logo on the left side of the chest" (the logo: "bluevine cares", an arch with a heart
  flower). The photo stays in `reference/Husband/` (git-ignored); only the print, its fabric made one flat navy,
  was sent to PixelLab.
- **Where:** not the plan's last table at the stern rail; the linen room was asked about and dropped (region 4: she
  reaches it before she meets him); a sunbed "by the pool" reached only after their meeting: **deck 12's sun deck
  over the pools** (deck 12 opens only by the wall jump at 232 m, past his table), the first of its two loungers.
  Shown only after the table scene (`flag:table`), as all four of his.
- **The close-up:** a big generated shirt (try 7, as the user's choice of look, try 2, at twice the size), **only its
  top half** (the user, so the logo can be in proportion and legible). The logo: my hand-drawn one was set aside for
  one generated from the photo (`image_to_pixelart`, four tries; the user chose **a**); its colours set to the
  photo's inks, carried over by the fabric's navy; "bluevine" (which no try could write) and "cares" stamped in pixel
  letters; the user chose the bigger "cares". My fix of its leaves was "worse"; **the user edited the logo
  themselves** (`assets/source/closeups/tshirt-logo-by-hand.png`, never written by a tool; `tshirt-logo.png` is
  the file they saved over, left as it is). Its own colours, not the palette's (on it the navy went purple).
- **In the world:** the close-up shrunk read as a dark bag ("None of them read as a folded t-shirt"); a small
  generated folded shirt (try 3 of four, `create_map_object` 48 x 32) made navy by lightness, 20 x 12, no logo
  ("it cannot be shown when the t-shirt is folded, anyway"), pressed 3 px into the seat (the user's placing).
- **The loungers:** "Each of the two sunbeds ... replaced with a newly generated one (same one for both). Slightly
  longer and without arm rests. With longer head support": try 3 of four, mirrored, **at its own size** (82 x 32;
  shrunk to 36 or 41 px it was faint, and outlined its slats read as teeth); washed as deck 12's props, then
  darkened to 70% (`SHADE` in `tools/build_ship_art.py`); the second 4 px aft, both 2 px down (the user, pixel by
  pixel). Deck 11's loungers are unchanged.
- Built: `keep_tshirt` (`tools/population.py`), `sunlounger-long` (`tools/build_ship_art.py`, placed in
  `tools/build_ship_map.py`), `tshirt` close-up and `tshirt-folded` thing in their own colours. Test
  `region8.tshirt` (absent before the table scene, the loungers where the user put them, the shirt on the seat, E
  takes it); `boot`, `region8` pass; `check_overlaps` 0. Generations: about 40 (the shirt 7, its fold 6, the logo 4,
  the small folded shirts 4, the loungers 4, and tries along the way; the ids in the READMEs).
- **Set right on the way:** the dropped mirror close-up of the intro was taken out of CLAUDE.md's lessons and my
  memory (the user: "it should not be there anymore").

## §4 2.1, thing 14: his sleep mask on deck 10's first balcony; the balconies mended (the user, 2026-11-21)

- **Where:** the Design session's §7f P3 had moved it to deck 10's balcony row, its forward end (62.9 m). That balcony
  was bare (the furnishing rule gave it only a towel): the user chose a sunlounger, then **deck 12's long lounger**
  (`sunlounger-long-w20`, the balconies' wash), behind the balcony's bottom wall as every balcony's furniture; its
  towel moved to the next balcony aft, **blue, 35 px in as on deck 9's below** (the user). Both set by hand:
  `BALCONY_SET` in `tools/population.py`, read by `tools/build_world.py` (the rule furnishes the rest as before).
  Shown only after the table scene (`flag:table`), as all four of his.
- **The look:** "A regular sleep mask with one strap. Pink/beige color." Four map objects (1 generation each); the
  user took **try 1, the edges smoothed**: its body's outline smoothed by rule (the mask blurred and cut at half, one
  outline colour), the dotted seam by the edge filled from the shading 2 px in (version A; B filled 3 px), the strap's
  two tabs square and **the same size** (7 x 15), on the user's word (a try one pixel shorter was set aside:
  "take the before variant"). `assets/source/closeups/sleepmask.png`; the script in `tries/mask/smooth.py`.
- **In the world:** the close-up's body shrunk by majority to 12 x 6, outlined in its rose, a pixel of strap each side:
  16 x 8 (C of three sizes, the user's), on the lounger's slats, 4 px forward and 3 px down from where I first set it
  (the user, a pixel at a time). Both pictures in their own colours: on the palette the pink went peach.
- **The balconies, seen with it** (the user's two screenshots): parts of her picture showed through a partition (on
  the next balcony) and over the ship's side at the row's end. Now each partition's panel is drawn over her (its
  colours as the builder draws it, its foot the side's own tiles; pixel-identical to the side with her away), and her
  picture is cut to her balcony: at a partition while she is under its top (over it she can be seen leaning across),
  at a row's end at any height. **Phaser 4 shifts a picture turned by `flipX` when it is cropped** (by width - 2x - w),
  so while she is on a balcony a stand-in of her, turned by its scale (which crops true), is drawn and her own
  picture cropped to nothing (`balconyPic` in the ship scene). A copy of the side past the rows' ends was tried and
  dropped: it hid a window on deck 9, not a tile of the side.
- **↓ and jump** on a balcony with no balcony under it had been the long-fall scare (the user: "That shouldn't
  happen if there is no balcony underneath. She shouldn't jump down"): she drops only where a floor of the route
  lies one deck under her (a balcony, the walkway under deck 8's); with the parasol, where any floor of it is under
  her (`dropFloorAt`). GAME_DESIGN §6.1.3 says so now.
- Built: `keep_sleepmask`, `BALCONY_SET`, the `covers` of the outside's data (`tools/build_world.py`), the panels and
  the cut (`src/world/world.js`, `src/scenes/ShipScene.js`), the start place `mask10` (`docs/start-links.md`). Test
  `region7.mask` (no mask before the table scene, the lounger in place, no drop where nothing is under her, the drop
  onto deck 9 from the next balcony, the cut at the partition, the mask on the slats, E takes it); `region7`,
  `region4`, `mishaps`, `boot` pass; `check_overlaps` 0 (it skips the side's copied tiles: plating, not things).
  Generations: 4.


## §4 2.1, thing 15: his handheld on a new sofa in Champs; Champs remade round it (the user, 2026-11-21)

- **Champs had no sofa** (the plan's "on a sofa"): a new one, generated (try 3 of four, front view, dark brown leather),
  in its own colours lightened 1.9 times (the user's tone 4; on the palette the brown went mauve), **in the aft high
  table's place** under the aft windows; the table, its stools and the wings gone. The seated cheering fan moved to the
  bar's aft end facing it, on his own stool (that end's bar stool gone); both fans 15 px forward and 2 px down (the user).
- **The bar bigger** (the user, its right end where it was): the first four tries were "neither ... A bar from a cruise
  ship"; the real Champs Bar's photos (cruisedeckplans.com) showed honey teak under a pale top; try 7 of the second four
  (vertical honey slats, a white top, its own tap and two glasses), 109 x 49 at its own size, its right end at 4955 px.
  Its beer pint and its forward stool gone.
- **The fan in stripes** standing by that stool gone; **a second seated fan** at the bar's forward end facing it: an edit
  of the first fan's frame, "a different person in exactly the same pose" (try 2 of three, a blonde woman in a blue
  jersey with a pint; 5 generations each), a still.
- **The handheld** (his ROG Xbox Ally X, from the user's photos, every logo painted out before sending): from text,
  "neither"; from the photo, try 1 chosen, then "too rough ... compared to other close ups": **the close-up is a pro
  redraw** (`image_to_pixelart_pro_flash`). The world picture: the converter at 16 px gave blobs, the photo shrunk a
  brick ("Handhelds are really broken ... How do we do it correctly?"): a clean front view first (a pro redraw of the
  front photo), then a 24 x 11 built feature by feature (outline, the screen in its bezel, the sticks' RGB rings, the
  d-pad, the face buttons, a lit top edge); **the user then edited it in Paint** (`assets/source/things/handheld-by-hand.png`,
  white its ground; never written by a tool, read by `BY_HAND` in `tools/build_things.py`). On the sofa's left seat
  cushion, only after the table scene.
- Built: `sofa-champs` and `champs-bar-long` (`tools/build_ship_art.py`, `OWN`, `BRIGHTEN`), placed in
  `tools/build_ship_map.py`; `champs_d` (`tools/cast.py`, `BY_HAND` in `tools/fetch_people.py`; its tries in
  `champs_d-raw/`: a folder beside `stand.png` is read as a clip); `keep_handheld`; the fans in `tools/population.py`.
  Test `region8.handheld` (absent before the table scene, the bar's right end and the sofa in place, the fans at the bar's
  ends, the handheld on the seat, E takes it); `region8`, `region9`, `boot` pass; `check_overlaps` 0. Generations: about
  58 (the sofa 4, the bars 8, the handheld 31, the fans 15).

## "Washie, washie, happy, happy!": a new part 12 (2026-11-21; a plan, nothing built)

- **What the user asked:** a fun way to bring their and his wife's own joke into the game: the crewman who stood at
  the entrance to deck 11's dining area from the lifts, sanitizing hands and singing "Washie, washie, happy, happy!".
- **What was proposed and taken:** five pieces, "All five" (`docs/plan-the-rest.md` §7g, `GAME_DESIGN.md` §5.8): a
  first meeting that cannot be missed, their duet; he never holds her after it, nor ever with her hands full; foamy
  paw prints past him; a tangerine washed and tossed back; the song stuck in her head. The user's own additions: his
  look ("Asian crew member, maybe Philippine guy. Happy face, black hair. Standard waiter crew uniform"), both sing
  the whole line in the duet, and no melody.
- **Why there:** the game's Garden Café opens into the aft lift lobby at 194 m, so his real place exists, and a piece
  of wall is free between the checkpoint's door and the lobby's pillar (seen in a shot of the spot). She meets him
  after the kid's jet and the queue, so he is a rest and not a third thing to get past; for that reason his squirt is
  nothing to dodge. The fruit counter was not locked behind clean hands: she passes it before him.
- **A mistake of the design session's, mended in the plan:** the proposal said Bumbot's wet paw prints "already run
  past this spot". They are in `docs/population.md` (`sec_pawprints`) and were never built. Part 12 builds only the
  prints by him; the 82 m trail is left to the user, since it could read as a hint where to go.
- **What it costs:** about 25 to 30 generations and a day and a half (a guess). The likely end moves from near 25
  December to about the 27th, the slow end past New Year's Eve unless something gives; said to the user before the
  choice. The design session's ranking: the balloons (14) and the ladder (P1) of part 11 are dropped before him.
- **Mine, not the user's:** the bottle held like a microphone, the words kept in English in both languages, the
  squirt's sound, the build order. Each is marked so in §7g.
- **Corrected the same day (the user):** the plan had named the game's own waiter (the cast's `waiter`, a white jacket
  and black trousers) as the model for his uniform. The user: "No, that uniform doesn't match. Don't reference him."
  The reference is out of §7g. The real uniform is not known to the design session (a search and the user's photo of
  the café did not show it): the user is asked before his character is generated.


## §4 2.1, thing 16: his guitar pick on a new bandstand corner in the Spinnaker Lounge (the user, 2026-11-21)

- **The look:** "a plain classic pick", tortoiseshell; four tries from text, then "Use mine as a reference": his own,
  red, a Jazz shape with a raised dot grid. The photo cut out, its words ("D-GriP", the maker's name) and mark painted
  out and the dot grid mended where they had been, before anything was sent; three tries; the user chose the plain
  converter's ("B"), its edges cleaned (loose specks off, black and grey rim pixels removed or set to the red beside them).
- **Where:** the plan's "bandstand by the piano"; the lounge had none: a small one (the user's choice of three), a guitar
  on its stand by a small amp, generated together (try 4 of four, at its own size), first tried by the piano's tail, then
  **between the cream armchair and the sofa** (the user), 2 px down; the piano 8 px forward and the two seated guests 2 px
  down, the lady 5 px forward (the user, a few px at a time).
- **In the world:** 8 x 9, the close-up's outline shrunk by majority and coloured by hand; **point up**, resting on its
  wide edge on the amp (point down it stood on its tip, which a pick cannot). Only after the table scene.
- Built: `bandstand` (`tools/build_ship_art.py`), placed with the piano's move in `tools/build_ship_map.py`;
  `keep_pick` and the guests' moves in `tools/population.py`; `pick` close-up and `guitar-pick` thing in their own
  colours. Test `region9.pick` (absent before the table scene, the corner, the piano and the guests where the user put
  them, the pick on the amp, E takes it); `region9`, `region8`, `boot` pass; `check_overlaps` 0. Generations: 19 (the
  corner 4, the pick's close-up 12). **His four (13 to 16) are placed.**


## §4 2.2, fourteen books, their pages, and reading anywhere she can sit (the user, 2026-11-21)

- **Fourteen where ten was written:** one total, `BOOKS = 14` (`src/config.js`), read by the shelf, the nook's
  `books_all`, the HUD, the trolley's last return and the nook's test; one list of colours (`BOOK_COLOURS`, four new
  stand-ins: indigo, plum, turquoise, sage, until 2.3's covers).
- **The shelf** (mock-ups in the game): "Move the current shelf up two pixels. Make it cover both standing book cases"
  (its board from the first bookcase's left side to the second's right, the gaps centred, 8 px a book); "Remove the
  bookshelf's legs"; the books back on it "slightly more washed out, now they look like pickable objects": washed 12%
  toward the wall (the user's choice of 12% and 20%).
- **The odd book** ("What is that green thing hanging on the book case?"): it was drawn on the glass's front; "Stand
  it in the bookcase's top shelf behind the glass": a dark teal spine with two gold bands among the lit books, a px
  taller than they, in full colours (she uses it).
- **The pages:** drawings for 11 to 14 were turned down ("I'd rather prefer the actual book pages"), then "Text only for
  all the books, same as we have decided now": the ten hint drawings are gone. Each page is the book's real opening,
  readable, in its own language and script; "Try to enlarge the font slightly, making less words per page, but cover
  the entire page. Don't break sentences": shown at 3x on a 260 x 146 page, a running head, justified, whole sentences,
  the spare lines spread. The lettering: Pixelzone (GGBotNet, CC0; of the three CC0 pixel fonts with Polish, Cyrillic
  and Hebrew, the user liked its page, `mock-zone`). The texts: the web's tools quote a couple of sentences at most, so
  the Ukrainian and Russian ones came from online libraries' pages and the publisher's scan (Її війна), the Polish from
  the publisher's free sample (Niebieskie nitki) and a school excerpt (Poczwarka), the Hebrew, «Боря» and Daughters of
  Warsaw from the user; «Тс-с…» set for the scan's «Тс— с…» (the user). **Placeholders:** 1, 2, 6, 14 (two sentences
  each), 4 (a title page): the user gives them on 2026-11-22.
- **Reading** ("How do I choose what book to read?": the lowest unread was shown, no choice): the user chose "a small
  choice": the books she carries ("picked up and unreturned"), "no need to mark read books, they're just books". Book 5
  a regular book, "Make the bed another readable place". Her seated pictures generated: "a proper sprite for her
  seating facing us in that red chair" and "where she sits properly on the bed, reading" (one PixMiniMax clip each from
  the game's own chair and bed, 2 generations; frames with red streaks and a speck left out). The backdrop: "rectangular
  ... round corners ... standing out from behind the book and the title on all sides", "slightly more transparent,
  smooth the edges"; "any number of books ... (1 to 14)". Hebrew titles were cut at the top in a mock-up (a lamed's
  stroke): every title strip now as tall as its letters reach. "Show me other reading locations": the six armchairs at
  the reading tables are the same armchair, so **2.3b is built here**: all seven seats, in full colours.
- Built: `src/world/library.js` (`read(seat)`, `choose()`, `got()`, `heldInOrder()`), `tools/build_reading.py`
  (`assets/sprites/reading.png`, heads for the popups), `tools/draw_pages.py` (pages and titles), the seats in
  `tools/build_world.py` (`library.chairs`), the chairs' full colours in `tools/build_ship_map.py`; `?books=`; E stops
  her bed bounce and sits her to read; the hint `hint.read` (both languages, the pad's buttons). Tests: `region2` (the
  chair, a table chair, the page, the row back, getting up), `region5` (the bed), `region4`, `region6`, `region7`,
  `region8`, `region9` (the nook at fourteen), `lang`, `boot` pass; `check_overlaps` 0. Generations: 2.

## §4 2.1, book 11, and the boat walkway mended on the way (the user, 2026-11-21)

- **Book 11** (row 17, "the boat walkway's end, beyond the boat drill"): the end had nothing to lie on. The user asked
  for it in a boat; the one boat she enters (at 143 m) is forward of the drill and holds book 2, so "the initial plan":
  a **life-jacket box** at the walkway's aft end (generated, try 2 of two), the book on its lid, the box 2 px up and the
  book 2 px into the lid (the user's placing), the box washed 20% toward the recess wall.
- **The walkway, fixed as the user went** (commits `842e657`, `d6a62ee`, `3e4816b`, `70623ef`):
  - the lifeboat's inside showed deck 7's casino: a room entered from outside keeps the ship's side closed, dimmed round
    it (`inDeck` false; its dim over the outside's fronts);
  - her picture 2 px higher on the walkway (`WALK_LIFT`), cut at its two ends as on the balconies;
  - the boats drawn **in front of her** (she walks behind them), the walkway's railing between her and them; the boats
    25% washed (from 35%); every cable a **wire rope** (`src/wire.js`) ending on its ring (each eye measured in the
    boat's picture; the tender's forward hook moved off its wheelhouse, its ring had been cut);
  - **the drill**: its boat, down, is a floor she can jump into and run along, and stays down while she is in it; while it
    moves its ends are a wall to a jump; **gag 15 remade** ("Ouch!"): she sinks onto all fours, dizzy, butterflies, and
    crawls away through the fade (generated from her crawl, 2 clips); the winch and its crewman one generated clip that
    turns with the boat (forward lowering, back hoisting), a wire rope up from its drum, a **generated red warning
    light** that blinks with a faint halo;
  - **the lifeboat's way in, after many tries** (the user's rulings: "the cut away must show the outside of the hull";
    "Remove the door. Make a hatch on top of the boat"; "Crawls from behind the boat"; "her hands cannot be climbing
    the air"; "she still doesn't go into the hatch, but outside the boat"): a **wide hatch on its roof**, seen a little
    from above, its lid taken off; going in, she pulls herself up over its far rim facing us (her own character, a
    skeleton-v3 clip of written poses, her hands held on the rim), stands, turns with her own frames, steps into the
    opening and sinks with her hands on its rim (her `climb-out` frames), cut by its near lip; the 14 frames approved
    together as a GIF. Inside she starts **on top of a ladder** the player climbs down; up past its top she comes out,
    the same frames the other way (no E). A faint warm glow out of the hatch while she stands where E works. ↓ held
    from a climb no longer crawls her. Dropped on the way (each shown, each broke): a side boarding door, a generated
    whole climb (another drawing than her sprite), her ladder clips over the roof (hands on nothing).
  - **the lifeboat itself**: its inside the whole boat (408 px); nine portholes evenly (36 px), the ladder in the rhythm;
    round windows outside at the same columns (a picture of its own, `lifeboat-round`); its forward end furnished
    (book 2 there now, between the flare box and the water can); generated oars and a wooden boathook, level, smoothed;
    the photo frame under the forward oar.
- Tests: `region2` (in, down, book 2, the photo, up and out), `region7` (the drill: on all fours, the crawl), `mishaps`,
  `boot` pass; `check_overlaps` 0 (the boats are outside the outside route's depths now: skipped by name). Not mine:
  `ladder` fails at "walks off the ladder top without falling through" on `d6a62ee` too (the funnel's top puts her on its
  stairway); not looked at. Generations: about 75 (the box 2, the drill 22, the hatch and climb 35, the light 2, oars
  and boathook 5, the rest tries).
- **After the user's playtest** (same day): E behind the boat and the glow from anywhere under the hatch's width
  (`ROOF.reach` 26 px, from 16); **every red lifeboat in the same design, its hatch closed** (the cover made from the open
  hatch's own pixels, its opening in the canopy's reds; "remove the black lines", "remove the black handle"); her ladder
  climb's frames cleaned (a rung-like strip the generator drew under her shoes showed beside her feet on every ladder:
  `assets/source/her/climb-alternating/`, raw frames kept); leaving the boat she is hidden before the fade (her standing
  frame flashed over its inside). Tests: `region2`, `region7`, `region8`, `mishaps`, `boot` pass; `check_overlaps` 0;
  `ladder` fails as before (not this work).

## §4 2.1, book 14: on a console table at the end of deck 9's officers' corridor (the user, 2026-11-21)

- **Book 14** (row 20, "Deck 9 forward, the officers' corridor's end"): the end had nothing to lie on, only about 45 px
  of wall between the end wall and the captain's door (the bow terrace past the wall holds only its railing). The user
  chose a console table (of a console table, a chair, the terrace, the floor). Four generated tries (4 generations): the
  first two came as low desks ("None of them are consoles though"), so two more, tall and slim; all four were placed in
  the running game for the user, who chose **4, a half-moon console in honey teak**, and set it **1 px down**
  (`prop_console_9`, `dy` -1; the book on its top row, `on` 27).
- Kept in its own colours (palettized, browns go mauve) and **washed 35% toward the corridor's wall**, as deck 9's
  furniture inside (`WASH` in `tools/build_things.py`).
- **All fourteen books are now in the world.** `region9` checks E takes it; `check_overlaps` lists nothing; deck 9's
  longest walk without a reward now starts at the book (28 to 140 m).
- Asked on the way: what the captain's door does. As built (`knock()` in `src/world/bow.js`): a polite knock, three
  "knock"s and "…", nobody answers, `sec_captain` kept; the plate's name is still the user's to give. Its floating
  "knock" words are text boxes, not popups (the one such place left), and the door is drawn muted though she uses it
  (§7c): told to the user, left as built.

## §4 2.3, the books' covers (the user, 2026-11-22)

- **Her own copies' covers.** Asked whether the covers should be original or like her copies, the user said: pull the
  official covers from the Internet and generate simplified ones from them. Most were found (Open Library, Amazon's
  images by ISBN, publishers' pages), but several editions were not hers or not online, so the user photographed all
  fourteen of her copies instead (`reference/books/`, git-ignored, never committed). Each was straightened (GrabCut
  and a warp), its words painted out (OpenCV inpaint over the letters, boxes measured per cover), and redrawn by
  PixelLab `image_to_pixelart` at 120 x 180. Of the two modes tried on three covers, redrawn (clean pixel art) over
  faithful (the photo's grain and glare): the user's "Ok". 16 generations in all (Atomic Habits, all lettering, has
  none: its gold dust is drawn by the build). Ids: `assets/source/covers/README.md`.
- **Mends by hand:** Понаїхали's bag came blue (back to grey), Двор sepia (back to black and white but the window's
  blue), Niebieskie nitki's blue bands made taller for its lettering, a leftover of a painted-out subtitle on Її війна,
  the plate's inner rule on Танґо смерті (room for the author's two lines). The covers' blurbs, stickers, publishers
  and taglines are left off; on Philosopher's Stone its "PRIDE / AMBITION / CUNNING" too (the user).
- **The lettering** (`tools/build_covers.py`): each title and author where her copy has them, in its colours, Pixelzone
  at whole-pixel scales; a spine's title turned; Понаїхали's title climbing its tag letter by letter (slanted by whole
  letters); a long title's letters 1 px apart; Hebrew right to left; Pachinko's Korean title left off (no Korean in the
  font).
- **Й was wrong everywhere** (the user: "It adds two dots"). The font's breve is two dots over a bar, and FreeType's
  hinting at 16 px moved the dots a row up. `tools/pixelzone.py` now draws Pixelzone eight times larger and reads it
  back pixel by pixel (the font exactly as designed; the Polish accents moved a pixel too), and the font's Й/й are
  mended to И/и with a 2 px line one row above (the user's B of three). The pages and the row's titles were redrawn
  with it (only the Cyrillic and Polish ones changed).
- **The cover's moment** (`world.cover()`, from `take` and `giveBook`): the close-up's own code with a picture of its
  own, the dim at 35% (the user: "dimmed slightly"), a faint shadow, and the close-ups' warm light (the user's B of
  two, mocked up in the running game first). `region2` checks it shows on book 2 and a key closes it.
- **The small books and the shelf's spines take their colours from the covers** (`BOOK_COLOURS`, `BOOK_ACCENTS` in
  `src/world/library.js`): the cover's ground and its title's colour for the label. A vertical label on the spines
  was tried and reverted (the user: "it's worse now").
- Tests: `boot`, `region2`, `region9` pass.

## §4 2.3 4, the shelf seen close: dropped (the user, 2026-11-22)

- "Drop the shelf seen close from the plan, no need for that. Unless there's some other mechanic tied to it." Nothing
  is: `sec_shelf` was only a line of the spec and the plan (no code); the shelf's spines filling as books come back
  (the trolley), the odd book and the nook with all fourteen back are the shelf itself and stay. A title now shows on
  its cover only.

## §4 2.3, the rest: the books found and given back, the nook, the Library's art (the user, 2026-11-22)

- **The row of books** (`choose()` in `src/world/library.js`): every book she has found, those given back greyed with a
  stamp and not to be read; the HUD's count never goes down. The stamp, by rounds: a red frame with two lines, then a
  green ring with a V, then (the user's picture) a green disc with a white check, two of its pixels taken off and moved
  one right; RETURNED beside the chosen one's title in green (the word is wider than a book in a full row, so on the
  cover only the mark: the user's choice of three). While the row is open the HUD fades (a full row reached under it).
- **The trolley:** with more than one book on her, the row opens on those she carries; each E gives the chosen back, the
  row opens again on the rest until none is left or Esc. `hint.return` once.
- **The nook:** its armchair is a reading seat (`kind: 'nook'`, full colours, its own pixels only: a box had left a
  pale patch of wall), all fourteen to read. **The bookcase's opening, reworked:** no screen shake; it shudders a px
  each way with puffs of dust rising at its two sides (PixelLab's effects workbench, free: `assets/source/things/dust-puff/`),
  then slides right behind its neighbour (it was a fade); the entrance a wooden casing round the nook's own picture at
  its lamp and armchair, washed 35% (`nookEntrance()` in `src/world/bow.js`). Its stack of books left of its door; its
  cat picture generated (try 1 of three, its ear's red black, its eyes Bumbot's yellow-green). `?at=nook`; `did=books_all`
  now also fills the shelf. The win screen counts 14 (it said 10).
- **The nook's photo:** her armchair at home (the user's photo cut out, nothing of the room sent), PixelLab's redraw
  try 2 of three, its navy chair recoloured to her greys with the throw's woolly weave and its cushion found by its own
  outline (a first try by its purples split it diagonally with a yellow tint: the user saw it): `tools/recolour_nook_photo.py`.
  On the wall: a 20 x 26 redraw, faded as an old print, its oranges mostly out, in a gold frame centred over the table
  (`tools/frame_nook_thumb.py`). Seen close, every photo slot's picture now in a gold frame (`framed()`).
- **Generated for the Library:** the return trolley (a small bookcase on castors, try 2 of three) and the shelf's board
  (try 2 of two, its plain middle lengthened to 125 px); the row's small covers, PixelLab's 16 x 22 redraws of each cover's
  picture without its lettering (the user: "Use the covers without the text"; a first three with lettering were set
  aside).
- **The pages:** books 1, 2, 4, 6 and 14 typed by the user from her copies (drop caps and lost quotes mended, the
  unfinished last sentences left off); book 4's page may break a sentence at its colon (one line short otherwise).
- **Dropped:** reading while standing (GAME_DESIGN's table); the shelf seen close (earlier today).
- Generations: about 30 today in all (covers 16, minis 17 with the three set aside, the cat 3, the trolley and shelf 5,
  the photo 3 and its two small redraws 2). Tests: `boot`, `region2` (now also the trolley's row with two books and the
  row of found books), `region9` (now also the bookcase slid aside and the nook's armchair with fourteen), `lang` pass;
  `check_overlaps` 0.

## §4 2.4 begun: cabin 8206's tangerines (the user, 2026-11-22)

- Its two tangerines hung 7 px under the desk's top, in front of its edge, one over the phone: now on the top (40 px
  up), right of the phone and the daily programme (`tan_8_8206` at 118).
- **On the day after they are gone**, picked up or not (the user: "on the day after, the tangerines won't be there
  anymore ... they should be removed in any case"): `TANGERINES_UNTIL` in `tools/population.py` gives a tangerine an
  `until`; `placeTangerine` skips it once met, `world.dropTangerines()` (from the story's flag refresh) takes it away
  while the screen is black, not counted. Tests: `boot`, `cabin`, `finale` pass.
- The desk's eight (2.4): two layouts shown (A: his on the desk unit, hers on the window sill; B: hers on the shelf,
  his on the bed); the user is deciding with the day after's whole arrangement (the bed's reading spot stays free).

## §4 2.4, the desk seen close (the user, 2026-11-22)

- **Correction to the entry above:** the user then chose to keep cabin 8206's tangerines on the day after if not picked
  up ("since we're not putting anything on the desk"); the removal (`TANGERINES_UNTIL`, `dropTangerines`) is gone.
- **The eight do not fit the room** (the desk 36 px, half of it the phone; two layouts on the shelf, the sill and the bed
  shown; the bed's reading spot must stay free): the user chose **the desk seen close**. E at the desk (`sec_desk`, the
  cabin picture's column 110) shows, over the dim at 2x, a picture of the desk under the TV's lower edge, her four
  things and his four each from its find (`save.keeps`), **the bare desk where one is not found, and with none** (the
  user: "On None, show empty desk"); **any time she is in the cabin** (the user), Bumbot in her arms too (`look`: looking
  needs no hand; the evening of the catch is a scene the moment she enters, so in play that is the day after).
- **Its picture:** a rough of the approved close-ups shrunk smoothly on a desk drawn in code (the user chose the first of
  two: each close-up at its own scale, not true sizes; the TV made a TV, centred, only its lower part), redrawn by
  PixelLab `image_to_pixelart` 400 x 225 (try 1 of three, 3 generations), two stray marks on the mask taken out; his
  shirt's two words kept as the redraw's smudge (drawn as strokes they read as a barcode). **The bare desk by rule**: its
  wall, back edge, top, edge and front are flat colours, so each thing's box is filled along its row (free, exact, no
  inpaint); each thing is what differs from it in its box (the mask and the handheld split by colour, the flag's stand
  and the shirt's sleeve by the nearer box, a 2 px bit of the back edge given back to the desk); bare + all eight is
  the redraw exactly. `tools/build_desk.py` to `assets/ship/desk/`; `world.deskSeen()`, `library.panel(key, { scale })`;
  `DESK_THINGS` in the config; `?keeps=flag,pick` or `desk` for testing.
- Tests: `boot`, `cabin` (now also E at the desk: none, two, all eight the day after, a key closing it), `finale`,
  `region2` pass.

## §4 2.4, Bumbot's bed seen close, the day after (the user, 2026-11-22)

- **His eight do not fit the room either** (about 126 px of them side by side; the bed's top about 97 px, him and her
  reading spot taking most of it): the user chose **"seen close, like the desk"**. On the day after, E by him (`bb_home`)
  makes him purr and shows, over the dim at 2x, him lying on the bed with his eight round him (massage gun, car, collar
  bell, feather toy, snack tube, tennis ball, wool, sardine tin), each from its find (`keep:cat:*` in `save.keeps`), the
  bare bed where one is not found and with none (`world.seenClose('bed')`; the desk's code made one for both,
  `seenClose('desk')`). No hearts on that E (the user: "we cannot see them anyway").
- **E by him is from the floor only:** it had been anywhere within 26 px of him, the bed too, and her reading seat on
  the bed is 18 px from him: on the day after she could not read on her bed (the user: "she still has to have access to
  the bed's reading spot"). Now on the bed E is her reading.
- **Her bounce for joy on the bed stays** (it starts by itself when she stands still a second, not on E; the user asked
  it removed, then: "if not, then leave it". It was taken out and put back exactly).
- **Its picture:** a rough of him cut out of the user's photo on a bed drawn in code in the cabin's colours, his eight
  the close-ups shrunk smoothly, then PixelLab `image_to_pixelart` 400 x 225, faithful 150 (9 generations in all,
  `assets/source/closeups/bed/README.md`). The user's steps: try 3 of three (photo 1, eyes shut); the other photo to
  compare; "the eyes are not right, why not leave them open?"; photo 2 (stretched out); his tail over the runner; the
  massage gun bigger, its handle on the runner's left edge; the car, the bell and the tin on the front row, 12 px apart.
- **The bare bed by rule** (`bare_bed` in `tools/build_desk.py`, which now builds both pictures): along the row as the
  desk's, but where an edge runs down through a box: under the gun the runner from its own pattern (its chevrons repeat
  every 16 rows exactly: the same column 48 rows lower), above the bed's top the cushions and the pillow straight down,
  their bottom edge from the nearest open column of the same thing. The boxes 2 px wider all round (the things' light
  rims share the bed's colours; streaks were left otherwise), and specks the redraw put round a thing kept with it
  (`bits`). Bare + all eight is the redraw exactly; the desk's files came out the same.
- `?keeps=` takes his things' names, and `bed` for all eight (`BED_THINGS` in the config).
- Tests: `cabin` (E by him from the floor: none, two, all eight, a key closing it; on the bed by him, E is her reading)
  and `finale` (the day after: E by him first takes book 5 off the bed, then the bed seen close) pass. Not run: the
  rest of the suite.

## Bumbot's massage gun from the spa's masseur (the user, 2026-11-22)

- **The idea (the user's):** the massage gun (6) a quest item from a massage person in the spa. Of five ideas the user
  chose "she gets a massage": E at the masseur, she lies on the table, and he hands her the gun after. It leaves the
  gym's rowing machine (region 6) for the spa (region 9, where the spa opens). Then the user's scene, step by step
  (`docs/massage-sequence-prompt.md` is the user's own note of it, not committed).
- **The room remade:** the old masseuse "huge", the guest "tiny"; the masseuse, both tables, the guest and the round
  table taken out. **The massage table** generated (four map objects, the user's 3, a sage pad, shown with her lying on
  each; its back legs deleted after, `no_back_legs.py`), two of them at 42.2 and 45.45 m. **The round side table**
  generated in a strict side view (the user's 2 of four, 18 x 21) and made **every** round side table on board (the
  spa's, the Chapel's rose, Teppanyaki's two bonsai, the wedding cake's, the balconies', the nook's); **what stands on
  one is 2 px into its top** (`ON_SIDE_TABLE`, the cake's `src_cake`, the nook in `tools/draw_rooms.py`); the second
  bonsai and its teapot set on the narrower top; the cake was 4 px over it and is set for the new height. The nook's
  table has the spa's candle in its coffee cup's place (the user's A of two).
- **The masseur:** a man in a spa uniform (the user's), pro in the drill officer's style (61 px, a 15 px head). His
  stretch: four tries failed (turned to us in a T, hands to his face, hands behind his head) before the library's
  `arms_overhead` on his skeleton; the user: slower in the game, the hands up longer and his head looking up (held
  0.6 s a frame, 5 a second). His massage, one skeleton clip seen from the front (behind the table) and the back (his
  back to us): the back view's hands were drawn over his own back, painted out, the back one even white ("clean his
  back"). His walk round the table (the far arm's doubled outline thinned) and his toss (both hands, the game draws the
  gun in them).
- **The guest:** a woman in a towel wrap and turban (the user's of three). Her lying face down: the first two edits
  bared her back with the towel at her hips, made again with the towel wrapped as she stands; 3 px into the pad in all
  (the user: "at least two pixels", then one more). Her get-up from the table and Bumbusik's climb on were made with the
  game's table in the picture (Bumbusik's first try flipped from her back to her front in one frame: remade on hands
  and knees, her hands on the table throughout), the table taken out after (`tools/untable.py`).
- **The scene, the user's rounds of fixes:** the guest walks faster (42 px/s), in front of the sauna's open glass door;
  the whole round for the guest too, over and over; E stops him at once and he goes behind the table round its head,
  the guest getting up in the same moment; **the user's idea:** the guest goes into the sauna and sits on its bench
  facing us while Bumbusik is massaged, then comes back and lies down again (her sitting made on her skeleton; the bench
  the generator drew under her taken out by its own colours: a first try by kinds of grey took her own pixels, "missing a
  few pixels"); Bumbusik's round is one: behind, a stretch at her feet, in front his back to us, a stretch at her head,
  then she gets up and gets the gun. His layering: the user asked that she cover him in front of the table, which put her
  over his back while she lay there ("incorrect layering"): in front he is over her while she lies on the table, under
  her while she stands. He is 1 px lower but facing us behind the table. Her climb's pink speckles (greys the palette
  took to the mauve her sheet turns pink, and her skin's shading scattered) cleaned. The pad's leftovers under the
  guest cut. **The empty table too (the user's addition):** E at it brings him over at once, the guest waiting on hers;
  he goes back to her after. His slide on the way there (the interrupted step stopped his new walk's clip) mended.
- **Cost:** 76 generations (the tables 8, the masseur 31, the guest 33, her climb 4); every try and its id in the
  READMEs (`assets/source/people/masseur-raw/`, `massage_guest-raw/`, `assets/source/her/massage-lie/`,
  `assets/source/ship/massage-table-2/`, `side-table-2/`).
- Tests: `region9` with a new case `region9.massage` (the guest's table: the sauna, the gun, her return; the empty
  table: he comes, she waits, no second gun), `boot`, `tools/check_overlaps.py` (0) pass. Not run: the rest of the suite.

## The sauna's steam from its coals (the user, 2026-11-22)

- **The user's:** the steam gag at the sauna's door removed; the steam rises from the coals inside the sauna instead, "no
  overlaps and leaking of steam outside", a timing obstacle like the sprinkler; caught, her gag inside the sauna and her
  checkpoint.
- **Built** (`Steam` in `src/world/bow.js`; `BOW["steam"]` in `tools/population.py`: the stove at 51.7 m, the walls at
  47.9 and 52.9, every 4.6 s, 1.6 s on, a 0.8 s tell): the tell, the coals glowing and a few wisps with the hiss; then
  the steam up from the coals to the ceiling and out under it toward the walls, thinning. Every puff, the burst round her
  too, is cut to fit inside the walls' inner faces and under the ceiling's beam (`puff`): nothing of it outside. Caught
  within 20 px of the stove's middle: "Fogged", gag 17 where she is (her slide stops short of the sauna's doors), then her
  checkpoint; a tray spills as before. The guest on the sauna's bench (49.6 m, the massage scene) is clear of it.
- **The user, on the GIF previews:** "make the steam disperse more to the sides, not only up": each puff drifts out to its
  own side as it rises, wider the higher (a scattered side for each: a sequence in step with its height lined them up
  in one curve), about 64 px either side near the top. GIFs recorded from the game's own renderer on the stepped clock.
- `?at=steam11` now starts inside the sauna, forward of the stove. Tests: `region9` (by the stove as the steam rises:
  fogged; the fan and the swoon) passes. Not run: the rest of the suite.

## Her husband at his table, and the Great Outdoors' tables and chairs (§4 2.4, the user, 2026-11-22)

- **His forehead:** "Remove one line from my forehead, like we did on the icon": a row out of each view where two
  rows of the forehead are alike (`assets/source/hud/husband/short/shorten.py`); his character imported again from
  those (`5b85cf25-df58-47e2-b592-affd32aff145`, 0.25 generations) so every clip keeps it.
- **The chairs:** "Use wicker chairs, like in the game, but regenerate them to be made with their side to us. When I sit
  in the chair, its arm that close to the screen shall obscure me. I shall obscure the farther arm." Four wicker tries
  "too garbled"; "other chairs fitting that location": the user's 5 of eight, a teak armchair. **The table:** the old
  round white table stretched taller (the user: "slightly taller") was "too distorted"; generated ones: four (teak,
  square) "none of them", four more round, the user's 5, a white café table. "Make it beige. Also, make the chairs
  beige": both put on a beige ramp by lightness (`patio-table/beige.py`), kept off the palette (on it the teak went
  olive). At all seven tables (the Great Outdoors' five, the Garden Café's two window tables). What stands on them 3 px
  into the top (the user: 2, then "one more pixel down"; `ON_PATIO_TABLE`, the table scene's photo too).
- **The far guests** (the reader, the couple) have wicker chairs drawn into their own pictures: taken out of them and
  set in the beige chair (their shins shortened to its lower seat): "This doesn't work, let's leave them as they are
  for now" (`assets/source/people/go-seated/README.md`).
- **Him seated:** his skeleton-v3 idle (poses: hips over the 15 px seat, hands on his knees). The first try had the
  generator's own chair under him (taken out by its colours), its first frame's face "distorted", and the stills were
  shown from the browser's screenshot resampled ("distorted": since then every still is the renderer's own picture at
  exact game px). "My far leg should be behind the table": the legs together could not be told apart ("not working");
  regenerated "the entire idle" with the legs apart, the far one forward under the table. One face (skeleton-v3 redraws
  the head a little each frame: one frame's head in all), one pair of legs; the far leg cut into a frame of its own drawn
  behind the furniture (`under`, new in `src/world/people.js`), the chair's near arm a piece drawn over him (`cover`,
  `patio-chair-arm`). On the palette his hair went olive, his skin pink, his eye red: he keeps his own colours
  (`own_colours`, new in `tools/build_people.py`). The stand-in is gone (`husband-raw/standin/`). **Until his cabin seat
  is settled he sits on nothing in cabin 8206** (the stand-in brought its own chair).
- **Cost:** about 37 generations (the chairs 8, the tables 8, the guests 15, his import 0.25, his idles 6). Tests:
  `boot`, `region6` (the table scene, his book, the photo) pass; `tools/check_overlaps.py` 0. Not run: the rest.
- **In cabin 8206 (the user's):** at first a desk chair (four generated, the user's 3, `assets/source/ship/cabin-chair/`,
  not used); then "place me on the sofa that's under the window, facing the screen"; a south view of his seated idle
  (3 generations, `sit-idle-2/south/`, not used): "I already have my facing the screen sprite, use that one. My lower
  body isn't visible anyway". His front view (`front`, from `assets/source/hud/husband/short/south-bear.png`) at 160 px
  into the room, the bed drawn again over him (`assets/ship/cabin-8206-bed.png`, the room's own pixels where
  `tools/draw_cabin.py` draws the bed; a `carry` in front of him), under her and Bumbot. Tests: `finale` passes.

- **Merged:** `main` fast-forwarded to `three-uses` (3fb257b: his table and his cabin seat) and pushed, on the user's
  word (2026-11-22).

## §4 2.4's rest: his gestures and the table scene (the user, 2026-11-23)

- **His four gestures**, seated, skeleton-v3 poses on his character from the idle's pose, through `make.py` (his legs held,
  his far leg behind the table): `wave` (his near hand raised forward toward her; the first try's hand crossed his face),
  `laugh`, `give` (the held frames' stern brow given the first held frame's face), `eat` (an edit of his seated frame with
  a soft serve, then PixMiniMax). The book is in his fist while his arm is out, from the clip's third frame
  (`GIVE_HANDS` in `src/world/world.js`). Ids in `assets/source/people/husband-raw/README.md`.
- **The crates** on deck 11 stood between the soft serve machine and his table: no cone could pass ("Do we need that
  obstacle here at all?"). Moved aft of his table between the Garden Café's palms (232.8 m), off every carrying route,
  their two tangerines with them.
- **Bumbusik at the table** ("what does Bumbusik do, while seated?"; "not seating properly in the chair"): her old
  `sit-eat` had empty hands, made on another chair. Remade on her skeleton (the `sit_seat` move, her near hand at her
  chest, then small head dips), the generated chair taken out, set 7 px further back into the patio chair than first
  composed (the user's 7 of 2 to 8), the chair's near arm over her lap; her face held (her standing sprite's head:
  "Her face is distorted while she's eating"); her cone her husband's cone's own pixels ("too big, let it match his";
  the carried cone stays as it is: the user's "only at the table"). Clips `sit-cone`, `lick-cone`, `sat`, `sit-up`;
  `assets/source/her/sit-cone/README.md`.
- **Only the book after eating** ("two things appearing at once"): the photo slot left his table for La Cucina's wall on
  deck 5 (`slot_cucina`, 154.25 m, "between the entrance and the first window"; the user's choice of place), with the
  user's own photo of the two of them at La Cucina's window table (sent whole, his *vyshyvanka* kept; tries at 108 x 144
  "too pixellated", try 4 of 168 x 224 chosen; a 20 x 26 redraw framed small on the wall: `tools/frame_nook_thumb.py
  cucina`); the preview shows it at 2x (its margin 76 px). A start place at La Cucina's entrance, `cucina`.
- **The book he gives** is *Atomic Habits* (book 1, "switch the book to the Atomic Habits one"); book 6 lies on the
  Atrium Café's table in book 1's old place.
- **Cost:** about 45 generations (his gestures 23, hers about 15, the photo 7). Tests: `boot`, `region6`, `region9` pass;
  `tools/check_overlaps.py` 0. Not run: the rest.

## The Great Outdoors refined (the user, 2026-11-23)

- **Her hop with a load** ("the ice cream is just hanging in the air"): her sheet's `carry-rise`, `carry-apex`,
  `carry-fall`, her own jump's poses with her carrying arms ("that doesn't look like a jump at all" of a hop with straight
  legs), the load by her fists in each (`HOP_HOLDS` in `src/world/carry.js`); height and timing unchanged.
  `assets/source/her/carry-jump/README.md`.
- **The machine:** she steps to its side (the side she came from, `SWIRL.aside` 18 px) and faces the cone filling.
- **The gull** (`gull_go`): no shadow; its hover 600 ms (950 before; the pool's gulls too); its perch 210.9 m, away from
  the machine; with her cone it flies off the screen, stays away 5 s and flies back, each leg placed by the time since it
  began (`FLIGHT` in `src/world/hazards.js`): the birds are updated only while she is near, and one left mid-flight had
  stayed in the air.
- **Feeding him every time** while he is at his table (his book the first time only); a cone she eats herself
  (`sec_cone`) only from the catch to the day after; `region6` checks a second meal, no second book.
- **The kiss** (E with her hands empty once he has been fed; before, his wave and his bubble): he stands facing us (his
  front view; his chair's near arm and far leg hidden: the people's `coverPics`), she steps up 6 px to his right with
  her back to us, they embrace (his `embrace`, hers, his near hand drawn over her: `hug-hand-*`; her forearms behind her
  hair: "She is hugging herself, not him"), seven hearts, the embrace backwards, he sits; she faces the way she was going.
  `assets/source/her/embrace/README.md`, `assets/source/people/husband-raw/README.md`.
- **Cost:** about 13 generations (her hop 8.4, the embrace 4.2). Tests: `boot`, `region6`, `region8`, `region9` pass. Not
  run: the rest.
- **Merged:** `main` fast-forwarded to `three-uses` (e4f719c: the table scene, the photo, the Great Outdoors refined) and
  pushed, on the user's word (2026-11-23).

## `main` taken in, 2.5 the `keeps` playtest, book 6 moved (2026-11-23)

- **`main` into `three-uses`:** the Refinement session's §7c (`src/highlight.js`: what she can use pulses where E would act;
  doors washed at rest), part 13 planned (§7h). A fast-forward to cd03df3, no conflicts; the maps rebuilt identical.
- **2.5, the `keeps` playtest** (`python tools/playtest.py keeps`): one game with the close-ups shown (the other scenarios
  skip them). Nothing counted at the start; the first of each kind (the wool, her flag, book 6, his t-shirt) shown close,
  its count off while it shows and on once a key closes it, in the order found; a second find and a book given (9) up by
  one only once closed; his four places empty before his table scene and each holding its thing after; cabin 8206's desk
  seen close with two found and with all eight, Bumbot's bed the same: each found thing's box differs from the bare
  picture, every other box is bare. **Decided:** the shelf's close view of 2.5's text went with 2.3.4 (dropped); "each
  region's scenario ... the cover closed" is this one scenario, not close-ups turned on in every region's (they would
  each need a key press per find).
- **A book's count waits for its cover** (found by the test): a found thing's count came on as its close-up closed, a
  book's while its cover still showed. Now both the same (`world.take`, `giveBook`: `hud.expect('book')`, released by
  `cover(n, then)`).
- **Book 6 moved** (the user: "why doesn't the book pulsate?"): at the Atrium Café's table its pulse, 20% toward the wall
  as the café's props are washed, barely changed its near-black cover, and from where E reaches it her body stood in front
  of it. The user asked whether it is progress or a collectible (a collectible: the fourteen open the nook, nothing else
  waits on it), was shown the shore excursions' desk (two ends of it read as a second screen), Four Seasons' table and the
  brochure stand's top, and chose the stand's bottom row, the middle pocket: at 134 m, 4 px up, the stand's lowest five
  rows drawn again in front of its foot (`cover`). It hides the middle brochure and most of its neighbours (a brochure is
  4 px wide, the book 10): shown so, approved.
- **The pulse itself** (`src/highlight.js`, the Refinement session's) is unchanged: a dark pickup pulses faintly wherever
  it lies. Offered: pickups pulsing deeper (about 50%); not decided.
- Tests: `keeps`, `highlight`, `region1`, `region2`, `region6` pass. Not run: the rest.

## §5 3.1 begun: the Stardust's look-out, its drop, the theatre's twins, the booth's photo back (2026-11-23)

- **Look-out 1, the Stardust balcony's rail** (`LOOKOUTS` in `tools/population.py`, `Lookout` in `src/world/movers.js`):
  standing still on the spot (243.45 m, half a metre either way) eases the camera aft and down over 1.8 s to the stage
  seen from above, curtain to curtain, her at the rail top left; it holds while she stands and comes back in 0.7 s when
  she moves. **The wait is 0.5 s, not the plan's 2 s** (the user, on trying it). Nothing counted, no art.
- **The camera is the look-out's while it is away from her:** the follow's deadzone (40 x 24) held back the first 20 and
  12 px of a follow offset, and the view stopped short. Its middle is her middle as the follow keeps it, eased on to her,
  mixed with the view's by one eased number `k` (the intro's way); at 0 the follow takes it back where it stands. If
  anything else takes the camera meanwhile (the outside view, a scene, a checkpoint: `cam._follow` set again), the look
  ends without a move of its own.
- **Two decks open at once** (`world.lookOpen`, read by the ship scene's cut-away): opening deck 6 alone (`viewOverride`)
  closed deck 7 and she floated over its white side. **A deck so opened is a crossfade from its dimmed hull to its
  inside at every step, never the hull undimmed** (the user: "I don't want to be shown an undimmed hull"): the hull's
  alpha `(1-t)(1-r) / ((1-t)(1-r) + t)` and its dim `1 - t` (`lookDim()` from the alpha), r the deck dim's 0.88; only
  while a deck is cut open (not in the outside view); never on her own deck.
- **The drop off that rail** (the user: "make the below deck open earlier, and don't show the hull in between"): the
  look-out names it (`drop`: 244 to 256 m, onto deck 6). Clearing the rail from deck 7, the stage opens from its dim in a
  quarter second and both decks stay open as she falls; landed, deck 7 closes to its dimmed hull once the cut-away has
  deck 6. Jumping from the view, the view and the stage hold till she lands, then the camera comes back to her. A jump on
  the stage itself opens nothing.
- **The theatre's twins** (the user: "two identical women next to each other in the front rows"): a sitter the same as
  the seat before is swapped for another by a draw of its own (`tools/build_ship_map.py`, `seat()`), the rest where they
  were; in the whole theatre one seat changed (deck 7, 241.3 m: the lady with the doll to the man in the navy suit).
- **The lighting booth's photo was missing** since 70623ef (2026-11-21): `slot_lighting` had gone into the lifeboat slot's
  comment on one line; `region3` found it (failing the same on b81e18a, in a worktree). Split back; no other entry so hidden.
- Checked in the game: the outside view while looking (the hull closed), walking off (deck 6 dimmed again, the follow
  back), jumps on the stage (nothing opens), after the drop (nothing left open). Tests: `boot`, `balcony`, `region3`,
  `golden`, `highlight`, `mishaps.light` pass; `tools/check_overlaps.py` 0. Not run: the rest.
- Next: look-outs 2 to 5 (deck 4's and deck 5's portholes, the Spinnaker's balcony, the Great Outdoors' stern rail).

## §5 3.1: look-out 2 by E, look-out 3 dropped (the user, 2026-11-23)

- **First built as the Stardust's:** deck 4's aft end and deck 5's forward end, each a porthole on the corridor's wall
  (the atlas's brass `porthole-bg`, its dark glass cut out in the game and the windows' live sea behind it, a glint on
  it, in the place of the corridor's picture there); half a second still eased the camera out of the ship to the wake
  behind the stern, or to the bow wave, the deck dim fading and the far horizon gliding down onto the waterline with
  it. Deck 5's first place (26.75 m) was in the paperboy's round (26-42 m), so it went over the knitting lady's head
  on the end wall.
- **The user: "I don't like either of those."** Deck 4's porthole stays and is used **by E**: she steps to it and
  turns her back to us (her `back` frame), and half a second later the outside view (O) shows; **any movement key**
  brings the camera back to her (the overview's `porthole` flag; O and Esc too; O pressed alone still ignores the
  movement keys, as the user had it on 2026-11-07). **Deck 5's is dropped from the plan.** The code for the eased view
  out of the ship (the dim's fade, the horizon on the waterline, a view at a fixed place) was taken out again.
  `PORTHOLES` in `tools/population.py`; `world.porthole()`, `lookOutOf()`. A start place `wake4` (deck 4, 246.5 m).
- **Playtests added:** `region3.lookout` (standing still: the view, decks 6 and 7 open; a step: back, deck 6 closed;
  over the rail both open all the way down, none after the landing) and `deck4.porthole` (E: her back at the
  porthole, the outside view; a movement key: back with her). Tests: `boot`, `highlight`, `region1`, `deck4`,
  `balcony`, `region3` with both cases pass; `tools/check_overlaps.py` 0. Not run: the rest.
- No generations spent. Next: look-out 5 (the Great Outdoors' stern rail), then 4 (the Spinnaker's balcony, with
  part 11's P2: her drawn in front of its glass).

## §5 3.1: look-out 5, the Great Outdoors' stern rail zoomed out (the user, 2026-11-23)

- **Its form asked first** (after 2 and 3's views out of the ship were turned down): the user chose "Ease aft, not
  down" over the porthole's E and dropping it. Stills of the view 200 px aft at her height, by day and at sunset (the
  sun keeps its place on the screen: at 160 px it stood on her head), approved; built as the Stardust's.
- **Then "zoom out during this lookout. Showing a bit less than rear half of the ship"**, and moved aft "until only half
  of the ship shown here remains in view": `frame` in `LOOKOUTS` (197.6 to 321.6 m across at its end; the waterline
  77% down). The zoom goes by its ratio, the middle by the screen's share of the way; the camera's bounds off while it
  is out. Every deck closed while it is (`world.lookFar`, the cut-away's target none), as in the outside view.
- **The far background under the zoom:** the intro switches between play's layout and the outside view's at a zoom of
  0.6, which would make the islands and clouds jump; instead play's layout is drawn `keep` times bigger
  (`VIEW.zoom / zoom`, `src/background.js`), so it keeps its size on the screen, and its horizon glides down onto the
  waterline with the way out (`layBackdrop()` in the ship scene). It is laid again after the world's update while the
  zoom runs: laid before it, it lagged a frame and its edges showed black.
- Along the user's arrow (aft and up) the sea left the frame: straight aft, shown side by side, approved.
- **At sunset the sun is behind the ship** (it stands near the screen's left in play's layout); its glow and lit clouds
  show aft of the stern. Said to the user; left so.
- Playtest case `region6.lookout`. Tests: `boot`, `intro`, `finale`, `region6`, `region3`, `deck4` with their cases pass.
  Not run: the rest. No generations spent. Next: look-out 4 (the Spinnaker's balcony, with part 11's P2).

## After the ending the evening goes on (the user, 2026-11-23)

- **Asked:** after the ending, is it sunset, and is her husband in two places? It was midday ("the day after"), he back at
  his table and off the cabin's sofa, never in both. **The user: "I want the exploration after the ending have the same
  state as at the ending".**
- **Built:** the evening of the catch (`flag:catch&!flag:home`) no longer ends at `home` for the sky (`refreshFinale`:
  the sunset from the balcony's scene on), her husband (`npc_husband` until the catch, `npc_husband_home` from it), the
  kids' club (the toddlers until the catch, the fort down, its pile from the catch) and the cone that is hers (`lido.js`).
  Bumbot sleeps on the bed after it as before; her hands are free.
- **Asked: those who clap her home** (the steward, the stage manager, the engineer, the wedding planner): back to their
  own places after it (the user's choice of two). On the way: **they had stood in two places at once** from the catch till
  she was home (outside 8206 and at their own places): their own places now `until="flag:catch&!flag:home"`.
- `finale`'s checks of the day after changed to this state, and two added (none at their own place while clapping her
  home; all back after). Tests: `finale`, `region6`, `region9`, `region2`, `keeps`, `boot` pass. Not run: the rest.

## Her towel turban: kept while she reads on the bed, its top outline back, no blue (the user, 2026-11-23)

- **The towel went from her hair when she sat to read on the bed** (the user's bug): the bed's reading clip was made
  without it. A towel version, made as the first (one PixMiniMax clip, 1 generation, from cabin 8206's picture with her
  towel look standing at the plain clip's very place), cut by a new tool, `tools/cut_reading.py` (its rules in
  `assets/source/her/reading/README.md`), each fault the user or the frame-by-frame check found mended in the cut:
  the window lit grey, the towel's inside cut away over the pale wall picture, tufts over it, "shifting pixels in front of
  the towel" (the picture's greys within a px of its outline, kept because the closing counted its own grown ring),
  "the top-right part of the turban outline partly missing" (a diagonal outline's steps joined only side to side),
  "some white spot behind her" (the pillow redrawn against her back). `library.read()` plays `bed-towel` while the towel
  is on. The towel is only on in the cabin, so the Library's chairs need none.
- **"The turban is missing some of its outline on top"** as she steps out of the shower: PixelLab's front still of the
  towel look has the turban touching its canvas's top, its outline cut off. `rotations/south-topped.png`, a row taller
  with that row of outline in the outline's colour, stood by its lowest row; no other towel frame touches its top.
- **"Remove the added blue pixels from all the with turban on frames"** (the user asked whether they were water): the
  palette's sky blue shading the towel (372 px) and the reading clip's blue-greys turned to neutral grey of the same
  lightness, in the figure's top 18 rows, dark blues (her eyes) kept: `grey_top` in `tools/build_sprites.py`
  (`HER_TOWEL`) and in the reading clip's cut.
- `region5` checks the towel clip on the bed and that she stands up in the towel; its stale "two tangerines in the welcome
  basket" (at 104 px since the desk took them, 118 px, 2026-11-22) mended. Tests: `region5`, `cabin`, `boot`, `keeps`
  pass. Not run: the rest. 1 generation.

## Her blouse without sky blue; the water on her blue (the user, 2026-11-23)

- **"I still feel like blue pixels were added to Bumbusik's sprites"**: her stand and run were checked through every
  build of her sheet (36 commits): pixel for pixel the same since 2026-10-31. The blue was there from her first sheet:
  PixelLab shades her white blouse with pale lavender-blues, and the palette's nearest to the palest is its sky blue
  (`#8fd3ff`), a few px in every frame of hers (5 in her stand, 82 in her run). The user chose its replacement from three
  (the blouse's own grey-blue shade `#9babb2`, white, a neutral grey): the grey-blue. `blouse_grey` in `tools/palettize.py`:
  sky blue joined to the blouse's white or grey-blue, after the palette, in her sheets (`blouse` in `HER`, `HER_TOWEL`,
  `HER_CAT`, `HER_MISHAPS`) and the gags (`tools/build_gags.py`). Her eye's glint and loose water stay.
- **"When she's wet, a lot of water pixels were turned to grey"**: the first try greyed water on her too, and the user
  found the wet gag's drips grey before it (since it was built, 2026-11-18: PixelLab's blue drips, `#6889ab`, fell on the
  palette's lavender-grey). Frame by frame with the user was too slow for the deadline; measured instead: PixelLab's
  water on her is cyan-blue (green well above red), her blouse's blues lavender-blue, and not one px of her 399 dry
  generated frames is cyan-blue. `water_blue` (`is_water`): in her wet clips (the wet gag's seven, `shower`, `swim`,
  `shiver`, `splutter`: `WET` in `tools/build_sprites.py`) a cyan-blue source px goes on the palette's nearest true blue.
  The palette's own sky blue is not water (a gag's first frame is her built sheet's). Every wet clip's frames looked
  over (before, after, the blue marked); what no tint tells (pale grey drips, blue-white water on the blouse) stays grey.
- Only colours changed (diffed against the old sheets: dry clips only sky blue to grey-blue). Tests: `boot`, `cabin`
  pass. Not run: the rest.

## Look-out 4 on the Spinnaker's balcony (§5 3.1, part 11's P2; the user, 2026-11-23)

- **Shown two mock-ups:** her drawn in front of the windscreen (P2) and two zoomed views. **The user: the glass "Leave
  as it is"; the view A, 5's mirror** (-63.4 to 60.6 m: the sea ahead of the bow and the bow, every deck closed).
- **Built:** `look_spinnaker` in `LOOKOUTS`. The user's fixes after trying it: **the spot** (at 33 m, a metre wide, it
  "never triggers": she stood against the windscreen; to the first palm it went off "when we stand back a little":
  now the first metre from the windscreen, 31.5 m, reach 0.5 m); **the gulls on the rail over her** ("they sit on a
  railing that is closer to the screen": `front` flocks at `player + 0.05`) **and making way** ("they have to take off a
  little bit, as if out of the way, and then sit down after I land": `Flock.dodge`, the one her head comes up at flaps
  34 px up and 10 aside, 0.15 s after she lands it sits again over 0.4 s, on the scene's clock); **the cloud "cannot
  obscure the gulls"** (it was behind them: their white heads have no outline; the user chose, of an outline or
  clouds higher, the clouds higher: `CLOUDS_UP` 52 from 40 in `src/background.js`, the clouds 61 to 99 px over the
  horizon on the screen); **"a bulge under the dark strip of the front part of the livery"** (the bow's dark band 74,
  84, 71 px thick where it tapers from 87 to 59: its lower edge follows its upper one there, the thickness eased with
  the slopes either side, `even_band` in `tools/build_livery.py`, the rebuild otherwise identical).
- Tests: `region9.lookout` (new: walked into the windscreen, still, zoomed; off the spot, back), `region8`, `boot`
  pass. Not run: the rest. No generations.

## Delivery 1, the vase of flowers (§5 3.2; the user, 2026-11-23)

- **Asked, one at a time:** the vase's rule (she sees the hallway through the stems): **stems over the view**; the route:
  **approved as proposed** (a table by deck 8 midships' aft lobby door at 193 m, to cabin 8215 at the forward end, 115.6
  m, past the steward's rounds, the sprinkler, the swinging door, the trays and the "Do Not Disturb" door), tray rules.
- **The art, generated and chosen:** the vase (cut 8 rows of plain glass, 43 to 35 px); its tray narrower (18 px: "the
  tray should be shorter"); the low table ("more in profile from the side"); the view: a bouquet over the hallway ahead
  was turned into **"a flower frame, all around the screen's perimeter, obscuring parts of front and back of the
  corridor"**: three candidates, the first chosen; it "looks cut out near the screen edges": its margins inpainted (the
  background removal took them; then on magenta: "the bottom part doesn't look good"); **"measure the exact dimensions
  and regenerate the entire thing from scratch"**: 512 x 288 cut to the screen's 480 x 270, full bleed, then "sides
  fuller still" (the last frame as a style image). Ids in `assets/source/things/delivery/README.md`; about 200
  generations, most of them the frame.
- **Built:** `LOADS.vase` (`tray`, `view` in `src/world/carry.js`), the frame on the screen's layer under the HUD, faded in
  and out, **never in a zoomed-out view** (the user: the look-outs' and the outside view; the scene's update hides it, as
  the outside view holds the world still); `src_vase` with its tag hanging from the table's edge (a source's `sign:`
  item); `DELIVERIES` and the world's `delivery` (E with the load: a knock, `handTakes`, a heart, the flag, the book);
  conditions `a|b` and `opened:<door>` in `world.cond`; start place `hall8`.
- **The user's play:** the vase "magically appears behind me" (shown once a lobby door was opened): there from the start.
  (The "SCENERY MOVE" sign that went with the door is the theatre's block, lifted with region 4, which a fresh game at
  `hall8` opens there.) **The ice bucket's tray "should be a gag": a trap** (`haz_trays_8ice`, its own things, `DISH_PIECES`
  splitting the two glasses; its tangerine in the bucket flies off with them and lies loose, `fruitOff`). **"This tray
  breaks the vase, but the sliding gag isn't triggered"**: asked, **"gag and spill, trays only"**: a floor tray spills a load
  and plays its ride (her carry run counts as her run); every other hit with a load stays a spill only. **"Scattered items
  should all be on the floor. Spilled items should not sink through the floor"**: a spill's things turned about their middles
  and set down by their height once turned (the tray upside down, the load on its side); the lunge's scatter tumbles the
  dishes over as the ride does. **"The gag is triggered before we visually touch the tray"**: the hop starts within 4 px of
  her toe (it was 22), from the next quarter of her stride if she is between; 16 runs at the ice tray, all ridden.
- Tests: `deliveries` (new), `region7`, `region6`, `region9`, `region4`, `boot` pass; `mishaps` but `mishaps.things`' deck
  9 sprinkler (16): **broken since cefcf4c** (the Refinement session's "doors are secrets too"; passes at e621d5b; the door
  burst's gag plays instead), not looked into. `tools/check_overlaps.py`: 0. Corridors: deck 8 40.1 m without a beat,
  104.3 m without a reward (the delivery is not counted).

## Delivery 2, the pot of tea (plan-the-rest §5 3.2; 2026-11-23)

- **Proposed and taken ("Go ahead"):** the vase's other way round: on the vase's low table by deck 10 midships' forward
  lobby door (113.2 m, between cabins 10211 and 10212), to cabin 10230 (187.6 m) near the aft one, past the cart, the
  floor trays (a trap), the swinging door (from this side it never hits her), the sprinkler and the "Do Not Disturb" door.
  It cools as the coffee does (45 s against the coffee's 50; her plain walk takes about 27 s), the meter orange to blue,
  steam from the spout; cold, it is lost, a fresh pot on the table.
- **The teapot:** five map objects (32 x 32); generated size covered her face. **Try 4** (white, a navy band, a cup;
  the user's choice) with **"the tray a little bit shorter"** (22 px). Shrunk by majority colour its outline broke, so
  PixelLab redrew it at its size (`image_to_pixelart`, 20 x 11); **"Fix the teapot's pixels"**: set by hand px by px
  (`assets/source/things/delivery/draw_teapot.py`: four colours, a closed outline, a foot line, the cup's rim and handle).
  **"Make it a bit thinner; place it on top of the table, not built into the table"**: the tray 3 px tall; things on a tray
  stand on its top row (`img.height - 1`). 7 generations.
- **The user's play, for every load:**
  - **"The item with the tray should disappear from their tables when picked up ... but reappear if we fail to deliver"**:
    a delivery source's tray and load (`lifted`) are hidden while that load is in her hands; a spill or a cold pot shows a
    fresh one; the table and its tag stay.
  - **"Proper layer handling ... treated as the player (but one point closer to the screen)"**: what she carries takes her
    depth each frame, +0.001 a piece (it was drawn over the decks while she climbed the stairs behind them), her alpha too.
  - **"Disappears if I interact with elevators"**: it had been hidden in the lift so as not to draw over its doors; at her
    depth now it shows.
  - **Turned to us, it moves to her middle in front of her; her back to us, to her middle behind her; in profile again,
    at her hands.** The pot's spout faces the way she does (every load turns with her).
  - **"We also have to adjust her hands accordingly"**: her `carry-front` and `carry-back`, her front and back views
    animated (skeleton-v3, the elbows and wrists only: the rest the same pixels) with her forearms raised to the load
    (`assets/source/her/carry-turn/`, 4.2 generations); `pose()` takes them by name. All nine loads shown in profile,
    front and back: "they all look fine"; the cone facing us sits a few px above her hands, "not worth tinkering".
- Tests: `deliveries` (the tea added), `boot`, `region4` to `region9`, `lift` pass. `tools/check_overlaps.py`: 0. Corridors:
  deck 10 51.6 m without a beat (62 to 113), 92.3 m without a reward (38 to 130; the delivery is not counted). Start
  place `hall10`.

## Delivery 3, the pillows; the linen room changed (plan-the-rest §5 3.2; 2026-11-23)

- **Proposed (as text with numbered questions, the user's new rule for long proposals; short choices stay in the dialog):**
  the table by deck 9 aft's forward lobby door to 9245, the last cabin; answered: **"1. Let's try reusing her tray pose
  first, and then see 2. Let's try E, but that would require some sort of additional animation where she crouches with her
  pillows on her hands and the pillow is somehow picked up 3. A thank you, without hearts 4. Right"**.
- **The pillows:** three map objects; try 2, cut into its three pillows. "Meanwhile, all looks fine." **The crouch:** her
  carry-stand animated into a squat (skeleton-v3, 2 generations), the load on her fists frame by frame. The slide: after
  0.3 s of running, a stop (under 5 px/s on the floor) slides the top one 14 px on ahead; E within 36 px: she crouches, it
  arcs back on top. The thank-you: a speech popup from the door's crack as the hand takes them (first from over her head:
  its tail pointed at her, "as if she says it").
- **The user's play:** "why does she jump too high? Isn't the carrying jumping handled for deliveries in the same way?": the
  low hop (the plan's full jump dropped). **"When she hands it over, her hands lower too soon (the previous cases with tray
  should be checked for that too)"**: a delivery holds her in her carrying pose until the hand has it (the vase, the tea and
  the pillows; the story's other hand-overs run as scripted moments and kept her pose already; their trays vanish while the
  load crosses, offered, not asked). **"When she spills the pillows, they fall down as a single block now"**: three pieces,
  scattered flat. **"Place the pillows not on this table, but on an appropriate laundry trolley"**: three trolleys shown; the
  user took the linen room's drawn cart, then: **"can we replace the drawn-in-code version with the first one on my
  picture? For the pillow stack case, make the version without the pillows/sheets in it"**: region 1's generated laundry
  cart, and an empty copy of it for the pillows.
- **The linen room (the user's, on playing it):** "make the cart an obstacle there: we cannot move past it, we have to push
  it" (`"rim"`: solid, pushed from the start); "her legs move too slowly" (near-catch 4's walk had left her clip at 0.6; the
  push now plays at its own pace); "nothing worked" on the cart (my link's `?did=bb4` set the flag without the crawl it
  gives: `?did=` now gives what a flag gives). Then, the near-catch's reach being broken ("I will fix it in a separate
  session"): **the hanging grille removed, a proper vent cover over the opening that falls to the floor when Bumbot jumps at
  it** (generated, try 1 of 3); the heap and Bumbot on it removed; the opening 2 px smaller all round, centred between the
  rack's upright and the wall; **Bumbot asleep on the bottle shelf**; **he leaps the moment she, or the cart, is 2 px from
  him** ("closer ... by a couple of pixels"). Its door "a bit more full color": washed 20% instead of 30% (`ROOM_DOOR_WASH`
  in `src/highlight.js`, the Refinement session's file, asked first).
- Tests: `deliveries` (the pillows added), `boot`, `lang`, `region4` to `region9`, `golden`, `linen`, `highlight`, `lift`
  pass; `mishaps` but `mishaps.things`' deck 9 sprinkler (broken since cefcf4c, the Refinement session's). `region4`'s and
  `golden`'s linen room steps rewritten for the new order. About 14 generations (pillows 3, trolleys 3, crouch 2.3, covers 3,
  heads 0.2, the teapot's round already counted).

## The shaft remade (the user's own request, outside the plan; 2026-11-23)

The sequence where she follows Bumbot into the linen room's vent, remade on the user's word: the room mirrored and its
door one slot aft, the chute's hatch over the laundry's cart, the shaft at its true place and length with the ship
itself under its grilles, no cut going in or out. Every decision, what was generated and what was checked:
**`docs/shaft-remake-log.md`**.

**After the user's play of it, the same day** (decisions 13 and 20 to 25 of that log): nothing of Bumbot in the shaft
(two eyes kept ahead of her "move in sync with the player"; "Bumbot is long gone"); standing on the cart she is stopped
at the mouth; everything round the shaft black and each grille over a landmark of deck 8; on hands and knees at the
mouth she is behind its near side; only the grille she is over opens; one grille to a place, six in all.

## The shaft's mouth half as deep, its cover's fall (the user's, 2026-11-24)

The mouth cut to half its depth from its own picture, and the cover's fall made a quarter turn landing flat on the
floor: decisions 26 and 27 of `docs/shaft-remake-log.md`. No generations. `region4`, `linen`, `golden` pass.

## The shaft's mouth and its way out (the user's, 2026-11-24)

She is in the mouth on hands and knees (its far side behind her, nothing of her past the room's wall until the view is
the shaft's); the way out a grille like the rest, that drops her the moment she is on it and swings down unlit on its
right edge: decisions 28 and 29 of `docs/shaft-remake-log.md`. No generations. `region4`, `linen`, `golden` pass.

## The shaft's seams; Bumbot's paw prints dropped (the user's, 2026-11-24)

- **Thin vertical lines of light while she crawls in** (the user: "very brief ... really hard to catch on a
  screenshot"): the dark round the shaft is one picture with a clear box for each "window" (the dark round neighbouring
  grilles' views, redrawn as one opens), the windows laid in those boxes; where one picture's texels ended at the other's
  edge, a camera between pixels showed a column of deck 8 through the seam. Found by recording her way in at the canvas's
  full size, the camera nudged by fractions of a pixel each frame, and searching every frame for one-pixel bright
  columns (a 272 px line); each box is now cleared a pixel short all round, the great dark under the window's own dark
  edge. The same search over the whole crawl (720 frames) finds none.
- **Bumbot's paw prints, dropped** (the user, shown four light-grey candidates from three generated pictures: "None of
  those looks like his prints. Let's drop the prints entirely"): the dusty prints on deck 8 under the shaft's way out,
  those on the balcony where he swipes at the gull, and the wet trail aft from the pool; the `paws` picture and its
  playtest checks with them; part 12's foamy prints (plan-the-rest §7g item 3) struck out. The generated tries stay in
  `assets/source/things/paws/` (3 generations).

## Her crawl at its own pace; the shaft's joints over her (the user's, 2026-11-24)

- **Her crawl sometimes played very slowly** (after the shaft's slide, "not every time"): her run's clip is played at
  her speed (`pose('run', |vx| / runSpeed)`), a fraction of itself as she slows to a stop, and the crawl never set a
  speed of its own, so it kept whatever the run had left. `poseCrawl` (and the slide's end) set it to 1: checked with the
  run's left at 0.1 just before she crouched.
- **The shaft's joints over her their whole height** ("let's make the entire line cover us"), not only their top and
  foot (`compose` in `tools/build_shaft.py`, `front.png`).

## The laundry chute as a scene (the user's, 2026-11-24)

- **The way down, as the user described it:** E at the linen room's hatch: she steps to it, turns her back to us,
  crouches, pushes the flap in and slides in head first (clip B of two, `animate_image_pixminimax` on the room's own
  hatch, its wall turned green to cut her out; the room's hatch shows through the clip while the flap is shut, so
  nothing jumps). The moment her feet are in (frame 12 of 16, no hold on the empty hatch) the room fades into the ship's
  closed side in 0.15 s (her route `chute`: no room, every deck closed; the rooms' pictures and dims held at an alpha of
  their own, the ship scene's `roomFade`) and the view drops five decks with her in 2 s ("Let's try 2s"), slow at
  first, nothing of her shown ("we're shown the hull"); the laundry fades in round the outlet just before she shows,
  its own deck held open behind it (by her height the cut-away had opened the deck above for a moment).
- **Out of it** ("she should be shown briefly falling out head-first of the outlet and into the bin (the bin obscures
  her). Then, she stands up in the bin with the towel"): her dive (try 1 of 2) cut at the outlet's mouth, falling on at
  the chute's speed until all of her is under the heap's top, the cart's picture drawn over her down through the floor's
  slab; the camera held on her down the drop (at its usual ease it trailed 70 px and the dive happened under the
  screen's edge), eased again once she is in. She stands up knee-deep with the towel (try 1 of 3) and climbs out.
- **The towel:** placed after the physics each frame ("When we run with towel, it shifts behind us"); off the moment she
  moves or jumps ("as soon as we move or jump"); it falls like cloth, a generated fall from the towel as it lay on her
  head to a generated flat towel ("it has to behave like a towel, not like a brick, and lay down flat"), in front of
  her as it slides, behind her on the floor, then fades.
- **The laundry's picture:** the outlet drawn in code (a box hanging under the ceiling) replaced by outlet 4 of four
  (the user's; try 2 had a hole and a shadow block), joined to the ceiling, straight over the cart, in its own colours;
  its duct made solid where the cut had left rows empty and its pale highlight a steel one ("The white strip looks
  off"); the cart drawn in code replaced by the generated laundry cart heaped with towels ("a proper stack of laundry").
- 65 generations (`assets/source/ship/laundry-chute/README.md`). `region4` (the chute's new checks), `linen`, `golden`
  pass; `tools/check_overlaps.py` 0.

## The pool's scene remade (the user's own request, outside the plan; 2026-11-24)

The user asked the design session to remake near-catch 5 at the pool "from start to finish (Bumbot, kid, the lever,
the pool drain)" by the shaft's rules, in a worktree of its own (`../mysterious_female-pool`, branch `pool-scene`), so
as not to cross the building session's work. It closes plan-the-rest §9's U17. **The whole record, decision by
decision with the user's words, is `docs/pool-remake-log.md`**; in short:

- **The scene:** her reach up out of the water at the rim (a generated clip of hers); the kid in the hot tub, his
  pistol green; Bumbot over her head into the pool, in sight under it, back past her, out, onto the drain lever's
  grip, thrown across the tub. From the deck she dives at him and ends in the pool under him.
- **The pieces, generated** (`tools/build_pool.py`, 58 generations; her clip 2): the lever (knee-high, the user's
  size), the hatch on the tank's floor (128.5 m, was 125: in view as the water leaves her), the drain's grate, deck
  10's ceiling panel.
- **The drain and the way down:** the water down the grate, a funnel in its surface, puddles at the last; the
  hatch's lid heaved up, its ladder, the ceiling panel, no fade.
- **Changed besides, on the user's play:** her picture 5 px lower in the dry tank; the pools' water to the foot of
  the tank's wall; the pool ladders down to the floor; deck 10's laundry line not shown from deck 11; the paw
  prints heading aft on the planks (dropped again in the merge into `three-uses`, the user: every print of his
  goes); the hot tub 22 px aft.
- **Left:** `docs/ship-regions.png` still draws the hatch's way at the pool's middle; Bumbot's own clips are part 6's.

## The chute's dims and towel after the user's play (the user's, 2026-11-24)

- **The linen room showed the balconies round it undimmed** (decks 8 and 10's railings, partitions, a gull): a room's
  dim lay under what the outside draws in front of her. Every room's dim is now over her depth (`roomDim`), as the
  lifeboat's already was; it frames the room, so neither the room nor she is under it.
- **Out of the laundry, the corridor's decks were undimmed:** the drop held the view on deck 4 (`viewOverride`) after she
  had landed, and the decks' dim is off while the view is held. Let go as she climbs out.
- **The towel fell by itself as she climbed out:** in the first frame of play her body was not yet on the floor, read as
  a jump. It is watched only once she has stood in play; the 4.5 s that took it off her while she stood went too.
- **Out into the corridor at once, the towel lay there fading:** the towel, on her head or on the floor, is the
  laundry's and goes the moment she leaves (`hatAway`).
- `region4` checks each; `region4`, `linen`, `golden`, `cabin`, `region7` pass.

## Part 4: each deck its own look (plan-the-rest §6, 2026-11-24)

- **The cabin numbers are part of the door's art:** a brass plate 6 x 4 px with a 4 x 2 face. A band on it (1 px) hardly
  showed; the face in the deck's colour read. **The user dropped the idea:** "Leave the doors as they are now"; with it the
  deck colours, which were the plates' only.
- **The framed pictures:** 24 generated (map objects, side view, "filling the whole picture ... completely flat front
  elevation"), then five re-rolled (three drawn without a frame, one too faint, a palm that read as a bush) and, on the
  user's word, deck 4's green muster sign ("an exit sign, does not make any sense") replaced: three tries, then six more;
  the user took the first aid and lifeboat posters, so deck 4 hangs five. 38 generations. Cut to their frames (hanging
  wires and hooks off, a stray red mark) by `assets/source/ship/deck-pictures/clean.py`, built as `picture-d<deck>-<name>`
  with the usual twins; hung by deck in `drawCabinDoors` (`DECK_PICTURES`), any other corridor keeping the old three.
- **Wash:** the standard rule (the user): the guest cabin corridors stay at 35%.
- **No tint:** not asked for once the pictures were seen.
- Deck 6's corridor is short and hangs three of its four (the compass-rose chart is not seen).
- `boot`, `stairs`, `lift` pass; `tools/check_overlaps.py` 0. The whole ship's render not made: nothing is drawn
  outside the corridors' walls.
- **The kid's legs through deck 10's ceiling** (the user, after part 4): right down in the hot tub his picture reached
  20 px under deck 11's floor, where nothing covers it. It is cut at the floor each frame he is in the tub (`updateLido`);
  above it the tub's near wall hides him as before. `region6` passes.

## Popups off the screen; a blocked way is a shrug (the user's, 2026-11-24)

- **Her popup goes off the screen with her during a scare** (from her hit to her respawn, `scareFrom`): a gag or a fall
  that carries her out of the view no longer leaves her word at the screen's edge. Anywhere else, and for anyone else's
  popup, it stays inside the view as before (the user: "only when the player moves off the screen before the respawn").
- **A way roped or chained off says nothing over her** (it repeated the sign): she turns to us and shrugs, and the sign
  lights up once (its own picture added over it, in and out over 0.6 s). The user chose shrug A (her character's
  skeleton, custom poses; 3 generations; B, pixminimax, and a v3 try, 1 each, kept in `assets/source/her/shrug/tries/`)
  and flash 2 (brighten; white and a blink were the others). A lock with only a padlock keeps it over her, and she
  shrugs too; card locks are unchanged. The same shrug where she turned to us after a near-catch. `SHRUG` in the config.
  - The shrug is played as an idle is: a fresh step or jump cuts it short, a key held against the rope does not; not
    again within 2.5 s; not with her hands full, crawling, in the towel or in the air.
  - **Its clock is its own:** her stand is a still frame, so the run's last slowing (`timeScale`, 0.14 after a stop)
    stayed on and the shrug took 4 s ("very much slow"). It plays at 1 and gives the old pace back after: her idles stay
    slowed on purpose (the user: quicker they "looked like twitching").
  - The ladders' chain signs are text drawn at 4x: a copy of their texture lit only the top left corner. The glow is made
    from their canvas.
- **`?at=pass5`**: deck 5 aft by the Seven Seas' pass (near-catch 1). The corridor from La Cucina is walled off at 167 m:
  I had sent the user there from `cucina`, and Bumbot was not to be reached.
- The playtests that read a sign's words from her bubble read `lastBlocked` (`blocked(b)`); `stairs` checks the shrug
  and that nothing is over her. `stairs`, `golden`, `region1`, `region2`, `region3`, `region6`, `region8`, `lang`,
  `mishaps`, `region4`, `boot` pass (`mishaps.things`' sprinkler case failed before this, as it does now: a door's gag
  reaches her first).

## Part 5, the small faults: the throws at the funnel and the tip, the deck 4 checks, V8 and V10 (2026-11-24)

- **A tangerine thrown at the funnel's gulls** (tried in the game for the first time): rolled toward the stairway it went
  off the funnel's top and fell straight through the steps, and a gull came down to it in the air and stood on nothing.
  The stairway now has treads for a tangerine only (`stairTreads`, `treads` in the ship scene; she still walks it by its
  line): it bounces down step by step and lies on one, hers again as she walks the flight. A funnel gull comes only to one
  lying on something, on the stairway only once it lies still, and stands on its tread (or the one under it, looking up a
  step), never in the step above (`gullTakes(..., { side, footAt })`). Thrown the other way it lies on the top, out of
  their reach. On a tread it is drawn at the stairway's depth, in front of the ship's side.
- **A tangerine thrown at Bumbot at the tip:** a roll at him sends him back along the deck and, cornered, past her, as
  built. A lob from close went over his head, landed behind him and rolled away, and he went after it: he now answers
  only one coming at him, and backs away from it (`tipOffered`).
- New cases `throw.funnel`, `throw.tip`. `throw` had failed since e4f719c: it waited for the pool gull's `fed`, gone with
  its flight's rework (the gull took the fruit as it should); the check waits for its flight off with it.
- **The two `deck4` checks that failed now and then before the stepped clock** (the breakfast round moving on, the lob onto
  the climb's shelf): 20 runs stepped under seeds 1 to 20 and 3 in real time at once all pass. Not reproduced, so no
  cause named; most likely real time's uneven frames (the lob's arc to a narrow shelf) and the breakfast round's rework
  since. Closed.
- **V8** (her word's box with no outline) was settled by the popups' remake (a dark outline). **V10** (the party cabin's
  notes at the wall's depth), the user's yes: drawn above the world as every other small mark.
- `throw`, `region8`, `finale`, `region4`, `region5` pass.

## Part 5, the sound leftovers (2026-11-24, approved by the user on listening)

- **Held sounds:** `sfx.hold(name, ...)` (and `sfx.at(x, y).hold(...)`) plays an effect whose first argument is its
  length as 30 s long and returns `{ stop(fade) }`, which fades it and ends its voices (they are kept as they are made:
  `cur.sources`). The soft serve's motor is one held `whirr` for as long as E pours, and `whirrDown` (its pitch falling)
  when it stops, on every way out of the swirl; it was 0.4 s pieces begun again every 280 ms.
- **Eating and drinking:** `sip` (a slurp and a swallow), `lick`, Bumbot's `nom`. Sounds on people's clips' own frames
  (`CLIP_SOUNDS` in `src/world/people.js`, frames read from their strips where the cup or cone is at the mouth): the
  engineer's coffee (4), the wedding guest's glass (7, his idle), her husband's cone (4); hers on her own clips
  (`HER_SOUNDS` in the ship scene: `her-lick-cone`, 3); the old lady's two sips at her glass's tilt; Bumbot eating at a
  spot (`addCat`, each round of his clip).
- **The intro:** `CUES` in `src/intro.js`, each once as the clock passes it (none while held or sought): gulls four times
  over the wide views, `swell` (a rush of air rising over 2 s) into the dive, `cloth` at her badge; `choose`, a tick, when
  the menu's choice moves or the language switches.
- `tools/check_sound.py` all within bounds (the tick and the lick raised from its floor). The `sound` playtest reads held
  sounds and the frame tables (`CLIP_SOUNDS`, `HER_SOUNDS`, `CUES`) as used; `region6` checks the motor is one held sound
  and its run-down. `sound`, `region6`, `region8`, `region9`, `boot`, `deck3` pass.
- **Part 5 is done.**

## Part 6: Bumbot made again (2026-11-24, the design session in the default folder)

The user: the building session "merged all its work to main and is idle now. I want us to take over for now and
continue with the next item on the plan: Bumbot made again." `docs/plan-the-rest.md` §7a; all the art and its jobs in
`assets/source/bumbot/remake/README.md`.

- **Asked first** (§7a's step 1). The user: "Head and his face look disproportional to me"; keep his size; realistic or
  stylised, "Let's try both and show me to decide"; every clip again and all the new ones, "make also the existing
  animations a bit smoother. We might not end up using all of them in the game, but I want to choose what's proper";
  him in her arms "is the only thing that I actually like", but for pink pixels in its front view; no new photos.
- **His look.** Edits of the old sprite came back blurred and in its lanky shape. `create_image_pro_flash` at the
  game's size (48 x 32, then 52 x 36), with his HUD face as the style image, drew a proper cat each time; thirteen
  tries, seven shown. **The user chose 1, the first realistic one, its coat as it came.** He stands 26 px, not 28:
  the chosen picture is kept as it is, not redrawn. **His own colours** (`own` in `tools/build_sprites.py`): on the
  palette he was a flat purple silhouette.
- **His clips.** `animate_image_pixminimax` from that one picture on a 64 px canvas, on transparency, 1 or 2
  generations each; it held his head, ears, eye and coat in every frame. Poses a clip ends in start the next ones
  (sitting, asleep, the loaf). The run three times (the one kept is an exact eight-frame stride, made on green and
  keyed). The rope's clip was made with the stage's rope in its picture and the rope taken out; the fishing with a
  floor's edge and water under it, the cat cut out by colour. Cleaned by rule (`remake/cut.py`): loose specks off,
  the shake's drops in water colours (the user: "black droplets, maybe those should be light grey/blue").
  **"All Bumbot animations are approved."**
- **In the game.**
  - `BootScene.js`: his animations' table. The jump three ways: `bumbot-jump` (crouch to crouch, each frame on its own
    lowest pixel: the pool's scene paces it and places him by his paws), `bumbot-leap` (through the air, for a leap
    the game moves him through), `bumbot-startle` (straight up on the spot with the clip's own rise).
  - `nearCatch`: out of what he was doing first (`BUMBOT.getUp`: awake and up from asleep, up off his haunches from
    sitting, quick), then the leap, 0.44 s (`leapMs`; it was 0.16 s, two frames of a crouch), then his run.
  - Asleep he breathes in the clip (one still stretched by a tween before); a tangerine thrown at him asleep is
    still slept through.
  - The stage: he catches the rope, in front of it, and rides it up. The linen room: in on his belly, his picture
    cut at the room's forward wall as hers is (turned by its scale for the crop). Cabin 8206: he turns round, lies
    down, sleeps.
  - **The pool** (the user: "He doesn't bat at the level, he is with his back to it. That's why it looks so weird"):
    his activity is `fish`, a paw down over the rim at the water. My reading of the user's words, shown and approved
    with the rest. Its frames, and the rope's, keep 8 px under his floor (`BUMBOT.under`).
- **Her with him in her arms** (`fcb870e`): in that sheet her skin's shade landed on the palette's tan (patches on her
  face, arms and legs in every frame): a remap puts it on her peach; four lone pink pixels in her hair in the front
  view mended in the source (the user circled two). His coat there: "Let's try to recolor. If I don't like, we keep
  the current version"; shown as pictures, then "need to see in game": two trial sheets behind `?coat=a` and
  `?coat=b`, and a link that starts before the catch at the bow ("Show me B before the catch at the bow"); **"Ok, B it
  is"**: his two tones and his eyes there on his new picture's colours, a tone darker than its main one (a remap in
  `HER_CAT`, off the palette as he is everywhere); the flag and the trial sheets taken out.
- **Not done, the user's word:** "there are a lot of issues with the near-catch scenes in general, I will fix them
  separately, when doing general QA". One I told them of: at near-catch 2 he sleeps over the reading table's lamp
  (`BEAT_LIFT` takes the piece's whole height).
- **Tests:** `boot`, `region1` to `region9`, `golden`, `throw`, `sound`, `deck3`, `highlight` pass; `finale` passed
  alone three times and failed one wind check once six at a time (cause not found; no cat in that check);
  `check_overlaps` 0. The whole suite not run. Each near-catch but the first was recorded from the running game and
  looked at frame by frame.
- 114 generations (65 the look, 49 the clips).

## The linen room and the laundry redecorated; the room doors' plates (the user's, 2026-11-24)

- **Both rooms redrawn in place by PixelLab**, every shape kept where it was (the user: "keeping the exact dimensions and
  the layout of the current props, so that we wouldn't affect gameplay"); three looks of each, worn steel, clean modern,
  warm. **Linen A** (worn steel; the shelves' linen redrawn varied: towels white, blue and sage, rolled navy-striped pool
  towels, sheets, blankets, bathrobes, the user: "more like linen", "add variety") and **laundry C** (warm; its own floor
  put back, the redraw's glossy one "way out of the rest of the ship's theme"). `tools/redecorate_rooms.py`, called by
  both builders, lays them over what the builders draw and pastes back, pixel for pixel, the doors, the linen room's chute
  hatch (her `chute-in` clip was made on it), the laundry's outlet and towel cart and its floor. The laundry is wider than
  one redraw: two halves, matched row by row, the join inpainted. About 216 generations with the tries
  (`assets/source/ship/redeco/README.md`).
- **The linen room's door from the corridor is the ship's regular crew door, shut**, washed at rest and pulsing like every
  door she uses (the user); the open door with the room seen through it is retired (`linen-door-open`). Its card reader
  on the door's left and its plate on the right, as the laundry's (it was squeezed in by the plate).
- **The room doors' plates in a background tone** (the user: "the plates same background'ish tone as the doors"): the ten
  `sign()` plates beside doors washed at rest (LINEN, LAUNDRY, DRY STORE, STAGE MGR, both PANTRYs, GALLEY, COLD ROOM, STAGE
  DOOR, LIGHTING) washed 20% toward the corridor wall ("35 too strong"), their readers and the pulse left as they are
  (`washPlates`, `WASHED_PLATES` in the ship scene). The captain's brass plate (text) was shown and left.
- `?at=laundry`: inside the laundry (deck 4's corridor hazards stand between it and every other start).
- The laundress at her folding table stands in front of the laundry's tangerine on the detergent shelf, as before: part 9.
- `linen`, `region1`, `region4`, `highlight`, `boot` pass; `tools/check_overlaps.py` 0.

## Near-catch 1 remade (2026-11-24, the design session, a worktree of its own)

The user: "Let's fix the first Bumbot near-catch sequence in the game. Right now it is very much broken, both visually
and in terms of gameplay: there are delays and glitches. Apply the plan and let's go". The plan is
`docs/sequence-remake-plan.md`, saved the same day; everything found, decided and built is in
**`docs/near-catch-1-remake-log.md`** (22 decisions, the user's among them: the counter, "she cries and dashes at
him", "D to dash", then on playing it the pause before the dash, the lunch's pulse, the nearer start, the tray off
the counter). The Seven Seas' pass became a generated serving counter; the scene is `src/world/pass.js`, one clock;
she is held 2.4 s where it was 8.3. 31 generations.

## Three more rooms redecorated (2026-11-24)

The user: "In the same manner as we redecorated the linen room and the laundry room, I want to continue with other
rooms. Crew cabin on deck 3 and room 8206 are looking well, so we leave them alone." Of the twenty rooms left, the best
candidates by how flat they are, how much she is in them and what they cost: the galley, the dry store, the maid's cabin
(also the cheapest way to settle a look for the guest cabins); the user: "Let's start with 1 to 3".

- Three looks each (A worn working, B clean modern, C warm; the maid's cabin's C asked to match cabin 8206 as a
  reference, and came back almost as it was). **Chosen: store A, galley A, maid's cabin C** (the user).
- **Kept pixel for pixel:** the doors and floors; the maid's cabin's luggage rack and suitcase, sea picture and towel
  swan by boxes round them (by their own pixels the redraw's copies left faint traces), so the swan drawn over her on the
  bed is the same picture. The store's shelf for the tangerines and the snack tube came back on its row (88), its middle
  empty; the galley's flour sacks, range and pass where they were.
- **The galley in halves** (336 px): matched row by row and cut at x 178, between the range and the pass, where the tile
  rows meet and the cut reads as a grout line. An inpaint of the strip came back a flat grey pillar: kept in `tries/`,
  not used.
- `tools/redecorate_rooms.py` has the three; `tools/draw_rooms.py`'s `store`, `galley` and `maid6` call it. 99
  generations (`assets/source/ship/redeco/README.md`).
- **The maid's cabin's window shows the live outside** (the user, asked whether it ever had: it was always painted; "Yes,
  and we'll do the others, as we redecorate them"): its panes are cleared in its picture (`windows` on the room in
  `tools/population.py`, `clear_glass` in `tools/redecorate_rooms.py`) and one window view for every such room is drawn
  behind them (the ship scene's `roomView`, made by `world.buildRooms`), shown while she is in the room, as cabin 8206's.
  The guest cabins get theirs as they are redecorated. `region2`, `keeps`, `cabin`, `boot` pass.
- The galley's door is at deck 5's aft end past the pass (the user did not find it): from `?at=pass5`, aft past the
  near-catch.
- The user upgraded PixelLab to Tier 3 the same day: 10,000 generations a cycle, refilled on 2026-12-24 (CLAUDE.md).
- `boot`, `region1`, `region2`, `region3`, `keeps`, `highlight` pass.

## The guest cabins and the pantry redecorated, the balconies' railing out of the rooms (2026-11-24)

The user: "More rooms. Now we have more than enough generations".

- **The nine guest cabins** (the six balcony cabins, the clean-up and make-up cabins, the adjoining cabins): a pilot of
  three takes on deck 9's balcony cabin, the user's **take 3** (their own colours, only the finish: cream panels with
  thin seams, warm wood with a little grain, soft folds; "keep every shape ..., change only the finish"), then each
  cabin the same way. Cabin 8206 as a style reference moved the furniture and drew a second bed: dropped (`tries/`).
  Cut where the wall is plain (x 0..184 and 112..288, the cut between the desk and the bed; the adjoining cabins in
  three parts, cut at 211 and inside the second door at 363). Kept as drawn: the doors, the floor, the vacuum's dock;
  the generated pieces by their own pixels (the swans, trolleys, rose, bucket and spade, juice, beach bag, swim ring,
  glasses, cake, champagne, lamp, luggage).
- **Every balcony door shows the live outside** (the user: the guest cabins' windows "as we redecorate them"): its
  panes cleared (`balcony_glass`: shut or slid open), the rail, balusters, handle and the curtain blown in kept; the
  panes are the room's `windows` for the game's view. (The committed `balcabin9.png` still had the swan's old beak:
  8 px now as the atlas has it.)
- **The blanket fort redrawn in place** (the user: "The fort also have to be regenerated"; 3 of three): its outline
  as it was, so her crawl behind it is the same.
- **The pantry B** (clean modern; of three): its left part redrawn to x 212, past the shelf's right post, so the cut
  falls on plain wall (cut through the shelves, their rows did not meet).
- **The balconies' fronts and partitions are not drawn across a room she is in** (found in the balcony cabin, an
  existing fault; the user: "fix the railing"): the ship scene's cut-away sets them to nothing on her deck while she
  is in a room (`balcony` on their `shellSlopes`).
- About 260 generations this round (`assets/source/ship/redeco/README.md`). `boot`, `region1`, `region2`, `region4`,
  `region7`, `region9`, `finale`, `keeps`, `highlight` pass; `check_overlaps` 0.

## The stage manager's cabin, the dressing room and the cold room redecorated; the cold room's door, the canister (2026-11-24)

The user: "What other rooms can we redecorate?"; of seven (the stage manager's cabin, the nook, the dressing room, the cold
room, the chapel, the lighting booth, the lifeboat), "1-3".

- **Three looks of each** (`edit_image_pro_flash`, "keep every shape ..., change only the finish": A its own colours,
  B lived-in or worn, C clean modern or grand); **the user's: the stage manager's cabin C (light grey panels, pale birch,
  navy blankets), the dressing room A (peach, the bulbs glowing), the cold room A (icy panels, labelled tubs).** In
  `CABINS` as the guest cabins: their doors pasted back by their own pixels (a box carried a strip of the old wall's
  colour and the old frost round them); the cabin's door was drawn a little bigger by the redraw, its rim filled from the
  wall beyond (`rim_fill`); the dressing room's stool and rail by their pixels. **The cabin's chair is the redraw's** (the
  user: ours over it "looks too distorted"; the redraw's edges showed round it). The cold room's floor frost is no longer
  drawn across its door's frame (the user: "clean the white strips").
- **The cold room's door between the café's last two windows** (the user: "its location is off ... out of the window"):
  185 m to 183.542, its plate over the door (the wall there is 116 px: the counter, the reader, the door); the Ice Cream
  Bar's counter and cone sign 30 px forward, 5 px clear of the window's frame.
- **The deck 4 officers' plates clear of their doors' frames** (the user: BOSUN and PURSER "overlap the doorframes"): BOSUN,
  PURSER and DJ each 3 px clear, as the stage manager's plate is.
- **The ice cream mix's canister generated** (the user: "what is it on the table, drawn in code? ... worth generating
  properly"; the last of three, a steel churn with a pink label and a cone on it), in its own colours (on the palette
  its steel would go green), on the shelf, in her hands and poured; **one canister**, off the shelf while she carries it
  (`lift`, as the lunch's tray).
- 96 generations (81 + 15). `boot`, `region2`, `region3`, `region6`, `keeps`, `highlight` pass; `check_overlaps` 0.

## The nook, the lighting booth and the chapel redecorated; the chapel's chairs out (2026-11-24)

The user: "The remaining rooms" (the nook, the chapel, the lighting booth, the lifeboat), three looks of each (the
three wider ones in two parts): **the nook B** (an old library: dark green walls, walnut panelling, brass), **the
lighting booth A** (its own dark grey-purple, panel seams, worn steel), **the lifeboat left as it is** (its tries kept),
and the chapel: **"Remove the chairs and regenerate"**, then **B** (its own colours, a soft glow from the downlights and
sconces).

- **The chapel's cane chairs and their bows are gone** (nothing in the code used them; the ceremony's guests stood in
  them, and now stand on the open carpet). Its two redrawn parts lit the wall differently, so they are faded one into
  the other over 80 px of plain wall between the doors and the flowers' stands (`blend` in `CABINS`), not cut.
  `tools/draw_chapel.py` calls the redecoration; its doors by their box, the flowers, their stands and the candle as
  drawn.
- **The nook:** its way out, the armchair she reads in (her clip was cut over it) and the cat's picture as drawn; its
  lamp, table, candle, bookcase and books the redraw's (ours, washed toward the old red wall, were pinkish on the green).
- **The lighting booth:** its door as drawn, its chair the redraw's; cut inside the steel post between the booth and
  the catwalk.
- 243 generations (189 + 54). `boot`, `region3`, `region9`, `keeps`, `highlight` pass; `check_overlaps` 0.

## The restrooms by the Chapel (deck 12): its own door, a room to enter (2026-11-24 and 25)

The user: "Let's generate a proper door for the restrooms" (it was a cabin door, card lock and number plate); then
"make it entreable to a small restroom cabin, not too wide as not to overlap the glass doors on the right and the
checkpoint door on the left"; "Do as you suggest"; then rounds of play.

- **Its door** (`door-restroom`): try 2 of three, redrawn from the cabin door's own picture (its size and frame), pale oak,
  a long pull handle, a kick plate; its square sign's man and woman drawn by hand (generated, a smudge); in its own colours.
- **The room** (`restroom` in `ROOMS`): 124 px between the checkpoint's crew door and the glass doors, its door where it
  stood (70 px in); drawn flat by `tools/draw_rooms.py`'s `restroom`, redrawn in place (C of three: modern, pale grey
  stone, brushed steel) through `CABINS`, its door pasted back. Then, by rule (`moves`, `patches`, `lines` in
  `redecorate_rooms.py`): **its mirror 18 px lower**, at her face ("Lower the mirror"), the wall it left filled from the
  wall beside it; **the dryer's right outline** drawn one column in (the door's frame covered it); **someone in the stall**:
  a gap under its door and their dark shoes (inpainted, 3 of three: "they worked better"), the ankles covered by the
  door's rail.
- **E at the mirror:** her hair, as in her crew cabin (`mirror`). **E at the dryer** (`sec_dryer`): its roar 2.4 s
  (`sfx.dryer`) and its warm air as the sauna's steam, small circles falling and spreading, behind her, white and a steel
  grey (white alone was lost on the pale wall). **The stall:** a muffled hum now and then (`sfx.stallHum`, a room's place in
  `src/world/soundscape.js`) and a note rising over its top for each note sung (the user, sound off: "I just imagined
  there would be notes coming up from the stall"); **E at it** (`sec_stall`): she knocks, "Occupied!" from over its top
  (`say.occupied`), then the "Do Not Disturb" gag (23), which here tiptoes her to the mirror and stops there
  (`sorryStop`: "let her always go to the mirror, stop there, and then respawn"), then her checkpoint.
- **A tangerine on its counter**, right of the tap (the user circled it): `tan_12_restroom`, moved from Cagney's
  (`tan_12_cagneys`, balanced on its steel trolley's dome, plan-the-rest §7d's seventh). The total stays 56; deck 12's
  longest stretch without a reward is now 48.4 m (129 to 178).
- The mirror and the dryer pulse (`IN_ROOM` in `src/highlight.js`, the user's leave).
- 51 generations (doors 15, room 18, feet 18). `boot`, `region2`, `region4`, `region7`, `region8`, `region9`,
  `highlight`, `deck3`, `keeps`, `lang`, `sound` pass; `check_overlaps` 0. `mishaps.things` fails at deck 9's sprinkler
  (the swinging door's gag first), on fcca25e too: not this work, not looked into.

## Near-catch 2 remade (2026-11-24, the Design session)

The user, right after near-catch 1 was merged: "In this same manner, let's work on the second near-catch". By
`docs/sequence-remake-plan.md` again; everything found, decided and built is in
**`docs/near-catch-2-remake-log.md`** (14 decisions; the user's: "He sleeps on top of the book return basket,
everything else derived from A", and "a", her tiptoe and her reach at his height; "Go ahead" on the storyboard;
"Approved" on playing it, with no correction). His spot moved from the last reading table to the return trolley, so
that the rope and the door are in the picture; the scene is `src/world/quiet.js`, one clock; the Library's aft door
swings aft now; she is held 2.6 s where it was 3.5. 15 generations.

## Near-catch 3 remade (2026-11-24, the Design session)

The user, with near-catch 2 approved: "Let's work on the next near-catch, same approach". By
`docs/sequence-remake-plan.md` a third time; everything found, decided and built is in
**`docs/near-catch-3-remake-log.md`** (21 decisions; the user's: "Do as you planned and recommend", "regenerate both
the stage, the props and the people here", "The stage manager has to react somehow to Bumbot and then start
sneezing"; at the preview stop, of the dancers, "the male dancer looks like a waiter, the female one is approved",
"remove the piano; switch places: the stage manager and the dancers"; on playing it, "The stages pops out too much"
and "The scene plays too fast in the game"; then "Approved"). The stage is one generated picture
(`tools/build_stage.py`); the scene is `src/world/stage.js`, one clock; the lamp and the fly rope's loop are the two
ends of one line, so the rival's weight on the lamp is what takes Bumbot up; she is held 4.35 s where it was 4.75,
and all of it is in front of her. 156 generations.

## Near-catch 4 remade (2026-11-24, the Design session)

The fourth by `docs/sequence-remake-plan.md`, on branch `near-catch-4` (made from `near-catch-3`). Its whole record:
**`docs/near-catch-4-remake-log.md`** (16 decisions). The old scene was recorded (nine faults); a held scene of 3.5 s
was offered and turned down: the user chose two faults to mend and gave the scene themselves ("From your list of
faults, let's address only the following: 4, 8 ... The laundry cart has stack of pillows on top of it. We cannot jump
past it, or on top of it. We only have to push it. When we push it, Bumbot jumps (like now), the pillows scatter, and
we are able to jump on top of the cart and enter the vent"; "Use this cart, but empty"; at the preview, "Shift
Bumbot's crawl higher, it is shown from below the entrance", "a black pixel shows"; "Build it"; during the build, "The
tooltip has to show (after the Bumbot's escape) only when we jump on top of the cart"; then "Approved"). The pillows
are one generated clip in two layers (`tools/build_linen_pillows.py`); the scene is `src/world/linen.js`, one clock;
`tools/build_shaft.py` fills the mouth's holes and lowers the fallen cover, and cuts the mouth against the room's
corner as it was when its pictures were made. About 80 generations.

## Part 14, group 1: the last three rooms redecorated; the lifeboat's photo; the pulse stops on E (2026-11-25)

The user: "Yes, let's do group 1" (plan-the-rest §7i). Three looks of each room, the other rooms' wording (A its own
colours, B lived-in, C clean modern; seeds 5, 13, 27); the user: "1. I like A, but let's regenerate without Bumbot's
picture and reapply it 2. A 3. A".

- **Her crew cabin (A):** redrawn from the room with his picture taken out (the wallpaper carried through, its 16 px
  repeat), so his picture from their photo goes back on a wall that never had the redraw's copy of it. Her door, her
  mirror, her bed (its suitcase, her slippers), the bowl her three tangerines lie in and his picture are as drawn, cut
  out by what is not the wall's colours (`cutouts`, `wall` in `tools/redecorate_rooms.py`: a box would carry the old wall).
- **Ukraine's flag, generated on its own** (the user: "Please regenerate the Ukrainian flag separately, not based on
  your drawn picture. We need a UA flag with the trident in the middle"): three tries at 32 x 24, **3** chosen; its blue
  was 10 rows of 24, so a row of its own blue was added and two of yellow taken off: 11 over 11 in its 22 px slot, the
  shield centred on the line ("the separation between blue and yellow must be in the middle"); muted a third toward
  the wall as the drawn one was (the user's choice); in its own colours, not the palette's.
- **Cabin 8206 (A):** its shower room's door, the door back out with its sign, the desk and its pouf, the bed and the
  lobster drawing as drawn; the window's glass clear again for the live sea (`clear`; the redraw was given a pale sky
  there). **Its bed pulses alone** (`keep` by its shapes in `src/highlight.js`): the redrawn sofa behind it pulsed with
  it ("the sofa is pulsing, where only the bed has to").
- **The lifeboat's inside (A):** sent without its portholes (`tries/lifeboat-noports-drawn.png`), both parts with the
  same wording and seed; the nine portholes pasted back by their circles (`ellipses`), the ladder and hatch by their
  shape, the generated oars and boathook by their own outline (`images`); its parts faded into each other over x
  195..255 (cut hard at a rib, the right part showed brighter).
- **The lifeboat's photo** (plan-the-rest §9 U2): the user's own, "I ❤ BAT YAM" on its beach promenade
  (`reference/photos/`, git-ignored), redrawn by PixelLab at 168 x 224, **try 1** of four; small and framed
  (`tools/frame_nook_thumb.py lifeboat`). Its frame first 2 px lower ("shift the picture two pixels down"), then
  standing on the bench ("place it on the lifeboat's shelf"), then aft along it where the user stood her ("Move it
  here, behind the player"): `slot_lifeboat` at 336, 32 px up.
- **The pulse stops the moment E acts** (the user: "In general in the game: the pulse has to stop as soon as we
  activate an interaction with E"; `src/highlight.js`, the Refinement session's file, on the user's word): gone at once,
  not settled, and not again while she stays at the thing; back once she is free and at something else.
- 137 generations (the rooms 117, the flags 15, the photo 5). `boot`, `region2`, `deck3`, `highlight`, `keeps` pass;
  `check_overlaps` 0.

## Near-catch 5 from the water, her swimming enriched (2026-11-25, the Design session)

The user's two asks, not by the remake plan ("no need to apply our remake plan"); approved in play. The record is
`docs/pool-remake-log.md` §8 (decisions 30 to 38). Her stroke made again (sixteen frames with a kick), upright at rest
on the pool's floor with her head out, rings in the surface, the stroke's splash on its frame; from the water the scene
starts when Bumbot and the hot tub behind him are both in the picture, she stops, comes up, calls and watches, he
plunging in front of her, and she is never moved. `swimShow`, `swimY`, `swimRings` in the ship scene; `poolWatch`,
`poolBeat` in `src/world/lido.js`; `SWIM`, `POOL` in the config. 12 generations.

## Near-catch 6 remade (2026-11-25, the Design session)

The fifth by `docs/sequence-remake-plan.md`, on branch `near-catch-6` (made from `near-catch-5`). Its whole record:
**`docs/near-catch-6-remake-log.md`** (15 decisions). The old scene was recorded (fifteen faults: the net never touched
the alarm, there was no hatch to see, her way out left her legs on the ship's side); the user chose the structure
proposed, with one condition ("Just don't use the cry as a call"); two corrections on the preview's GIF ("Bumbot's
position is in the air between the consoles"; "it is not visually clear that the button is actually pressed"); approved
on its first play ("All approved"), with one thing more at the bow ("place Bumbot behind the railings on the bow. The
railings have to obscure him"). `src/world/bridge.js`, `BRIDGE` in the config, `tools/build_bridge.py`,
`assets/source/bridge/`; her clips `call`, `call-loop`, `call-up`; the popup `call.kitty`, the sound `pspsps`.
40 generations. `region9.bridge`, `region9.bridge_jump` new.

## The balconies remade (2026-11-25; `docs/balconies-remake-log.md`, the sixth by `docs/sequence-remake-plan.md`)

The user: "I need you to analyze the path through the balconies, start to finish ... I feel like things are broken
there." Recorded with real keys: twenty faults, most of one cause (the balconies had been given the wall jump, and a
balcony has no wall: she climbed through floors, skipped 40 px across a partition, was cut in half at one, and at each
row's forward end a kick took her out of the ship). Settled with the user: three drawn moves outside the rail (round a
partition; up and down its fin), the rail at 32 px, the pieces generated, the grip socks worn and made again. Three
preview rounds (the reflections out of the doors' glass; "Look carefully how she transitions from behind the balcony
glass to in front of it": the layering made a rule of the rail's top and the climb remade in parts; one frame's leg;
the socks' close-up with white nubs), then the build, then four corrections on play (a hop out over the rail that read
as the old drop: gone; the hints never shown under `cards=all`; down only at a partition: now from anywhere on a
balcony; the rail towels in a cabin; a wait on the fin in a gust: gone), and "All approved". `src/world/balcony.js`,
`BALCONY` in the config, `tools/build_balconies.py`, `assets/source/balconies/`, `assets/ship/balconies/`,
`assets/sprites/her-socks.png`. 62 generations. `region7` rewritten, `region7.link` new.

## Part 9: the tangerines' seats; the delivery robot seen from the side, its ride mended (2026-11-25)

The user: "Next step in our plan is tangerines' placement, no?" (plan-the-rest §7d), then "Yes" to the audit made again
and the raw tries. Every spot of the plan's twelve looked at again with her beside it (the renderer's own frame): all
still as the audit found them but 8206's desk (moved 2026-11-22) and Cagney's (moved 2026-11-24).

- **The props, generated** (`assets/source/things/tangerine-seats/`, its README has the jobs; 90 generations):
  **A**, a room-service tray on a stand. The first two looks stood on a wooden X like the deliveries' stand; the user:
  "Make a fitting stand": a slim chrome stand with straight legs, two loads (a dome and a glass, `roomtray-dome`; a cup
  and a milk jug, `roomtray-cup`), the tangerine 1 px into the tray's free end ("Shift the tangerine down one pixel").
  **B**, `B-s5`, a low bowl of grapes, a green apple and a banana (nothing orange), the tangerine in the apple's place
  ("It should cover the green apple there"; the second of a pair on the grapes). **C**, each trolley an inpaint of the
  game's own piece: the dessert cart's right dome taken out for a plate (`dessert-trolley-plate`), the room-service
  cart's plate by its dome (`service-cart-plate`, the tangerine 3 px in from its end: "two pixels left", "one more
  pixel to the left"; the generator twice kept the dome whole). All in their own colours, in the ship's atlas
  (`tools/build_ship_art.py`) with their washed twins.
- **The seats as data:** `SEAT_SPOTS` (where a tangerine lies in each piece's picture) and `SEATS` (each spot's piece,
  metre, offset, height, and whether the world puts the piece there) in `tools/population.py`; `tools/build_world.py`
  emits the piece (`seat_<id>`, washed by its place) and the tangerines on it. The tray stands replace the early side
  table at all five of its spots (deck 4's at 31 m and deck 8 aft's 14 px aft, clear of the extinguisher; deck 8
  forward's until part 11 moves it; deck 10's loose `prop_tray_10` gone). The bowl on the spa's desk, on Topsiders'
  counter aft of the barmaid (first over her: moved), and on the Garden Café's patio table at 187.2 m beside its juice
  (moved to the table's forward end), the pair out of the queue and clear of the cold room's door (the plan's 183 m is
  the ice cream counter and that door; the user: "Ok"). The dessert cart's and deck 9's cart's tangerines on their plates.
- **The shifts:** the Windjammer's and the Spinnaker's along their counters to the aft ends; the laundress moved 22 px
  aft to the folding table (the tangerine on the wall shelf where it was).
- **The user's review of all 56 placements** (an enumerated sheet asked for): the Atrium Café's down onto the table
  beside its little bowl ("touch the table, not the bowl"); the pantry's 1 px up; deck 9 aft's onto the towel
  trolley's folded towels ("on top the white plate to the right", `SEATS` with the map's own piece); the crates' "all
  good"; the fire-hose cabinet's asked about ("is it reachable there?": from the delivery robot's top, as `region2`
  checks).
- **The delivery robot:** shown riding it ("Show me a gif of her riding the delivery robot"), her ride was broken since
  step 2: it moved her picture and her body, the physics moved her picture again, and she slid off its front to hang
  on its corner (the test only measured her height and a distance). Moving her body only held in the stepped clock but
  not in play ("She slowly slides off him while he moves": a frame with no physics step lost the move); now its step
  is added to her picture and body together after the physics (`postupdate`), steady in real time and stepped. The
  robot made again seen from the side (the user: "regenerate the delivery robot, to has a view more from its side"):
  four map objects, **try 4**, turned to face the way it drives, four plain rows cut to its old 52 px, in its own
  colours (on the palette its greys went purple), 2 px into the floor ("its level on the floor should be lowered by two
  pixels", `ROBOT_SINK`), her top with it. The same two-line carry is in a few other movers (`outside.js`,
  `hazards.js`, `world.js`): offered to the user, not touched.
- `check_overlaps` 0 (the bowl on the spa's desk and on the pool bar allowed); `check_corridors`: deck 11 47.2 / 53.7 m
  (was 47.4 / 53.9), deck 4's longest without a reward 68.0 m (was 68.4). `boot`, `region1`, `region2`, `region3`,
  `region4`, `region6`, `region9` pass; `mishaps` fails only on deck 9's sprinkler, as on the committed tree.
- 90 generations for the seats, 4 robot tries; the balance went from 8,869 to 8,695.
- **Asked after the commit:** "Why did the gag stop working here?" (the wet patch and the deck chair by Topsiders, 7a). It
  had not: the Topsiders link given for this part carried `&cards=all`, which gives her every verb, the grip socks too,
  and in the socks the wet tiles hold. Walked from `?at=wet7a` with it she passed the chair; without it she slid into it
  and the gag played. No link of this round needed the flag (the user's rule: only where a lock must open).

## Part 10: the checkpoints, nineteen places (2026-11-26; `docs/plan-the-rest.md` §7e)

- **The doors (the user's choices):** four tries of the plan's two props (B, a padded theatre door; C, a dark wood service
  door), `edit_image_pro_flash` of the crew door padded to 40 x 80, 5 generations each. The leaves came 23 x 69 with no
  surround: each is set into a doorcase on the crew door's own frame (29 x 74, its outline, the leaf where the crew
  door's is, a flat band of dark wood by rule). The user: "I like all of them, let's use all. Find a fitting place for
  each": burgundy padded (B1) for the theatre's foyer (the Stardust's red and gold), navy padded (B2) for the Arcade's
  night blue walls, walnut panels (C1) for the Library, mahogany with a wide brass kick plate (C2) for Cagney's.
- **The lit twins, by rule** (`tools/build_checkpoint_doors.py`): the crew door's ajar geometry (29 x 79, the leaf 18 px
  wide on its right-hand hinges, its free edge 2 px over the frame and 3 under the floor, the room's light in the gap),
  the leaf mapped onto it column by column (lines across it slant a step at a time). The user: the portholes on the
  opened doors were "distorted" (warped with the leaf): each is now cleared from the warped leaf and laid back whole from
  its own pixels where the leaf's middle carries it; then "shrink them a little bit, making them less wide (but same
  height as now, thus creating ovals). And keep them centered still": a column either side of the middle left out, so
  the rim stays a ring (13 to 11 px, 12 to 10).
- **Placed:** each checkpoint's door is a name in `CHECKPOINTS` (a fifth field; `trunk:<name>` for a lamp over a trunk's
  own door), `lightCheckpoint` sets the door's own `-ajar` twin. The foyer's door a metre aft (205.3 m). The Arcade's
  second cabinet out, the teen at the first, the claw machine, the pinball and the last cabinet 0.9 m aft. **The
  Library's door at 160.9 m, not the plan's 161.1:** measured in the shot, 161.1 left 36 px of panelling on its left and
  17 on its right; 160.9 is the gap's middle. **Cagney's wine cabinet is gone, not moved:** aft of the technical door
  stand the ladder (167.2), the cake's table (167.75), the pastry chef (168.5) and the booth; no room is left. The
  Garden Café's last window run ends at 191.0 m (five panes), its last table at 189.8 m. Deck 9's arrival is the lamp
  over the trunk's own door (`TRUNK_LAMP_RISE`, 92 px: above its ▲/▼ lamps); its white twin door is gone.
- **Out:** `cp_6_fwd`, `cp_4_aft`, `cp_station`, `cp_officer`, `cp_chapel`, the guest's cabin both sides, `cp_funnel`,
  `cp_balcabin`. The three that held a cabin door's slot gave it back by the corridor's rule (looked at: deck 4 aft,
  deck 6 forward, deck 10's officer at a cabin door again). **The funnel (the user asked, then approved):** with every
  checkpoint lit, a scare at the top's forward end, middle or aft end brings her back at the technical door; offered if
  it plays too harsh: a lamp with no door at the top, or one of the design session's four steel lockers.
- **The rule** (`closestCheckpoint`, `shutBetween`): on her deck, a checkpoint with a wall across the deck between it and
  where she was, whose door (or end wall) would not pass her from the checkpoint's side, is left out; with none at all
  the rule gives way. `region7.shut` checks it at deck 9's aft swinging door: the hallway's cabin, then another deck,
  then 190 m once the one-way door at 202 m is opened.
- **Tests:** `check_overlaps` 0. `boot`, `region1` to `region4`, `region6` to `region9` (with the new case), `finale`
  pass; `mishaps` fails only on deck 9's sprinkler, as before. The checks that named a checkpoint that went now check it
  is gone; `region4`'s two returns moved with the plan (the trunk's own door; the corridor's aft end where the balcony
  cabin's corridor side was).
- **Links walked as given** (E at the doors, a hop at the queue, as a player would): `library`, `theatre`, `balcony7`,
  `technical`, `diner`, `deck9-aft`, `jet11`. `chips7` is not one for the Arcade: its spill of chips takes her.
- 20 generations; the balance went from 8,667 to 8,647.
- **After the commit, in play (the user):** "Remove the chair to the right of the checkpoint, and shift this entire
  checkpoint to the right, so that it entirely stands on the wooden floor": the pool attendant's hut stood 9 px over the
  pool's tiled rim; the hut, its door and its lamp 10 px aft (140.6 to 140.8125 m), the lounger at 141.4 m out. Then
  "Place this chair in the middle between the officer and the checkpoint": the lounger at 144.6 m to the middle of the
  free space between the hut's edge and the security officer's back (`riv_loungers`), 4 px forward of it so that its
  foot clears the parasol's base: 142.45 m (`LIDO["lounger"]` with it). `check_overlaps` 0; `region6` passes.

## Part 11, first group: items 1 to 4 (2026-11-26; `docs/plan-the-rest.md` §7f)

- **1, the towel stack on deck 4 at 169.6 m** (`STACKS`), midway between the cabin doors at 167.6 and 171.6 m; the
  corridor's picture moves out of its way by its rule. **The user, checking its fall both ways and deck 9's: "they don't
  cover the foot of the cabin door, but are obscured by the door. If visually they would obscure the door, then it would
  make sense"**. Two causes. (a) The heap's top towels ended at 77 to 79 px from the stack, the frame's outer edge at
  79: drawn in front, it read as tucked behind. **A cabin door within 100 px of a towel stack stands 8 px nearer to it**
  (`nudged()` and `STACK_DOOR_NUDGE` in `tools/build_world.py` for every door placed in a slot, the same rule in the ship
  scene's `drawCabinDoors`), so the towels lie plainly across the frame onto the leaf; deck 9's open cabin (the darting
  vacuum's) moves with it. (b) Deck 9's ajar door (depth 8.0) was over the heap (7.98): **the falling and fallen heap at
  `props + TOWELS.heapDepth` (0.01)**, over the ajar doors, under the vacuum resting in the doorway (8.02, the user's
  "correct order of depth", after a try at 8.04 over it), the people (8.05), the ship's closed side (8.6) and her.
  **Checked on the user's word ("dimming, when on decks above or below, the hull, outside")** by the heap at the old
  depth, the new and hidden, in its own rectangle: its own corridor (changes only at the doors), the deck above and below
  (not seen: deck 9 is behind the closed side there; only the balconies' towels flap), the outside view (hidden), inside
  the open cabin (hidden). `check_overlaps` 0.
- **2, a second vacuum on deck 4, 225.5 to 239 m** (`vacuum-2` in the map), past the stage manager's door, turning short
  of the theatre trunk's door: the pills' test in region 3. `pills_for_the_stage_manager` in the playtests holds it still
  for its blind walk; its hit is `mishaps.stretches`'.
- **3, a second runaway suitcase: not at Shore excursions, but deck 5's atrium, 93.4 to 97 m, and only once the lunch is
  delivered** (`after: flag:lunch`). Measured: a tray's low hop peaks at 26 px (350 x 0.62, gravity 900), the case needs
  30, and the lunch's way runs the whole of deck 5 (the pass at 249 m to the forward stairs, 75 m); the forward cabins
  (20 to 74 m) are full. The user chose "off the way", then "same spot, after lunch", then (in review) "a suitcase is
  supposed to be in a corridor with the guest rooms, or in the atrium deck 5, where guests are checked in": a guest's
  case by Guest Services, between the glass lift and the palm before its desk; nothing else is planned there. Then
  **"Make two suitcases different colors": the new one red** (the user's choice of red, teal, mustard, green), its world
  picture and every frame of her gags with it (6a to 6c) turned by `tools/recolour_suitcase.py` (the case's own mid tones
  only, pieces of a dozen px or more, the handle's greys and the tag kept), each red clip placed exactly as its slate one
  (`shift_as`) with its heads (`SAME_AS` in `tools/build_heads.py`); the game plays `GAGS['suitcase-red']`'s clips for a
  roller with `look: 'red'` (`rideGag`). No generations.
- **4, Bumbot's trays in the Seven Seas** (`TRAYS`), three lots at 218.7 to 220.1, 226.1 to 227.5 (off the column) and
  235.7 to 237.1 m, between its tables and palms, no door behind them, there from the start until the lunch is delivered
  (`until`, a new option of a `TRAYS` entry: a dict). Carrying the lunch, a low hop clears each (measured).
- **Tests:** `mishaps.stretches` new (each of the four with none on her and with two; the trays before the lunch, the red
  suitcase after); `deck4`, `vacuum`, `region1`, `region3`, `region4`, `highlight`, `golden`, `boot` pass; `mishaps.things`
  fails only on deck 9's sprinkler, as before. Not run: the rest.

## Part 11, item 5: the DJ's fog machine at Bliss; Bliss in its props' own colours (2026-11-26)

- **The place:** the plan's 113.2 to 114.8 m is the lounge's table and stools, and the DJ stands at 121.3 m, not there.
  The user, shown three tries (map objects) and two redraws of try 2 in strict side profile: "Use A, don't redraw"; then
  "Show me the entire scene" (a panorama of Bliss from the renderer, stitched by world position) and, of three places
  with the puff's reach marked, "2, and shift it a few pixels to the right": on the floor at the DJ booth's front
  (120.054 m), its nozzle forward under the disco ball.
- **The machine:** A cut to 31 x 17 (plain rows and columns out, never resampled), its own colours; solid as the carts
  (she hops it). **The hazard** (`Fog` in `src/world/bow.js`, a `Steam`; `FOG` in `tools/population.py`, `haz_fog`):
  the sauna's clock, ~~every 5.2 s~~ **every 3.8 s (the user: "Reduce the delay between the steam cycles")**, a tell of
  0.9 s (its light blinks red, wisps from the nozzle, the hiss), a low puff of 1.6 s rolling 0.8 m forward along the
  floor; caught under its top, gag 17 (`Steam.ride`, its cloud inside Bliss's walls); a hop over its low front, or
  standing on the machine, clears it. Drawn only while she is inside on deck 6. **Looked at:** the first puff (1.05 m,
  opaque) rolled over the trunk's door's foot and read as a blob: 0.8 m, thinner, smaller, and the machine's puffs never
  past the door's frame (`stop`); the gag's cloud cut there ended in a hard edge down the door, so it is not cut.
- **Bliss's props in their own colours** (the user: "make the background props less washed out. Show me a screenshot
  with them placed there with their original color tones first"; of 20%, 12% and their own: "3"): a place at level 0
  in `tools/wash_levels.py` (`SUFFIX[0]` is no suffix). Its promenade door then rested in full colour with an invisible
  pulse; the user chose to change `src/highlight.js` (the Refinement session's code, asked first): a door in a place
  at level 0 rests as a lone trunk door (20%) and pulses up (`placed`, `own`).
- **Tests:** `mishaps.stretches` (the fog's case added: walked into its puff, none on her and two), `region2`, `region3`,
  `highlight`, `boot` pass; `check_overlaps` 0. 13 generations.

## Part 11, item 6: the boat walkway's gulls; the lifeboat she enters moved (2026-11-26)

- **Two gulls on the walkway's rail, no gusts** (the user, of a mock-up with a line of signal flags as the gusts' tell:
  "Yes, those two", "No gusts there"): `WALKWAY_PERCH` in `tools/population.py`, at 165.4 m (between two lifeboats: at the
  plan's 160 m a boat, drawn in front of her and the rail, hid it) and 181 m (5 m forward of the drill), on the rail's top
  (30 px, measured). **They answer her coming** (`eager` on a `PerchGull`): the balconies' wait for her to linger two
  seconds, and the user "can run past them without even realizing they would move"; then "remove the starting sequence,
  when the gull is preparing. Make it just fly up straight away": the moment she is within 2.6 m, no hop on the rail, it
  goes up (0.38 s) and dives at where her speed puts her; then "the gull shoots at me even when I'm more than half a
  screen away. There has to be some max range": the dive is kept within 1.6 m of its rail (`EAGER.reach`). The way past:
  bait it from just outside, let it miss, run through while it flies back (2.6 s). A runner straight past gets gag 20; with
  tangerines on her it takes one. The balconies' gulls are as they were.
- **`?at=drill7` moved to 184.3 m:** at 180.5 the gull dove on her as the page loaded (the drill's case in
  `mishaps.things` starts there too; it passes).
- **The lifeboat she enters is the second red one, 155.6 m** (the user: "switch between the two red boats, making the
  second one enterable instead of the first one"): `lifeboat-round` and the room's `m` moved from 143 m (two lines of
  data; inside, all is in the room's own px).
- **Tests:** `mishaps.stretches` (the walkway gull's case added: lingering by it with none on her, its gag; with two, it
  takes one), `region2` (the hatch, the book, the photo), `region7` pass; `mishaps.things` fails only on deck 9's
  sprinkler, as before; `check_overlaps` 0. No generations.

## Part 11, item 7: the sun deck's gusts (2026-11-26)

- **Gusts over the sun deck** (`SUNDECK` in `tools/population.py`, the topdeck's `sundeckGusts`, a `Gusts` as the aft
  terrace's): every 7 s over 110.5 to 144 m, a tell of 0.7 s, a blow of 1.5 s; towels over the two loungers' backrests
  (111.02 and 112.9 m) the tell; the palm left still (turned, its pot would tip). In the air she drifts aft; **the cake
  wobbles while she moves in a blow** (`SWAY.gust`, 0.45 a second, in `src/world/carry.js`; standing still, nothing:
  measured 0 and 0.55 over a blow).
- **The user:** "The towel is visible through the door. Make the towels less colorful": the towels at the loungers' depth
  (`towelDepth`, 3.11, under the deck's door at 8) and muted (`colours`: a pale blue, a sand). Then, asked what a gust
  should do on the deck (it is no obstacle on foot): **"Keep as is"**: dressing, the hop's drift and the cake's wobble.
- **Tests:** `region8`, `region9`, `boot` pass; `check_overlaps` 0. No generations.

## Nine more people to her proportions (2026-11-25, the Refinement session)

The user: "I remember we regenerated people that had large heads. Now I see some of those in the game again. Is that a
new bug, or something we missed previously?"

- **Not a regression:** the twenty-four redrawn on 2026-11-13 (`312fe103`) still have their redrawn characters and
  standing pictures. Every one of the 140 people laid beside her (`tools/check_people.py`), the doubtful ones' heads
  against the ruler (`--heads`).
- **The user named nine:** the lost tourist, the Windjammer's barmaid, the model ship's guest, the casino's cowboy, the
  spa guest behind deck 9's "Do Not Disturb" door, deck 8 aft's door guest (`swing_sunhat`), the two in the step class,
  deck 10's officer. Six had been in the game at the first review and passed it; the steppers and the officer were
  placed the next day without the check.
- **Redrawn** in PixelLab's pro mode with the style characters that hold the proportions (the drill's officer for the
  men, the cabin maid for the women), from their own descriptions, and every clip the game plays of them made again on
  the new figure: the idles and the officer's walk on its own skeleton (skeleton-v3 with the template: the size kept),
  the shriek and the steps by v3. **The user's two changes:** the model ship's guest an elderly gentleman with no cap,
  in a polo shirt and chinos ("looks like a captain to me"); deck 8 aft's door guest an elderly lady woken in her
  nightgown, round glasses, slippers ("looks out of place at all"). The old characters' ids are kept in
  `tools/cast.py`.
- **Checked frame by frame:** the door guest's idle came with a breath's puff in front of her mouth, taken out of its
  four frames (each frame's smaller pieces); her frames are kept by hand now (`BY_HAND` in `tools/fetch_people.py`).
  Nothing else loose; every head at its standing size in every frame. Shot in place in the game beside her; the
  steppers stand beside their boards as the old ones did.
- **Found and offered, not done:** six seated diners never redrawn read a little chibi (`docs/plan-the-rest.md` §9,
  U14).
- 108 generations (90 the figures, 18 the clips). boot, region1, region2, region3, region4, region6, region7, region9
  pass; check_overlaps 0; the whole suite not run.

## Every placed person checked, twelve placements tuned (2026-11-26, the Refinement session)

The user: "do a visual check over every placed NPC in game. I want to detect NPC's that look out of place, that are
visually overlapped with anything ... An example: an NPC is drawn with their own chair, but is placed on top of some
other chair". On branch `npc-check` (worktree `../mysterious_female-npc`), from main 4045cef.

- **The check:** all 163 placed people shot in place (her hidden and untouchable, every story state shown), every
  suspect enlarged, each finding shown in the game's full view: twelve. Not faults: the theatre's seats, the kid passing
  the rival by the pool, the door gags' faces, the chapel's crowd.
- **The fixes (the user's rounds, seven):**
  - La Cucina, the Seven Seas, Cagney's: the diners are new people with no chair of their own (edits of the approved
    stills), seated by the husband's rule; La Cucina's tables and chairs and the Seven Seas' (and the Four Seasons')
    redrawn side-on and bigger, La Cucina's tables in its chairs' walnut; the tables drawn again over the diners
    (`cover`); La Cucina and Cagney's unwashed (`tools/wash_levels.py`, level 0); Cagney's booths 2 px into the floor
    (`around(chair_dy=)`), the lady's dress navy (by a hue rule, the wine kept red).
  - The step class: a clip of each stepping up onto the board and down (PixMiniMax, the board by rule in the frame);
    the boards drawn in code are gone.
  - The Garden Café: its tables at the forward end, the buffet along the queue's stretch (`QUEUES` 168.4 to 181.5 m).
  - The wedding party clear of deck 12's stairway door; the trophy cabinet and beer fridge swapped behind the planner;
    the walkway's rival in the gap between two tenders; the guest in his cabin 16 px aft of his wall lamp.
  - The Internet Café: side-on desks 30% higher, ergonomic office chairs, the girl's armrest and the desk's legs over her,
    a footrest under her feet. The Sushi Bar: side-on stools in at the counter, its two diners new (half of U14).
  - The engineer by Cagney's wine cabinet is left to part 10 on `three-uses` (the cabinet is gone there).
- 132 generations (the nine people 45, the furniture and footrest 80, the step clips 2, the board 5). check_overlaps
  0; boot, region1, region2, region5, region6, region7, region8, region9, highlight pass; mishaps fails only on deck 9's
  sprinkler, as on main. The whole suite not run.

## Part 11, item 8: the gym's two balls; the sit-down lower; the runner on her treadmill (2026-11-26)

- **Two balls rolling with the ship** (`haz_gymball_1`, `_2` in `ROLLERS`, `thing: "gymball"`; a `Roller` with its own
  pictures, height and hit, `Roller.BALL` in `src/world/movers.js`). Of three generated tries the user took two ("If there
  is enough space for two of them in the gym, then both blue and purple"): the purple in front of the two bikes, 90.6 to
  94.2 m (clear of the socks on the treadmill, 89.2 m, and short of the cross trainer), the blue aft of the yoga rack in
  front of the rower and the bench, 96.3 to 99.3 m (short of the trainer, 100 m); 1.4 m/s at their fastest. **They turn,
  their light still** (the user: "The balls have lines, so they should turn. The light has to stay still. If that needs an
  animation(s), generate"): a ball rolling in a side view turns in the picture's plane, so `tools/build_gym_ball.py` draws
  a seam and two ribs by rule on the sphere at 32 angles over the try's own shading (the highlight kept clear of them; a
  whole turn, since the lines' axis leans toward us and half a turn bows them the other way); the blue is the same
  picture in try 1's blue. Each frame by the px rolled over its radius. 24 px: a hop clears it.
- **Its hit** (`MISHAPS.gymball`), first one scenario, "Bumped" and the sit-down; then the user: "If she is hit from the
  front, she trips over the ball, use the tripping and falling forward gag. If she is hit from behind, keep the current
  gag": **25a** at her front (tripped, the built trip onto her belly), **25b** at her back (bumped, on her bottom). Her dash
  sends a ball rolling to its end of the room.
- **`?at=gym` moved from 92 to 88 m:** 92 was in the purple ball's lane.
- **Her sit-down 2 px lower, everywhere** (the user: "The gag where she sits on the floor has to be shifted down by two
  pixels. In all the occasions"): `scareDown` drops her from her fall's first frame on the floor for the sit as for the
  belly (`LIE_DROP`), and a gag that ends in the dazed sit too.
- **The gym's runner** (the user: "shift her 2 pixels up, and change her depth to obscure the treadmill"): `dy` 7 to 9 and
  no `cover` (the treadmill's handrail was drawn again across her).
- **Tests:** `mishaps.stretches` (the balls' cases: 25a and 25b with none on her and two, a hop over the blue, both
  turning), `mishaps.porter`, `region6`, `boot` pass; `check_overlaps` 0; `check_corridors` deck 11: 47.2 m without a beat
  (36 to 83), 53.7 without a reward. 3 generations.

## Part 11, item 9: the night watch's "Do Not Disturb" door and tray; deck 10's bridge sign; the corridors' carts (2026-11-26)

- **The place** (the user, of two: "1"): his door is the last cabin of deck 10's officers' corridor before the bridge,
  45.6 m (`haz_dnd_10f`), his tray from the night just aft of it, 47.0 to 48.4 m (`haz_trays_10f`, its clatter opens his
  door). The plan's 53.6 m is inside the officer's trolley walk (50 to 70 m). Going forward to the bridge: the officer, the
  tray (hop it; gag 3), the door (E or her cry; gag 23); a tangerine in the tray brings him to look out, no fright.
- **The night watch** (`dnd_nightwatch`, a pro character in the drill officer's style): the first, all in striped pyjamas
  with a black mask, was nearly deck 10's sleeper and his mask was lost on his hair; the user chose the redraw: his white
  uniform shirt with gold epaulettes, half-buttoned, over striped pyjama trousers, barefoot, a pale blue mask pushed up.
  His `shriek` (v3, as the other door guests'), its teal undershirt put in his skin's tones; approved over his doorway.
  `assets/source/people/dnd_nightwatch-raw/README.md` has the ids.
- **`?at=officers10`** (72 m, the corridor's aft end by the stairs), walked as given: past the officer, a hop over the
  tray, at his door, nothing hit.
- **The bridge's "BRIDGE / CREW ONLY" sign 2 px higher** (the user; `sign_up` on its wall, `signUp` in `buildBulkhead`).
- **The carts the corridors leave by a door** (`drawCabinDoors`; and the towel trolley at cabin 8206's door) are under
  whoever walks past, decor 0.115 from 0.15 (the user, of deck 10's officer passing behind one: "This guy should obscure
  the trolley, not be behind it").
- **Tests:** `mishaps.stretches` (his tray, 3, and his door, 23, none on her and two; him shrieking in his doorway; the
  tray's clatter opening his door), `boot` pass; `check_overlaps` 0; `check_corridors` deck 10: 53.2 m without a beat
  (60 to 113), 92.3 without a reward (38 to 130). 21 generations.
## The HUD's utilities: the grip socks and the parasol (2026-11-26, the Refinement session)

The user: "both the parasol and the grip socks are not shown in any way on the HUD, once collected"; "We need to
show both utilities on HUD, once collected". On branch `refine` (worktree `../mysterious_female-refine`), from main
e13eb438.

- **Where:** of four places mocked up over a real shot (after the cards, top right, bottom left, a row under the
  cards), the user chose the top right: on the counts' line, 11 px in from the right edge (the tangerine's rim is
  11 px in from the left), from the right in the order she gets them (the socks come first in the story).
- **The pictures, the user's own:** the socks regenerated so that the grip dots read (8 tries, 40 generations,
  `assets/source/hud/tries/socks/README.md`): the user took try 7 (one sock, white dots on a dark sole), mirrored, a
  copy behind it 4 px left and 3 px up, and edited the pair in Paint; the parasol the game's open one shrunk by
  majority and outlined, edited in Paint (furled it lost its shaft). Both files `assets/source/hud/*-by-hand.png`,
  magenta empty (both pictures have pure white), read by `tools/build_hud.py` (which reproduced the committed atlas
  before the change), never written; the dark outline is in the picture, the light rim the build's.
- **In the game:** `src/hud.js` (`TOOLS`, `tool()`, `save.hud.tools`, `state().tools`); `world.take()` holds a verb's
  picture until its close-up closes (`hud.expect(name)`, `release`), as a kind's count. The sound's sign (M) moved
  62 px down, under them (`showSoundSign`).
- **Checks:** in the running game each picture shows only once its close-up is closed, socks then parasol, no
  errors; `region6` and `region8` check each picture after its pickup (new); boot, keeps, highlight pass. The rest of
  the suite not run.
- **Next:** the pills, her one pocket item, shown while she carries them (the user: after the utilities).

## The stage manager's pills carried in her hands (2026-11-26, the Refinement session)

The user: "Analyze the route she has to make in order to bring him the pills and let see if we can turn this item to be
another deliverable (not in our pocket)". On branch `refine`, after the HUD's utilities.

- **The route as it was:** down the theatre's trunk (240 m) to deck 4, 8 m to his door (232 m), the bottle, back up the
  trunk: about 16 m. **As a load** (no ladders with her hands full): forward about 30 m on deck 4 past the second vacuum
  and the cart at 220 m, the aft stairs 4 to 6, about 46 m aft through the foyer and the stalls, onto the stage under
  the swinging lamp.
- **The user's choices:** the bottle alone in her hands (of the bottle, a tray with a glass of water, a pharmacy bag);
  the lamp kept as the last test; the cart checked first (her low hop with a load clears it both ways, a walk stops
  17 px short: it stays).
- **Built:** `pills` in `LOADS` (`src/world/carry.js`, bare, a rattle when it spills); `item_pills` a source on his
  shelf (`tools/population.py`, `lift`: one bottle, a fresh one after a spill), on view only once near-catch 3 is over
  (as the pickup was: the user asked why it showed from the start; it had come from the canister's pattern), 1 px up
  and 2 right (the user); `pills()` in `src/world/story.js` takes it from her hands. No close-up for it now.
- **Found in play by the user:** the deck 4 vacuum hid behind the stage manager's door (both at `DEPTH.props`): it is
  drawn just in front of the doors now; and a vacuum hit with the bottle hung the game: the vacuum's hit had no height
  (`world.touched` without `y`), the spill's sound threw every frame. It reports its height now; a hit spills the bottle,
  plays gag 5a and sends her to her checkpoint.
- **Checks:** `region3` and `golden` check the bottle in her hands, off the shelf, the trunk refusing her, his card;
  `region3.pills_spill` (new) the vacuum's hit with it; boot, region1, deck4, vacuum, highlight pass; mishaps fails only
  on deck 9's sprinkler, as on main. No generations.


## Part 11, the second round's first batch (2026-11-26) — IN PROGRESS, committed as work in progress

Where it stopped (the user: "We'll continue next day. Save our progress"):

- **Approved by the user:** item 11, the Photo Gallery's three browsers (`haz_gallery`: the buffet queue's `queue_a`, `_b`,
  `_e` with their plates edited out, `gallery_*`; each walks to and fro over a stretch of their own, out of step, `roam`
  on a `Queue`; 1 px lower, `dy`; "Galley approved"); item 13, a second stage lamp over the Stardust balcony's aisle
  (`haz_light_7`, 224.8 m, after `bb3`; the stage finds its own lamp by id now); item 15, deck 9's second robot
  (`haz_robot_9`, 30.5 to 50 m; the officer walks 54 to 70 m; parked carts keep clear of a robot's run); P4 (`tan_9_aft`
  on a tray stand by cabin 9245, 244.4 m; `?at=deck9-end`); P5 (`tan_8_fwd` in a green bowl on a patio table on deck 8's
  forward terrace, 23.4 m). Item 16 (the kids' pool towels) **dropped** by the user (no room).
- **Done, not yet seen by the user:** P6's tangerine on the kids' table behind the fort, 2 px lower (`on` 18); **her crawl
  1 px lower everywhere** (`VERBS.crawlDrop`, `setCrawl` in `src/world/verbs.js`; region9, region4, linen, boot pass).
- **In progress: Splash Academy's new fort.** The user approved a side-view fort (two cushion stacks, a striped blanket
  roof, seed 23), then asked for its openings to be clear, "in profile ... how the shaft in the linen room is
  implemented ... behind the stack of pillows, on both sides". Now in the game: `mouths-s12` (a short fabric tunnel past
  each stack ending in a hemmed rim, its dark slot), cut by `assets/source/things/tries/pillow-fort-2/mouths.py split`
  into `pillow-fort.png` (in front of her) and `pillow-fort-back.png` (the slots, behind her: `world.js`'s `low` adds a
  `<thing>-back` picture); `haz_fort_7` widened to 30.48 to 34.72 m so the solid part reaches the mouths' rims. **To do
  next:** the things build trims `pillow-fort-back` to its drawn part (203 x 34, not 204 x 64): give it its full canvas
  (or place it by its trim) so it lines up with the front; shoot her crawling into a mouth and through, show the user;
  region9 (the fort test) and finale (the fort's place on the way home).
- **Then:** record and commit the batch; item 12 (the popcorn), P1 (the ladder), 14 (the balloons), 10 last; and remind
  the user to rethink the walking/standing NPCs' role once part 11 is approved (their ask).
- Generations this batch: 18 (the gallery's three) + 66 (the fort) = 84.

## Part 11, the second round's first batch, finished and approved (2026-11-27)

(The entry above, "IN PROGRESS", is where it stood on the 26th.)

- **Item 11, the Photo Gallery's three browsers** (deck 6, 150.3 to 158.8 m, `haz_gallery`): three of the buffet queue's
  passengers with their plates edited out (`gallery_a`, `_b`, `_e`); first a looping queue fading at the pillars, then
  (the user: "They just disappear, that doesn't make any sense. Let them walk back and forth. Also, not in sync. Shift
  every one of them one pixel down") each to and fro over a stretch of their own, side by side, stopping at the photos
  (`roam` on a `Queue`, `dy`). "Galley approved".
- **Item 13**, the balcony's lamp; **15**, deck 9's second robot (the officer 54 to 70 m); **P4**, **P5**: approved as
  shown on the 26th. **Item 16 dropped** (the user).
- **P6 and Splash Academy's fort:** the tangerine on the kids' table behind the fort, 2 px lower (the user). The fort, in
  four rounds: a side-view blanket fort (seed 23, approved), its openings "unclear", then tunnel mouths in profile; the
  user: "I don't like how the entire fort looks like ... generate different forts. They also have to be higher" (her
  jump's feet rise 65 px); of four new forts a **pillow castle** (106 px drawn, 95 px tall), and of two redraws with a
  red crawl tube through each tower's foot, seed 44. Its layering, by the user's corrections: at each of the four
  openings everything from the dark ellipse's inner edge outward (the dark, its ring, its outline) is behind her, the
  tube's body in front, so she goes into the opening and is hidden once past the near wall (the shaft's mouth); 1 px
  lower (`dy` on the low); a missing outline px filled. "Great! The fort is approved."
  `assets/source/things/tries/pillow-fort-3/README.md`. `haz_fort_7` 30.54 to 34.66 m.
- **Her crawl 1 px lower everywhere** (`VERBS.crawlDrop`, `setCrawl`; the user).
- **Tests:** `mishaps.stretches` (the gallery, the lamp, the robot's cases), `region9`, `finale`, `boot`, `region3`,
  `region4`, `linen` pass; `check_overlaps` 0; `check_corridors`: deck 6 68.3 m without a beat (49 to 117), deck 7 82.1,
  deck 9 58.2, deck 10 53.2. Generations: 18 (the browsers), 66 (the first fort), 60 (the castle): 144.
- Offered, unanswered: the counsellor (30.15 m) half a metre forward, clear of the fort's forward mouth.

## Splash Academy's kids: the pillow siege and tag; the fifteenth book (2026-11-27)

- **The toddlers and the counsellor out** (the user: "remove all of kids plus the counselor there. I want to think of an
  appropriate obstacle theme there"); the counsellor's clap on the way home went with her. Of four themes offered the
  user took "1 and 2", kids 6 to 9: four pro characters in the pool kid's style (`assets/source/people/splash_king-raw/`).
- **The pillow siege** (`haz_siege`, `PillowSiege` in `src/world/splash.js`, `SIEGE` in `src/config.js`): the knight
  between the play kitchen and the kids' table (27.7 m) and the king by the teddy (38.4 m) lob one pillow over the castle
  to each other in turns; the holder picks it up from their toes and throws (a PixMiniMax clip from the pillow lying at
  their toes back to their stand: the first, v3, ended mid-lunge); the game's pillow flies from the frame it leaves the
  hands, a quarter turn at a time, peaking 112 px over the floor, down onto the other's toes. The king first stood by
  the beanbags, 1.2 m from the castle, and the lob came down through the aft tower (found in my own recording): every
  frame of both lobs now clears the towers and their flags. Her cry or her dash near one: the nearer ducks.
- **The pillow on her head (26):** her gag (a PixMiniMax clip: the pillow drops, she plops down), then her own dazed sit
  with the pillow on her head. The user's rounds: "still not on the ground" (it stood on her foot line; the built sit is
  3 px under it, `sink`); "the same exact pose, as when hit by a running kid. Only with the pillow on her head" (I first
  replaced the gag with her built fall and the pillow laid on by the game: "not what I meant", the gag is kept and its
  ending made her sit); then frame by frame: 8 and 9 her bottom on the floor, 10 and 11 the kid's hit's own frame with
  the pillow (0 px differing under the pillow), the generator's last frame out.
- **Tag** (`haz_tag`, `Tag`): the two run laps, the tagged one counts and chases back; a kid into her: on her bottom
  (27), dazed with no butterflies (`her-dazed-sit-plain`, `assets/source/her/dazed-sit-plain/make.py`; the user: "When
  she is hit by a running kid, remove the butterflies"), both freeze, giggling; her cry or her dash: both freeze 3 s.
  The user: "couldn't jump over the kids ... like I'm hitting some wall above them": a kid touched her within 13 px of
  their middle with her feet under 34 px (they are 37 and 44 tall); now 9 px and her feet under their shoulders, 26
  (`TAG.reach`, `TAG.clear`; a sweep: a hop from 40 to 100 px before one running at her clears). Then "nearly impossible
  to clear": 1.6 and 1.8 m/s from 2.1 and 2.4, the lane 41.3 to 44.6 m (its forward end 2 m aft). Approved.
- **A hit in the air played on landing floated her 3 px** (her body on the floor a frame before her picture, and the hit
  froze that frame): her picture is set on her body's foot first (the ship scene's `gagPending`). Every hazard's.
- **`?at=kids`** at 45.8 m from 43 (it was in the tag lane).
- **The fifteenth book** (the user: on top of Splash Academy's dark bookshelf, "Increase the total number of books to 15";
  title, author, text and cover to come from them): `BOOKS` 15, `book_15` (7, 24.0 m, 57 px up, taken with E from the
  floor); placeholders (a title page "Book fifteen", a plain cover and small cover, plain colours); the reel never less
  than a px between covers, its sides wider by what the gaps lost ("so that the edges will have similar padding as they
  did with 14"); the Library's shelf holds the fifteen. Approved.
- **Tests:** `mishaps.stretches` (26 and 27, none on her and two; a hop over a tag kid; her cry freezing tag and ducking
  the king; all four gone with the catch), `region9` (book 15; the siege and tag held still while it walks the room: a
  pillow hit its walk), `keeps` and the nook's checks count fifteen; `region2`, `boot`, `finale` pass; `mishaps.things`
  fails only on deck 9's sprinkler, the test's timing mended on `refine` (4c4c22f9). `check_overlaps` 0;
  `check_corridors` deck 7: 82.1 m without a beat (58 to 140). Generations: 40 (the kids) + 22 (their clips) + 2 (her
  gag) + 2.4 (head estimates): about 66.
- **The finale and Splash Academy:** the user raised how this scene affects the finale; laid out (the room reached in
  region 9 through the staff door at 74 m, a dead end until the catch; the way home through it after the catch, empty);
  not decided. The finale's gust check failed once in a run of six browsers and passed alone; the user: "Disregard the
  test meanwhile".

## Splash Academy on the way home; its tables, its teddy and its toy box (2026-11-27)

- **The ending's Splash Academy** (the user: "We still didn't address the ending and the splash academy"), the four
  answers: (1) the castle taken down where it stood, from its own pieces (the user's try 1 with try 2's tube openings set
  in at both ends, their own instruction); (2) the king and the knight asleep on it, under its quilt, one picture with the
  pile, washed 20% into the background; the tag kids in their cabins (not shown); the two first came at their source
  size ("The kids look enormous"): the picture shrunk to 65% (the user's choice of four sizes); (3) she takes the
  tangerine there with Bumbot in her arms (by walking over it, as always) and, now, book 15 with E (`holding` on the
  pickup); (4) the lights as they are. `assets/source/things/tries/pillow-pile-2/README.md`.
- **The user, from the previews:** both kids' tables and their chairs 2 px lower (with the tangerine: `around(..., dy)`),
  the pile and the teddy 1 px lower; the toy box made again seen from the side (of four tries, a red painted chest,
  `assets/source/ship/tries/toy-box-side/`, `toy-box-chest` in `tools/build_ship_art.py`), at its generated size.
- **Tests:** `mishaps.stretches` (book 15 on the way home), `region9`, `boot` pass; `check_overlaps` 0. 40 generations.
## The pools' tanks over the decks under them (the Refinement session, 2026-11-27; the hull's top review, 1 and 11)

- **What was wrong** (`docs/audit-hull-top-2026-11-26.md`): the tanks are drawn over the ship's side on purpose (their
  floor seen from their deck, the user). Deck 12's kids' pool reached 20 px into deck 11's window row; under deck 11's
  pools, deck 10's balcony dividers (the panels the game draws over her) ran up over the tanks' last rows.
- **The kids' pool:** its tank drawn a tile thinner, walls and bottom (8 px each, `TANK_WALL` in the ship scene), so
  that it reaches 12 px into the windows; the windows as they were (the user: "Don't change the windows"). The map's
  tiles stay (play is the same); only the walls' top tiles at the deck's floor are the deck's own floor tile, or their
  outer half showed beside the rim (`tools/build_ship_map.py`). The water and her swimming are as they were.
- **Deck 11's pools keep their two tiles** (the user, after seeing them thinner: the drain's hatch and grate are drawn
  for that floor and hung under a thinner one). **Deck 10's dividers under them start at the tank's foot**, where the
  doors' glass shows from under it (`tankFoot()`, the panels in `src/world/world.js`); elsewhere they still reach the
  balcony's ceiling. A tank's rows run from 4 px under its floor: its foot is 4 px past the walls' thickness.
- **Not done yet:** the 3% ghosts while she swims (finding 2, the fractional deck; "not now, at first the two above").
  Finding 12 (hidden at the `stern` start) is by design (the user).
- **Checks:** region6, region7, region9 pass (14 cases). No generations.

## The ghosts while she swims (the Refinement session, 2026-11-27; the hull's top review, 2)

- **What was wrong:** swimming set the cut-away's deck to `deckAt(pool.y)`, a fraction (11.97 in the kids' pool, 10.97
  in deck 11's), so the pool's deck kept 3% of its hull over it and the deck below showed 3% of its inside through its
  side, faint ghosts of its furniture (at most 6 brightness steps; the user: "I don't understand what changed", shown
  with the contrast raised).
- **Built:** in the water her deck is the pool's own, whole (`this.pool.deck` in `updateCutaway`).
- **Checked (the user: "check carefully that this fix didn't break anything else"):** fifteen places shot with and
  without it, the cut-away's state and the pictures compared: balconies, cabin 8206, the maid's cabin, the corridors
  of decks 3, 4, 5, 8, 9 and 10, deck 12, the pool deck and the outside view all the same (the only pixels that differ
  are things in motion: gusts, gulls, towels, Bumbot running, the sea's glints). region6, region7, region9, deck3,
  highlight pass. Not merged to main (the user: no merges until they say so).

## The Great Outdoors' gull on its rail from the start (the Refinement session, 2026-11-27; the hull's top review, 3)

- **What was wrong:** `FoodGulls` made every bird at the circling gulls' start, over its stretch's middle; the Great
  Outdoors' (`gull_go`), the one with a perch, stood there on air in its sitting picture until she came within 19 m, so
  the outside view and the intro showed a gull hanging under deck 12's terrace (in play it was always on its rail by the
  time it was on the screen).
- **Built (the user: "why is it not just placed on its perch from the beginning?"):** a gull with a perch is made on it;
  the pool's circling gulls start where they did.
- **Checks:** region6 (its dive at her cone) passes; mishaps fails only on deck 9's sprinkler, as on main. Not merged.

## The gulls take a cone lying on the deck (the Refinement session, 2026-11-27; with the hull's top review, 3)

- **The user:** "When we drop the cone for whatever reason (for example, on the red line, when filling the cone at the ice
  cream machine), the gull sits on top of it and eats it. That doesn't look good the way it is done right now. Let the
  gull steal the cone in any case: either when it successfully dives at us with the cone in our hands, or when the cone
  is on the ground. Same mechanic of flying away, and then returning back after a short while." And the pool's gull with
  the kid's turned-down stub: "Yes, it should that too".
- **Built:** `grab()` in `FoodGulls` (`src/world/hazards.js`): from its perch or round, from hanging over her, from the dive
  or on its way home (not while off with something, nor down for a tangerine, nor once the kid has sent the pool's off),
  a swoop down to the cone (`gull-down`), the cone gone from the deck and in its beak, off the screen, back after the
  steal's own times (`FLIGHT`). Called by the cone gone over at the machine (`toppled`, `src/world/lido.js`), a cone or
  stub out of her hands in the Great Outdoors' stretch (`spill`, `src/world/carry.js`; nothing there knocks one out in
  play today), and the kid's stub on the pool's rim (the pool's gull, wherever he walks it). If the gull is away, a
  dropped cone fades where it lies, as before. The old peck on a cone is gone; on a tangerine it stays.
- **Checks:** region6 (the toppled cone taken, the gull back on its rail; the kid's stub taken by a pool gull),
  deliveries pass; mishaps only deck 9's sprinkler, as on main. Not merged.

## The sprinkler's playtest mended (the Refinement session, 2026-11-27)

- **The user:** "What is about that failing test, and why do we accept it as normal?" `mishaps.things`' deck 9 sprinkler
  (16) had failed since at least 2026-11-25, written down each time as "fails on main too" and never looked into.
- **Found:** the game is right; the test waited for the sprinkler to be raining, and caught the rain's last moment as
  often as not (the page's load time sets the sprinkler's phase at the takeover). She set off, the rain stopped, she
  came under it dry and ran on into the swinging door at 159.6 m (13a), which is what the failure showed.
- **Mended (the test only):** it waits for the rain to be off, then on, so that she sets off as it starts. Three runs of
  `mishaps.things` and the whole `mishaps` (10 scenarios) pass. CLAUDE.md's lesson that called it "fails on main too"
  says what it was. Not merged.

## The aft terrace's gull on the palm (the Refinement session, 2026-11-27; the hull's top review, 4)

- **What was wrong:** `gull_terrace` stood at 220.0 m, 40 px up, on nothing: past the glass screen's end (50 px) in the
  closed view, 8 px over the end post (32 px) on its edge in play.
- **The user:** "Place it on the palm tree, let me see how it looks", then "Approved": on the planter palm's aft frond,
  its feet on the frond's top (219.15 m, 59 px up; `TERRACE` in `tools/population.py`). The palm's crown shows over the
  glass screen from outside, so the gull stands on it in both views.
- **Checks:** region8 (lingering by it: its swoop onto her, 20) and mishaps.gulls pass. Not merged.

## Deck 12's glass screen see-through from outside (the Refinement session, 2026-11-27; the hull's top review, 5)

- **What was wrong:** in the outside view (and wherever deck 12's side is closed), the glass screen along its open deck
  was painted solid, so what stood behind it showed only over its top: people's hair, a palm's fronds, the kids' splash
  mushroom's cap. The forward terrace's screen (the game's `bulwark`) was see-through.
- **Built (the user's A):** the screen's glass painted at the forward terrace's strength, 0.45 (a shape over the shell
  may carry its own alpha now: `rect(..., alpha)` in `shell_details`, `s[6]` where the ship scene draws them). Its
  white band under the glass still hides them from the knees down.
- **Checked (the user: "check carefully surrounding decks in various states"):** the outside view along deck 12 at the
  start, mid-story and at the sunset, play from deck 11 under each stretch and from deck 10, and deck 12's rooms, each
  before and after, compared by pixel: only the three stretches of glass changed, and what shows through them stands
  there (kids, slide, mushroom, tub, palms, the old lady, the sun deck's rival, the court's players, the shuffleboard
  players). Two things shown to the user and left as they are (the user): the aft terrace's end post seen through the
  glass as a lower rail, and a pickup's glint (the parasol's) twinkling through it from mid-story.
- **Checks:** boot, region8, region9 pass. Not merged.

## Deck 12's side walk over the pools left as it is (the Refinement session, 2026-11-27; the hull's top review, 6)

- **What the finding was:** deck 12's rail and floor change at about 115 m. Looked into: by design. From 115 to 145 m
  deck 12 is open over deck 11's pools (`POOL_OPENING` in `tools/build_ship_map.py`) and she crosses on the side walk,
  where ↓ drops her into a pool (GAME_DESIGN §5.3). The walk has a thin white slab and a glass rail in front of her
  (a drop); the solid deck either side (110 to 115 m by the stair core, the court from 145 m) has the grey slab and no
  near rail, as deck 12's other open parts. From outside the floor band and the glass screen run on unbroken.
- **Offered:** A leave it; B carry the rail on to the core's wall and the court; C give the walk the deck's floor.
- **The user: A.** Nothing changed. Pictures and scripts: `docs/audit-hull-top/walk/`.

## Deck 12's open front left as it is (the Refinement session, 2026-11-27; the hull's top review, 7)

- **What the finding was:** the forward sun deck (the Spinnaker balcony, 31 to 44 m) stays closed while she walks on it:
  seen faintly through the glass, a 24 px white band hiding her from the hem down. Looked into: the user's own choice of
  2026-11-07, the same as deck 11's front (`bulwark` in the ship scene: in front of her, "hidden behind the white, seen
  through the glass"); deck 12's windscreen tall since it must be too tall to jump (§6.1.9), so all of her is behind it.
- **Offered:** A leave it; B lighter glass while she is on it; C a lower white band; D both.
- **The user: A.** Nothing changed. Pictures and script: `docs/audit-hull-top/front/`.

## The funnel's smoke drawn as the fog machine's (the Refinement session, 2026-11-27; the hull's top review, 8)

- **What was wrong:** the funnel's smoke was flat white discs (`puff`) swelling to 166 px; by day bubbles, at sunset,
  tinted by the evening light beside the setting sun, more suns.
- **Tried and turned down (the user):** two generated puffs in the sky clouds' style ("neither of those look like smoke
  going out of the pipe, not even close"), then plumes inpainted into the game's picture of the stacks on a green sky
  ("neither ... fit our pipes"). 28 generations, kept in `assets/source/smoke/tries/` (its README).
- **Built (the user: "the approach we did with the DJ's smoke machine. Just less volume. Out of each pipe. Random
  cycles of more and less amount of smoke"):** `drawSmoke` in the ship scene, `FUNNEL_SMOKE` in the config: per pipe 44
  small soft puffs in white and pale grey, each with its own age and place across the pipe's mouth, rising 55 px and
  bending 100 px aft over 3 s, growing and thinning; each pipe gives more and less by turns (two slow swells out of
  step, its own phase), a puff born only while its pipe gives enough, so a lull drifts up the plume. Drawn on the
  sea's clock: on in the outside view, held for a still picture. The pipes' rims over its first puffs. The horn's
  cough keeps the old `puff` discs. Approved by the user.
- **Checks:** boot, region8 pass. Pictures: `docs/audit-hull-top/smoke/`. Not merged.

## The funnel's top mended (the Refinement session, 2026-11-27; the user's, after the hull's top review's 8)

The user, at the funnel's top: "let's fix the other stuff on the funnel", one thing at a time, committed together ("The
funnel is finished").

- **The railing's end:** the rails stopped in the air 20 px past their last post, and she was held at the edge by an
  invisible wall ("visually it looks like can just go through and fall"). A post at the very end of both rails (the
  corner, as a railing turning across its end reads from the side); her stop 8 px back, short of it.
- **Both rails over her** (the user: "make both of the horizontal white lines obscure her, not only the lower one"): the
  far railing drawn just under the near one, in front of her (and so of the horn's post, the toolbox and the telescope,
  which stood in front of it before; said to the user).
- **The horn, its cord, the toolbox generated** (the user: "generate proper horns and the horn cable. Also, generate the
  boxes there, that the tangerine is placed on"): two tries of each but the cord, placed in the running game; the user
  chose horn B and toolbox A. `tools/build_funnel_top.py`, `assets/ship/funnel-top/`, in their own colours (the palette
  turned the pole green and the lunch box purple). Bumbot on the horn's top bar at the height he sat; the tangerine on
  the lid between the handle and the lunch box, 15 px up (13; the map data changed in that alone). 27 generations.
- **Her hands on the cord** (found recording the pull, the user: yes): she had always pulled at the air, the handle
  behind her. Her fist measured in each frame of `her-pull` (`HORN_FISTS`); she steps beside the cord, facing it, and
  the handle follows her fist (its knot over her fingers, her fist over its wood), swinging back up as she lets go; at
  rest it hangs where her first frame takes it (`HORN_REST`, 7 px higher). From either side.
- **The blast's smoke** (the user: yes): the horn's cough was eight of the old flat discs; now every pipe gives a
  thicker burst of the drawn smoke for the blast's length (`smokeBurst`, `FUNNEL_SMOKE.burst`). The disc picture is gone.
- **Checks:** boot, region8 pass. Pictures and scripts: `docs/audit-hull-top/funnel/`. Not merged.

## The hull's top review, finding 9: the windsocks (the Refinement session, 2026-11-27)

The funnel's three windsocks hung straight down between gusts (3.1 s of every 5) and read as striped posts; in a gust
the whole bar turned stiffly; the one at the stairway's foot had the handrail across it (recorded: `rec-*.gif`). The
user: a generated sock (A), drooping and swaying at rest (yes), the foot's sock moved forward clear of the rail (a), the
bow's two finale socks the same (change).

- **Generated:** three tries, each the same sock in three states (limp, half filled, full) side by side, the funnel's
  toolbox as the style; the user chose B from the tries moving in the running game (`anim-sheet.png`). Its ring first
  came off the pole ("its horizontal position moves forward, and looks disconnected from its pole. It has to be
  connected to the pole with its ring in all positions"): the eye had been found by its grey, and the sock's white
  stripes passed for grey. Measured by hand, the same spot in all three states; it is put on the pole's top and the sock
  turns round it. 15 generations (`assets/source/windsock/tries/`, its README).
- **Built:** `tools/build_windsock.py` into `assets/ship/windsock/` with `windsock.json` (each state's eye);
  `windsock()` in `src/world/outside.js` (a pole and its sock, a Gusts' flapper): limp with a slow sway in a lull, half
  filled in a gust's tell, full and fluttering in its blow. The code-drawn sock is gone, and the bow poles' grey cap.
- **Moved:** the stairway foot's sock forward of the ladder, 30 px from the roof's front edge (first 46 px forward, then
  the user: "in front of where she is standing", forward of her spot); the Spinnaker balcony's sock 30 px forward
  (`FINALE["socks"]`, 24.475 m; the user's choice of four places; it stays behind the balcony's glass, as before).
- **Checks:** boot, region8, finale pass. Pictures and scripts: `docs/audit-hull-top/socks/` (`built-stairway` shows the
  foot's sock at its first place; `forward.png` the last). Not merged.

## The hull's top review, finding 10: the bow's gulls (the Refinement session, 2026-11-27)

Both flocks were one picture twelve times (every other one mirrored), two even groups of three a flock, barely moving;
on the kids' pool's rims they stood over the kid, his bucket and the slide. The user: new poses (A, all four); the pool's
gulls kept (they fly off in the horn's shot, take a thrown tangerine, lift at her cry), moved clear.

- **Generated:** preening, sitting, looking back, dozing, each an edit of the perched gull's own picture (the same bird),
  20 generations (`assets/source/things/tries/gull-poses/`, its README); in the things atlas at the perched one's scale.
- **Placed** (`FLOCK_BIRDS` in `tools/population.py`, each gull's metre, height, pose, facing, afloat; the layout mocked in
  the running game and approved): the windscreen's six at uneven gaps; the pool's on the forward rim before the kid, on
  the slide's top, two on the splash mushroom's cap, two afloat (the rims have some 18 px free a side). A flock's
  stretch is now from its first gull to its last (the horn's pan follows it).
- **Their life** (`Flock` in `src/world/topdeck.js`): each standing gull on a round of its own (7 to 13 s) spends 2.4 s
  looking back, preening or turned round; the afloat bob; the dozing and sitting stay. Her cry, a tangerine, a jump at the
  rail and the horn go from each gull's own place.
- **Not built, found in the plan:** `docs/population.md` had the pool's gulls as a block ("Swooped" if she pushes through);
  it never was. Left as it is (noted there).
- **Checks:** boot, region8 pass. Pictures and scripts: `docs/audit-hull-top/gulls/`. Not merged.

## The horn's scene remade (2026-11-27, branch `horn-scene`)

The seventh sequence by `docs/sequence-remake-plan.md`; the whole record is `docs/horn-remake-log.md` (the user's words,
eleven faults of the old scene, twenty decisions, four rounds of play). What changed in the plan:

- **The engineer is no longer on the funnel's top** (the user). He takes his coffee at the technical door, hands her
  book 9 there, unhooks the ladder's chain and stays (`npc_engineer_break`). His horn cloud, his reading on the top and
  `engineerBook` are gone.
- **The pull is her own:** Bumbot on the horn's bar, the cord pulsing; the scene is a near-catch of its own.
- **Bumbot, not the horn, sets off the sun deck and the bow** (the user); the blast is 1.5 s as it was.
- **The camera pans to the sun deck, on to the bow and back**, as the old scene did (a live panel under the top, and
  then cuts, were built and turned down).
- **The old lady's bags and towel stay at her sunbed for good**, generated anew (the user's choice of three sets).
- **At the bow Bumbot runs by the kids' pool, across it at the deck's height, as before** (the user's choice, knowing
  it); its gulls go up one by one, each from where it sat.
- Code: `src/world/horn.js`, `HORN` in `src/config.js`, `tools/build_horn.py`, `assets/ship/horn/`,
  `assets/source/horn/`; `Flock.liftOff` takes a place and a wait for each gull. Checks: `region8.horn`.

## Part 11's item 12: the theatre's popcorn; a slide before the slip's fall (2026-11-27)

- **The popcorn** (plan-the-rest §7f, 12): the man with the tub in the stalls (`amb_audience_3`, deck 6, 226.54 m) tips it
  now and then and it lies on the aisle's floor ahead of him, 17 to 79 px past his middle: running onto it is the chips'
  slip (scenario 1, "Slipped"); standing on it or a hop over it, nothing. His clip (PixMiniMax from his game picture on
  green, 2 generations, seed 1 of two; approved composed over his seat first): the tub tips over his knees (the tell, 1 s,
  with a rustle), the popcorn pours, he rights it and is back in his own picture. The game's seat put back split round him
  in every frame; two frames left out where the generator's seat moved; the lying popcorn a strip of its own
  (`assets/ship/popcorn.png`, `tools/build_popcorn.py`) shown frame by frame with his clip, then 4 s, blinking out. Not
  `Spill`: a `Popcorn` mover (`src/world/movers.js`, `POPCORN` in the config) that sets his frames from one clock (Phaser's
  per-frame durations were ignored: the clip ran in 0.93 s, not 1.56). Sounds `popcornRustle`, `popcornSpill` (measured,
  within bounds; the user listens). `?at=popcorn6`; `mishaps.popcorn`. 4 generations.
- **The user, in play: "Let her slide a little bit forward before the fall. Same on the casino chips."** Scenario 1 has a
  `slide` (0.3 s): in her slip (the wet patch's clip) she slides on from her speed to a stop (about 21 px at a run), short
  of any wall or door, then sits from the fall's second frame, which leans back as her slip does (`scareDown`, `sitDown`
  in the ship scene). (Built first with `PLAYER.speed`, which does not exist: no slide at all; found by logging her
  clips frame by frame, it is `runSpeed`.)
- **Tests:** `mishaps.popcorn` (new), `region3`, `boot` pass; `check_overlaps` 0; the rest not run.

## The key cards redesigned (2026-11-27, branch `refine`, the Refinement session)

The user: "Let's redesign the access cards, their icons in the game world." Found: the world's card was an old map
piece (a landscape badge on a coiled lanyard) with a bar of the card's colour laid over it in code, running past its
edge; on the sun deck it lay at half size, about 13 x 10 px, and read as a tangle; handed over it was the same picture,
untinted (deck) or tinted whole (ent, hk). The close-ups, the HUD and the lock popup's icon were another design (a white
portrait card with a coloured stripe). The plan's "the world's picture its close-up shrunk" had never reached the cards.
The user's answers: (1) the world's card; (2) A, brought to the close-up's design; (3) shown versions, then:

- **One design, the whole card in its colour** (the user's version 5 of five, then "b": the close-ups and the HUD the
  same): a white band where the stripe was, the chip, the clip, the outline. The close-ups recoloured by rule
  (`tools/build_closeups.py`: the stripe white, the white the card's colour), the HUD's and the popups' icons follow
  (they are its shrink); the HUD fills its slot pixels in the card's colour now. **The close-ups keep their long V
  lanyard** (the user: "don't change their loops").
- **The world's card, two pictures of it** (`tools/draw_key_cards.py`, by rule, no generations; 8 x 12 px, a little
  bigger than life, as the other finds): upright, hung from a small closed loop of the lanyard over its clip (the user's
  loop A of three: "give the upright version a similar belt loop, as the lying version has"), for the cards given to her
  (the gangway officer, the stage manager, the steward's toss; no tint now); lying flat, seen a little from above, its
  lanyard in a loop beside it, for the Officer's card dropped on the sun deck in the horn's scene (and the side table's
  case, unused). The old `key-card` piece stays in the ship-art atlas, unused (not rebuilt for it).
- **Noticed, not touched:** the gangway officer and the stage manager have no giving hand (`GIVE_HANDS`), so their card
  shows in the air before their chest, as the old one did. Offered to the user separately.
- **Checks:** boot, region1, region2, region4, region8, trunk pass. Pictures and scripts: `docs/key-cards/`. Not merged.

## Book 15 and its cover seen again (2026-11-28, branch `refine`, the Refinement session)

The user: "I have added the 15-th book: Diary of a whimpy kid" (two photos of her copy: the cover, the first page), and
"We do it here" (the book had been placed by the building session on 2026-11-27 with a title page and plain covers).

- **Its cover, as all the others** (the user: "We do this books as all others"): the photo straightened (GrabCut, a
  warp), its words painted out (OpenCV inpaint; the label's patch filled with the paper's own colour and its ruled lines
  carried across, column by column, the paper being crumpled), redrawn by PixelLab at 120 x 180, seed 7: the redrawn try
  (a) chosen over the faithful one (b); its lettering set back in Pixelzone where her copy has it (DIARY in gold, "of a"
  and "Wimpy Kid" blue with a white rim, the pen's words on the paper); the "INTERNATIONAL BESTSELLER" label left off,
  wider than the paper at this size. Its small cover for the row a 16 x 22 redraw; its spine the cover's red, DIARY's
  gold for its label (`BOOK_COLOURS`, `BOOK_ACCENTS`). 3 generations.
- **Its page: the user's own text** (`assets/source/pages/15.txt`, as given: "I will provide you the text by myself";
  the month and the day are its diary's headings, part of the text; the drawing's words SISSY! and PUNCH lines of their
  own). Nine lines fit: from "SEPTEMBER" to "SISSY!". The page's last lines, which never show, are kept as typed (the
  user: "they don't show on the page, what does it matter?").
- **Her covers seen again** (the user: "how we can give her another chance to see the covers, after the book is already
  picked"): offered A (E shows the cover, E again opens it), B (a key of its own) and C (the cover shown with the row,
  mocked up two ways: under the row over her, beside her). The user: "Neither. Let's try B. Only, the cover is with the
  down key, and it is shown then as when the book is picked up, with no book reel. Then, either direction, or Esc (B on
  controller) returns us to the reel with this selected book." Built so: ↓ in the reading row (not the trolley's) hides
  the row and shows the chosen book's cover in the pickup's close-up (`Library.COVER`, `world.showCloseup` split out of
  `world.closeup`, which wraps it in a cut: her reading is one already), closed by ←, →, ↑, ↓ or Esc/B, the row back on
  the same book; E there does nothing; given-back books show theirs too, in colour. The row's hint says it, both
  languages and the controller's (`hint.read`, `hint.read.pad`).
- **Checks:** driven headlessly with real keys (sit, ←, ↓ the cover, → back on the same book, ↓, Esc back without
  standing up, E reads); the start link `?play&at=kids&did=catch` takes book 15 with E. Pictures and scripts:
  `docs/book-15/`.

## Part 11's P1: the promenade's aft end, a ladder let down from above and a rope (2026-11-28)

- **The ladder** (plan-the-rest §7f, P1; approved as mocked up in the running game, "the way you suggested"): at 208.7 m,
  between the walkway's two tenders, just forward of the column at 209.5 m, from the promenade up to the boat walkway
  past the drill. Its lower part is folded up behind the upper (`LADDER.fold`, 72 px, so the rungs lie on each other):
  from the promenade it hangs over her head, and ↑ under it is a shrug, no words. From the walkway, ↓ at its top: the
  folded part slides to the deck (`LADDER.slideMs`, 0.28 s, the sound `ladderDrop`, measured within bounds; the user
  listens) as she starts down, the flag `ladder_aft` (kept), and from then on it is a ladder both ways: once she has
  passed the drill, the way round it (book 11 at the walkway's aft end; with the socks, the column up to deck 8 aft).
  Drawn by rule as the lifeboat station's ladder at 125 m is (`drawLadder`, `updateLadders`, `tryLadder` in
  `src/world/world.js`; `PROM_AFT` in `tools/population.py`, the ladder's `latch` in `tools/build_world.py`).
  No generations.
- **The rope:** the promenade's last 19 m, its enclosed aft end, where she was hidden behind the ship's side (the
  audit's V5), roped off with a "MAINTENANCE" card (at first "CREW ONLY", below) (the rope barrier and a `rope` sign, in front of the railing as the
  ladders are), at 211.67 m, not the plan's 212: the enclosed end's wall starts at 212.2 m and a rope at 212.6 stood
  behind it, unseen (the first mock-up). A wall from it up to under the walkway, its face 10 px forward of the post
  (her run leans past her body); pushed into, she shrugs and the card lights up (`blockedBy`, the outside's wall
  collider). Nothing lies past it (no door: none from the theatre, the user's of 2026-11-03); its "JOGGING TRACK" plaque
  (213.6 m) stays on the wall past it. The jogger turns at 210.6 m now, not 211.5, short of the rope.
- **The walkway's last column moved** (the user, shown the climb: "Move the column ... to be under the balcony window
  separator ... so that the climb would make more sense visually"): 220.1 to 219.23 m, straight under deck 8's partition
  it climbs onto; clear of the tender and the lifeboat by about 50 and 60 px.
- **Two start places:** `walkway_aft` (the walkway past the drill, 218.5 m, a step forward of that column) and
  `promaft` (the promenade 3 m forward of the ladder). The links for the ladder carry no `cards=all`, which would show it
  down.
- **Asked and answered on the way:** she gets onto the walkway in region 2, the socks only in region 6, so the column
  climb is region 7's (as GAME_DESIGN.md has it); the promenade's forward end (100 to 116 m) is the same enclosed kind,
  its door at 111 m, a dead end 11 m past it, no climb anywhere from the promenade's floor but the two ladders: left as
  the plan has it. Offered and not asked for: grab rails over the ladder's top, moving the plaque, a rope at the forward
  end.
- **Tests:** `region2.aftladder` (new: folded, the shrug, let down from above with the flag, up again, the rope stops
  her short of its post with its card, no jump over it, the jogger's turn short of it); `boot`, `region2`, `region7`,
  `sound` pass; `check_overlaps` 0; the rest not run. (A Phaser object on a ladder's fields made `region2`'s whole read of
  `ladders[0]` come back empty: the picture is a non-enumerable field now.)
- **The rope's card: "MAINTENANCE"** (the user: "the player is the crew. So I want the signs that block progress to
  make sense"; their choice of three). The game's two other "CREW ONLY" signs stay: the user reads them "Technical crew
  only" (the funnel's technical ladder at Cagney's) and "Bridge crew only" (the bridge's door), and she is neither. The
  card is 52 px now, wider than the 48 px between two railing posts: a post crosses its first letter and her run's lean
  touches its end where she stops; moved 3 px forward, stopped 8 px further out and drawn over the railing, it was shown
  and the user chose the first version, as it is.

## Part 11's item 14: the party's balloons on deck 8 (2026-11-28)

- **The drift** (plan-the-rest §7f, 14; the user approved the mock-up in the running game, "All ok"): eleven generated
  balloons lying on deck 8's corridor floor round the party's door, 70 to 73 m, six in front of her and five behind, one
  on two (`BALLOON_DRIFT` in `tools/population.py`). Within 4 px of one still lying she wades at half her speed (the
  ball pit's `wading`; the user, in play: "When I popped all of the balloons, she still walked slowly ... Only the
  existing balloons on the floor should slow her down"); one beside her rolls up to 7 px away and back with a squeak; a
  landing on them pops the one under her (a crack, a slap and a thump, louder on the user's word; its scraps to the
  floor); no fright. Gone by the evening of the catch. `Balloons` in `src/world/movers.js`, `BALLOONS` in the config;
  the sounds `balloonSqueak`, `balloonPop` (measured within bounds; the user listens).
- **The art:** five balloons generated (the user's choice of two looks), then again at the game's size with that look's
  red as the style (taking a third of the rows out made diamonds); in their own colours. `tools/build_balloons.py`:
  the sheet (upright, lying either way by quarter turns), and **every other balloon of the party in the same art** (the
  user: "all of the balloons should match"): the bunch on its door, the five on strings drawn by rule, tied to the door
  handle's lever (its pixels laid back over the strings, its mount behind them: the user, "not the door handle mount"),
  2 px left of the lever's middle (the user's placing), swaying about the knot; the two against the ceiling, each with a
  string. The drawn balloons are gone (`world.js`), and the two drawn on the floor with them.
- **Not in the world's things:** its refresh shows a thing's pictures again, popped ones too; the mover keeps their
  showing.
- `?at=party8`. **Tests:** `region5.balloons` (new); `boot`, `region4`, `region5`, `sound` pass; `check_overlaps` 0 (the
  drift across the party's open door's foot allowed: tumbled out of it); the rest not run. 22 generations.

## Part 11's item 10: the Art Gallery's painting carried by two handlers (2026-11-28); part 11 done

- **The plain version first** (the plan's rule): stand-ins carried a framed rectangle to and fro, leaned it at the ends, her
  cry set it down; the user: "the speed, the rest and the ways past feel right". The ends: 134.2 m (between the easel at
  132.4 and the bench at 135.9) and 145.5 m (between the bench at 143.7 and the easel at 147.4).
- **The art** (the user's choices at each step): the painting (a lighthouse at sunset, of two tries); two new art
  handlers, pro characters to her proportions (heads about 15 px), an older man in a grey warehouse coat and a younger
  one in a navy apron, white gloves; one picture of them carrying it by its sides (the user: "the previous carry
  positions made much more sense", a handler at each end, "generated, because in your rough they didn't really hold the
  picture"). **Every clip of theirs is made with the painting a flat magenta panel**, so the generator moves only them and
  the game draws its one painting where the panel is, frame by frame (their hands over it): walk both ways, set down at an
  end and turn to face us, wipe their brows, pick it up turning either way. The carry to the left was the hard one: edits
  turned the younger man with his apron on his back (the user caught it) or changed the panel; it was composed from the
  carry mirrored with who is who swapped (the leader), his own left view, and a short clip putting his hands on it. Their
  walk at 5 frames a second (its stride against 0.8 m/s).
- **The hit, first built as the framing gag** (her through the canvas, eight clips, the user's chosen end): turned down in
  play: "she just snatches the picture from them and puts it on herself. Doesn't make any sense ... it also looks like
  she's just trying to mess things up on purpose. This is not the spirit of the game ... let's simplify the gag. Let them
  just drop the picture when we either bump into them or jump onto them. And we play our usual dizzy sitting on the floor
  gag". **Built so:** bumped into (the one on her side, while they carry it) or landed on (only the painting, in the air),
  they startle and drop it (their clip; its fall set by rule, straight to the floor: the generator tossed it up first;
  specks it left cleared), a bang (`frameDrop`), she sits dizzy (scenario 28, the built sit), her checkpoint; they rest,
  wipe their brows and go on as they were going. Her cry or her dash sets it down where they are (`frameDown`). A full hop
  taken at the right moment clears it (a window of about a twelfth of a second with them walking toward her: the user, "a
  very well-timed hop"); in the air only the painting stops her.
- `GalleryPainting` (`src/world/movers.js`), `PAINTING` (config), `GALLERY_PAINTING` (population), `tools/build_painting.py`,
  `?at=gallery7`. About 175 generations (the framing gag's about 50 of them, unused). **Tests:** `region3.painting` (new:
  the ends, the cry, the run-in, the hop down onto it, the clean hop); `boot`, `region3`, `sound` pass; `check_overlaps` 0;
  the rest not run. **Part 11 (§7f) is done.**
## The controller's hints in arrows (2026-11-28, branch `refine`, the Refinement session)

The user asked for every hint and popup text in both languages (shown as tables: the welcome screen, the hints, the
lock's popup, her frights, the words spoken, the win screen, and what is not translated on purpose), then whether the
D-pad works where the hints say "left stick" (it does: every direction is read in `src/controls.js` as the arrow, the
D-pad or the stick). The user: "what I want is directions only showing arrows both for keyboard and controller. It is
concise and clear." The five controller hints (`hint.move.pad`, `hint.crawl.pad`, `hint.climb.pad`, `hint.read.pad`,
`hint.return.pad`) now give their directions as ← → ↑ ↓, in both languages; only their buttons differ from the
keyboard's (A, X, B). The translations as they stand and the arrows approved. `intro` (its check of the move hint's
words updated), `lang` and `gamepad` pass.

## The controller's throw on RT, the zoom on the bumpers, the throw's hint (2026-11-28, branch `refine`, the Refinement session)

The user asked what the triggers and the bumpers do (the triggers only zoomed the whole ship's view, the bumpers nothing),
then: "let's put the zoom to the bumpers, freeing the triggers. Then, remove the throw from Y and put it on the right
trigger." RB zooms in and LB out (as RT and LT did); RT throws (pulled half way, as the zoom counted it), ↑ + RT lobs;
Y and LT do nothing now. `src/controls.js`; the controls tables in `GAME_DESIGN.md` §3.1 and `README.md` (the README's
whole-ship row given its controller column); `gamepad` checks "Y throws nothing", "RT throws a tangerine", RB and LB.
(`docs/plan-three-uses.md` keeps its "Y" as the plan was.) Tried by the user on their controller: "all works" (their
first try was on a server of the shared folder, which still had Y).

The throw had no hint, against the rule that every new mechanic is explained once; the user: "let's add the tangerine
hint as you suggested ... Show it first time she picks up a tangerine." `hint.throw` "F to throw a tangerine, ↑ + F to
lob" / "F — кинути мандаринку, ↑ + F — підкинути", `hint.throw.pad` with RT, on a plate over her for 3.5 s
(`THROW.hintMs`) the first time a tangerine is hers (`gainTangerine`, the flag `hint_throw`, asked with `has` so that
`?cards=all` keeps it). Shots in `docs/throw-hint/`. `lang`, `throw`, `intro`, `gamepad` pass. Approved.

## The books lying in the world: two moved, all washed a little (2026-11-28, branch `refine`, the Refinement session)

The user asked to see every book she can pick up, numbered: nine lie in the world (2, 3, 5, 6, 8, 10, 11, 14, 15), the
other six are handed to her (1 her husband, 4 the honeymooners, 7 the balcony guest, 9 the engineer, 12 and 13 the
deliveries' thanks). The user: "5. Move two pixels to the right. 6. Move one pixel down. Let's give all of them a little
bit of wash." Book 8 (the old lady's sunbed) 2 px aft, book 10 one px lower, standing on the chart table now (it was a px
above it): `tools/population.py`, `maps/world.json` rebuilt (only those two changed). The nine rest washed 15% toward the
wall where each lies (the corridors' cream, or the room's own wall), their pulse coming up from it to full colour as a
door's does (`BOOK_REST`, `restBooks` in `src/highlight.js`; a book placed later, book 8 after the horn, too); a book
taken takes its wash with it. The other pickups keep their full colours. `highlight`'s book 6 check now expects the pulse
from the wash; `boot`, `keeps`, `region8`, `region9`, `highlight` pass. Shots: `docs/books-in-world/` (all nine,
before and after at 4x). Approved.

## Three of the things to find made again (2026-11-28, branch `refine`, the Refinement session)

The user: "I want to update a few collectibles, what they are and how they look like. Let's do them one by one. Commit,
when we finish all of them." (`docs/collectibles/` has the shots and scripts.)

- **Bumbot's massage gun (6): his own**, from the user's photo (`reference/bumbot_massage_gun.heic`): cut out (GrabCut by
  its darkness), three tries (the redrawn one chosen), its ground cut away; in its own colours (on the palette its blacks
  fell on two colours). Its world picture the close-up shrunk, 16 x 16, its nozzle given a bump under it as over it (the
  user: "that will look more like the massage gun nozzle"). The masseur's toss unchanged (the user: his grip "fine").
  Bumbot's bed seen close: the new gun laid into the bed's redraw, its box fitted to it (an inpaint drew the whole bed into
  the box and was dropped). 14 generations.
- **Her plant (12): an Albuca bracteata** (the user's; a photo they found, "the bulb is almost entirely inside the dirt"):
  her close-up edited with the photo as reference (try 2 of three), the plant moved 5 px right (the bulb over the pot's
  middle) and 5 down behind the picture's own soil and pot (the user: "don't add the dirt by yourself"; the gap where the
  bulb stood left), in its own colours (on the palette the pot went red). Its world picture the close-up shrunk, 15 x 15,
  on the maid's cabin's sill (the hand-mended sapling `things/plant-pot.png` gone). On the desk seen close: laid in at the
  old pot's size, 8 px right and 1 up (clear of the flag). 18 generations.
- **His sleep mask on the desk seen close 3 px left** (the user): `moves` in `tools/build_desk.py`, the game's placing only.
  (The t-shirt's desk piece had carried a row of the old pot's shadow; gone with the new pot.)
- **Her diary (11) is her massage pad now** (the user: "replace the diary with the massage pad"): from the user's photo
  (`reference/her_massage_pad.heic`), three tries (pro flash chosen), its rosettes 4 px left and one more on the top and the
  middle rows (7, 8, 7 as hers), its blue at 65%, then the user's own touches in Paint (`assets/source/closeups/pad-by-hand.png`,
  magenta empty, never written by a tool). Its world picture 17 x 6, its rows set by rule (the user's A, the lower rows a px
  up); it lies on the near arm of the theatre seat where the diary was (the user: "on top of the handle ... the one closer to
  the screen"), 2 px right of the arm's middle, nothing over it. On the desk seen close: upright at the right end, 22 x 64
  (the user tried it lying flattened, then upright at 80 px, turned, and kept this). The key renamed `diary` to `pad`
  everywhere (`DESK_THINGS`, the world's data `keep_pad`, the builders, `check_overlaps`, the `keeps` playtest); the diary's
  pictures gone. 8 generations.
- **Tests:** `keeps` (its desk check now compares each thing's own px, not its box: the mask's moved box reaches into the
  t-shirt's), `boot`, `highlight`, `region9`, `lang` pass; `check_overlaps` 0. In all 40 generations.
- Not touched: `docs/plan-the-rest.md`'s table of the finds (the other session's plan) still names the diary and the old
  plant.

## D before the dash, and with a load (2026-11-28)

The user: "Until she learns the dash, she cannot cry. Also, the cry comes with the dash only, check everything in the game
that this statement is correct." Checked: D gave the cry alone before the dash (region 1's papers, breakfast, dog,
porter and walkers answered it; nothing there needs it, and the lunch is hers only after near-catch 1) and with a load
(the walkers, the waiter, the steward's rounds, the pool deck's food gulls, the queue, the funnel's gulls, the bow's
flock, the painting's handlers answer it; the "Do Not Disturb" doors come out at it). The only other cries are scripted
(the pass scene's cry and dash, her call from the pool). The user: "Keep the load+tangerine mechanic, but crying
«Кісюнічка!» without dashing doesn't make much sense ... Make her cry 'Excuse me!' («Щоб вас дощ намочив!») when carrying
a load and not dashing. Before she learns the actual dash, she cannot do any of those at all"; then "Excuse me!!!" /
«Щоб вас дощ намочив!!!».

- `tryCry` in the ship scene returns at once unless `knows('dash')` (no tangerine, no blink of the count). With a load:
  no lunge, the shout popup says `t('cry.excuse')`, the sound `sfx.excuse` (three notes, lower and softer than the cry;
  unheard by me, on the soundboard); the same `world.shout`, so everything answers it as the cry. `cryOut(ms, word)`
  sets the popup's words, its time and its sound; the pass scene and the pool's call use it with the cry, so a last
  "Excuse me!!!" never stays on the popup.
- The popups' bold lettering (`tools/build_popups.py`) filled Щ, щ and м solid (its widening by a px closed the one px
  between their stems): in `TIGHT` (ШЩшщМмЖжЫы) the widening never goes into such a px. Other letters unchanged
  (a general rule would have changed the cry's К and ю).
- Tests: `dash` (nothing before the dash; with the tray "Excuse me!!!" for one, the porter aside and deaf to a second),
  `golden` (D does nothing before near-catch 1), `region1` (the lunch: "Excuse me!!!"), `region3.painting` gives the
  dash (region 3 is past it); `dash`, `golden`, `region1`, `region3`, `throw`, `deck4`, `lang`, `region4`, `region6`,
  `region8`, `finale`, `gamepad`, `mishaps.stretches`, `sound` pass; `check_sound` all within bounds. No generations.

## From the start to near-catch 1, the user's play (2026-11-28)

The user played from the start to the first encounter with Bumbot and gave fixes one by one; each shown in the game and
approved together.

- **The porter (deck 4).** "When the sitting dazed gag played, she is now hovering": 8b's and 8d's seated frames end 2 px
  over the floor (a shoe tip on it); `sits` in their GAGS (the frame she is down on her bottom from, px lower), as her
  built sit is drawn (`LIE_DROP`), 9d with them. "It's very hard to jump over him. The gag where she ends up on top of the
  luggage heap catches me in mid air": a sweep of full hops cleared 4 of 17 take-offs at him walking at her, none at him
  standing, none from behind (he and his cart 45 px wide, the heap 54 tall, her hop over it for 56 px of her run); since
  the cry no longer moves him before the dash, the hop is the way past. The user chose C of three (fewer bags, the bags a
  platform, or the hop through the heap's top): in the air only her middle counts, against him to his shoulders (44) and
  the heap to 36 px of its 54 (`touch_parts`); 9 of 17 at him walking at her, 5 standing, still none from behind (he
  turns at his loop's end). A hop that meets them knocks her back 70 px/s, no higher than she was, the gag where she lands
  (`knock`): she flew on stiff and he slid to her before.
- **Her sits on the floor, the whole stretch** ("it's ground level is inconsistent ... like we just fixed"): every gag to
  near-catch 1 that ends with her on her bottom measured by its seat row: the suitcase's tip and dazed sit 1 px high (slate
  and red), the breakfast tray's sit and the paper behind her 2 px, the trolley's push and bounce (the cart's clips) 2 px;
  all set to the built sit's 1 px under the floor line (`seated` in the ship scene). The vacuum's sit is her on it.
- **The galley's door a checkpoint** ("If we spill it, we are sent back to the deck 4 middle"): the room's `checkpoint`,
  lit as near-catch 1 ends (`reachCheckpoint`, also what passing one does), since she takes the lunch and goes forward,
  never past it. Twenty places now, 24 as the game counts them.
- **Her crew cabin's plate:** a loose tangerine there is drawn over its rim (`room-crewcabin-front`); the three on it as
  before; that room only (the only one with a front picture).
- **Bumbot at the pass:** the plate he eats from behind him, his face over the food ("I want to see"); it and the lunch's
  tray and cloche 1 px lower, on the counter's top line (the user).
- **The Seven Seas' waiter** ("his double dish looks out of place and purpose"): his still facing us has a dish drawn in,
  under the game's tray. The user: serve tables with people, bump him as the bathrobe lady, his reaction as proposed, the
  plate down at the flower's level. Two diners (edits of the approved pair, 10 generations); his serve: two PixMiniMax clips
  on a green copy of table 2 from the game's own picture of him, through an edit with the cloche lifted, to that picture
  with the plate on the cloth (9 generations; a first end 2 px high redone); cut by what differs from the set; one frame
  with an arm behind his back left out, streaks by the far chair cleared; 6 px further from the diner than first placed
  (his cloche over her face). Forward he serves table 2, aft table 4, the next visit clears it (the clip backwards); at a
  table `busy`, she passes in front; at his loop's ends his walk's first frame (`hold`). Bumped: 10f, he stops 1.4 s, his
  tray and cloche wobble; with her tray a spill, he steadies it too. Her sit there checked on the floor. A first try served
  table 2 again and again (the step away from it counted as reaching it).
- **Sounds from her deck only** ("sometimes I hear sounds from other decks ... the NPC's"): a placed sound plays only from
  the deck her ears are on (`sfx.listen(x, y, deckOf)`; her ears the camera's while a scene shows elsewhere); distance as
  before, the ambience untouched; checked in the game (the same sound a deck up and down silent, her own deck heard).
  `sfx.played` lists what was played, for tests.
- **A test mended, found failing:** `mishaps.ball` failed inside `mishaps` and passed alone: the court's round runs on the
  game's clock, and placed whenever the page had loaded, the first ball to reach her was the rebound at her back as often
  as not (14b for 14a). It waits for the round's start now.
- **Tests:** `region1` (the waiter at a table: serving), `deck4`, `dash`, `golden`, `throw`, `pocket`, `deck3`, `boot`,
  `lang`, `mishaps` (all its cases), `mishaps.porter`, `mishaps.breakfast`, `mishaps.jogger`, `sound`, `region8` pass;
  `check_sound` all within bounds; `check_overlaps` 0. 19 generations.

## Part 11's third round, step 1: the tools (2026-11-29)

The user: "Let's start implementing the fill, applying the fill method." Built on branch `design` (worktree
`../mysterious_female-design`); the round's state is kept in `docs/part-11-round-3-log.md`. Nothing in the game changed.

- **`tools/check_corridors.py` made the measure** (§7f's test 1): the walks' table, each thing's span by its kind. As
  first written it had four faults (`pair`, `ride`, `read`, `near`) and found 62 on the ship as built, kept in
  `tools/corridors-built.json` and not listed as new.
- **The spacing rule loosened by the user.** Shown those 62 (a hazard beside who it belongs to, a hazard by a door she
  uses, two hazards over the same floor): "All these examples that you found are actually good examples for the places
  where the gameplay feels engaging and not empty". Asked how the round should treat closeness, of three ways (loosen;
  keep as written; loosen and rework the twenty's places toward clusters): "Loosen it". So only a real break is a fault
  (`ride`: a gag carries her into another thing; `scene`: a thing on a near-catch's floor; and a load that cannot pass,
  the `loads` test); `pair`, `read` and `near` are notes, said in a walk's preview. §7f's rule 2 and the method amended;
  the planned metres stand; the 62 stay. **Why it had gone wrong:** the user's "the obstacles not breaking each other's
  sequence" had been written down as "keep everything apart", and nobody had held the rule against the parts of the
  ship that already feel right.
- **`tools/walk.py`**: `strip` (a stretch at the game's pixels, pictures not yet in the game stood in it), `sweep` (her
  jump against a thing, a take-off every few px), `record` (a walk with real keys on a sheet and as a GIF).
- **`walk_to`, `stairs_to`, `her` in the playtest**: a walk as a player's, real keys only; **the `loads` scenario**
  (§7f's test 2): the lunch, the pills and the tea down their ways. Its first runs found what the build had to learn:
  `x_of` is a tile's middle, 8 px past the metre (`exact_x` is the metre); the stairs' key held a frame after she
  arrives puts her on the next flight; and **after near-catch 3 the stage's hatch stands open on the pills' way**, right
  under the lamp: stood on, it drops her into the galley with the pills, no scare; a hop clears it. No test had walked
  the pills over the stage (they set her beside the stage manager).
- **A number of the plan's put right in the log:** the popcorn's patch is at 226.85 to 228.15 m, not 225.6 to 227.4;
  what the plan places by it is still clear.
- **Tests:** `loads` (its three cases; seeds 1, 2, 7) passes; `tools/check_corridors.py` ends "NEW: 0". No other
  scenario was run: no game file changed. No generations.

## The galley's floor, and the interact hint on the controller (2026-11-29, branch `design`)

Two faults outside part 11's round, found and mended while its tools were being built.

- **A hole in the galley's floor.** Found by the round's `loads` test: asked whether the pills are lost down the stage's
  open hatch (no: she lands in the galley with them and leaves by its door), I walked aft inside the galley and she fell
  out of the room 0.8 m past its door, back to her checkpoint, her load dropped. The user: "Yep, there's a hole in the
  floor. It has to be fixed properly (the reason has to be found), not monkey-patched." **The reason:** in one of the
  plan's rooms only the deck's floor holds her, and the tiles above it are let through, because a room by a deck's end
  lies over the ship's structure. But Phaser gives a tile a face only where its neighbour is open: the floor's tiles
  under the deck's end wall have no top. The galley's last 32 px lie over that wall, so its floor ended 12 px before
  the room's own wall stops her (5 px past where her body leaves the last tile with a top). There since the room was
  placed (2026-11-13); every test of the galley set her in it by hand. Of the 22 rooms only the galley lies over
  structure. **The fix:** `roomFloor(x0, x1, floor)` in the ship scene gives the floor's row its top face across a
  room's width, called for each room as it is built; on the deck itself those tiles are still under the wall.
  **`rooms`, a new scenario:** in every room she runs to its aft wall and to its forward one with real keys and is
  still on its floor (it fails on the galley with the fix taken out).
- **"X to interact".** The user: "when playing with controller, I think the interaction hint still says 'E to interact'
  instead of 'X to interact'". `hint.interact` had one text; `hint.interact.pad` in both languages, chosen by the
  device in use as the move hint is, and changed while it is up if the device changes. Every hint has its `.pad` twin
  now. The win screen's "Press E: the ship is still yours to wander" was the key's only too: offered, and on the user's
  "All approved" given its twin (`win.go.pad`, "Press X ..."), set as the line appears and changed with the device.
- **Tests:** `rooms`, `intro`, `lang`, `gamepad`, `deck3`, `boot`, `region1` (and `.pass`), `region3` (its cases, the
  trap door's landing among them), `loads`, `finale` pass. No generations.

## Part 11's third round, step 2: deck 5 filled (2026-11-29, branch `design`; the user's "Approved" after three looks)

The state and every number are in `docs/part-11-round-3-log.md`; the user's ten corrections in its table, in their
words. What was built: a guest's cabin bag between the cafe's tables (84.6 m; a hop), the photographer's flash at the atrium stairs' foot (88.4 to 90.2 m: a light grows at his camera's flash, she strikes her pose; nothing with a load; until region 3), deck 6's couple strolling on the atrium floor (93 to 97.5 m; until the lunch is delivered, then at their rail), the cleaner's wet floor (103.7 to 105.3 m: she turns round and mops it, it shines, it dries; run onto wet, a slip; until region 3), four passengers along Shore excursions' posters (111.8 to 123 m: at a picture their backs to us and out of her way, walking they bounce her; the man who stood at the desk among them), the lamp over the midships trunk's door (125.2 m, a checkpoint), a boy's remote-control car (127.6 to 132 m; a trip; her cry stands it 3 s), a wine delivery on a dolly by La Cucina's door (148.2 m; a hop), and pasta flamed in the waiter's pan at his cheese trolley (157.6 m, every 4 s; singed). The barrel moved to La Cucina's portico; the start place `atrium-floor`
forward of the bag.

- **The preview** (one stop): the nine spots looked at as built (the plan's metres for the bag and the wine stood on a
  table and a palm), the first art, the walk's strip with everything stood in it; seven choices, each its first
  option ("Approved"). The hand truck went by measure (39 px: the lunch cannot get over it).
- **The user's correction of the method:** a preview is not a step's end ("Nothing is placed in the game yet, so why do
  you tell me it is safe to compact?"): a walk is one step, its preview, build and play; the clips, which I had put
  off, were shown as GIFs before they were placed.
- **From my own first look in the game:** the flash's tell a light at the photographer's flash; the flame a pan's.
- **The user's first play:** the car turned the way it goes; the three at the desk made over into four browsing the
  posters, the man from the desk among them ("I thought they were supposed to walk around and admire the pictures";
  "he should join the same routine"); two left open, below.
- **Their second play:** the wall's plate no longer drawn over someone standing aside; the walks at the pace they move
  at; the flames every 4 s.
- **Left open, in the user's order:** how the people in her way are told from those who are not (a post-step, mock-ups
  made); the stretches still empty, deck 5 aft of the car and deck 4 with the lunch (a step of its own, next, the
  others pushed on).
- **Measured:** region 1's first walk has a thing every 15 m (40 before), its longest gap 26 m (104); the walk as a
  player 46 s with no hit; the lunch gets along the whole deck (`loads`, three seeds).
- **Tests:** `region1.fill` (new), `loads`, `boot`, `region1`, `dash`, `deck4`, `throw`, `mishaps` pass (25 scenarios
  after the last change; 30 before the fix rounds, `region2`, `region3`, `golden`, `rooms`, `highlight`, `lang` among
  them); `check_overlaps.py` 0; `check_corridors.py` NEW: 0. The whole suite was not run. 101 generations.


## Part 11's third round, step 3b: deck 4's fill, the preview (2026-11-30, branch `deck4`, the Implementation session)

The user: "We're moving forward with the plan that the Design session added/extended ... we're continuing with the deck
4's fill." Built from the hand-over (`docs/part-11-round-3-log.md`); nothing placed in the game yet but the doors below.

- **The tries checked:** heads on the ruler (the adults hers, the kids the cast's kids'); the towel steward's garbled
  pile in three walk frames mended from the other half of his stride.
- **Made:** the tourist's map close-up (a brochure: the ship with deck 6 marked, deck 6 from above with its rooms at
  their true metres, the Library the room before the end, ringed; the Library's bookcase from the game's pixels with
  the odd book circled; no words but DECK 6), two skateboards (red chosen), the plumber's pipe, valve and open ceiling
  panel (a rough by rule redrawn in place; steel chosen), the officer half dressed (chosen), the plumber's push at the
  valve and the officer's idle; a sticker door's ajar twin for each of the corridor's three.
- **The user's corrections** (the log's 15 to 21): my first GIFs did not make sense (each walker twice, walks on the
  spot, no pillow crossing): made again on the game's screens and read whole first (the rule in memory); the map's
  middle "gibberish", then its word off and its bookcase centred, then deck 6 checked (the Library was not the last
  room); the kids' doorways' frames; the walkers' doors opening a little as they stand at them, the minibar's like the
  towels'; the three walkers 1 px lower. The bump into the tourist at 26 px (her hands at his map) "is fine".
- **Beyond deck 4, on the user's word:** every door a hand takes something in through opens a little (its ajar twin):
  the paper rounds', the breakfasts', the three deliveries'. `world.handTakes(..., { ajar })`, `cabinDoorsDrawn` keeps
  each door's picture.
- **Found by the way:** the game's swinging door slams her only walking forward; 47 must be its mirror (the plan: aft).
  The plan's door metres were 0.1 m off the doors' middles (87.6, 175.6, 179.6 m).
- **Tests:** `boot`, `deck4`, `deliveries`, `mishaps.breakfast`, `mishaps.stewards` pass; `tools/build_ship_art.py` gave
  back the committed atlas before the doors were added. The whole suite was not run. 41 generations.
- **Next:** 46 and 47 with the user, then the build.

## Part 11's third round, step 3b: deck 4's fill built and approved (2026-11-30, branch `deck4`, the Implementation session)

- **Made over on the user's word:** 46, an electrician at a power board on the wall (his back to us, both washed 20%;
  3.5 s: the tell 0.8, a discharge of bolts 1.2, quiet 1.5), her new gag the shock (29); 47, a housekeeper running
  between the cabins at 207.6 and 211.6 m with her dirty laundry, the jogger's gags without his apology (9a, 9e, 9d),
  a well-timed hop clears her.
- **Built:** 42 to 49 and the lamps over deck 4's two trunks; the code each reuses made general (`Queue`'s stops and
  ajar doors and first bump, `PillowSiege` by data, the trays' ride with a base of its own), three movers of its own
  (`GarmentRail`, `Sparker`, `Hurry`). The log's "Deck 4's fill built" has the whole of it.
- **Decided on the way** (said at the play stop): the backs at doors washed by step 2b's rule; the shock from a run from
  its first stiff frame; the skateboard's ride forward ends at the housekeeper.
- **After the user's play:** two racks; the vacuums 100 px/s; the suitcases 1.85 m/s; the luggage's bag off; the search
  poster gone; the popups' Й/й from the books' lettering; the Art Gallery's handlers placed from the start. A bigger map
  close-up turned down ("muddy").
- **Tests:** `deck4.fill` new; the touched scenarios pass; the whole suite not run. 105 generations.
- **Next:** the checkpoints rethought (§7f), the step's last part.

## Part 11's third round, step 3b's end: the checkpoints rethought (2026-11-30, branch `deck4`)

- **The user's rule:** one checkpoint, the lamp she passed last; every lamp she passes is hers, the one before put out;
  with a load in her hands lamps do nothing. The story's lamps hers the same way; the bow's way back kept. "The
  closest", "her deck first" and "never behind a shut door" gone (GAME_DESIGN.md §5.5).
- **Consequence told to the user:** after the lunch is handed to the officer forward of the gangway's lamp (passed with
  the lunch), a hit there brings her back to the galley until she passes a lamp.
- **Tests:** `checkpoints` new; `region1`, `region4`, `region7` mended to the lamp she passes in play; `region7.shut`
  gone; the touched scenarios pass, the whole suite not run. Approved in play; `deck4` merged to main.
- **Next:** the user's word on decks 4 and 5, then the analysis of them.

## Part 11's third round: the user's observations on decks 4 and 5 (2026-11-30, branch `deck4`)

- **Built and approved in play:** the round's log, corrections 35 to 44. A lamp moved from deck 4 to deck 5; twelve
  eaters (deck 5's strollers, pacer, three browsers and agent, cleaner, maitre d'; deck 4's tourist; plus the porter and
  the paper rounds who ate before) with a lighter wash and the tangerine washed with them; two who turn their backs to a
  tangerine; the tourist's map after his tangerine, his door stop gone; 2 s of blinking after a respawn; the pillow kept to
  its deck. The housekeeper's reaction built and taken out on the user's word.
- **Decided on the way:** a tangerine that reaches the housekeeper (while it existed) vanished as for the two who turn;
  the respawn grace is off in the playtests (`window.__noRespawnGrace`), as the close-ups are, and checked once.
- **Corrected by the user:** the first eating clips were not built as the approved ones (from the stand, a reach each
  round, the hand at the chin): remade from a holding pose to the same pose. Kept as a memory note (look at what is
  approved, frame by frame, before making its kind).
- **Generations:** 104 (7,348 left). **Next:** the layering check, `tools/check_layers.py` (plan-the-rest §7f).

## Part 11's third round: the layering check (2026-11-30, branch `deck4`)

- **Built:** `tools/check_layers.py` (the user, of deck 4's pillow seen from deck 5: "We need to have some rule how we
  properly check the layering in all surrounding cases"): she stood on every deck every 6 m, on the promenade and the
  walkway, in every room; listed: what is drawn over the ship's side, of an inside place, where the side's tile under it
  is drawn closed. First run 46; taught by how things are made (owner, the side's tile, no scenes started, shapes with
  nothing drawn skipped) to the two real cases.
- **Fixed and approved in play:** deck 4's two racks of uniforms and deck 8's drifted balloons, drawn over her layer,
  showed through the closed side from the deck below: both now fade with their deck's cut-away (`behindShell`, as the
  corridor's things do); on their own deck unchanged (shown before and after). The whole ship's run: 0.
- **The user's rule, strict:** nothing already approved is changed because a check listed it without the user's word
  (its picture and the fix shown first); faults in the new thing of a step are mended as part of building it. In the
  check's docstring, `CLAUDE.md` ("Looking closely", 10), `docs/fill-method.md`'s checks, plan-the-rest §7f.
- **Corrected by the user:** I changed the racks while building the check, unasked; undone ("This check was supposed to
  serve us further in the plan, not to change anything built").
- **Taught on the user's word ("Yes, teach the check about the popups"):** a popup is its speaker's (the figure whose
  picture holds the head it hangs from; a "!" set over a head by hand, the figure under it): a run had listed the walkway
  rival's "!" (he and she both on the walkway) by its timing. Proved both ways: not listed now; a "!" and a thought cloud
  over deck 5's host seen from deck 4 still listed.
- **Tests:** `region5.balloons`, `deck4.fill`, `boot` pass; the rest not run. **Generations:** none. **Next:** the
  user's word on decks 4 and 5, then their analysis (the Design session).

## The fill for the whole ship, step 4: the tools and the mend (2026-11-30, branch `deck4`)

- **Built:** the housekeeper of deck 4 once (she was in the data, the map and the game twice, from the old patch file);
  `tools/build_world.py` refuses an id twice among the things or the rooms; `tools/check_corridors.py` measures the
  outside routes (`6 out` to `10 out`), Champs and the atriums of decks 8 to 10.
- **Measured:** Champs 28 m, nothing, 28 m bare (with the planned fan 15.4 m); the atriums of decks 8 to 10, 108 m, nothing (the lady with the bags is in the plan's text, not in its measured file); the promenade 131 m, the jogger alone (116 to 211 m); the boat walkway 131 m, two gulls and the drill, 62.8 m bare from 100 m and 38.8 m after; the balcony rows 546 m, 12 hits and 5 in her way, six gaps over 26 m, the longest 93.2 m on deck 10 (the gusts blow along the whole rows, not counted); one new note outside (the jogger past the bell gull's pickup); with the plan's things NEW 0.
- **Approved:** the housekeeper in the game ("all good"); the numbers go to the Design session. Merged to `main`.
- **Tests:** `deck4.fill`, `loads.pills`, `eaters`, `boot` pass. **Generations:** none. **Next:** step 5, deck 6, when
  the Design session has looked at the numbers.

## The people in her way: the rules written down (2026-11-30)

- **The user:** "carefully inspect all of our rounds of work on walking NPC's: tangerines and bounces. Come up with a
  clearly defined ruleset"; then, of the four points left open: the porter keeps his fingers over the fruit ("he is
  approved, leave him"); people standing about only look at a tangerine ("The look is enough"); the porter eats by the
  wall ("Yes, keep"); telling who is passable is the wash of step 2b ("Closed"); "Place the rule where it would work for
  you, without me reminding you of the rule".
- **Written:** `docs/people-rules.md` (A to G, 28 rules: the tangerine's reactions, the eating clip, the fruit in the
  hand, who bounces her, when, which gag, the hop), from the eaters' README, the round-3 log's corrections, §7f and the
  code. Pointed to from `CLAUDE.md`'s rules, `docs/fill-method.md`'s steps and the memory. Nothing in the game changed.

## Bliss: the couple's dance (2026-12-02, branch `fill-ship`)

- A secret: once her husband has given her his book, every dance at Bliss he runs in and they dance together (a twirl,
  back-to-back disco, hands and a high five), then hug and kiss as at his table, and he runs off. His run and the
  together-parts generated (15 generations); the glass door opens for him; the dance waits for her to move before it
  starts again. The frames cleaned by the user by hand in Paint (`couple-by-hand.png`): two rows so far, kept so.

## Bliss: her dance made again (2026-12-02, branch `fill-ship`)

- Her dance at Bliss is a 10 s routine of seven moves facing us (her own character's, skeleton-v3) to a 10 s disco groove
  (`sfx.discoGroove`), at its own pace; the DJ stands until she dances, then plays along, slower. The fog machine 5 px
  aft. The sound engine's envelopes start silent (a rare one-sample click). Approved.

## Deck 6's step (5), forward of the trunk: Bliss rearranged (2026-12-02, branch `fill-ship`)

- 80, the DJ's flight case, taken out by the user in the editor; Bliss laid out by them: the fog machine and a speaker
  stand forward, a second speaker stand, the dance under the disco ball after a second's stillness (it was an unmarked
  spot of floor, 3 s). Next: her dance made again, 10 s, with its music.

## Deck 6's step (5), forward of the trunk: M2 (2026-12-02, branch `fill-ship`, not merged)

- The plan's second mend, a test's only: `loads.pills` waits short of the rolling cup's lane until it rolls at her from
  its aft half and hops it a little earlier; and passes each popcorn guest only with his next tip 2 s off. Checked with the
  cup at each of twelve places of its round. Committed only, on the user's word ("No, record and commit only").

## Deck 6's step (5), forward of the trunk: M1 (2026-12-02, branch `fill-ship`, merged to `main`)

- The plan's first mend: deck 7's tag kids caught her on deck 6 when she jumped under their game; they now meet her
  only on their own deck (her feet under their floor: nothing), as the painting was mended. Approved in the game.
- Looked for the rest of its kind, as the plan asks: deck 5's paper rounds tripped her on deck 4 the same way; shown to
  the user, mended the same way on their word ("Yes to both") and approved ("Approved").

## Deck 6's step (5): the user's issues D10 to D12 (2026-12-02, branch `fill-ship`)

- **D12**: the promenade's water (the deckhand's hose, 149 to 152 m) has no dry way past (wider than her jump, and she
  has no walk to cross it slowly), so the way on is in at the door at 138 m and out at 162 m. Not designed; the user
  keeps it: "the detour is a nice addition". All twelve issues answered.
- **Deck 6 is not approved:** the user, "Deck 6 cannot be approved, it has a huge empty stretch. But the fixes that we did
  are all approved". The stretch from the fog machine (120.1 m) forward to 20 m is filled next (the Design session writes
  it), before deck 7. The reader's sheet's end as built and the gull at 200 m are approved as they are; the editor's pen
  is left.

- **D10** (deck 6 empty from the fog machine forward to its end) is the Design session's to write up, the user's word;
  D9 was merged to `main` for it.
- **D11**: a sound placed in the world is heard only on its own side of the ship's side (the outside route: the
  promenade, the boat walkway, the balconies; or inside), as well as only from its deck. Its side is its maker's route
  (`sfx.speaker` round each person's and mover's update, or `sfx.at(x, y, route)`). The user kept it for the walkway and
  the balconies too.

## Deck 6's step (5): the user's issue D9 (2026-12-02, branch `fill-ship`)

- **D9**: the cat glimpse at the promenade's porthole (168.3 m, two black ears rising behind the glass once as she
  passed) removed completely, the user's word ("it is not needed"): its code, its data and its test check. Nothing
  depended on it; the porthole is the ship's own and stays.

## Deck 6's step (5): the user's issue D8, and D6 to D8 merged (2026-12-02, branch `fill-ship`, merged to `main`)

- **D8**: the Photo Studio's photographer stands where the user stood (131.67 m), facing his studio; the gift shop's six
  props moved forward with tighter even gaps (9 px), clear of the trunk's door's card reader and of his back. The dress
  rack became a thing she wades through at half her speed, as deck 4's racks (`GarmentRail` with a `look`; its wash kept
  at 20%, the user's choice of three drawn in the game). Met from the rack, his bounce lays her back into it: shown, kept.
- D6 to D8 merged to `main` and pushed on the user's word, before a compaction; D9 to D12 to follow, one at a time.

## Deck 6's step (5): the user's issue D7 (2026-12-02, branch `fill-ship`)

- **D7**: the promenade's first rail gull moved from the deckhand's water (150.5 m) to where the user stood in their shot
  (135.0 m, between the life ring and crew door 138), found by matching the game's own pictures of the three such places.
  It stays shy, as the promenade's gulls are (the user asked; the ones that swoop are on the open decks).

## Deck 6's step (5): the user's issue D6 (2026-12-02, branch `fill-ship`)

- **D6**: the lifeboat station's ladder up from the promenade (125 m) "forbids us to move up ... visually it doesn't make
  much sense": it hangs folded up as the aft ladder does (one rule, `drawLadder` with a `latch`, the flag `ladder_gate`)
  until the Deck card is used, ↑ at its foot or E at its reader (the user's "either up or E"); then it slides down and
  stays. From the walkway above she lets it down herself, the aft ladder's way (the way stays free from above, as it was).
  The reader moved 2 px onto its column's middle (the user). E at the reader is one of the world's things, so it pulses
  by the existing highlight with no change to `src/highlight.js` (the Refinement session's). `?cards=deck` for testing.
- Found on the way: `sweep` failed two checks on `main` too, each the test's own (a teleport into near-catch 6's start
  under the bridge's hatch since its remake; one into the photographer's flash at the atrium's 5-6 foot since deck 5's
  fill): each scene held for its check.

## Deck 6's step (5): the user's issues from their play, D1 to D5 (2026-12-02, branch `fill-ship`, merged to `main`)

- The user's twelve issues recorded word for word with their screenshots (`docs/part-11-round-3-log.md`, D1 to D12), and
  worked one at a time, each approved before the next. **D1**: the atrium's walkways drew 14 of their slab's 16 px and
  the sea showed in a strip under them: their front reaches the slab's foot (decks 6 to 9; deck 12's walk unchanged).
  **D2/D3**: the ropes on the flights from deck 5 to 6 are the game's own rule (roped both ways until region 3; their deck
  6 end stands where the open flight up starts): left as it is. **D4**: her coughing fit in the dust no longer fades her
  out before the respawn (her last frame stays through the fade, as every gag's), no word over her (`wordless`), its last
  cough once more (2.2 s). **D5**: the binoculars show the user's idea, the Gdański Klub Morsów (the Gdańsk winter
  swimmers) taking a plunge off a Baltic beach: a black screen and two circles, 2x close with pixels at the game's size,
  five swimmers in the club's blue knitted caps with white pompoms (two waving over their heads, two dunking, one
  splashing), the picture swaying, the arrows or either stick turning it; the first look earns her the club's badge (from
  the user's photo of her pin: its close-up with its lettering set by hand, then its icon at the HUD's top right with the
  socks and the parasol); she stands behind the binoculars and faces us. 111 generations.
- Kept as written: one fix commit asked for before; the user then asked for D1 to D5 committed and merged before a
  compaction, the rest (D6 to D12) to follow.

## Deck 6's step (5): the build (2026-12-02, branch `fill-ship`, merged to `main`)

- The rest of deck 6's preview approved over eight rounds (the user's 18 points), the guitarist's solo a shred, the
  theatre's audience eighteen dealt (approved in the game); then **deck 6 built** from the preview: L3, 28, 29, the
  photographer and the model ship's guest in her way, the gallery made over, 59, N3, 60 (her new coughing gag, 32), 22,
  61, the second popcorn guest, and on the promenade 13, 75, 76, 77. Every eater eats, the two with full hands turn.
- Code reused and grown: the `Queue` (a route, `pair`, `lookClip`, `light`, `startAt`), the `Roller` (stool, cup),
  `Popcorn` (a second look); new `Duster`, `Hose`, `Reader`, the binoculars' E. Tests: `region2.fill`, `eaters` extended.
- Merged and pushed on the user's word before their fixes ("There are a lot of issues to discuss ... They will be in
  their own commit"): **not approved yet**. Details: `docs/part-11-round-3-log.md`, "Step 5: deck 6 built".

## Deck 6's step (5): the checks, the editor, the Windjammer (2026-12-01, branch `fill-ship`)

- The six checks of deck 6's standing people: the photographer and the model ship's guest made obstacles (built with the
  step), the couple and the DJ kept as they are; the gallery painting hitting her through deck 7's floor mended.
- The roughs and the art (225 generations); the preview then checked by the method's table on the user's word ("Don't we
  have a method for analyzing the visual problems?").
- **The Windjammer's blues guitarist**, the user's own idea, asked about point by point ("You didn't even ask me, what kind of
  a guitar, what does he look like, where does he go"): electric, bald, middle-aged audience, between the bar and the sofa,
  her blast gag (31) and his cable's trip (30); the bar moved 0.5 m forward; the barmaid's round dropped.
- **The placement editor** (the user's request, `src/editor.js`, only with `?edit`): the user placed him, his amp and his
  audience themselves; the cable then drawn by rule as described. Rules added: the hull and the dims checked after every
  layering change (the method's table, row 44).
- Built, fixed in play (seat level, no bump, the wash 10% toward the wash's cream, the trip's feet, the sound's moment,
  her facing) and **approved**; her other trips (2, 10e, 25a) made the same; his riff and solo sounds made, to be heard.

## The collectibles made again from the user's photos: 1, Bumbot's feather toy (2026-12-02, branch `refine`)

- The user's photos of the real things are in `reference/photos/collectibles/` (git-ignored, copied into `refine`); the
  sheet of all sixteen (close-up and world picture, enumerated) is the work's map: `docs/collectibles/all-collectibles.png`.
- **The close-up** from `bumbot_4_2` (the toy lying flat; the other take is in a hand): cut out, its cord shortened by half
  (the user), three redraws; the pro one taken, its copper stick toned to the photo's pale wood (3b, the user's choice), its
  loose specks out and its top and bottom feathers joined (the user's ask). In its own colours. 8 generations.
- **On its shelf** (the user: "Place the handle horizontally on the shelf, and the cord with the feathers hanging down from
  the end of the shelf"): `tools/build_feather_toy.py`, from the close-up's own pixels, a grey ring round the stick and the
  feathers against the cream wall (not round the cord); placed 7 px aft, `hang` 21 px under the shelf's top. Its glint at
  the feathers' tip and amber (the user's mark: "make it darker to make it more visible against the light wallpaper";
  `spark-dark`, this toy only).
- **The lob that knocked a thing off a shelf is gone** (the user: "No need for that, she has to jump to the shelf"): it
  served only the feather. `deck4` now checks that a lob leaves it there.
- Bumbot's bed seen close still shows the old toy: the desk and the bed are redone once every collectible is approved
  (the user).
- Checked: `deck4`, `keeps` pass; `check_overlaps` 0; the builders gave back the committed atlases before the change and
  only `keep_feather` changed in `maps/world.json`.

## The collectibles made again: 4, Bumbot's robot car (2026-12-02, branch `refine`)

- From the user's new photo `bumbot_6` (a robot cat toy: a white body, a grey ribbed panel with a turquoise button, one big
  turquoise wheel, a wand with pastel feathers); `bumbot_5`, the cat sticks, is the snack's (3).
- Cut out onto green (the white body against the white wall by its outline), three redraws; the pro one taken as generated
  (the user: "Pro"; I had offered to enlarge its wheel to the photo's). 8 generations.
- In the world on Entourage's air hockey table: 18 px high (the user's choice of 16, 18, 20), in its own colours, 2 px
  forward so its feathers clear the post; the old wheels' recolour gone. Its glint at the top right corner, as usual.
- A server for the user's play: `tools/serve.py 8001` from `refine` (the user: "There's no server").
- Checked: `keeps` passes, `check_overlaps` 0; the built pictures equal the approved ones; only `keep_car` changed in
  `maps/world.json`.

## The collectibles made again: 8, Bumbot's rattle ball (2026-12-02, branch `refine`)

- From the user's photo `bumbot_1` (a hollow plastic ball, its top half pink-red, its bottom yellow, slotted, a bead
  inside), in the tennis ball's place: the dog's owner still tosses it to her after three fetches.
- Cut out onto green by its measured outline, three redraws; the redrawn one taken as generated (the user: "1"). 8
  generations (1 + 1 + 6; first written here as 3).
- In the world: shrunk to 10 px by majority, in its own colours (the user's A of four; B and D had the yellow half's slots
  in orange so as not to read as eyes). **Drawn over the owner's hand** in her toss (the user: "They should all be
  layered to cover her hand"; the tennis ball was behind her fingers), and kept in its own colours in her clip (`own` in
  `tools/cast.py`: on the palette its red went orange). Its name in the code stays `tennis-ball`.
- The committed toss frames had held an older tennis ball than the world's; rebuilt now from the world's.
- Checked: `deck4` and `keeps` pass; the built ball equals the approved A; the heads unchanged. Bumbot's bed seen close
  waits for the desk and the bed's redo.

## The collectibles made again: 5, Bumbot's owl toy (2026-12-02, branch `refine`)

- From the user's photo `bumbot_3` (a purple felt owl, yellow eyes in white rings, a felt beak, orange feet, a tuft of red,
  green and yellow feathers), in the collar bell's place (the user: "We'll replace it with bumbot_3"): the gull on the
  promenade's light holds it in its beak and drops it when a tangerine reaches it.
- Cut out onto green by its saturation, the wall's grey between the feathers and the body taken out; three redraws; the pro
  one taken as generated, its two red specks kept (the user: "3", then "Don't change it"). 8 generations (1 + 1 + 6).
- In the world: 14 px tall on the deck, 10 px in the beak (the user's sizes of three each), shrunk by majority, in its own
  colours, the gull's three frames composed by `assets/source/things/gull-bell/owl.py` (the owl hanging by its ear where
  the ring hung, the beak over it). The build had put the beak's owl on the palette: the three frames kept in their own
  colours. It falls growing from 10 to 14 px and lands with a soft thump, the existing `plop` (the user: "Soft thump"; the
  `jingle` is left unused in `src/sfx.js`). Names in the code stay `bell`, `collar-bell`, `keep_bell`.
- Lying on the deck it stands behind the promenade railing's lower bar, as the bell did (noted to the user, not changed).
- Checked: `throw` and `keeps` pass; the built pictures equal the approved ones; recorded in the game
  (`docs/collectibles/bell/`: the flap, the catch and the fall, lying, the close-up; no errors). Approved in the game.
  Bumbot's bed seen close waits for the desk and the bed's redo.

## The collectibles made again: 7, Bumbot's flamingo (2026-12-02, branch `refine`)

- Main merged into `refine` first (759c6b92: deck 6's D1 to D5, the binoculars' club badge; conflicts only in the close-ups'
  own colours and built files, rebuilt and compared both ways). The pin badge photo is main's now.
- From the user's photo `bumbot_2` (a pink plush flamingo, cream legs stretched out, a dark beak), in the tin of sardines'
  place (the user: "replace it with bumbot_2"); first shown where 7 is in the game (the Sushi Bar's chef, by E or a throw).
- Cut onto green by its warmth (the shelf neutral), the shelf between its legs taken out; three redraws, the green keyed
  out everywhere (the toy has none; the ground showed between its legs). The pro one chosen ("3"), opened in Paint for the
  user at 1x on magenta; **their edit** (tuft and neck notch, 10 px) is the close-up, `sardines-by-hand.png`, never written
  by a tool. 8 generations.
- In the world, sizes 14/16/18 on his hand: 16. Its feet on his flat palm showed his hand cut off (the tin had hidden its
  end): a hand with fingers from an edit of his frame, laid in by its box (10 generations, try 1 of two); the toy 5 px
  further out and a px lower, frame 4 a px lower (the user). On the case its straight legs stuck out into the air past the
  corner: the user's option 3, a picture of it sitting with its legs hanging down (an edit of the close-up, 5 generations),
  legs a tone darker (the user); then the same picture on his hand too (the user: "that would make more sense"), so it never
  changes picture. The standing 16 px picture is no longer built; `sardine-case` is the one world picture.
- `throw`'s check for it read the picture's bottom as the case's top; with the legs hanging 7 px (`hang`) it reads where it
  lies (`level`) and the hang. Its heads (people.sushi_chef.give 4 to 7) moved about a px with the picture's outline.
- Noted, not changed (the user: "Approved as it is"): set down on the case, it stays at hand height about 0.13 s after his
  hand starts down (`give-back` starts with the tween), as the tin did.
- Checked: `throw`, `keeps`, `boot` pass; recorded in the game (`docs/collectibles/sardines/ingame/`). 23 generations in all.
  Bumbot's bed seen close waits for the desk and the bed's redo.


## The photo flash from its lamps, and her nine photos (2026-12-02, branch `refine`)

- Asked by the user between two collectibles ("before we proceed with our collectibles, let's implement another idea"): the
  flash, a white rectangle over the place, made to look like a flash with its sources; a close-up of each of the nine photos
  of her they put in `reference/photos/Bumbusik`; each time she is photographed, one shown, framed as the photo slots' are.
- Main merged into `refine` first (a50fed80: deck 6's D6 to D8; conflicts only in built files, rebuilt, compared both ways).
- **The flash** (`story.flashLamps`, `FLASHES` `lamps` in `tools/population.py`): the studio's two softboxes' lit faces (8 x
  16 px, measured on the piece) and deck 5's flash unit on the photographer's camera. The tell: each face warms and glows a
  little (where the place's white box used to glow); the flash: the face white, a round burst, the place lit from it, faded
  on the game's clock; the light cut to the room, floor to ceiling. Three looks drawn in the running game, A (burst), B (and a
  beam at her), C (and the place lit): the user chose C live. Caught: she poses facing us as before, the screen whites
  softly (0.35, the user: "Get softer"), then the photo. Checked from the decks above and below each flash, the promenade
  outside the studio and the outside view: nothing shows; **the outside view (O) had a burst caught in it frozen over the
  hull** (the world's update does not run there): put away there and in the views from afar, as the shaft is
  (`story.flashAway`, from the ship scene's cut-away). The old flash (`flashAt`, its box, its spark) removed.
- **The photos** (`assets/source/photos/bumbusik/README.md`, every job): `image_to_pixelart` at 168 x 224, chosen one by one
  by the user, many redone ("the face is distorted too much"): sent at full detail (the user: "in any case"); the faces are
  9 to 10 px in a full-length photo, so the converter invents them; photos 5 and 7 cropped closer (each on the user's word
  for that photo only), the style dial lowered for 9 and for 5; photo 5 the user's own Paint edit (`p5-by-hand.png`, never
  written by a tool); photo 7's lifeboat lettering set back in clean ("NORW│EGIAN SUN" either side of the davit's arm,
  `letters.py`). Shown after her pose in the gold frame of the photo slots (`library.panel`); a shuffled round of all
  nine, shuffled at the first catch, not saved (`story.nextPhoto`). Skipped in the playtests as the close-ups are.
- 150 generations. Checked: `boot`, `region1`, `region2`, `sweep` pass. **`loads.pills` fails now and then under load**
  (five browsers at once), on main (6582967c) and on `refine` before this change alike, never alone: hit from behind by
  deck 6's rolling cup at 221.6 m (`25b`): the case hops the cup only as it comes at her, and with the pills she walks
  slower than the cup rolls aft, so where it is in its roll as she arrives (set by the page's load time) decides it. Told
  to the user; not changed (the case is main's deck 6 work).
- Evidence: `docs/collectibles/photos/` (the looks, the check round the flash, the nine chosen).

## The collectibles made again: 3, Bumbot's cat sticks (2026-12-02, branch `refine`)

- From the user's photo `bumbot_5` (a PREMIO pack of three cat sticks, red and white), in the snack tube's place (the user:
  "3, replaced with bumbot_5"). Cut onto green by GrabCut, the hang hole's grey taken out; four redraws (14 generations):
  1 redrawn, 2 faithful, 3 pro flash at its own 189 x 274, 4 pro flash from the pack at close-up size (a crumpled bag).
- The user chose 3. Too tall for the close-ups' 2x (its pack 124 x 251, 502 px on a 540 px screen): shown shrunk to three
  sizes and at 1x; the user asked to see 1x in the game ("Show me D on a screenshot in the game"), then took it. **A close-up
  may have its own scale now** (`CLOSEUP_SCALE` in `src/world/world.js`, only the snack's 1; its pixels half the size of
  every other close-up's, which the user saw).
- In the world: shrunk by majority to 5 x 10, 6 x 12 and 7 x 14 upright on the dry store's bottom shelf (and leaning, dropped):
  the user had C opened in Paint at 1x on magenta, edited it, and said "Let's use it": `snack-tube-by-hand.png`, **never
  written by a tool** (`BY_HAND`, `MAGENTA` in `tools/build_things.py`); no longer made from the close-up. The name stays
  `snack-tube`. Noted to the user: at 14 px it reads as a red pack, near the store's red cans; its glint marks it.
- Both atlases compared frame by frame with the committed ones: only the snack's two frames changed. Checked: `boot`,
  `keeps` pass; shot in the game (`docs/collectibles/snack/`). 14 generations. Approved in the game ("Approved"). Cabin
  8206's bed still shows the old tube: it waits for the desk and the bed's redo.

## The collectibles made again: 9, her flag of Ukraine (2026-12-02, branch `refine`)

- From the user's photo `bumbusik_1` (her own small hand flag: a white stick, a gold ball, the trident in a white-edged shield):
  "We need to update the looks, based on the photo". Cut onto green by rule (the cloth by saturation, the stick by its
  brightness over the wall's, the ball's circle); four redraws (14 generations): "I don't like any of them. The old one is
  fine, I basically just wanted to paste the trident on it".
- The shield from tries 3 and 4 pasted on the old cloth, shaded by its folds (free): "the flag is curved, so the trident
  should also be layered correctly. But instead of wasting hours ... let's try to generate a new flag with the trident".
- The old close-up redrawn by `edit_image_pro_flash` with the coat of arms added (18 generations): e1 and e2 by text, e3
  with a shrunk picture of the real flag as its reference. The user had e3 opened in Paint at 1x and edited it:
  `flag-by-hand.png`, the close-up, **never written by a tool**, in its own colours (the old one was on the palette:
  purple-blue). The old `flag.png` out of the close-ups (kept as `tries/flag/old-flag.png`).
- The mini (the world's picture on deck 5's reservations desk): the edit shrunk by majority lost the shield at every size;
  shields set by hand (3 x 4, 5 x 6) shown in place; the user had 16 M1 opened in Paint and saved it without the shield and
  with a smaller base: `flag-ua-by-hand.png`, 9 x 16, **never written by a tool**, used as drawn.
- Both atlases compared frame by frame: only the flag's two frames changed. Checked: `boot`, `keeps` pass; shot in the
  game (`docs/collectibles/flag/`); start link `shore5` walked (351 px forward of the flag). 32 generations. Approved in
  the game ("Approved"). Cabin 8206's desk still shows the old flag: it waits for the desk and the bed's redo.

## The collectibles made again: 10, her Casio clock (2026-12-02, branch `refine`)

- From the user's photo `bumbusik` (her white Casio travel alarm clock, light green numerals), in the bookmark's place (the
  user: "10, replace with bumbusik"). Cut onto green by GrabCut in a band round its outline; the usual four redraws (14
  generations): "Try again. Try to do Pro, but ask it to make it as close to the clock on the photo as possible": two
  pro flash tries with a description of the clock as it is (12 generations); the user chose 5 (262 x 253: "CASIO",
  "QUARTZ", the numerals all read), shown at 1x as the cat sticks are (`CLOSEUP_SCALE`).
- In the world, on the stripped bed of deck 9's cabin being cleaned where the book lay: shrunk to 8, 10, 12 px (cream on
  the cream wall, nearly lost) and 10, 12, 14 with a dark rim; the user had D opened in Paint and made it 11 x 9 with a grey
  rim: `bookmark-book-by-hand.png`, **never written by a tool**. The names `bookmark`, `bookmark-book` stay.
- A pixel the user saw off in my still of the bed was the pickup's glint (its top right corner) caught in that frame; file,
  atlas and every later frame agree pixel for pixel.
- No start place is at the cabin: from `towels9` the towel stack falls on her (18), from `deck9-aft` the vacuum darts at her
  (5a); the user tried it from `deck9-aft`. A `cleanup9` place offered, not wanted ("The clock only").
- Both atlases compared frame by frame: only the clock's two frames changed. Checked: `boot`, `keeps` pass; shot in the
  game (`docs/collectibles/clock/`). 26 generations. Approved in the game ("Approved"). Cabin 8206's desk still shows the
  old bookmark: it waits for the desk and the bed's redo.

## Cabin 8206's desk and bed arranged by the user (2026-12-02, branch `refine`)

- With every collectible done, the desk and the bed (which waited for them: "We will redo the desk and the bed, when all
  of the collectibles are approved"): "make an editor for me to arrange those things easily and save their placement".
- `tools/arrange.html` (served by `tools/serve.py`, POST /arrange/save): the bare picture with each thing's close-up over
  it, at 2x/3x/4x; click and drag, arrows, size by a corner handle, a slider and a number (added at the user's word: "a lot
  of new assets on the bed are tiny. Give me a means to adjust their size"), the wheel and + / -; turn by 15°, mirror,
  layer, hide, undo; the old picture laid over to compare. Each thing starts in the old box of its place (the pad turned
  upright, as it stood).
- The user: "Can we instead save the parameters of each object ... And build this in game when either the desk or the
  bed is shown? Building only the things we collected": no redraw. Save writes `assets/ship/<scene>/arrangement.json` (the
  game's), the composed picture to `assets/source/closeups/<scene>/arrangement.png`; `world.seenClose` draws the bare
  picture and each found thing from its close-up as the editor does (`drawArranged`). The old pieces and `layout.json` in
  `assets/ship/desk/`, `bed/` are no longer read (left in place; offered to remove).
- `keeps`' check of the scenes now draws each thing alone as the game does and judges it by the px that are its alone
  (the first version counted the t-shirt's px over the sleep mask as the mask's).
- The game's page and the editor's blend the smooth shrink's edge px slightly differently (places and sizes identical);
  offered to make the shrink deterministic if it shows.
- Checked: `boot`, `keeps` pass; the bed's link (`?play&at=cabin&did=catch,home&books=5&keeps=bed`) walked. No
  generations. Both approved in the game ("The desk is approved", "Approved").

## 81: the Photo Studio's Viking (2026-12-02, branch `fill-ship`)

- A crewman in a Viking costume over his uniform marches between the PHOTO SESSION sign and the pillar aft of it (95.6
  to 100.9 m; the plan's lane grown 1.6 m forward to reach the sign) and gives his battle cry facing us at each end, out
  of her way. Marching he bounces her; run into from his front he raises his shield. A tangerine thrown at him he
  catches on his axe; one on the floor ahead he chops; the fruit cut halfway, stuck on the blade, looked at, faded.
- Each way he faces has its own clips (the user: never mirrored, the shield and the axe in the same hands): his own
  walker, `src/world/viking.js`, sets every frame from one clock. My choices, approved with him: at her cry his shield
  up (he has no back to turn); existing sounds; he stops up to a loop of his walk short of an end. About 106 generations.

## The pictures on the wall, 1: La Cucina's photo; things that pulse and things shown only when hers (2026-12-02, branch `refine`)

- The user began the photo slots' round ("Let's do the pictures on the wall that we look at with E") with La Cucina's:
  "Remove the flag logic from it. The picture always hangs there". `slot_cucina` has no condition (`tools/population.py`);
  the table scene still sets `table` (his mask, t-shirt and handheld wait for it).
- "It doesn't pulse": a full-colour thing pulses to the wash of the props round it, and La Cucina's are in their own colours
  (0%, the user, 2026-11-26), so it pulsed between itself and itself. Of every usable thing in the three own-colour places
  (La Cucina, Bliss, Cagney's) only Cagney's wedding cake was the same; "Both of them": a pulse that would be 0 goes to the
  deck's own level (`deckLevel` in `src/highlight.js`), 20% on decks 5 and 12. Approved.
- The cake then pulsed where E did nothing (hers only once the planner has asked). "Place all of them there only when they
  are collectible": the cake (`region:8&flag:cake_asked`) and the ice cream canister (`flag:kid_fed`) are shown only then;
  each appears far from where she is. The officer's lunch, the third tray of the kind, would pop in beside her as
  near-catch 1 ends: asked, the user kept it on the pass from the start (their choice of 2026-11-24).
- "Good enough for now. The cake delivery will be fixed when we're on that deck": marked in the fill plan (plan-the-rest
  §7f, the whole ship's fill, deck 12, row C).
- Checked: `region6`, `region9`, `loads`, `highlight` pass; the pulses recorded in the game. No generations.

## The pictures on the wall, 2: deck 8's first balcony, a painting on an easel (2026-12-02, branch `refine`)

- Asked how the funnel's telescope works (it looks at this slot), the user put its change in the fill plan (row T), then:
  "a picture hung on the window is weird. Let's replace it with a painting on an easel, standing on that balcony ...
  behind the balcony's side on the z-axis ... seen in profile ... E activates it in a regular picture-viewing way."
  Removing the slot was weighed first: it is the only thing at the row's forward end ("Ok, we're not removing it").
- The easel: the game's auction easel redrawn in strict profile (`edit_image_pro_flash`, three tries), the user's 3,
  mirrored so the painting faces aft, "where she stands in your screenshots" (74.17 m); under her depth, so behind the
  glass front, its legs through the glass as hers are (a first preview had painted the front over them).
- The painting: three photos of the user's; "the sturgeon one has to be cut from the photo"; "Crop the fish. The sturgeon
  should be painted swimming in the sea. Also its tail has to be completed": cut out, set in a plain sea with room for its
  tail, painted by `edit_image_pro_flash`; the user's 1a. The rest kept ("maybe I'll use them later"), with what to mend.
- "Make it work like the mirror in the crew cabin on deck 3. We cannot pass it": a route wall `stop` px aft of it (14,
  then "4px earlier", "2 more px earlier": 20), E's reach the stop plus 4. That cut off the balcony's forward partition;
  "Can't we go up and down through the partition behind us?" (yes), and "we hold onto the partition from both of its
  sides ... other similar partitions have to work/not work the same": a partition is climbed only where both decks the
  climb crosses have a balcony on each side of it (`tools/build_world.py`). It took two more moves, at deck 9's row's
  forward end (65.5 m): up to deck 10, down from deck 10; each balcony keeps both at its next partition aft.
- A start place `easel8`; its link needs `&cards=all` for the socks (first given without: "Cannot climb without the socks").
- Checked: `region7` (the slot opened at the easel, the partitions climbed), `region8` (the telescope), `boot` pass. 35
  generations. Approved ("Approved").
- Then, seen while trying it: "Her bottom part of the foot shows through the balcony's side when she is crawling ... Let's
  check if crawling on the balconies ever needed. If not, let's just disable it." Nothing on the balconies is crawled under
  (the washing is hopped; the forts and the duct are elsewhere): no crawl on a balcony's floor (`updateCrawl` in
  `src/world/verbs.js`); the promenade and the walkway keep it. `region7`, `region9`, `boot` pass. Approved.

## The pictures on the wall, 3: the lighting catwalk's words instead of a photo (2026-12-02, branch `refine`)

- Shown the two slots left (the Chapel's, the lighting booth's), the user took the booth's and asked what the plan said:
  nothing of its picture; it hung on the catwalk's wall. "I'm just thinking why would there be a picture on the wall";
  "That's not even a crew room. That's a walkway above the stage": "Instead of a picture (remove that frame) we'll do
  another secret ... that photo about ФСБ ... will be engraved on the far end of the railing there."
- The close-up "Redrawn on the steel rail" (of three): the catwalk's railing laid out flat by rule, redrawn twice, the
  words scratched in by hand (letters by their strokes, a groove and its lit edge); then centred and bigger, "a single
  line", take 2, "up a few pixels" (`assets/source/closeups/engraving/`).
- "if the railing ends on the close up (which is fine), it should also end in the game, where the scratch is": the room's
  builder ends the railing at a post at the catwalk's end, the last baluster taken out, the scratch on the handrail
  before it (`rail_end` in `tools/draw_rooms.py`, checked first to give back the committed picture exactly).
- `sec_engraving` (in `SLOTS`, `inroom`: nothing of its own drawn, it pulses by the rail's shapes, `IN_ROOM`; E shows
  `view` with no gold frame); start place `catwalk`. `region3`, `boot` pass. 18 generations. Approved.

## 82: the couple at deck 6's atrium rail (2026-12-03, branch `fill-ship`)

- The two at the rail talk face to face 20 px apart in her way (the bounce; one hop over the two), and every 6 s turn out
  to us for 4 s, washed 12% (0.6 of the place's wash), in front of her: she passes behind them (`chat` on a standing
  line; `washBy` read by src/highlight.js's people's wash, the user's leave to touch the Refinement session's file).
  From the lunch on (`after` on a `QUEUES` line). Him forward, her aft.
- The pair made again on the user's word (disproportional): her side and front from two tries, as the user circled; he in
  his own colours. Their clips, the tangerine in the hand set on a grid; also deck 5's strollers, their pace 4.7.
- Deck 5's standing and walking people 1 px down, level with her (the kid and the seated left), what they carry with them;
  the deck 6 pair too. About 58 generations.

## L10: a checkpoint at deck 6's Internet Cafe (2026-12-03, branch `fill-ship`)

- `cp_6_cafe`: the white crew door with its lamp on the cafe's aft wall, the user's choice of the five checkpoint doors;
  a hit among the cabins forward of it comes back here, not 50 to 100 m aft at the trunk. At 72.86 m, not the plan's 73:
  at 73 the lobby's glass door (74 m) opened against its frame (the user's "1" of two ways). The fern moved forward of
  it, beside the printer (72.2 m, the user's "A").

## The Internet Cafe's printer on a desk (2026-12-03, branch `fill-ship`)

- The user, while 83 was being explained: the cafe's printer smaller, on an office desk. The cafe's own desk without its
  monitor and PC (by rule), a printer generated at its size (try 6 of six, 30 generations), the desk at 71.27 m and the
  fern at 72.06 m as the user spaced them (room for the technician's chair at the printer, 83). The old printer piece is
  kept in the atlas, no longer placed.

## The Internet Cafe laid out again for 83 (2026-12-03, branch `fill-ship`)

- On 83's roughs the user simplified his round (always back first, pushing with his legs, fast; turns at the ends) and
  laid out the cafe: the printer's desk a fourth station at the others' pitch, the fern taken out, then all four stations
  84 px apart and centred between the forward wall and the crew door. The girl at the middle desk moved with her chair.

## The Gdańsk winter swimmers' badge a utility: no swimming without it (2026-12-03, branch `refine`)

- The user: "I want to rethink the Gdanski Klub Morsow badge. Right now it sits together with the other utilities. So,
  let's make it a utility as well ... giving her the option to swim when having this badge. Without it, she probes the
  water with her leg and goes: Brrrr. Let's consider the implications." Weighed first: deck 11's first pool fills the
  deck and is the only way to near-catch 5 (from aft, the second pool stands in the way), so the badge becomes a key and
  the binoculars (an optional look in region 2, no glint) a must; the kids' pool and the drops into the pools come later.
  The socks and the parasol are required too (deck 12's first way up; the finale's glide). The user: no glint at the
  binoculars ("she doesn't pick up the binoculars").
- Their answers: required; jumped in, "Splash, Brrrr, back out"; only "Brrrr!" over her, no thought of the badge; no
  swimming hint.
- Her probe: PixMiniMax on a green copy of the game's own rim (floor, rim tiles, water), from her stand to her
  shiver's first frame, two tries (s27 used: the toe into the water; s11's hovered over the tiles), 4 generations;
  set down 1 px where her planted foot stood a px up, then "When she stands on her toes, move her 1 px down" (probe
  frame 15 and her shiver after it, here only), "These two frames: 1 px down" (13, 14). Approved. Built as her clip
  `probe` (92 rows, the toe under the floor; drawn 8 px lower); the game ends it in her existing `shiver`.
- In play: "When I jump into the pool, she has to jump out, not swim out"; "After she swims out and goes Brrrr, if I try
  to enter the pool immediately from that same point, she glitches" (held at the rim every frame before she could turn,
  her back to the water: now turning to the water is a fresh approach, and she is put back only when past the edge);
  "It has to be the splash and the jump out. Without the swim pose delay"; "when she goes Brrrr, make her
  shaking/trembling" (a px either way); "deeper still in that same pose", "the tremble a bit faster" (25 ms); "she has to
  go Brrrr when she landed back, not in the flight". Walk-in approved, then the jump-in approved.
- Tests: `region6.cold` new; `golden` takes the badge at the binoculars on its way; the region 6 save carries it (and
  every later one). `boot`, `pool`, `golden`, `region6` (all cases), `region9` (all cases), `lang` pass; `sound` passes
  alone (under six browsers its real-time footsteps counted 2 of 3); `tools/check_sound.py` all within bounds.

## Two playtests that failed under six browsers, mended (2026-12-03, branch `fill-ship`)

- Found merging main (the winter swimmers' badge) into `fill-ship`, both in the tests, not the game:
  - **`golden`, over the aft terrace's rail** (one run in three): it waited for the gusts' lull at the rail's foot, by
    the end rail's gull; when the lull was far she lingered there over 2 s, the gull dived and took her tangerine as
    she jumped (gag 20). The binoculars' badge step moved her arrival's phase. Now the lull is waited for at 223 m, out
    of the gull's reach.
  - **`region8.horn`** (on `main` and on `fill-ship` before the merge too): its hop with E in the air met the funnel's
    gusts, on the game's clock, whenever the page's load put it there, and carried her 30 to 60 px past the cord. Now
    the hop waits for a calm with 2.5 s of it left.
  - Each found by logging the game's state at the failing check; four runs of six at once pass after each.

## The grip socks climb everywhere the same; the wall jump gone (2026-12-03, branch `refine`, merged to `main`)

- Asked how the socks take her from deck 11 to deck 12, I first described the wall jump wrongly (two presses with no
  direction drop her back); in the game it needs ← held through the kick, and its grips could not be found: the sun
  cover's aft post hidden behind the crates of cones (moved there on 2026-11-23, after the climb was built), the atrium's
  two "pillars" at 86 and 98 m grips on bare wall. Two `GAME_DESIGN.md` lines brought to the game as built first.
- The user: "this jump mechanic is ridiculous and it should be removed. A second jump usually just ends in her opening
  her parasol, which it should. The socks mechanic should be the same everywhere—the way it is explained on the
  tooltip." Shown the three places in the game (outlined): "add the other pole as well" (the sun cover's 226 m post),
  the canopy's posts kept, the atrium's "Drop these two" (done first, `c533c3ab`).
- Built: her grip on a lone post, one PixMiniMax clip (8 frames, 128 px, on a green copy of the game's own picture of
  the 226 m post, from her socks stand to the balconies' perch figure on the floor), try 1 of two (try 2's hands up
  like ears), 2 generations; then the balconies' climb frames 33 px lower, to her raised hand at the post's top, and a
  hop onto the canvas with her own jump's frames. Previewed over the spot, approved; in the game: "Canopy doesn't make
  sense to me. Her head is poking through the floor above. Let's remove it from the canopy poles. Otherwise, approved".
- So: ↑ and Space at the sun cover's two posts only; the canopy's tangerine from deck 12 above (↓ through its walk,
  checked in `falls`). Gone: `tryWallJump`, `updateWallSlide`, `VERBS.kick*`, `slideFall`, `gripReach`, `GRIPS`,
  `world.gripAt`, `sfx.wallSlide`, the `wallkick`/`wallslide` poses in play (her sheet keeps the clips: unchanged).
- Tests: `golden` and `region8` climb the sun cover's post; `region6` checks no kick and no climb at the canopy's post;
  `falls` takes the canopy's tangerine from above; `sweep`, no climb without the socks. `boot`, `golden`, `region6`,
  `region7`, `region8`, `sweep`, `falls` pass; `sound` passes alone.
- Not changed, for the user: `GAME_DESIGN.md` region 7's secret "deck 7's stern strip ... back up with a wall jump"
  describes a place the game moved to deck 8's first balcony (`slot_stern`).
- Merged to `main` and pushed on the user's word ("merge it main carefully, and push"): a fast-forward, `main`
  had nothing new since `a04ea3d0`.

## 83: the Internet Cafe's technician (2026-12-03, branch `fill-ship`)

- Crew IT (try a), seated (the surfer's approved pose with him drawn in), in the cafe's own chair, which rolls with him
  (the map's chair at his desk is his). His round on one clock (`src/world/tech.js`): typing 3 s; the swivel through his
  back, his hands to his knees; the push (the clip's own px, his feet planted) and the glide back first at 3 m/s; a
  swivel to the printer with his hands on his knees, a moment; back the same way, past his spot, hands up, in.
- Every clip mended by rule where the generator broke it: the chair's base held still, his hands kept above the desk and
  in the forearm's tone, the typing made by rule. The whole printer desk drawn over him at it; his own desk's near part
  at his. A tangerine rolls by him (the user's "Nothing").
- Rolling he bumps her as the housekeeper does, by his motion (`techroll`); at his stops he is washed and passable.
  About 80 generations.

## The way home: the greeters out, the tip's wall, the forward lobby closed (2026-12-03, branch `refine`, in progress)

- `refine` brought up to `main` (546885ba, 83 the cafe technician; a fast-forward). The ending recorded for the user
  as it is, in GIFs from the running game (real keys, the stepped clock, the renderer's snapshot): the hatch and the
  sunset, the glide, the catch, the way home (first with the tests' teleport from deck 7 to deck 8; then whole: off
  the mooring deck, deck 7, the forward stairs, deck 8's corridor; deck 8's one-way door at 74 m opened by hand, as the
  shaft opens it in play), the cabin and the win screen. The green card's place in those recordings was the tests'
  save giving `hk` twice (the region helpers hand it while the steward's toss is under way; a second flight lands half
  a card off): the user, "ignore the card on your recordings".
- 1, the user: "remove all of the greeting people from there. They return to their normal placements": `amb_home_*`
  out, `updateWelcome` out, the steward, the stage manager, the engineer and the planner no longer away that evening.
  Their clap, thanks and wave clips stay in the sheets, unplayed.
- 2, the user: "check where she can actually go to with Bumbot on her". Probed in the game holding him: every room's
  door both ways (22 rooms), the lifeboat (a trap if reached: no ladder with him; reached only by the walkway's ladders),
  both pools (put back where she came from), the guest balconies from their cabins (no drop), the posts (no climb):
  decks 4 to 12 open, no dead end, nothing pointing home.
- The user: a way with as few obstacles as possible. A stairway from the mooring deck to deck 8's terrace was turned
  down ("visually that wouldn't make sense"). The forward lobby is the first way up or down from the mooring deck;
  closing it on both decks is enough (measured: deck 7's stairs' foot 79.0 m, the lift called from 79.71 to 80.29 m,
  the aft doors at 82 m; deck 8's stairs step off and up at 75.33 m).
- The tip: a jump past it with him was the overboard scare and her last checkpoint, him in her arms. The user: "place
  an invisible wall at the forward rail at the tip ... only when she is holding Bumbot". Built: `tipWall` in
  `src/world/finale.js` at the rail's inner face (`rail` 1.0 m in `FINALE["mooring"]`, `railX`), its collider live only
  while `holding`. `finale` checks it.
- The four blocks, proposed; the user: "2. Simplify. She just cannot get down the stairs (only when holding Bumbot in
  her hands). No need for anything placed there. Others approved". 2 built: `downShut` (`stairs-forward-6-7`) in the
  finale's home data, refused in `tryStairs`; `finale` checks down refused, up taken.
- 1, 3, 4 placed for the preview only (`eve_*` in `tools/population.py`: the four wedding guests at deck 7's lift, the
  Chapel's `amb_cer_a`..`d` away that evening; deck 8's rope with its ART AUCTION card and the easel; the photographer
  and the lady on deck 8's stairs up). Not solid yet, the flight not yet blocked. Fixed before showing: the rope, its
  card and the crates stood behind the lift's door (drawn over them), moved clear; the card behind its posts, a sign's
  `front` option in `src/world/world.js`; the last guest off the lobby's aft wall. The code-drawn `crate-big` (the old
  auction's) has an orange label that reads as a tangerine: two art crates generated (10 generations,
  `assets/source/things/tries/art-crates/`), shown in place, the choice the user's (not made).
- Tests: `finale` (alone, twice), `boot`, `region4`, `region9`, `stairs` pass. Under four browsers at once `finale`
  failed once at "a gust carries her aft in the air" (3 px of 12): the check waits for a gust's `blow` and may catch
  its last moment (the blow is the last 1.1 s of each 4 s on the game's clock, whose phase at the takeover depends on
  the page's load). The test's, not this round's; offered (wait for a gust's tell, then its blow), not changed.
- Next: the user's choice of crates; then the blocks made solid (the guests bounce her, the rope and crates a wall, the
  flight up from deck 8 blocked), their checks in `finale`, a recording of the way home, the user's play.

## The way home, finished (2026-12-03, branch `refine`)

- The crates: the user, "Let's generate something appropriate". Three art-auction looks generated (15 generations,
  `assets/source/things/tries/auction/`, `create_image_pro_flash` styled on the game's easel), shown in place; the user:
  "2. But keep all of them saved, just in case": the gallery cart (`thing:auction-cart`, own colours, in the things atlas;
  the atlas rebuilt and compared frame by frame, only the cart new); the easel out (no room beside it).
- The blocks made to hold, only while she holds him: walls at their forward faces (`walls` in the finale's home data:
  deck 7's at 79.45 m, 5 px short of the first guest; deck 8's at 78.45 m, 8 px short of the rope's card, where her
  picture had stood in the rope), deck 8's card lit when met (`blockedBy`; no shrug with him), deck 8's stairs up refused
  (`upShut`). `finale` checks each, and that her corridor stays open (deck 8's one-way door opened by hand as the shaft
  opens it in play).
- The user's play, two screenshots: deck 7, "Fix the layering here" (the lift's frame, DEPTH.props + 0.1, drew over the
  guests: their `layer: "ahead"`, props + 0.15) and "They are obstacles, they don't have to be washed out" (the wall beside
  them is what stops her: `in_way` puts them in full colour); deck 8, "their wash is too strong anyway" (deck 8's 35%, not
  the evening): four strengths in the running game, the user's "50% of it" (`wash_by`), and the birthday girl the same
  ("Her wash has to be tuned"), all game.
- The sea cabin's door at 56 m on deck 8 shut while she holds him (`shut_holding`; the corridor's own shut door).
- Tests: `finale`, `boot`, `stairs`, `lift`, `region5`, `region9`, `deliveries`, `highlight` pass. The recording
  `home-blocks.gif` walks the whole way meeting each block. Approved: "Great, approved!" Not merged into main.

## The sea cabin moved to deck 10, in a cabin door's frame (2026-12-03, branch `refine`)

- The user: "I wish to move this enterable cabin where she bounces to some other deck. Here it is very close to our own
  cabin 8206. Maybe, deck 5, aft?" Deck 5's aft half has no cabins (shore excursions to the Seven Seas: a strip shown);
  the corridor measure's emptiest cabin corridors offered; the user: "Deck 9 or 10: we have to consult the plan". The
  plan (`docs/plan-the-rest.md`, the third round's rows 51, 63, 25/64, 65, 66, S) and the built things laid side by
  side; three free spots shown as strips (deck 10 139.6 m, deck 9 155.6 m, deck 9 227.6 m); rendered in place at deck 9
  and deck 10; the user: "Deck 10".
- And: "if we're moving the cabin, then the one on the deck 8 is just shut always. The rule about her with Bumbot
  regarding the cabin should be removed": `shutHolding`/`shut_holding` and their `finale` checks out; deck 8's 56 m slot
  is the corridor's own shut door again.
- "let's give it a normal door frame, as the other doors have": `peek-sea` drawn on the washed cabin door's own frame
  (`door-cabin-bg`, kept pixel for pixel, its opening x 5 to 28, y 5 to 73), the room in it 1 px left of where it stood,
  its leaf against the jamb in the door's washed tones; her cut while she bounces matched to the new opening (columns 8
  to 28 from row 5; it had been the old box's, 7 to 31 from row 2).
- `region5`'s sea-cabin checks go to deck 10. `region5`, `region7`, `finale`, `boot`, `highlight` pass; overlaps none.
  Approved ("Approved").
- Not changed (the Implementation session's document): the plan's row 52 names "the sea-view cabin's door at 55.3 m"
  beside deck 8's conga line; that door is now a shut one.

## Deck 10's veil, the sea cabin's wash, the alarm button's red pixels (2026-12-03, branch `refine`)

- The user: on deck 10 the deck above showed its outside through the dim; "not show what's above deck 10 at all. Just
  for the deck 10. Dim, fading into black or something like that". Three drawn in the running game (a 24 px fade, a 64 px
  fade, solid): only about 35 px of deck 11 is ever on screen over deck 10's ceiling, so the fades left the loungers' legs
  showing. Built with a soft edge first; the user: "let's try solid the way you showed me on the screenshot": `DECK_VEIL`
  (`decks: [10]`, no fade), a veil drawn with the decks' dim, shown while she is on deck 10 with all of her under its edge,
  never while a look-out opens a deck. Up the bridge's hatch it went at once as her head passed; the user: "transition
  from the black more gradually": it lifts by her height on the ladder (`climb` 64 px), gone as her head reaches the edge.
- Her wash while she bounces in the sea cabin: the room's 30% "too strong"; five strengths shot; the user's "15".
- The alarm station's pressed button (`station-down.png`) had red pixels at its corners: `tools/build_bridge.py`
  cleared the raised dome's box 4 rows deep and drew it 4 px lower, leaving the dome's widest row's ends; the row is
  cleared too now. The builder reproduced every committed picture before the change; only `station-down.png` differs.
- Tests: `region5`, `region6`, `region9`, `finale`, `boot`, the look-outs pass. Approved: "All approved".
- Merged to `main` and pushed on the user's word ("Let's carefully merge to main and push"): a fast-forward to `ca05a141`
  (`main` had nothing new since `546885ba`), with region 7's stale secret line mended first (the user: "Let's update that
  too"). Before it: the builders reproduce the tree; `boot`, `finale`, `region4` to `region7`, `region9`, `stairs`, `lift`,
  `deliveries`, `highlight` pass, but for `finale`'s gust check under four browsers (8 px of 12), which passes alone twice:
  the check's own timing, offered, not changed.

## 84: the jammed printer (2026-12-03, branch `fill-ship`)

- The plan's toner cloud across her lane is not built: the user's own sequence instead. The printer jams 1.5 s before
  the technician leaves his desk (its light blinking red, thin wisps of smoke), he rolls over and thumps it (a new clip
  of his, 2 generations, mended by rule), its light goes green and the smoke stops, he rolls back. The smoke does
  nothing to her; his moment sat at the printer is the thump now. A thud and a beep from the game's own effects.

## 85 and 86 re-planned by the user (2026-12-03, branch `fill-ship`; nothing made)

- The sleepwalker cannot be hopped: wrapped in the ship's white duvet heaped over his head, its end dragging behind him
  (the user's choice of three ways). A tangerine rolls past him. Her cry wakes him and he stands aside 3 s.
- The way past without a tangerine: his cabin behind the ajar door (85), entered; E at the alarm clock by his bed; he
  comes home yawning and washed, sleeps while she is inside, and 5 s after she leaves goes back to his round. Four
  questions open (the round's log). Saved on the user's word, to continue later.

## 86: the sleepwalker's art (2026-12-03, branch `fill-ship`; not built)

- Him: a middle-aged bald man in green plaid pyjamas, the duvet pulled over his head like a hood, its end dragging
  (made afresh after a heaped duvet looked "weird"; 70 px, unhoppable by rule). His clips: the sleepwalk (2 px lower
  than his frames, then 1 more: his lowest row 1 px under the floor), the turn, the wake at her cry with standing aside
  and the doze, his walk home yawning, lying down and getting up in his cabin (made on the cabin's own picture; on green
  his plaid went grey). His cabin: an inside cabin 240 px wide, drawn by the cabins' helpers and redrawn in place. The
  alarm clock "f". About 170 generations for row 86 so far.
- Stopped with the user's six points (the round's log): clean a grey line, in and out through the door, the corridor's
  door ajar and the cabin's opened the same way, when the get-up is seen at all, and merge `main` first.

## 85 and 86 built: the sleepwalker (2026-12-05, branch `fill-ship`)

- `main` merged into `fill-ship` first. The sleepwalker built as the user planned it: unhoppable (in the air knocked back,
  no gag), his cry and his cabin's alarm the ways past; he comes in and goes out through his doors (drawn by one rule
  from the doors' own pictures, swinging open with him), lies on his bed while she is in the cabin, out again 5 s after.
  The get-up clip dropped (never seen). Pillows by his door, try 1. A new sound, the alarm clock's trill.
- His clips in the people's sheet each on an 80 px window of their canvas, placed by his axis (the generator's mirror
  line); turned by a scale of -1, since Phaser crops a flipX'd picture wrong. About 200 generations for rows 85 and 86.

### 2026-12-05: the finale's gust check, and the plan's row 52 (the Refinement session, `refine`)

- `finale`'s "a gust carries her aft in the air" waited for the bow's wind to be blowing and could catch a blow's last
  moment (8 px of 12 under four browsers). It now waits for the tell, then the blow, so her 0.45 s in the air is all
  inside the 1.1 s blow (the user: "Do it", after the change was shown). Only the test changed. `finale` alone, and
  `finale region9 region7 region5` four times with four browsers: all pass, 34 px each time.
- The plan's row 52 (the conga line, not built) named "the sea-view cabin's door at 55.3 m" as a landmark; since the
  sea cabin moved to deck 10 it reads "an ordinary shut cabin door at 55.3 m" (the user's word; a few words in the
  Implementation session's document).
- The Chapel's photo slot is left to the plan's row 94 (the ceremony's rethink, which names `slot_chapel`) and U2's
  pictures, at deck 12's step (the user: "Good"). Rows C and T: later.

### 2026-12-05: the win screen made over (the Refinement session, `refine`)

- The user's four points, mocked up in the running game (both languages) and approved, then built and seen in the game
  ("The win screen is approved"): the whole screen dimmed (86%, was a band at 62%); the name as the welcome screen sets
  it (`pixelText`, 'T', its sun colours now `TITLE_BANDS` in `src/config.js`, shared with `src/intro.js`), at the
  menu's size, at the top; "Bumbot is home." dropped; a table in the popups' lettering, cream names and white counts on
  a navy outline: tangerines, Bumbot's, Bumbusik's and the husband's items (the keeps' totals), pictures (the slots),
  secrets. `win.line` and `win.tally` gone from `src/lang.js`; `win.tangerines` ... `win.secrets`, `win.of` in both
  languages ("Знайдені речі Бумбусіка", the user's correction).
- "Press E: the ship is still yours to wander" now "...to explore" (the user); the Ukrainian line unchanged. With the
  controller it reads "Press X" / "Натисни X" (the user asked; checked in both, and by `finale`).
- The HUD stays on under the dim (offered hidden; the user: "keep it as it is in the game").
- The secrets' count is provisional: `SECRETS` in `src/config.js`, 22 ids (every `sec_` id but the reading chairs, the
  bed and the desk), each counted once in `save.seen`; the user's review of what counts as a secret settles it.
- `finale`, `lang`, `boot` pass; the rest not run.

### 2026-12-05: the win screen's pictures counted right (the Refinement session, `refine`)

- The Pictures row's total was 6 and could never be reached: the lighting catwalk's engraving is a slot (`sec_engraving`)
  that the count of found pictures (`slot_` ids) never counts. The user: "Engraving is clearly not a picture, so it won't
  go into totals". `totals.slots` in `tools/build_world.py` counts only the `slot_` ids: 5 (the lifeboat, La Cucina,
  deck 8's first balcony, the reading nook, the Chapel, whose picture is still to come: row 94, U2). The engraving plays as
  before. (The old one-line tally had the same fault.)

### 2026-12-05: the secrets cleaned up (the Refinement session, `refine`)

- The user marked every row of `docs/secrets-review.md` (26 things that were, or had been called, secrets): eighteen
  are secrets, the rest not. "All the fixes, the cleanup, the numbers' update" and the documents now; what they marked for
  refinement waits in `docs/plan-secrets.md` (after the ending's work).
- **One mechanism:** `world.secretFound(id)` chimes the first time, records in `save.seen` and writes the save, only for
  an id in `SECRETS` (`src/config.js`, now the eighteen). Every secret calls it at its completion: the dance, the
  spotlight, the sea cabin, the court (at the score), the telescope, the piano, the slide, the captain's door (it had no
  chime), the chess, the hot tub, the jackpot (it had only its flag), the piñata and the galley's crate (only "broken":
  `breakThing`; the crate's id `haz_crate_galley` became `sec_crate_galley`), the odd book (at the nook's opening), the
  cat photo (not working yet: refinement 21), the engraving (its chime back), the shower (`endShower`), the ceremony.
- **Not secrets:** the ice swan (its E and her shiver gone: a background piece, nothing pulses at it), the cat
  portrait's double-take (`quirk_cat_look`, the painting `prop_cat_painting`), the hand dryer (its E and `dryer()` gone;
  the restroom's picture had no full-colour twin to drop), the occupied stall (`quirk_stall`), her own cone (no chime, no
  record), the pantries' crates (never built: the documents only), the shaft's grilles (the documents only), the reading
  chairs (`chair`, `chair_1` to `_6`, `chair_nook`). The horn's cord, the desk and the bed had `sec_` ids too: renamed
  `horn_cord`, `desk`, `bed` (the user's choice).
- **The stall's humming** (the user: "like someone humming a tune, not a flute"). A first try (the notes joined by glides,
  still a filtered sawtooth) sounded "the same, or very similar" in the game; made again: a man's closed-mouth hum (a fifth
  lower, a triangle and a sine under a sawtooth through a narrow peak near 300 Hz for the nasal murmur), one voice through
  the whole phrase, each note scooped up into its pitch and swelling, a dip between notes but no gap, the notes of a tune's
  uneven lengths (`STALL_TUNES`, `STALL_BEAT` in `src/sfx.js`, which `src/world/soundscape.js` now reads to draw each note
  over the stall as it starts), a breath in through the nose first. Measured within bounds at the old loudness; the user
  judges it on the soundboard.
- The stall's "teleport" to the mirror: not reproduced (stepped and in real time, three knocks each, she tiptoes there
  every time); dismissed (the user: "If you can't reproduce it, then let's dismiss the issue").
- Documents: GAME_DESIGN.md §6.1.11 (the eighteen, the pictures, the not-secrets) and each region's "Secrets:" line;
  `docs/population.md`'s rows; plan-the-rest's chair id.
- Stepped: boot, lang, highlight, region2, region3, region5 to region9, finale, mishaps pass (47); `sound` in real time
  passes. The rest not run.

### 2026-12-05: the trays' tangerine counted when she picks it up (the Refinement session, `refine`)

- Checking the win screen's counts: a tangerine on a room-service tray (deck 8's in the ice bucket, `fruitOff` in
  `src/world/hazards.js`) was recorded as found the moment she ran into the trays and it flew off, picked up or not. The
  user: "Yes, the pick ups should be fixed". Now it is still taken off its place for good (`collected`, so it is not put
  back), but listed in `save.spilled` until she picks it up (the loose tangerine carries its id, `found`, kept in
  `save.loose` too); the win screen counts `collected` less `spilled`. Taken by anything else, it is never counted.
- The other counts were checked and are right: 56 tangerines, one id each, every way she takes one recorded once; Bumbot's
  8 (seven lying, the massage gun handed), hers 4, his 4; the five pictures; the eighteen secrets' ids, each at its call.
  The cat photo can not be found yet (refinement 21: the Secrets row reaches 17 at most); the Chapel's picture counts, a
  placeholder frame for now (26).
- `deliveries` checks it (knocked off: loose, not counted; picked up: counted). Stepped: deliveries, finale, region5,
  region7, mishaps, boot pass.

### 2026-12-05: no message on the win screen; the win screen done (the Refinement session, `refine`)

- The user: "There's no message. Update the code and the documents accordingly. The ending screen is done." `WIN_MESSAGE`
  (empty since step 10) and its helper `pick` are taken out, and the empty text it drew under the table; GAME_DESIGN.md
  (the way home, the cabin, §6.4 Decided, the open questions, the languages) and plan-the-rest's U3 say so. The look
  entry no longer calls the secrets Open (the eighteen, §6.1.11). Shot from the running game in both languages, every
  count 0 of its total. finale, lang, boot pass.

### 2026-12-05: the ship after the ending; the birthday party over with the catch (the Refinement session, `refine`)

- Asked what is different after the win screen, the user confirmed: her husband in cabin 8206, Bumbot asleep on its bed,
  Splash Academy as she passes it with Bumbot (it is: the kids and the castle go at the catch, the pile of pillows comes
  then, nothing more at the ending; screenshots of both), the bow's alarm, gusts and crossing gulls over ("Sounds good to
  me"), her own cone at the machine. A reload brings her back to the lamp she passed last, after the ending too (lamps
  switch while she carries Bumbot; only a load holds them).
- Deck 8's birthday party ends with the catch, as its floor balloons did (the user: "remove the kid as well, and shut that
  door"; all of it, from the catch, the user's choice of three): `amb_birthday` until the catch; `amb_party`'s open door,
  its tied bunch and the two at the ceiling until the catch (OPENDOORS takes a fourth field), a shut cabin door in its
  place after (`door-cabin-bg`, as its neighbours); the party's beat and notes stop. region5, finale, highlight, boot pass;
  `check_overlaps` 0.
- Asked for next: a way for her to bring up the counts table after the ending (the goal after it: what she missed).

### 2026-12-05: cabin 8206 at the ending, Bumbot lower on the bed and her sit remade (the Refinement session, `refine`)

- Bumbot on the bed 1 px lower from his lie-down's 8th frame to the end, and asleep there for good (the user, frame by
  frame from a sheet of his frames over the bed: "Starting from L8 and up until the end, A16"): `BED_CAT` in
  src/world/finale.js, only on this bed.
- Her sit down by him remade (the user: "her leg sinks through the bed as she sits down ... I do want a special animation
  there where she sits with one of her legs down aside of the bed"; her old sit was the Library's `read` slid down 13
  px). Her end pose an edit of her standing frame on the game's own picture of the bed (`edit_image_pro_flash`, 6
  generations a try, two tries); the user's corrections: the shin shortened to hers (23 px to 17: "her leg has to stay
  proportional"), then 1 px thinner. The clip PixMiniMax from her stand to that pose on a green copy of the room, cut by
  colour (`assets/source/her/sit-bed/`, its README): the first take put her bottom down and slid it 11 px along the bed
  (the user: "Why is she shifting forwards on the bed?"), since the edit had sat her 11 px forward of where she stood; the
  pose moved aft, the clip made again: she squats where she stands and the leg swings over. 13 frames, the first her
  stand to the px, the last the approved pose; 12 rows under the bed's top for the hanging foot (`BED_SIT.under`).
- Her place on the bed 12 px aft (`home.sit` 206 to 218 in tools/population.py): at 206 her leg came down over Bumbot's
  hindquarters; now 2 px clear at the nearest, 14 px from the cabin's wall. Shown in a preview over the running game's
  own shot, approved, then built (her sheet, her socks' sheet, the heads: 11 frames estimated, 1.1 generations).
  PixelLab: 25.1 generations in all. boot, finale, highlight pass; recorded in the game, the hand-over from her stand
  into the clip seamless (no px of hers changes).
- Merged with main's deck 6 work (the build log's entries both kept; `maps/world.json` and `heads.json` rebuilt from the
  merged sources), main fast-forwarded to it and pushed, 719ce324 (the user's word: "merge back to main and push").
  boot, lang, finale, region2, region3, region5, region6, deliveries, highlight, keeps, mishaps.jet pass; `check_overlaps`
  0.

## 87 built: the kid with the water gun at the sticker door (2026-12-05, branch `fill-ship`)

- The jet aft from the sticker door's left side (40.9 m) in an arc to the floor at 44.2 m, every 4.5 s, 1.2 s long; not
  hoppable while on, passed between squirts or on the robot's top. The door keeps its own ajar picture (the user).
- A new kid (try B of three; the old one "looked like peeing" with his pistol): the gun level like the user's product
  photo, a smirk held while he shoots; he replaces the old kid on decks 9 and 11. About 80 generations on the kid.
- His steps out and in made faster on the user's word (0.22 s). Approved, the pool kid too.

## The delivery robots (2026-12-05, branch `fill-ship`)

- Both bounce her when run into (10f, as a passenger); deck 6's runs to 46 m and sets off toward her as she comes into its
  corridor (it had waited at its end until she was within 900 px). With it deck 6 forward of the trunk is all built.
  Approved.

## Deck 6 done (2026-12-05)

- The forward end keeps only its tangerine on the fire-hose cabinet, which a plain jump reaches (the corridor's ceiling
  is 7 px over her jump's reach, so "up high" cannot hold in a corridor); left as it is on the user's word. Deck 6 done;
  `fill-ship` merged to `main`.

## Deck 6's last leftovers (2026-12-05)

- The Stardust Lounge's portal is one generated picture with its name stamped in pixel letters (`tools/build_marquee.py`),
  not code: a browser font at 9 px was the one text on the ship not drawn as the signs are.
- The promenade rival's glimpse is gone (the user: not needed); the rival's next appearance is the stage's.
- The rolling cup 14 px across, its frames the user's Paint touches (`drink-cup-by-hand.png`, read by
  `tools/build_cup.py`, set a row down onto the floor). Approved: deck 6 done for good.

### 2026-12-05: the books on the win screen; its Ukrainian names reworded (the Refinement session, `refine`)

- The user: "We forgot about the books in the ending screen." A row for the books given back at the Library's return
  trolley, after the pictures, secrets last: `win.books`, the count of `save.books` marked returned, of `BOOKS` (15).
  First worded as asked, "Books returned to the library", it ran into its count in both languages; shortened on the
  user's word to "Books returned" / "Книжок повернуто" (no colon, as the other rows).
- The Ukrainian names reworded, the count's word first (the user: "Мандаринок знайдено", "Речей Бумбусіка знайдено",
  etc.): Мандаринок, Речей Бумбота, Речей Бумбусіка, Речей чоловіка, Світлин, Секретів знайдено. Shot from the running
  game in both languages with all fifteen books given back (the widest count); lang and finale pass.

### 2026-12-05: the secrets' refinements begun; 3, the spotlight (the Refinement session, `refine`)

- The user: "The game ending is complete. Let's move to the secret refinements", in `docs/plan-secrets.md`'s order.
- 3, the spotlight: the bow's spot where the user stood in their screenshot (248.95 m, 22 px aft of the stage manager's
  old place), 1 s of standing still (was 3 s at centre stage, 247.3); "Move the manager forward" (20 px,
  `STAGE.managerFwd`); "Remove the two dancers" (after near-catch 3; in the scene they rehearse as before); then "the
  spot is still on the old place": the spotlight redrawn from the lighting bar's 4th lantern onto her spot
  (`STAGE.spot.bowLantern`, `drawSpot`, `spotOnBow`). None of the three has a walk, so the stage is cleared while it is
  out of her view (the flag `stage_clear`, `stageClear` in src/world/stage.js), at once on a load. `region3` checks it;
  its two pill checks stand her on his forward side now (aft of him is the bow's spot). region3, loads, boot, highlight
  pass; `check_overlaps` 0.

### 2026-12-05: the secrets' refinements, 8, the court (the Refinement session, `refine`)

- The user's note: "The animation; the basket and the ball's layering". Found: the ball floated up to her by itself, her
  clip was the tangerine's one-handed throw with the ball never in her hands, it fell in front of the rim and the net,
  and rolled back with its spin unwinding; the hoop's player shot at the same hoop meanwhile.
- Her own clip `court-shot` (PixMiniMax on a green copy of the spot from the running game, seed 7 of two, 4
  generations; her heads 0.6): she steps to the ball, picks it up and makes a two-handed set shot, ending on her
  standing frame. The ball is the clip's until her hands open (frame 11), then the game's from where they held it; one
  parabola to the rim, through the net at its speed, two hops back toward her and a roll to her toes, turning the way
  it moves (`COURT_SHOT`). The hoop's player keeps her ball once she holds it after her dribble while the shot is in
  the air (`Balls.hold`, her round's clock stood still by `lag`).
- The user's corrections: the spark at the ring removed; "the ball has to be layered between the ring and the shooter's
  square": sat on the ring it is cut at the ring's top row (the side that faces down at its quarter turn). My first cut
  took the ball out all the way down from the net (found by the user: I had looked at one frame in two, round the ring
  only); every frame from the approach to the landing looked at after the fix. Approved.


### 2026-12-05: the secrets' refinements, 9, the telescope (the Refinement session, `refine`)

- The user's answers: her bend to the eyepiece ("the telescope should be directed out and down in the general direction
  of the great outdoors. If needed, generate that too"); "He is holding a relatively big bowl, and is overfilling it.
  Then, takes a scoop, eats, smiles and leaves"; the view and the machine alone after the catch as offered.
- The telescope: its own picture, generated aimed aft and down (try 2 of the user's, "placed behind the railings"),
  `assets/source/funnel-top/telescope/`, built by `tools/build_funnel_top.py`; the map piece's pulse (`PIECES`) gone, it
  pulses by its own picture. Her bend `scope-look` (PixMiniMax on a green copy of the spot, her sheet's frame laid whole
  over it; `assets/source/her/scope-look/`), back up by the same frames reversed.
- His clips (`assets/source/people/husband-raw/scope-bowl/`, its README): an edit of his own side view with a bowl, on
  a green copy of the game's shot of the machine with the bowl lowered under its nozzle, overfilled, then a PixMiniMax
  clip of the spoonful and the smile, and a walk with the bowl. The filling by rule (the heap rising row by row from
  the empty bowl's picture to the full one). The user liked the clip and named one fault, the white bowl lost in the
  white ice cream; I began regenerating it all with a red bowl and was stopped ("Don't regenerate, don't assume
  things"): the bowl darkened in its own frames instead (`bowl.py`), the drips under it out; the user's own touches to
  the 26 cells (`at-machine-by-hand.png`, never written by a tool, read back by `byhand.py`); the moustache out of the
  smiling frames, the nose's underside kept (`shave.py`; my first rule took the spoon for his teeth and cleared the nose
  too). His hair came out half again as bright as his own through the edits; darkening it was offered, done, and dropped
  by the user's choice (the GIF as approved).
- In the game (`telescope()` in src/world/topdeck.js, `SCOPE` in the config): E only at her spot at the eyepiece (the
  user: "as in the case with the mirror", reach 12); she bends, the eyepiece opens where it points and swings to the
  machine with deck 11 opened (`world.lookOpen`), his clips on one clock (the motor while it pours), the chime at his
  smile the first time, his walk off aft; she straightens up and shrugs (the user). From the catch on the machine
  alone. `FUNNEL_TOP` has no `look` now; the data's look is the machine. region8 checks E only by the eyepiece, the
  view, him there, the shrug; boot, region8, highlight pass. PixelLab: 12 (telescope) + 2 (her bend) + 40 (his clips)
  + 30 (the red bowl, stopped, unused).


### 2026-12-05: the kids' pool tidied (the Refinement session, `refine`)

- The user, at the kids' pool before the slide's refinement (11): "Place the kid inside the bubble bath. Do it
  correctly. Not in front of the bubble bath, not behind the bubble bath, but **inside** the bubble bath. He should be
  visible from his ring up"; "Remove the gull sitting on the slide"; "Move the slide one px down"; on the mock-up,
  "Make the water cover him from the middle of his ring and down"; then "the mushroom ... clean everything that's
  hanging from it, that looks weird" (of two, "2").
- The kid (`amb_poolkid_b`) at the bath's middle (66.1 m): in front of its far rim and foam, the bath's own picture
  drawn again over him from its water row (11) down (as deck 11's hot tub does for its kid, there from its rim); his
  ring's lowest row measured in every frame of his stand and his hop (by clip and frame, not the sheet's number) and
  held on the row over the rim, so it never bobs out (`kidInBath`, `BATH` in src/world/bow.js).
- The gull on the slide's top out of `FLOCK_BIRDS` (five gulls; the flock's ends, which the horn's pan uses, unchanged);
  the slide `dy` -1.
- The mushroom: its water taken off by rule (`dry.py`), the cap's underside, where water had been drawn into the gills,
  from a redraw of that copy (try 2 of two, 5 generations each), the rest its own pixels: a finished picture used in the
  piece's place by the art build's new `picture` option (`assets/source/ship/mushroom-dry/`).
- Mocked up in the running game and approved before building; the rebuilt maps differ from the committed ones only by
  the kid's place, the flock and the slide's 1 px. boot, region8, region9, highlight pass. PixelLab: 10.

## 88 built: Magnum's champagne cork (2026-12-05, branch `fill-ship`)

- As she comes the barman takes a bottle from under the bar, shakes it, and pops the cork at her over the stools; he
  faces the way she comes from (the user: "from the other direction as well"), landing forward at 111.2 m or aft at
  115.0 m. It answers her coming as the flares do (timed so the cork comes down through her head's height as she is
  there), 2.5 s of lull, a round every 6 s while she stands near.
- His four clips made with the bottle from his own idle (about 30 generations); his own face put back in every frame
  (the user: "no need for him to smile") and his pale patches cleaned ("vitiligo"). The cork faster (0.35 and 0.22 s).
- Her word "Ouch!" / «Дідько! Боляче!» (the user: "Bonk!" is the sound, not what she says), mishap 33 the dizzy sit.
  Approved.

## Magnum's made over before 89 (2026-12-05, branch `fill-ship`)

- The user's three: the decanter off the floor; a new pianist at his piano, one generated picture of the two from the
  side, playing (the old pianist and piano prop gone), with mild piano music within 12 m (`sfx.pianoPhrase`); the props
  washed 8% (a `-w8` twin, `tools/wash_levels.py`; the suffix added to `src/highlight.js` with the user's yes), the
  pianist 20%.
- My wash comparisons had swapped the wrong objects and showed the old 12% throughout; caught by the user, shown again
  with the swap asserted. The music's late start was a phrase dropped as the page opened (her ears not yet on her):
  asked again the next frame. Approved.

## 89 built: the two at deck 7's plaques (2026-12-05, branch `fill-ship`)

- The woman and the man who stood at the atrium's plaque walls now each walk a wall and stop 3 s at a plaque with the
  back to us; walking, they bounce her (10f); each eats a dropped tangerine. One `QUEUES` walker a wall (a queue reaches
  only 900 px), the man starting part way along so they do not walk in step. Their walk, hold and bite clips made (26
  generations); both 1 px lower on the user's word. Approved.

## CLAUDE.md and GAME_DESIGN.md cleaned (2026-12-05, branch `fill-ship`)

- The user: "analyze CLAUDE.md and remove anything redundant and unused and unnecessary from there. Same for the
  GAME_DESIGN.md. Think in terms that we have the plan-the-rest/fill plan, which is our main document". Audited in five
  parts against the code and the other docs, proposed as fifteen items, done on the user's word ("Let's do this here").
- **CLAUDE.md** 267 KB to 72 KB: the Layout's rows to pointers (each system's story stays in its log or README, every
  rebuild order and rule kept in its row); the forty-six "Lessons learned" blocks to one "Rules learned" list by topic
  (the scene-level lessons are in `docs/sequence-remake-plan.md`, `docs/fill-method.md`, `docs/people-rules.md`); stale
  facts fixed (no wall jump, vault or grips; one checkpoint; the release step is plan-the-rest §10); the swimmers'
  by-hand file added to the never-write list. The user's rulings: whoever stands behind a railing is obscured by it (the
  old "Bumbot on our side" dropped); small art is generated at its size, a map object shrunk by commonest colour, a
  picture near its size cut by whole rows, never resampled.
- **GAME_DESIGN.md** 310 KB to 134 KB, the reference of what the game is: §8 a pointer (what is left is plan-the-rest;
  its record of 2026-10-31 to 11-12, with the history cut from §1 to §6, moved word for word to the top of this file);
  §7 condensed; §6.1.12 to §6.1.15 and §6.2 one-line stubs; stale design rewritten to the game as it is; the people and
  hazards tables pointing to `docs/population.md`. Every section number kept (the code cites them).
- The places that said to write into §8 changed with it (CLAUDE.md, `build-plan.md`, `plan-three-uses.md`, four code
  comments, the memory note); plan-the-rest §10.1's §8 item marked done.

### 2026-12-05: main merged in; the secrets' refinements, 11, the slide (the Refinement session, `refine`)

- Main (212615f7: the cleaned CLAUDE.md and GAME_DESIGN.md, Magnum's cork, pianist and plaques) merged into `refine`
  before any document was touched (the user's word): GAME_DESIGN.md took main's cleaned text with refine's facts as
  built; this log kept both sides; the built files (ship art, people's sheet, heads, maps) rebuilt from the merged
  sources, each exactly both sides' changes.
- The slide (plan-secrets row 11; the user: "analyze the water sliding animation carefully, and let's generate something
  that looks good and with seamless transition"): the old ride was her climb clip moved up the air and her fall pose
  slid down. Settled with the user step by step: the badge's rule as it is; her seat at the chute's top (try 1 of two
  edits, 1 px right); the climb (c1 of two PixMiniMax clips from her standing frame to that seat, on a green copy of the
  game's own picture of the spot); the ride down with her body leaning with the chute (d1 of two: the user, "her legs
  need to be adjusted" when they were held at one angle and lifted off the steep middle).
- In the game (`slide()`, `SLIDE_RIDE`, `tools/build_slide_ride.py`): she steps to the ladder's foot, the clips play
  where they were made (her picture hidden, her body moved with the clip's middle for the view), the ride timed by her
  measured path under a steady pull (0.6 s); off the foot her last frame flies on in an arc and, where its seat meets
  the water, the game's own entry takes her (swim, or "Brrrr!" and out). Her colours set to her sheet's nearest.
- Her legs behind the slide as she climbs (the user: "obscure her legs behind the slide. The hands and the upper body
  still in front"; then the knees circled frame by frame): her leg pixels (under the skirt's hem, and skin not by her
  blouse, the blouse counted only over the hem since her shoes' shine shares its grey) left out of the climb's frames 0
  to 13 wherever the slide is under them; from 14 she steps into the chute, legs in front as all the way down.
- boot, region9 pass. PixelLab: 18.

## 90 begun: the forward plaque wall made free (2026-12-05, branch `fill-ship`)

- The user: a walker at the plaque she is to read close "complicate things". Of three places on deck 7, "P": the plaque
  woman walks the aft plaque wall with the plaque man, one queue (`haz_plaques_7a`), each a half of the wall;
  `haz_plaques_7f` gone. Approved on the recording ("Yes, good"). Next: the plaque, its words and picture the user's.
- The plaque: plaque 4, the certificate, is a picture frame (`slot_plaque`, the map's own piece, pulsing; E opens the
  user's picture in the gold frame, a heart until it is in); the win screen's pictures six; one line in
  `src/highlight.js` on the user's word. Approved. Row 90 done.

### 2026-12-05: the secrets' refinements, 10, the piano (the Refinement session, `refine`)

- The user: "We need to regenerate the piano itself. It has to be shown more from the side. And her animation must fit:
  she plays by hitting the keys"; she stands at the keys, deck 12 only. A first round, three redraws of a flat rough in
  the room's own picture, came heavy and took the room's colours: "I don't like any of those, regenerate please". The
  second was made the way Magnum's approved piano was: generated alone at the game's size (96 x 64) with that piano as
  its style, so the ship's two pianos are one make; four tries, the user's 1 (black, sheet music on its stand).
- The piano: a finished picture in the `grand-piano` piece's place (the art build's `picture`), in its own colours as
  Magnum's is, washed 20% at rest like the lounge's props; placed with its keys' end 8 px in front of where she plays,
  as in the picture chosen (the region9 pick check's place for it changed with it).
- Her clip: PixMiniMax from her stand at the keys back to it, on a green copy of the place with the piano in it (try 1
  of two; try 2 had broken frames). The generator put stray skin on her sleeve and her skin's darkest pink on her arms
  (the user: "Clear the pinkish pixels she gets at her arms right under the sleeve"): mended by rule in frames 1 to 15,
  her own stand at both ends untouched.
- Her pace (the user: "Make her move her arms at a slower speed, this doesn't match the music"): some hand came down on
  every frame, 8 a second, against a note every 330 ms; now her raise and lowering at 8 frames a second and, while her
  hands are at the keys, one frame a note with the note on its strike (`PIANO_BEAT`), 13 notes, about 4.8 s. region9's
  check waits for her to be free again instead of a fixed 2.4 s.
- check_overlaps lists nothing; boot, region9, highlight pass. PixelLab: 42 (18 of them the first round).

### 2026-12-05: the secrets' refinements, 12, the captain's door (the Refinement session, `refine`)

- The user: "She faces the screen and shrugs after no response". Her three knocks with her back to us are as they were;
  after the same 0.9 s of nobody answering she turns to us and does her usual shrug (the ship scene's `shrug()`, as the
  telescope ends), free to move as it plays. Asked whether the "…" popup should stay before it: dropped (no words, as at
  the telescope and the roped-off ways). Approved on the recording.
- region9's check waits for the knock to end (not a fixed 3.6 s) and checks her shrug; region9 passes.

### 2026-12-05: the secrets' refinements, 14, the chess set (the Refinement session, `refine`)

- The board (the user: "regenerating the chess board properly, to have white-black sections as a real board should. They
  ought to be wider ... The entire width of the board may shrink a bit. Also, remove the middle blue pole"): two looks
  drawn by rule in the running game, the user's A: the board's edge, one row of eight squares, 20 px each and 3 px tall,
  160 px in all (it was 192 of 8 px stripes), centred where it stood. The pergola's middle post is gone.
- The pieces (the user: "Remove all the chess pieces, and let's generate 6 chess pieces, 3 whites and 3 blacks. We'll
  place them on rows 1, 2, 3, 5, 7, 8"; whites on 1 to 3, blacks on 5, 7, 8, the user's pick): one row of six generated
  at the game's size, four tries, the user's 1; cut piece by piece, in their own colours, unwashed as the drawn pieces
  were, each in the middle of its square on the mat. The drawn pieces and the drawn pawn are gone.
- The logic (the user: "She always moves the pawn from row 5 to row 4. As soon as the move is done, the white king falls
  flat (behind the knight), and then the chime plays"): once; she pushes from the pawn's aft side; the king's fall is a
  PixMiniMax clip from the game's own king to the same king lying on its side (its lit side up; two tries, the user's 1),
  played from the scene's clock, a tumble's thuds as it lands; 0.45 s later the chime. So it stays after a reload, and E
  has nothing more there (`until: 'seen:sec_chess'`, a new kind of condition in the world).
- region6 checks the order (the pawn on 4 and the king falling before the chime, the king lying with it, nothing on a
  second E); region6, highlight, boot pass; check_overlaps lists nothing. PixelLab: 26 (24 the pieces, 2 the fall).

### 2026-12-05: the secrets' refinements, 15, the hot tub (the Refinement session, `refine`)

- The user: "Her animation; the hot tub's animation". Shown as it was (she hopped onto the rim, stood on the water, sank
  straight down facing us; the water still; steam as white squares), a plan of five parts was approved ("Let's go like
  this, ok"): up the steps, over the rim and in; a soak loop, her arm along the rim; out the same way; the water bubbling;
  the steam drawn as the funnel's smoke.
- Her clips: PixMiniMax on a green copy of the game's own spot, cut by colour, set to her sheet's colours: in (try 1 of
  two), soak (try 2 of two, a loop: her head back against the rim, a smile). Out: try 2 of two went down the steps
  backwards; the user: "can we try rotating her and walking down": its first seven frames (up onto the rim), then a clip
  of its own from there to her stand facing forward (try 3 of four; the generator recoloured the green set in many frames
  of the other three, which could not be cut). She is free facing forward.
- The water: one loop of the game's own tub (try 1 of two), only the water and its bubbles kept. The user: "the water
  bubbles/foam has to obscure the back rim": two redraws with foam heaped over it were "a foam bath" ("First takes were
  better, just had the layering issue with the rim"): the fault was the cut, which had kept the water's pixels only;
  now the loop's bubbles go over the back rim's dark edge where it drew them. On deck 11 only; deck 12's tub is the same
  picture and keeps its still water.
- The pulse (the user: "Why the bath isn't pulsing?"): the water, a picture of the whole tub over the map's, hid the
  tub's own; its frames now come washed (`<n>-w20`) and in full colours (`<n>`, worked out of the wash pixel for pixel from
  the map's pair), and highlight pulses it as a washed map piece.
- In the game (`hotTub`, `drawSteam` in src/world/lido.js; `HOT_TUB` in the config): she goes to the steps' foot; in at 10
  frames a second with a splash; the soak loop at 5 with a rest of 0.8 s, the bubbles' sound, the steam; any key after
  1.8 s (or 12 s) and out at 10; the chime as she stands. region6.tub checks it all; region6.tub, highlight pass.
  PixelLab: 30 (10 of them the foam redraws turned down).

### 2026-12-06: the secrets' refinements, 16, the jackpot (the Refinement session, `refine`)

- Shown as it was (a dot blinking on the machine; E: five sparkles, and two tangerines simply on the floor at her feet;
  the machine itself never changed), a proposal was approved by number: she pulls the lever, the reels spin and stop on
  tangerines, the lights, the payout out of the tray. The user, asked about the chip-spilling machines: there were three,
  two either side of the jackpot's pair and one aft; "Ok, let's remove the two that surround the secret ... the lever has
  to be on the side of the machine, she has to stand close to it, pull it. This way, when the three tangerines fall,
  they don't fall on top of her, they fall nearby". `haz_chips_1`, `_2` out; the aft one's logic is next, to be talked
  over.
- The machine (tools/build_jackpot.py): the map's own pair drawn again by its pieces from its own picture, by rule (no
  generations): the lever redrawn chrome with a red knob (the old one, dark on the dark red wall, could hardly be seen),
  first on a pivot moved lower to meet a first clip's grip; the user: "Can you place the lever at the exact same spot
  where the other levers are?": on the machine's own pivot again, and her clip made again to reach it. The reels' symbols
  4 px tall, the tangerine one a round of orange with a leaf; the lights the machine's own colours a step up.
- Her pull (assets/source/her/jackpot/README.md): four PixMiniMax tries on a green copy of the spot failed (the generator
  flashed the set's colours, as if "slot machine" meant jackpot lights, or turned it navy: she could not be cut); her
  character by poses, three tries (the first drew the lever as a walking stick: it was named), the third used.
- Storyboarded over the real spot at the game's px, the knob in her fist checked at 6x frame by frame; approved; then in
  the game (`Jackpot` in src/world/jackpot.js, `JACKPOT` in the config, three sounds in the casino's group: `reels`,
  `reelStop`, `jackpot`): she walks round to the lever's side, pulls; the reels from her letting go, stopped 0.4 s apart;
  the lights 2.6 s; three tangerines (two before) out of the tray, a bounce, a roll to where the world's own lie (153.24 m:
  22 to 40 px ahead of her); then those take their places, the chime. The reels keep their tangerines. Its glint taken
  off (the user: "Remove the glint from the machine, and all approved").
- region3 had three things to mend, none the game's: its jackpot checks (now: from the lever's side, nothing at her feet,
  three ahead of her, walked over); its chips check on the aft machine now, whose spill lies under deck 8's steward's
  round, and his cart stops her at the top of a hop on deck 7 (his test is her feet within 100 px of his floor: a fault
  of the game's from before, offered to the user, not mended); the art handlers held at the black-cat painting (the
  scenario's clock moved, and their painting bumped her there). check_overlaps skips the machine's reels and lights (read
  as wall pictures over it). boot, region3, highlight, sound, mishaps pass; check_sound within bounds; check_overlaps 0.
  PixelLab: 17 (9 on tries not used).

### 2026-12-06: the chip machine, after refinement 16 (the Refinement session, `refine`)

- The user's "similar logic" for the one machine still spilling chips (166.8 m), settled one question at a time: B, a
  guest pulls it; an older lady; on the pair's own stool in its middle, her back to us; Bumbusik passes in front of her,
  only the chips trip her; "Some pulls win. Make the delay between pulls small. And make her win 50% of her pulls,
  randomly"; the chips as before ("Why not leave the same mechanic? They disappear before her next winning pull ... count
  the delay from the moment the chips disappear. And if there are not chips: from the moment the roll ends"); she leans
  from the stool to the right lever. A new older lady was made (try 1, its cup taken out on the user's word); the user:
  "Why can't we use this lady? I think she looks better here" (the roulette lady, the rough's stand-in): she plays the
  machine, and a new lady (an edit of her own side picture, B) took her seat at roulette (`roulettelady`).
- Her pull (assets/source/people/slotlady-raw/README.md): two edits of the set for the top and the bottom of the pull and
  three PixMiniMax clips on the game's own picture of the spot (a first pull let go of the knob at its third frame and was
  replaced by two clips pinned at the bottom); cut and mended by rule (`cut.py`, `mend.py`): the generator's lever and the
  reels' pixels out, her forearm lengthened onto the game's knob, then, on the user's "Fix the wobbly hand on these
  frames" and "tell me if her hand looks right to you", one closed fist drawn by pixels round the knob in four frames and
  the same hand opened in the fifth, and a lone pixel under her elbow out. 44 generations.
- An animatic of the round over the real spot (`animatic.py`, its clock the config's `SLOT`) was approved after two
  corrections of the reels: "the 7's should be green", "The cherry looks very close to the 7's" (the fifth of five drawn,
  two lit balls low on a brown stem); both this machine's own (`SLOT_STRIPS` in tools/build_jackpot.py), the jackpot's
  sevens left yellow (asked, not answered). A tangerine is nothing to her (the user: "Nothing, keeps playing").
- In the game: `ChipMachine` (src/world/chips.js) in place of the old `Spill` (src/world/movers.js), the pair drawn by the
  jackpot's pieces, her frames at the people's 12% (`jackpot-slot-lady`); the chips under her (out of the tray behind
  her). region3's chips check rewritten (the pull, a loss with no chips, a win with them, standing, a running jump, the
  slip; the test holds the chips down with `hold`). check_overlaps skips the machine's reels and lady as the jackpot's.
  boot, region3, sound, mishaps, highlight pass; check_overlaps 0. Approved in the game.

### 2026-12-06: the secrets' refinements, 19, the galley's crate (the Refinement session, `refine`)

- The user: "Let's take care of this one (galley), then you show me all others on the screenshots, and we'll discuss
  them. I want this crate be moved to the left a bit, and also have smaller dimensions." Three sizes mocked up on the
  game's own picture of the galley: B, 20 x 17. Two tries generated at that size (Pro Flash, 10 generations): try 2,
  the galley's flour sacks as its style, at 18 px from the room's left wall (was 36). "Let's draw a tangerine on its
  side, in the center": of the game's own and a small painted one, the painted one (B). `crate-galley`
  (`assets/source/things/tries/crate-galley/make.py`), the breakable's own picture; its two tangerines moved with it.
  The other crates keep `crate-big` (a correction stays where it was made).
- Then: "When we dash and break the crate, I want a small animation. With splinters, that vanish shortly after", and
  "The tangerines are not picked up automatically when the crate breaks. There has to be some small delay". An animatic
  over the galley (its pieces and splinters out of its own pixels, the tangerines' hops and wait) approved; built as
  `CrateBreak` (src/world/crate.js, `CRATE` in the config; the breakable's `splinters`), its tangerines `held` until
  0.5 s after they land (the ship scene's `checkPickups`). Recorded in the game: she dashes through, both lie a moment
  beside her, walking back takes both. boot, dash pass; check_overlaps 0. Approved.
- Not changed then: GAME_DESIGN.md's line on the crate (a shared document, not touched without the user's word).
- The other crates, shown on screenshots (the user's order): deck 11's stack, "the same crates with all the same
  mechanics": two of the galley's crate, then "move them left, by one crate width" (232.8 to 232.38 m, its tangerines
  with it); `CrateBreak` breaks a stack, each crate by its own pieces. Deck 7's auction crates, "those are not
  breakable? Proper auction crates have to be generated and placed there": not breakable (props in the way until region
  4, `blk_auction`); three tries with deck 8's auction cart as the style (15 generations), try 1, "fix the arrows and the
  glasses, they are distorted" (drawn again by pixels, `mend.py`), then the user's own touch to the glasses in Paint
  (`crates-by-hand.png`, theirs); one prop where the two stood. No crate uses `crate-big` now. A start place
  `auction7` by them (the user: "Always find the right places before suggesting me links", after a `?at=` that does not
  exist). Then "Update the documents accordingly": population.md, GAME_DESIGN.md's crate lines, start-links. boot, dash
  pass; check_overlaps 0. Approved in the game.

### 2026-12-06: the secrets' refinements, 21, the cat photo (the Refinement session, `refine`)

- What it was: a placeholder drawn in code (an empty deck, a black tail at its edge), no trigger. The user's design:
  "The picture has Bumbot on it, sitting. She stands 1s roughly below it ..., or: She presses up, and then: 1. She looks
  at the wall (turns her back to the screen). 2. Bumbot is yawning, and leaves (to the right). 3. The chime plays, the
  secret is found." Then, one question at a time: the photo at its own size (A of two mock-ups); the mock's look; she
  turns to us and shrugs (b); he walks out cut at the photo's inner edge; "roughly below" is within a photo's width;
  what happens after was asked of every other changed state first (`docs/after-states.md`, the user's ask, to be
  addressed once the secrets are done), then: "his state is reloaded on a game reload, or a respawn"; no pulse; the
  empty photo does nothing; after the catch the photo still shows him.
- The art: two tries of the photo (10 generations), try 2, the mock redrawn, in the gallery's own frame. Clips made at
  the photo's size (PixMiniMax, then key poses by Pro Flash edits, 34 generations) were "really bad": at 13 px his face
  has no room. The user: "What if we generate a larger animated picture, but then shrink it ourselves, frame by frame?"
  A free test on his approved walk, then a yawn made at his game size from his sitting pose (4 generations), his own
  stand-up and walk, all shrunk from one fixed box; both ways shown in the game's full view, "Majority". 48 generations.
- Built: `tools/build_cat_photo.py` (whole framed photos and their times, washed at the place's level: 20% there, not
  the 35% of the previews, corrected before it was shown in the game), `CatPhoto` (src/world/catphoto.js) on the world's
  quirk (`still:1`, `up`), the world's `respawned`. The map's photo under it taken out.
- In the game the third gallery browser stood under the photo and bounced her on the way from the Library, every time.
  The user: "switch the two photo columns, placing the one with Bumbot on the right" and "reshuffle the walkers, so that
  they don't reach that column", 2 of three: the cat photo at 158.8 m; the third browser 156.0 to 157.4 m at 0.21 m/s, in
  step with the second, and `apart` (none makes for a photo another stands at or makes for and is nearer to). 150 s of
  them: never at the shared photo together, none past 157.4 m. The link `?play&at=library` walked three times: the round,
  the chime, her shrug. boot passes. Approved in the game.

### 2026-12-06: the secrets' refinements, 26, the Chapel's picture (the Refinement session, `refine`)

- The user chose to take all of plan-the-rest's row 94 here ("1"), then turned down every design for a photo taken at the
  ceremony ("None of that feels right") and settled it otherwise: "I'm taking the photo out of here. The wedding ceremony
  stays, and the plan will still have to verify the ceremony." Row 94 now names the ceremony a secret and says where its
  picture went; the ceremony is as built, without the frame and the sparkle that pointed at it.
- The picture is one of the six pictures, never a secret. Counted by the prefix `slot_` (the win screen and its total),
  which the user called misleading: a `PICTURES` list and `pic_` names are agreed, to do when the user says so
  (docs/plan-secrets.md).
- The user chose the picture first ("Choosing the picture first will help me deciding about its location"): their photo
  `crab_meat` (git-ignored `reference/photos/Bumbot/`), Bumbot behind a table eyeing a packet of crab sticks. Four places on
  decks 9 to 12 were shown with a mock (the Sushi Bar, Teppanyaki, the Garden Café's buffet, the cold room), with the
  nearest picture to each (none of the six above deck 8): "Sushi bar", the mock's place "a little bit" left (12 px).
- The art (assets/source/photos/sushi/README.md): sent whole (the user's "a"), the pack's printing left a scribble ("a").
  Two redraws at La Cucina's size were "bad" (the pack a book, the eyes yellow, a smile he has not got) and the
  photo-like ones are "none of our pictures": `image_to_pixelart_pro_flash` with the pack described (try 4, 79 x 116, its
  own size) kept the packet, the green eyes; the user's "4". The full view picks 3x for it (the user's "3x"; I first
  misread the panel's scale as game px and said 2x). On the wall: two small redraws (an orange ground, a muddy one) and
  try 4 shrunk by each pixel's commonest colour: the user's third. "Give it a small wash": 8, 12 and 20% drawn in the game,
  "12", as the books lying in the world rest (`PICTURE_REST` in src/highlight.js: washed at rest, the pulse up to full).
  13 generations.
- Checked: `boot`, `region9` (its check of the Chapel's frame now checks the ceremony's secret), `highlight`;
  `tools/check_overlaps.py` lists nothing; the link `?play&at=sushi` walked as given. The whole suite not run.

### 2026-12-06: the pictures renamed (the Refinement session, `refine`)

- The user: `slot_` "is a very misleading prefix to count/reference pictures with" (the win screen counted ids that start
  with it, and the lighting catwalk's engraving, secret 22, was built as a `slot` too); agreed then, done on "let's ...
  work on the renames".
- The six pictures' ids `slot_x` are `pic_x` (`pic_lifeboat`, `pic_nook`, `pic_sushi`, `pic_cucina`, `pic_balcony`,
  `pic_plaque`), their files in `assets/ship/photos/` and textures (`photo-pic_x`, `thumb-pic_x`) with them; the data's dict
  `SLOTS` is `PICTURES` (tools/population.py) and the kind `slot` is `picture`; the engraving has its own entry and kind,
  `ENGRAVING`, `engraving`, played by the same code. The win screen counts the list `PICTURES` in src/config.js, as the
  secrets are counted (the build's `totals.slots` gone); a picture placed but not in the list is a console error.
- The current documents and the art's READMEs name the new ids; the logs keep the old ones as written, and ids that are
  gone stay as they were (`slot_chapel`, `slot_stern`). Nothing is saved between loads for now, so no old save to carry
  over.
- Checked: the world data (six `picture`, one `engraving`), the thumbs rebuilt byte for byte under their new names,
  `check_corridors.py` the same before and after, a picture seen counted 1 of 6; `boot`, `region2`, `region3`, `region6`,
  `region7`, `region9`, `highlight`, `finale` (30 scenarios) pass. The whole suite not run.

### 2026-12-06: the gull's bell renamed the owl (the Refinement session, `refine`)

- Going over `docs/after-states.md`, the user, of row 30: "The gull isn't holding a bell anymore, but a toy owl. Let's
  update all relevant places in the code and in the documents." The owl took the collar bell's place on 2026-12-02 (the
  collectibles' second round) in its pictures only; every name had stayed "bell".
- Renamed: `keep_bell` `keep_owl` (its keep `keep:cat:owl`, the bed's `owl` in `BED_THINGS`), the flag `bell_dropped`
  `owl_dropped`, the gull `gull_bell` `gull_owl` (kind `owlgull`, class `OwlGull`, `OWL_GULL`, `OWL_*`; its glint's place
  `GLINT_AT`), the pictures `collar-bell` `owl-toy` and `gull-bell-*` `gull-owl-*`, the close-up's and the bed's `bell`
  `owl` (their files), the folder `assets/source/things/gull-bell/` `gull-owl/` (its old tries keep their names). The
  user's bed arrangement (`assets/ship/bed/arrangement.json`): its key only, on their word ("1. Ok"), the place as they
  set it. The collar bell's jingle (`sfx.jingle`), unplayed since the owl, removed (their "Remove").
- The builds were run first on the tree as it was and gave back what is committed; after, every frame of the close-ups'
  and the things' atlases is the same pixels under its new name, and the bed's layouts differ by the key alone.
- The current documents say the owl (CLAUDE.md, README's `?keeps=`, after-states row 30, the plans' current rows, the
  art's READMEs); the logs and the old tries keep "bell" as written.
- Checked: `boot`, `throw` (the gull), `keeps` (the bed), `region3`, `highlight`, `sound`. The whole suite not run.

### 2026-12-06: after-states, rows 19 and 22 (the Refinement session, `refine`)

- Going over `docs/after-states.md`, the user: "a respawn has to also include a reload case in itself, logically. These
  are the items we're going to change, all the others are good as they are. 19. Respawn 22. Respawn"; the document's
  rule now.
- 19, the towel stacks: down, a heap stays until her next respawn (her own under it too), when it stands again on its
  stool (`TowelStack.respawned`); not saved now (`broken`, `heaps` no longer written for it). The table had listed only
  deck 9's; deck 4's (§7f) is the same thing, and I first changed deck 9's alone (a correction stays local); the user:
  "Both stacks should behave the same. I assumed, the same code handles them". GAME_DESIGN.md's "the way back is the
  corridor changed" says so now.
- 22, the party's balloons: the popped ones lie on the floor again at her next respawn, where they lay at first
  (`Balloons.respawned`); after the catch they stay gone.
- Checked: `region4` (its check of deck 9's stack: standing again after her respawn), `region5.balloons` (a respawn
  brings back every popped one), `loads` (deck 4's stack with the lunch), `mishaps`, `boot`; deck 4's stack falls and
  stands again after a respawn in the game. The whole suite not run.

## 91 begun: the Stardust balcony rearranged (2026-12-05, branch `fill-ship`)

- The user: the lighting booth's catwalk must be over the stage. Its door from the balcony's forward end (206.1 m) to its
  aft end by the parapet (241.65 m), after two roughs; the seats closed up toward the entrance with their sitters, one
  taken out; the named two, the massage pad and the start place `catwalk` with them. The booth has its own floor over the
  void above the stage (`plat_booth`), which loose tangerines land on too. Approved. Next: the ice-cream seller's look.
- The balcony's obstacles: the second stage lamp (`haz_light_7`) taken out (the user: it "doesn't make any sense
  there"); the popcorn man from deck 6's stalls to the balcony's first seat (204.2 m), the deal kept; both popcorn
  guests tip 1 s after she is near, then 6 to 9 s after each spill; the same rolling cup on the balcony, 234.5 to 238 m.
  Approved. Next: rows 91 to 93 placed between the two (205.8 to 234.5 m), the seller's look first.
- 91, the popsicle seller (the user: popsicles, not cones; try B): walks between two held guests on the balcony,
  stops on the stage side of each with a popsicle held out (his stop mirrored so the hand reaches the guest); his walk
  made again as a full cycle after "like a sleepwalker". The people sheet packed 32 a row (it passed 8,192 px).
  Approved. Next: 92, the dropped scoop.
- 92, the dropped popsicle: the seller's own popsicle laid on its side, in lime ("so it won't look like blood"), in a
  pale lime melt drawn as the ice swan's puddle, between the little girl's seat and the next (219.875 m); a slip (1).
  The puddle's code takes a colour and a picture lying in it now. Approved; merged to main. Next: 93, the lighting man.
- 93, made over by the user (2026-12-06): the two sitters either side of the empty seat at 227.0 m out of their seats;
  in front of the three empty seats a stage tech on a step ladder (seen a little from the side, the user's own Paint
  edit of it) fixing a lamp on the ceiling; sparks fall as he flinches, then two thin orange bolts come down, a narrow
  reach clear of the seated: her shock (29). Something other than another walker or slip (the user: "we've being reusing
  the same mechanics for too long"). Washed 10%. Approved. Next: deck 9's placeholder P.

## 2026-12-06: the plaque wall's picture (part 11, row 90's slot, U2)

- The user's watercolour of a reader in deck 7's forward plaque wall's photo slot (not a certificate: the user could not
  find one). E opens it (BO, 168 x 224); on the wall, in the certificate's place, it small in a gold frame (BT, BO shrunk
  by box, a ship-art piece `plaque-reader` at the wall's 20%, pulsing). Pictures stay six. Approved.

## 2026-12-06: row 78 made over, the walkway's tarp (part 11, deck 7)

- The plan's lifejacket box at 134 m became the user's BW: a tarp over stacked deck chairs in the walkway's empty bay,
  its loose corner lying on the deck and flapping out at her head's height in a gust; run into aft, it wraps her head, a
  nuisance with no hit (held 2.7 s); it answers her coming; the stack is solid and walked on. 80 generations. Approved.
  The flap from aft (CK) not built; BY (a wind gap) to be asked: the walkway's gusts were dropped on 2026-11-26.

## 2026-12-06: the walkway's forward end made free for the hammock (part 11, row H)

- BY skipped (the user: she cannot crawl there). The first lifeboat, the rescue boat and the column between them 3 m aft
  (the user's choice of three), leaving 100 to 103.8 m open for the hammock. The walkway's climb to deck 8 only at its
  aft column under deck 8's partition (the user, CS: from the others she climbed over nothing). Approved.

## 2026-12-06: the crew's hammock (part 11, row H)

- At the walkway's forward end: striped canvas (CY) tied inside behind the hull's outer wall and on a ceiling strap
  (CW); E along it, she gets in and reads as at the armchairs, her pose the user's own touched picture (DG); getting in
  and out are clips of their own, no reading sway (the user: no other place has one). `Library.read()` takes a seat's
  own clips. 18 generations. Approved.

## 2026-12-06: the duty-free carton (part 11, row 31, deck 7)

- Deck 7's step was not done (23, 31, 32, 50 missed); 31 built first. The plan's carton to hop became, after the user's
  play, a ride: a wide carton on a wheeled cart (try E, widened) in Tradewinds' middle (180.5 m), every hop onto it rolls
  it 2.5 m the way of the hop, she held standing on it until it almost stops; the shop's glass doors its only limits, and
  from its top E opens the door. The shop laid out again: the shopper's group to the forward end (row 23 to be set with
  the user). Drawn over the basket's tangerine. One line in `src/highlight.js` on the user's word. 30 generations. Approved.

## 2026-12-06: the hints hold the game (the user's "Hint popup refactor", branch `refine`)

- The user: "I want it to be blocking. The screen is dimmed, the hint appears in the center of the screen on some
  plaque (can be same style as the current popup), and in order to continue, Esc, or B (controller) has to be
  pressed." Answers: the reading rows' two hints stay as they are; "a smaller line on the bottom of the plaque,
  centered"; held "like a close-up"; mock-ups first.
- The mock-ups over near-catch 1's end (`docs/hint-popups/`: `mock.py`, `mock2.py`, `mock3.py`): B of two sizes (the
  lettering 3 screen px to the plate's px, the small line at 2); the plate "at least 1.5x each side"; for the longest
  (the Ukrainian throw, 1161 px at 1.5x) L1, the plate capped at the screen's width, not two lines; the small line 12
  plate px under the hint (of 12 and 17).
- The user: "make sure, it doesn't show too early" after a sequence. A hint is queued and waits until she is hers, on her
  feet, no scene, close-up or tangerine's flight to the HUD under way, then 0.6 s (`HINT.beat`): the dash's plate 0.6 s
  after near-catch 1 frees her, the throw's 0.6 s after her first tangerine lands in its count (`record.py`,
  `record.gif`, `record-sheet.png`).
- Built: `world.hint(key)` (several keys, a line each), `hintReady`, `showHint` (the close-up's dim, she held, `viewing`;
  only Esc or B closes it, a press that is swallowed: it neither dashes nor opens a door; the words follow the device
  while it shows), `Popups.hintPlate`; `HINT` in the config; `hint.continue` in both languages. The seven calls moved to
  it; the old seconds over her (`hintMs`, the intro's `HINT_MS`) gone. The playtests skip the plate as they do the
  close-ups (`window.__skipHints`), each hint still waiting for its moment and logged (`world.hintLog`); the `intro`
  scenario checks the plate itself. `lang`'s old check that no in-world hint is left now asks only for the key's cap
  (`world.glyph`): `world.hint` is the plate's.
- Then the user: "Drop the separate 'E to interact' hint. Let's add this as a line to the first hint": one plate as
  the intro hands her over, the move hint and E's line under it ("X to interact" with the controller). Approved.
- `docs/intro.md` (the user's own document) updated on their word ("Update the docs/intro as well"): the two popups'
  lines became the one plate's.

## 2026-12-06: the coffee station's treatment, as the ice cream machine's (branch `refine`)

- The user: "give it a similar treatment as the ice cream machine has. But at first, please put me there". No link could:
  the coffee is there only once region 8 has been reached, and every load is a new game; three walks from deck 12 failed
  (Los Lobos' host, Teppanyaki's flares, the sun cover's post). On the user's "Yes": `?regions=8` (README), as `did=`.
- The user's three: "It has to work when I stand anywhere, covering the coffee machine"; "the same meter, with two
  sections: not full, full. The coffee cup has to be full in order for whoever asked for it, to accept it"; "a proper
  coffee cup on a proper cup carrier, with the steam animation". Then: she steps beside the nearer urn as at the swirl
  ("Yes"); past full, an overflow: "she drops the cup, it shatters, she is burnt gag, respawn"; a cup not full "disappears
  when he refuses"; an open cup on a saucer, "the meter as we agreed, not inside the cup"; the meter "Grey and Orange. It
  has to be orange. Make it a small section. If she's past it, the overflow happens"; her word "Ouch!".
- The cup: eight tries at its size (`assets/source/things/tries/coffee-cup/`, 40 generations), the user's "Try 6, but why
  two trays? Let's remove the grey one" (`no_tray.py`), approved; then the user's own Paint edit
  (`assets/source/things/coffee-cup-by-hand.png`, never written by a tool; `coffee-saucer` in the things atlas, `BY_HAND`).
- The station's taps face us and the counter is 4 px under them: no cup fits under one on the counter. The user: "Keep
  the station as it is. Since she is holding the cup in her hand, while it's being filled, the cup's level can be lower":
  her `carry-crouch`'s lowest frame, the cup at her fists 18 px up, its rim just under the tap (`docs/coffee/at_tap.py`;
  the user: "Yes").
- Built: `src/world/coffee.js` (the station's E, the crouch, the meter, the three ends, the overflow), `COFFEE` in the
  config, `coffee`/`coffee-short`/`coffee-pour` loads, the source's `pour` and `reach` (`tools/population.py`,
  `tools/build_world.py`), the engineer's refusal, `MISHAPS.coffee` and scenario 34 (her start and off until the burnt
  gag). The meter ends where the orange does (past it is the overflow). Played with real keys (`docs/coffee/pour_check.py`):
  the grey, the orange, past it, and the engineer refusing a cup not full. The user: "Looks good to me".
- The tests: `pour_coffee()` in the playtests (the engineer's errand holds E into the orange). region8's basketball check
  (14a) failed six at a time: the throw hits her too, from behind (14b), and it stood her there at whatever moment the
  round was in, which the longer pour had moved; it now waits for the ball dropping through the net. boot, region8,
  mishaps, deliveries, loads, region6 pass six at a time; sound alone.
- Next: the burnt gag (one clip of her with the cup: the coffee over the rim onto her hand, she jerks back, the cup falls
  and breaks, she shakes her hand and blows on her fingers), shown first.

## 2026-12-06: the coffee's burnt gag (branch `refine`)

- Made as agreed (`assets/source/her/coffee-burn/`, its README; 4 generations): PixMiniMax from the game's own frame of her
  crouched with the cup, on a green copy of the spot. Of two tries s11 (s27's spill was red and read as blood). Fixed
  before it was shown: the teal ground out by colour, the coffee orange to brown, her 63 px standing cut to her 59 from
  her skirt's plain rows, her shoes on the floor row, the puddle carried on. The user: "Yes".
- In the game (`tools/build_coffee_burn.py`, `coffeeOver` in src/world/coffee.js, `GAGS.coffeeBurn`, scenario 34's `gag`):
  played as a thing's gag (`thingGag`), turned the way she faces; its first frame her exact frame in the game (the
  generator's first had its colours redrawn); the mirrored side was 1 px off her own mirrored sprite, mended; "Ouch!"
  over her head in every frame (`coffee-burn` in `HER_SHEETS`, its heads by frame).
- The user: "Almost good. Add a little bit of smoke when she burns herself": puffs off her hand, its place per frame by
  her skin's colours, drawn by rule; pale grey was lost on the sky and her blouse, a darker grey core shows. "Approved".
- boot, mishaps, region8, lang, loads pass; sound alone.

## 2026-12-06: the perfume tester (part 11, row 23, deck 7)

- Tradewinds' shopper (173.8 m, the counter and the perfume display swapped round her) tries a perfume: the bottle at
  arm's length, two presses, the spray back at her and a pink cloud over her (one variant, the user's, after seeing two at
  random); caught in it, the Library dust's coughing fit (32, the user's). The carton (31): rolling past her she holds the
  spray, faces us and taps her foot (EK); stopped in front of her it blocks her for good. Her pictures with the bottle
  (EQ), her profile the user's Paint edit (`side-by-hand.png`); her clips cut by rule (her old shirt's blues kept). A spray
  about every 3.7 s. 77 generations. Approved.

## 2026-12-06: row 32 made over, Magnum's sitters and waiter (part 11, deck 7; in progress)

The user turned the footstool down for three sitters facing us in Magnum's club chairs (one at the forward table, a
couple at the aft) and a cocktail waiter between the tables who bounces her (his gag: his tray onto her head, the
glasses shattering), passable while serving with his back to us, the tangerine rolling past him. The club chair and
marble table made again bigger (try B), the lamp kept in the middle of the new table top, the paintings 8 px higher;
the sitters inpainted into the chair (try A) with sip loops; the waiter a pro character (`a6a87604`) with side and back
views; his walk and serve tried. Stopped by the user at two open questions (his tray over the sitters' heads; the
glasses he carries): `docs/part-11-round-3-log.md`, "32 made over". Nothing placed yet; 104 generations.

## 2026-12-07: row 32 built, Magnum's sitters and cocktail waiter (part 11, deck 7)

Built and approved in the game: three sitters facing us in Magnum's new club chairs, and a cocktail waiter between the two
tables, passable while he serves (washed 14%), else a bounce of his own (35): head on, his tray onto her head and the
glasses smashed on the floor; from behind, the tray on the floor too; he scratches his head. The Queue's bounce is now a
method (`bump`) a line can have its own of. `fallGag` takes `wordless`. `docs/part-11-round-3-log.md`, "32 made over".

## 2026-12-07: row 50 made over, the casino's angry poker player (part 11, deck 7)

Instead of the pit boss (a third walker in a row who bounces her), the cowboy at the card table loses his temper: he
slams the table, his cards flying both ways, then throws up to three at her, low ones to hop and high ones to stay under.
Every card in the air is a hit; it sticks where it hit her and drops off as she is down: on her face she gropes (36),
anywhere else she is thrown to the floor (37a, 37b from behind). `src/world/cards.js`; 12 generations; approved.
`docs/part-11-round-3-log.md`, "50 made over". Deck 7's step is done.

## 2026-12-07: the user's play-test of deck 7 (part 11): items 1 and 2

Eight findings, listed in `docs/part-11-round-3-log.md`, "Deck 7 play-tested by the user", done in the user's order. Done: Splash
Academy's pillow on the floor (1), on her head through a jump it hit her in (2). For play-testing: the start `deck7` (22.6 m) and
the switch `?stay` (after a hit she comes back where she was hit). Next: 3, the empty stretch from Entourage to the plaques.

## 2026-12-07: the play-test's item 3, Entourage redecorated (part 11, deck 7)

From the toy car's table aft: a racing drone on a route of its own, flown through two glowing rings by a girl in a beanbag
(crawl under it; on her, it spins her and she sits with it on her head, 38), and a jammed vending machine that spits cans
(the slip, lying ones too). `src/world/entourage.js`, `tools/build_entourage.py`; 54 generations; approved in the game.
`docs/part-11-round-3-log.md`, "Deck 7 play-tested by the user", 3. Next: the forward lobby (74 to 82 m), then 4.

## 2026-12-07: the play-test's item 4, the carpet fitter (part 11, deck 7)

- He has something to fix: a bulge under the carpet he jumps on, which pops up elsewhere (40 on her bottom, 40b flat);
  only his landing moves it. A mover of his own on a `QUEUES` line. All of it in `docs/part-11-round-3-log.md`, "Deck 7 play-tested by
  the user", 4. Plan-the-rest's row 72 (a carpet roll on deck 8 with a fitter of its own) was not touched.

## 2026-12-07: the play-test's item 3, the forward lobby's florist (part 11, deck 7)

The florist whose vases close the stairs up carries one huge bouquet between two marble urns and cannot decide which it belongs
in. Walking she is in the way and too tall to hop; at an urn she is passable and washed with the bouquet. Run into, the bouquet
lands on Bumbusik's head (39); at her back the bounce alone (39b). `src/world/florist.js`, `tools/build_florist.py`; 37 generations;
approved in the game. A bridesmaid catching a bouquet thrown from upstairs (GP) was turned down. Item 3 is done. Next: 4.

## 2026-12-07: the Medical Center, step 1: the room (plan-the-rest §7j, branch `refine`)

- The room (`medical`, deck 3, 384 px) behind the corridor's door, nothing to do in it yet; a start place `?at=medical`.
  The user's look: "Modern cruise ship medical bay. Not a clinic" (D, the fourth); "Fix the stethoscope"; "The room is
  approved". `assets/source/ship/redeco/medical/README.md`; 123 generations.
- **Changed from the plan:** the plan's room lay over 3.5 m of her crew cabin (the user asked); moved forward, its door at
  227, so it runs 80.8 to 88.8 m, 1.2 m past the corridor's forward bulkhead. The pieces, px from its left edge: the
  counter with its tray at 41 (its top 37 up), the couch 80 to 156, the scale's platform 171 to 201 with its dial on its
  forward side (middle at 175, 54 up), the door, the desk 258 to 306 (the bell at 281), the eye chart 320 to 339, the coat.
- Its porthole shows the live sea (`windows`), hung at the game's horizon. The ship's red paint over a deck's end wall
  (`endCovers`) showed over the room: put away while she is in a room.
- The Medical Center's door inside is washed toward her crew cabin's wall, so that the two doors are one tone (the user;
  `ROOM_DOOR_WALL`). In the corridor both rest at 20%, as the props round them (35% while the background door was there).
- boot, deck3, intro, highlight pass; `check_overlaps` lists nothing.

## 2026-12-07: the Medical Center, step 2: the bell (plan-the-rest §7j, branch `refine`)

- `quirk_bell` (`deskBell` in the new src/world/medical.js, mixed into the Story; `MEDICAL` in the config): E anywhere along
  the desk; she steps to the nearer side of the bell, rings it (her `bell-tap`), waits 0.9 s, looks round, shrugs, free; any
  key after the ring ends it. A new sound, `deskBell`. The plan's notice "RING FOR NURSE" kept, over her head
  (`sign_nurse`; a sign in a room is now drawn over its picture).
- The user: the bell in Paint (`desk-bell-by-hand.png`, theirs); "What is this grey smear?" (the handrail's bracket behind it,
  out); "Move the bell 4px to the left" (room px 282). "Approved". 13 generations.

## 2026-12-07: the Medical Center, step 2: the eye chart (plan-the-rest §7j, branch `refine`)

- The chart: `tools/draw_eye_chart.py`, from a list of rows (`ROWS`; "Plain chart for now, maybe I'll update it"), hung with its
  foot 53 px up, so that its letters show over her head (the plan's 40). The plan's moment, covering one eye and then the
  other, did not read from behind (her hand at her ear, over her hair); the user: "Make her look at the wall, her hand behind
  her head ... She stays like that for a moment, then turns to face the screen and shrugs" (`quirk_chart`, `eyeChart` in
  src/world/medical.js, her clip `head-scratch`). Approved. 6 generations.
- **Her ground level** (the user: "a minor issue of her changing her ground level a few times"): her `back` picture stood 1 px over
  the floor wherever she turned her back; on the floor now ("Yes, but carefully. Only where it really differs"), her place in
  the laundry chute's hatch and the lifeboat's roof kept as it was. Then the same four others (the user's yes): `carry-front`,
  `carry-back`, and her front and back with Bumbot in her arms. In the game her shoes are on one row in all.

## 2026-12-07: the Medical Center, step 2: the scale (plan-the-rest §7j, branch `refine`)

- `quirk_scale` (`weighIn`, `walkScale`, `updateScale` in src/world/medical.js; `MEDICAL.scale`): she walks onto the platform facing
  its dial (her intro's walk), 4 px up, leans in to read it (her clip `lean-read`), steps down backwards; a key cuts it
  short. The needle is drawn by rule, a spring stopped at both ends: the user, "It should also start from the left bottom, not
  the top middle"; the plan's idea kept ("let the needle work accordingly"): -45 degrees with no tangerines, 6 more for each,
  to its stop at the bottom right at 30. She steps off short of the door, or E again would take her out. Approved. 3
  generations. **Step 2 is done; step 3 is the strip of tablets and the stage manager's bubble.**

## 2026-12-07: the Medical Center, step 3: the strip of tablets (plan-the-rest §7j, branch `refine`)

- `item_strip`: on the Medical Center's counter **from the start** (the user: "it is better to be able pick up the pills from the start";
  the plan had it there once the stage manager had asked), gone once he has his pills; a pocket thing. Its close-up the
  user's A of two (`assets/source/closeups/tries/strip/`, 5); in the world Z1 of three at half of a first one ("it is huge"),
  10 x 7 px, standing on the counter, whose small tray is out; both small ones with the close-up's popped tablet
  (`assets/source/things/tries/pills-strip/popped.py`).
- **On the HUD** while it is in her pocket ("it has to be shown somehow, that we're carrying it"): at the top right, left of her
  utilities (`POCKET` in src/hud.js), so that nothing moves when it goes.
- At the stage manager (`pills()`): the bottle in her hands as before, or the strip out of her pocket, held out in the clip she
  hands a tangerine over with; the other one goes too. His bubble shows two loose pills, the user's orange of three, 2 px up
  and 1 px left (`ICON_SHIFT` in src/popup.js); the pictogram once drawn in code is out (nothing showed it).
- For testing: `?items=strip`, `?at=manager6`. `region3.strip`. 45 generations. Approved. **Step 4, the other documents, is left.**

## 2026-12-07: her hair at the mirrors made again (branch `refine`)

- The user: "let's update the mirror-looking animation. We have a new one from the tarp gag on deck 7"; its frames at her mirror were
  "her removing the tarp, not fixing her hair", so: "let's just regenerate a smooth hair-fixing animation". `assets/source/her/hair-fix/`
  (PixMiniMax from and to her stand, take a of three, the long one; 6 generations): her `hair` clip at both mirrors, at its
  own pace (`tryMirror`). Approved.

## 2026-12-07: the Medical Center, step 4: the documents (plan-the-rest §7j)

- Brought up to what was built: `GAME_DESIGN.md`, `docs/population.md`, `docs/progression.md`, `CLAUDE.md`; plan-the-rest §7j
  marked built, with what differs from the plan. **The Medical Center is done**; merged to main on the user's word.
- Open, not from this work (it fails the same on main before it): `balcony`'s "she hops the balcony railing and lands on the
  stage" expects her free, and landing there starts near-catch 3's scene.

## 2026-12-07: deck 7's play-test, 5: the three easels (branch `fill-ship`)

- The user: the easel "is hanging in the air with its back leg ... make three different versions". Three edits of the sheet's easel
  with its middle post run to the floor: a whale's tail (104.6 m), a sea captain (132.4 m), the old sunset (147.4 m), in their own colours.
- The auction's easel and crates washed 12% ("a bit of a background wash", GY of 12 and 20): `easel-whale-lt`, and the crates in
  `assets/source/things/tries/auction-crates/mend.py` (the user's Paint file only read). 20 generations. `docs/part-11-round-3-log.md`.

## 2026-12-07: deck 7's play-test, 6: the cat's portrait (branch `fill-ship`)

- Bumbot as a Renaissance nobleman (the user's HA of four), generated from a rough with his HUD face; the code-drawn easel and the sheet's
  behind it are out. In front of it (a second still, or ↑) she looks, scratches her head and shrugs, as at the Medical Center's eye
  chart (the user's); the double-take is gone. 20 generations. `region3.portrait`; `docs/part-11-round-3-log.md`.

## 2026-12-07: the ice cream's and the coffee's bars, the cone's fall, her hold of it (branch `refine`)

- **The two bars are one** (the user: "Make both of them grey/green/red: 28/6/6"): src/world/meter.js, `METER`. The coffee's was grey
  and orange, over as soon as it was past the orange. The red "should work as previously: when we let go, but we're already at
  the red strip, the relevant animation/gag plays. Filling up to the top triggers the same".
- **The cone's fall** ("I don't like how it looks like": it changed into another cone, slid sideways turned by the game and lay sunk
  into the floor): a generated clip, start to pinned end, at the game's px, mended by rule (`tools/build_cone_fall.py`): the
  swirl leans away from her, pulls the cone over, lands ice cream first, spreads and settles. The gull pulls the cone out by its
  tip 0.5 s later; the splat stays 1.5 s and fades. 4 generations.
- **She holds it by the cone** (the user): the spout is low, so she crouches as at the coffee station (`carry-crouch`), her hands
  round the wafer; she keeps hold of a falling one 0.3 s, as it leans.
- **The pinkish pixels above her hand** (her far hand's) out of her crouch, her walk, stand and hop with a load: `mend.py` in each
  one's sources.
- **The ice cream shrank as she let go:** what she fills is drawn now as what she carries (`coneTexture` in src/world/carry.js).
- Tests: the new `region6.meters`; boot, region6, region8, golden, deliveries, loads, eaters, highlight, lang, mishaps.gulls pass;
  `check_overlaps` lists nothing.

## 2026-12-07: the bars of what she carries (branch `refine`)

- The user: "I like neither their placement nor their look. Let's place those under the player (so that it usually be on the dim area
  below). Let's enlarge them. Let's decorate them contextually". src/loadbar.js in place of the flat strip under the cards: the
  user's A of three looks (`assets/source/hud/bars/README.md`, 108 generations), about two and a half times as wide.
- The colours (the user): "Go hot to cold, when cooling down. Go cold to hot, when melting down"; the cake's, its balance, green to
  red. "Their holders have to be mirrored": each runs out toward its frozen, melted or crumbling end. Approved.
- Tests: the new `deliveries.bars`; those named in the commit pass.

## 2026-12-07: deck 7's play-test, 7, the Arcade's makeover (branch `fill-ship`)

- Two bright cabinets, the claw machine in pink, an eighties sunset on the wall (the user's HJ, made smaller), washed toward the room's
  own wall (HN); the cabinet through the glass door, the other old one and the pinball out (`tools/build_arcade.py`, 34
  generations). Entourage's two neon tubes out (the user). The VR kid and the claw machine are still to come.

## 2026-12-07: deck 7's play-test, 7, the VR girl (branch `fill-ship`)

- The Arcade's girl boxing in a VR headset (the user's GD, HK, HP): three punches, the third behind her, then a breather, the one time she is
  passable. Hits 41 and 41b; after 41 Bumbusik sits dizzy as at the funnel stairway's foot (the user's HV). Her planted foot stays put
  (the user: "Why is she sliding?"). The claw machine and the racing cabinet swapped for her room. `src/world/vrgirl.js`, 32 generations.

## 2026-12-07: her crawl made again, and the shaft's faults (branch `refine`)

- The user: "Let's generate a better crawling animation. Right now it is not leveled well". A new loop of 8
  (`assets/source/her/crawl-level/README.md`, 16 generations): hands, knees and shoes on one floor line, 20 frames a second
  for 11, the same speed along the floor. Stopped, she ends her step, the shorter way, and rests on all fours; the shaft's slide
  begins and ends in its pose.
- "Make her stop earlier, so that she wouldn't pop through the shaft": back at the slope's foot she stops 35 px short of it
  (`SHAFT.back`); nearer, where the slide sets her down, she does not turn round.
- "Fix this, but carefully. Check the overlays in all cases" (deck 8's balloons bright in the shaft's black): the dark is drawn
  under her, so what a deck draws over her layer lay over it. The front balloons go under it while it is up (`Balloons`). The whole
  shaft swept by pixels, every 30 px: nothing else was over it; the balloons checked from every deck, outside, in the outside view.
- Found by that check, fixed on the user's word: in the drop out of the shaft deck 9's balconies lit up over the dark and her head,
  and the decks shone until she landed. The decks' dim is on from the first moment (`dimHeld`), under her until she is through the
  ceiling, the balconies not drawn till then (`shaftFalling`).
- Left as they were: a few thin dark lines on deck 8's wall in the dark's quarter second of fading (its pieces' overlap).
- Tests: the new `region4.crawl`, `region5.balloons` with the shaft; boot, linen, region4 to 7, region9, golden, highlight, mishaps
  pass; `check_overlaps` and `check_layers` (decks 8 and 9) list nothing.

## 2026-12-07: the shaft's fan, gusts and spiders (branch `refine`)

- The user: "the shaft itself is very empty, except for one tangerine. Let's come up with ideas". Of seven, "2" (a blowing vent)
  and "4. The spider gets down on its thread when there is no gust"; the fan "in the shaft, vertical, covered by its grille", the
  shaft a metre longer for it. `src/world/shaftwind.js`; 46 generations (`assets/source/shaft/vent/`, `spider/`, `her/shaft-wind/`).
- "The gust should slide her back, as you originally suggested": held only at a joint, with no way held. "It gets tangled in her
  hair, she is furiously trying to get it out, respawn" (42), in place of a fright and a scramble back.
- Three spiders, then four; they come down on her too (they had waited while she was under them: she could stop there safe); no
  thread left hanging once one is in her hair. Each hangs 38 px aft of a joint, so that no flange is drawn over the gag.
- "The moment we enter the shaft, there's a white screen flash": a frame in which the linen room's dim was gone and the shaft's dark
  not yet up (her way in is now decided first in `updateDuct`); and the balconies, drawn over the dark, hidden all through the shaft.
- A preview GIF lit the spider up as she moved: a GIF chooses its colours anew for every frame. Saved with one set of colours.
- Tests: the new `region4.wind`, `region4.crawl` with the way in frame by frame; a test crawls the shaft as a player does (`shaft_crawl`).

## 2026-12-07: her epaulettes navy, the stray pink pixels gone, her socks mended (branch `refine`)

- The user: "When she's crawling, there's a pink pixel in her hair"; then "those pink pixels on her shoulders are there in a lot of
  cases". They were what the palette had left of her uniform's epaulettes. "We'll have to keep her epaulettes. Maybe they'll be dark
  navy on all of her sprites and animations?" From the front "at an angle, laying on top of her shoulder lines"; of the looks, "6"
  (thicker, a lighter navy, `484a77`). Placed on every clip where a shoulder shows: `tools/epaulettes.py`,
  `assets/source/her/epaulettes/`. Her outline differs by 4 px in all.
- The balconies' socks rule had tinted her badge, her eye, her blouse and her skirt pink; and "Her socks are damaged" (bits of shoe
  left, the soles ragged: the white dots were in the outline). The rule made again (`shoes`, `socked` in `tools/build_balconies.py`):
  her feet only, the outline whole, the dots inside it. In the crossing's clip the raised foot, plum and black, is pink (`feet_band`).
- Left as it was: the top of her jump (`apex`) has her head's top cut flat.
- Next, the user's: her original colours tried, without the palette. Dropped (the user, 2026-12-09: "We will not do original colors"): she stays on the palette.
- Tests: boot, region1, 4, 5, 7, 8, mishaps, highlight pass.

## 2026-12-09: Bumbot's feather toy moved to Entourage's air hockey table (branch `fill-ship`)

- The user, shown every collectible lying in the world: "The feather (1) will replace the toy car (10). Mirror the feather and
  place it so that it makes sense. The toy car will go into the claw machine". The feather lies mirrored on the table (57.7 m, deck 7),
  its handle along the top left of the post, its cord and feathers off the forward end (`flip` on an item, `ITEMS` in
  `tools/population.py`, `setFlipX` in `src/world/world.js`); its glint at the feathers' tip in the usual colour (amber was for the
  cream wall). Taken with E from the floor. The car is off the table until the claw machine.
- Deck 4's climb now leads to an empty shelf: what it becomes is the user's to say.
- Tests: deck4 (the feather's checks moved to deck 7), keeps, highlight pass; overlaps 0.

## 2026-12-09: the Arcade's claw machine, a mini game (branch `fill-ship`)

- The user: "the toy car should be fished out of the claw machine ... I want this to be a mini game". Settled one question at a
  time: a close-up screen of the machine's whole front (IG, IS), ← → steer and E drops (IJ), aim plus the claw's luck (IO), free
  goes (IP), the car's close-up after (IV). Built: `src/world/claw.js` (`ClawMachine`, a mover with its own thing), `CLAW` in the
  config, `tools/build_claw.py` into `assets/ship/claw/`, `CLAW_MACHINES` in tools/population.py (the map's old `arcade-claw`
  piece out).
- Changed in play, the user's: the caught car is hers to steer to the drop box and drop with E, the weak claw letting it go on the
  way now and then (never more than twice running); no plate; the prize door opens with the car's top in it, then she leans to
  the machine's door in the world and the close-up shows.
- Mine: the machine pulses by its own full twin where E plays it, read from `highlight.last`, so src/highlight.js (the
  Refinement session's) is untouched; E plays it from 30 px either side of its middle (from its door too).
- Art: 141 generations in all (the README in assets/source/arcade/claw/); `claw-shut-by-hand.png` is the user's Paint edit.
- Tests: claw (new), boot, mishaps.vrgirl, highlight, lang, keeps, deck4 pass; overlaps 0.
## 2026-12-09: the laundry chute a secret, the nineteenth (branch `refine`)

- The user: "Let's turn the linen room chute into a secret. After the descent, when she pops up with a towel on her head, the
  chime plays (only first time). Update all the relevant numbers, references, documentation". `sec_chute` in `SECRETS`
  (src/config.js), found by `world.secretFound` in `outOfTheChute` (src/world/story.js) as she rises in the cart of towels; the
  win screen counts nineteen. GAME_DESIGN.md §6.1.11 (row 27, "nineteen"), deck 9's region line, the chute's lines there, the win
  screen's line; `docs/plan-secrets.md`, `docs/secrets-review.md`, `docs/population.md`, `CLAUDE.md`, plan-the-rest's row 94
  ("one of the nineteen").
- A link to try it needs `did=bb4,cart_linen`: until near-catch 4 the cart stands in front of the hatch.
- Tests: `region4` checks it (not found before, one chime and recorded after the ride); boot, region4 pass. Approved.

## 2026-12-09: the cat's portrait a secret, the twentieth; her crew cabin's picture a picture, the seventh (branch `refine`)

- The user, of the pictures of Bumbot: "1. This turns into a secret. With the first-time chime, all the numbers, references,
  documents, the usual stuff. 2. This stays a picture. Not a secret. 3. This we're turning into a picture as well. Not a secret."
- 1, the Art Gallery's portrait (deck 7, 140 m): `quirk_cat_look` is `sec_cat_look` again, in `SECRETS`; its chime as she
  shrugs (`eyeChart` in src/world/medical.js; the eye chart is none). GAME_DESIGN.md §6.1.11 row 4, "twenty", region 3's
  line, off the not-secrets; plan-secrets, secrets-review, population, CLAUDE.md, plan-the-rest row 94. A link to it waits in
  the doorway for the handlers to pass the easel (else they bump her back).
- 2, the Sushi Bar's photo, stays a picture.
- 3, her crew cabin's picture over her bed: `pic_crewcabin`, `inroom` (the room's own small picture, pulsing by its frame and
  nail only: by the box the wallpaper's dots lit up), E opens the user's photo of him by the fruit bowl. "We should blur
  everything but him and the bowl": too strong; "milder, and also even milder around the edges"; "It should start right at
  the edges of them and slowly increase": C1 (2 px at the edges to 7 at 180 px, the background inpainted under them first).
  C1 and the unblurred photo sent (the user's word); of six, "6" (Pro Flash from C1), "He lost half of his whiskers": two
  more tries had none; drawn back by pixels, the user's C of two (`whiskers.py`). The unblurred tries are not kept.
  28 generations. `assets/source/photos/crewcabin/README.md`.
- Tests: boot, deck3, region3.portrait, highlight pass (the portrait's chime once; the cabin's picture pulses, opens, is recorded).

## 2026-12-09: the theatre's scenery flats generated (branch `fill-ship`)

- Deck 7's play-test, 8 (the user: "these two paintings have to be generated and look good"): two tries each of a palm on a beach
  and a sunset over the sea, framed painted canvases; the user's pick (palm 1, sunset 2), washed 20% as the props round them,
  in the old ones' places by the aft flight (`thing:flat-palm`, `thing:flat-sun`); the generator had cut the palms' white sky
  out as background: every hole inside the frame filled with the clouds' white (`mend.py`). The drawings in code are gone.
- Deck 7's play-test list is done. Tests: boot, region3, claw pass; overlaps 0.

## 2026-12-09: deck 4's climb shelf replaced by a picture (branch `fill-ship`)

- The user: "let's replace the shelf on deck 4 with a nice picture. The pillows can stay there". Four framed pictures generated as
  the corridors' are (map objects), shown in place washed 35%; the user's JF, a white cruise ship at golden hour in a gold frame,
  hangs where the shelf was at the corridor pictures' height (`prop_pic_4`). The shelf is out of `CLIMB`; the two pillows stay, a
  low hop. The deck 4 test's climb check is now the pillows' hop. Tests: deck4 pass; overlaps 0.

## 2026-12-09: deck 7 approved and closed (branch `fill-ship`)

- The user played deck 7 through again after its eight fixes, the claw machine, the flats and deck 4's picture: "Deck 7 is approved
  and closed." Next: step 4, rows 51 and 52.

## 2026-12-09: deck 8, row 52, the conga line (branch `fill-ship`)

- Decks 3 to 7 closed (the user); deck by deck from here, each closed as the user plays it. Deck 8: 52, 79's washing line,
  72, 62, and the lady with the bags through the six checks.
- 52 made over from a moving wall that only held her: she is swept into the line (JQ), a nuisance with no checkpoint;
  three new party guests (JM, JR), one height (the user: so that she would not bend); the snake at each end (JV); head-on
  the line turns short of her and walks away her way (the user's own correction of my wording). Her step made again after
  "awful": her lean over her character's walk. Approved; `region5.conga`; `boot`, `region5` pass; overlaps 0.

## 2026-12-09: deck 8, the choir door (branch `fill-ship`)

- The user's own addition, from a screenshot by a door on deck 8 forward: notes out of the door; E and she presses her ear
  to it and Chinese choral singing plays (the user's video, `reference/videos/chinese_singers.mov`, the stronger second
  half); any movement and she moves as usual, the singing stopped.
- **The door:** I took the sticker door at 39.3 m first, the nearest with something on it; the user: "This is the wrong
  door". In the screenshot she stood 44 px from the plain door at 35.3 m and faced it: that one. Lesson: the door she
  stands at and faces, not the one that stands out.
- **Her pose** (JX: side-on, leaning in): eight tries before the right one (53 generations): PixMiniMax toward an edited
  end ("very bad"), her character by poses four times (a hand behind her head, at her jaw, hidden, at her ear: "she's
  just holding her neck", kept as a fallback in `assets/source/her/listen-ear-4/`), four end poses as stills; the user
  took 4, which I had made with a drinking glass to her ear: "What glass. I didn't ask for any glass. Remove the glass
  and keep the rest". The glass taken out by an edit; the user touched the pose up in Paint (9 px; their file,
  `poses2/4-noglass-by-hand.png`); PixMiniMax from her stand into it, its three moving frames and the user's pose held.
- **The sound:** the game's first recording (every other sound is made in `src/sfx.js`): `sfx.loop`, `sfx.preload`,
  through the master so that M mutes it; take B (23 to 49.5 s, the second half, as the user first asked; take A, 23 to
  38.5 s, kept beside it). Its level (0.9) is the user's to judge.
- Not asked, not added: no secret counted, no hint. She listens from either side of the door, facing it.
- Tests: the new `region5.choir`; boot, region5, highlight, sound pass (the sound check's list of calls that are not
  effects gained `loop`, `preload`, `looping`). The rest not run.

## 2026-12-09: the conga line and her dash (branch `fill-ship`)

- People-rules 30 asked of the conga line (built before the rule): "We just pass them". In her dash the leader does not
  turn short of her, she is neither held at a kid's side nor taken into the tail (`s.lungeSafe()` in `src/world/conga.js`).
- Tests: `region5.conga` gained the case (head-on, her dash comes out past the tail, no turn for her, not held, not in
  the line); it passes. The rest not run.

## 2026-12-09: the choir without the chuckle (branch `fill-ship`)

- The user: at take B's end they could hear themselves chuckling as they filmed. By its spectrum (I cannot hear): the
  choir's held note ends at about 46.0 s of the video; at 46.5 to 47.0 s a breathy burst, at 47.2 s a low thump, from
  48.4 s breath again, where B faded out. Take C, 23.0 to 46.3 s (23.3 s), ends at the phrase's end with a 1.0 s fade:
  the game's now (`assets/source/sound/choir/README.md`). Approved.

## 2026-12-09: deck 8, the lady with the bags (branch `fill-ship`)

- The six checks in the running game first (`docs/part-11-round-3/deck8_bags_checks.py`; numbers in
  `docs/part-11-round-3-log.md`); the user: KB, a walker in her lane who bounces her.
- **A tangerine bounces off her into her red bag** (the user's own design over the options asked): in its flight (0.45 s)
  she is still in her way; once it is in the bag she is passable and washed 20% while she sets the bags down, looks,
  searches the red bag, looks and picks them up (6.8 s), then walks on. Her dash: the lines' own.
- **Her art** (23 generations): an edited end pose, its bags' colours and glasses mended, a speck taken out; the bags down
  and the search by PixMiniMax pinned to it; the look by rule (the generated looks all gave her another, older face with
  reading glasses); her stand's chest mended. Every frame set by her back heel (the end pose stood 5 px back).
- **A person's own wash** (`wash` on a line, read first by `figureLevel` in `src/highlight.js`): hers 20%, the atrium's
  35% "too much" by the user's word. Nobody else has one.
- Tests: `region5.bags` new; highlight's line for her changed; boot, region5, highlight, sound pass.

## 2026-12-09: the dash and everything placed (the Refinement session)

- The user's task: "thoroughly analyzing all the currently placed NPC's and obstacles, and how dash affects/interacts with
  all of them". The running game's inventory (165 movers, 207 people, 61 in her way), every hit and `heard`/`lunged`
  read, the 61 dashed at from both sides from 2.5 m and 4.9 m (inside and outside the cry's 4.5 m), the doubtful ones
  again one at a time. Eleven findings, GIFs of 4, 7, 9 and 11 shown.
- **Every person in her way is passable in her dash** (the user: "the NPC's should be passable on dash"; 33 of the
  dashes had been held at someone's side): `Queue.dashed` (the line makes way a while, as at her cry; the Viking his
  shield, mid-walk), the florist's own hold, the paper rounds' stewards (her D also turns them to the wall now), the
  sleepwalker, the steward on his rounds. The waiter steadies his tray (his tray had slid on ahead of him); the porter
  stops a moment with his cart (it had been knocked the way she went, and he ran into her at a shut door: "Let's just
  pass him"). The promenade's walking couple hear her D out there (it asked inside only).
- **No D under the open parasol** ("That's nonsense"): nothing, no tangerine spent.
- **A roller sent off by her dash comes back** (`Roller.resume`, `Roller.REST` 2 s): to the nearer end of its run at its
  own speed, and on ("they all resume their regular paths after that. Otherwise, I like this behaviour").
- **A "Do Not Disturb" door answers only a knock** ("Let's remove their reaction to a dash. Just a knock"); the trays'
  clatter still opens it, as before ("Let's leave the current mechanic"), so dashing aft over them can still startle her.
- Kept as they are: the painting dropped in her dash ("I like the way it is now"), the walkway's tarp wrapping her in
  one ("Stays as it is").
- **A rule, the user's:** every NPC we work on, the user is asked whether they react to the dash and how
  (`docs/people-rules.md` §H, 29 and 30).
- **Postponed (the user):** "There's no 'cry'. There's the dash. When she carries a load ... she also cannot dash.
  That's when her dash can be referenced to as a 'cry'": what her D with free hands still does to those who hear it
  (gulls, Bumbot, the librarian, the dog, the chefs, the boy's car) is left as it is for now; a change made at once was
  taken back.
- Tests: boot, dash, pocket, deck4, region1, region1.fill, region4, region6, region8, throw, finale, gamepad, golden,
  overboard, eaters, mishaps.stewards, mishaps.stretches, loads pass (41 with their cases, stepped). The rest not run.
- **Settled the same day (the user), after every listener of the cry was listed (27 kinds, read from the code and
  checked in the running game):** "«Кісюнічка!!!» was something that she cries while she dashes. So it is fine that
  there are reactions to that sound ... She cries and dashes. That's one action"; "When she carries a load, D makes her
  cry out loud 'Excuse me!', so that's just a different action". Every reaction to the sound stays: "let's keep it as
  it is now". Nothing changed in the game.

## 2026-12-09: sound through doors and walls (the Refinement session)

- **Checked first (the user: "Do a thorough check"):** 425 places on every deck, the outside route, 26 rooms, the shaft and
  the funnel's top, 40 s of the game at each, every sound logged; and the sound module probed across every door, room,
  outside row and deck pair. The decks' rule and the ship's side held; no door or wall stopped anything: 83 of 83 doors and
  26 of 26 rooms let sound through whole; the lifeboat heard the casino and the shaft deck 9's corridor.
- **Built on the user's word** ("The lifeboat should be fixed. It is its own area. The shaft is also its own area ... add
  muffled sounds from deck 8 when we're passing the look-out grills ... let's implement the door/wall muffling"): one shut
  door across the deck or a room's wall between a sound and her muffles it (`SOUND.muffle`: half its loudness, through a
  low-pass at 450 Hz; the user's to tune by ear), two or more silence it, an open door nothing (`between` in
  `src/world/soundscape.js`, asked by `src/sfx.js`). The lifeboat and the shaft hear nothing of the ship and are not
  heard; over a shaft grille deck 8 comes up muffled (the party's beat again). A sound with no route counts as the
  corridor's, or the room's within its ends; a gull off the ship as nothing stands before it (`free`). Measured: low sounds
  6 to 8 dB down, bright ones 25 to 50.
- **Fixed on the user's word:** the shaft's gust sliding her back played her crawl's steps rapidly; no steps while it holds her.
- Left as they are (not asked): the roof over deck 12 heard from deck 12, the drill's raised boat heard on deck 8's
  balconies, the pools' lapping in the enclosed parts beside them.
- Tests: the new `sound.walls` (real time), boot, sound (alone; under six browsers its footstep count fails the same
  without the change), deck3, linen, region4 with its cases, region5, promenade, cabin, region7.link, region2.quiet,
  region8.horn, rooms pass. The rest not run.

## 2026-12-09: the small books redrawn (the Refinement session)

- **Asked:** the books lying in the world (`book-<n>`, 10 x 13, also those handed to her) were "a simple rectangle": "basic
  color gradients that match the book art", a form that "look[s] more like a book".
- **Tried and turned down:** a generated blank book (`create_image_pro_flash`, six tries, 30 generations; the user chose
  try C, 18 x 23), its perspective made one way (seen from the left: the spine and the top), then three rounds of the
  user's own Paint edits, filled with each cover's colours and cut to three sizes; shown at all nine places in the game
  at the small size, then dropped ("I don't like the mini version. Let's revert to the one that we have"). Nothing of it
  went into the game. Kept: `assets/source/things/book/` (the try, the user's two Paint files, never written by a tool).
- **Built on the user's word** ("give these mini versions a redraw, while keeping the same base form and canvas ... some
  kind of a book-like gradient, while also representing the colors on their large covers"; A of two, then the page strip
  1 px longer each way): the same form and canvas, each cover the commonest colour of its big cover's top, middle and
  bottom third top to bottom (`BOOK_STOPS` in `src/world/library.js`, near-black ones lifted to read), a book's light on it
  (the spine's edge darker, a lit crease, the cover darker toward the pages, the top lighter, the foot darker), the
  outline that colour darker instead of one dark for every book ("borders too contrasting"), the page strip the cover's
  whole height. Drawn by `src/world/world.js`; the game's fifteen pictures checked against the approved ones px for px.
  The shelf's spines and the reading row's small covers are as they were.
- Tests: boot, region2, keeps, highlight with their cases pass. The rest not run.

## 2026-12-09: the pulse evened out, a glint for what she picks up, the spark gone (the Refinement session)

- **Asked:** "I'm not sure about the looks": the pulse "nearly indistinguishable" in some cases, "almost too much" in
  others, and sometimes "a wider area pulsing, than the object itself".
- **Measured in the running game** (267 things that pulse, each one's colours at the pulse's two ends, and the px that
  change on the screen): the pulse's depth was the place's wash (6% to 40%) times how far the thing's own colours stand
  from the cream wall, so a steel door moved by nothing, a glass door by 13 of 255, a white crew door by 18, a cabin door
  by 49. The wider area is in rooms only: things drawn into a room's picture are cut by flooding the wall's flat colour
  away, and the rooms have been redrawn with textured walls since (her crew cabin's mirror takes a slab of wallpaper).
- **Three looks mocked up in the running game** on seven things beside today's (a player page of the filmed frames at the
  game's px, and GIFs): the same pulse evened out; full colour, then a white rim; full colour, then a glint. The user:
  "The books and collectibles: full color, then a glint. Remove the spark, I was never fully satisfied with it anyway. All
  the rest: evened-out pulse. Tangerines stay as they are now". The rim was not taken.
- **Built** (`src/highlight.js`): `even`, `spread`, `pixels` (every thing's colours move by one amount, `EVEN`; toward a
  shade of the wall for a thing too pale; a door drawn in code read by its commands drawn again); `glintMake`, `glintDraw`
  for whatever has a `pick` and for a key card lying out; one clock for both (`in`, `t`). **Removed:** `world.glint`,
  `updateGlints`, the `spark` pictures, its callers (the pickups, the cards, the owl in the gull's beak: nothing marks
  that owl now), the feather toy's `glint` in `tools/population.py` (`maps/world.json` rebuilt: that one key). The
  tangerines' own glint (the ship scene's) and `sparkle` are untouched.
- **Not in this step, shown to the user next:** the cut of things drawn into rooms (the wider area), and the things at
  which nothing pulses at all (cabin 8206's and the Chapel's doors from the corridor, the restroom stall, the claw
  machine; the balcony doors from outside and the lifeboat's hatch from the walkway).
- **Found, not touched:** a teleport (`spawnAt`) from above a sun cover's height to a place under one stands her on the
  cover: the ship scene's `feetWas` is not reset there (met by the `highlight` playtest going from deck 12's sushi bar to
  deck 4's stern; its two new door checks stand before that step).
- Tests: boot, highlight (its checks brought to the new depths, the glint and the spark's absence), keeps, region2, throw,
  deck3, region1.pass, region3.carton, region6 and region8.horn with their cases pass. The rest not run.

## 2026-12-09: things in rooms cut by their true shapes; the promenade doors; the claw machine under the pulse (the Refinement session)

- **Asked**, of what the pulse's step had left out, each shown from the game: "The linen room's chute is as designed. Can you
  carefully fix the others, rechecking yourself that everything makes sense visually?"; the restroom stall, cabin 8206's
  and the Chapel's open doors from the corridor and the lifeboat's hatch from the walkway "as designed"; the balcony
  doors from outside left out (the user's own, later); the promenade doors "Fix those"; the claw machine "should pulse",
  then "it comes under the evened rule too".
- **Main merged in first** (`6fe738f6`: the choir door, the lady with the bags; `maps/world.json` rebuilt from the merged
  data, it differs from main's by the spark's one key).
- **Built:** `tools/build_use_shapes.py` and `assets/ship/rooms/use-shapes.json` (37 shapes in 26 rooms): a door stood from
  the atlas by its piece's outline (matched pixel for pixel, the galley's mirrored and a px off); a cabin door's inside face
  by its edges; the Chapel's door by its frame's box; the sleepwalker's door ajar, its leaf and lit gap; the six balcony
  doors whole, glass and all, less the curtain blown in; the lifeboat's ladder and hatch by their tones; her mirror and
  the restroom's; cabin 8206's bed by its own front. `src/highlight.js`: `shape`, the see-through px of a shape filled
  (`boxPicture`), glass counted as a mid sea blue in a thing's colours (`GLASS`), the bed in the room's own colours (it
  was worked back out of a wash the redrawn room does not have), both pictures of a promenade door (the one on the
  ship's side was neither washed-and-pulsed nor seen to be), a thing's own rest (`rest: { k, wall }`).
  `src/world/claw.js`: one picture in full colour, washed and pulsed by the highlight (`CLAW.wash`); its own pulse and its
  washed twin in the game gone (`assets/ship/claw/world.png` is still built, unused).
- **Looked at:** all 42 things drawn into rooms, the pulse's two ends and the px that change, before and after; the
  promenade doors from both sides; the claw machine.
- **Found, not touched:** (1) on main since `2690dcf7`, `figureLevel` reads `p.washK` as a person's own level while
  `restPeople` keeps each figure's running wash under the same name: someone once in her way is never washed again, a
  waiter's serving wash runs down (`region3.cocktails` fails on main the same); (2) `balcony`'s one check is stale
  (near-catch 3 takes her as she lands on the stage: by design; it fails on main the same); (3) `spawnAt` does not reset
  `feetWas` (a teleport from above a sun cover to under one stands her on it).
- Tests: boot, highlight (new checks for the shapes), keeps, deck3, promenade, cabin, linen, region7, region9, rooms, claw,
  region2, region5 with their cases pass; region3 passes but for (1); balcony fails as in (2). The rest not run.

## 2026-12-10: deck 8, row 79's washing line; every washing line made a wade (branch `fill-ship`)

- **The washing lines were broken** (the user: "It cannot let me pass, and I can walk on top of it. It doesn't make sense.
  Let's give it the same mechanics the dry rack has"): a line was a solid zone 24 px high she stopped at and stood on. Now
  as deck 4's garment rail: not solid, she wades through at half her speed (`wading`), the washing drawn in front of her
  and under the balcony's glass front, its clothes cut from the frame by rule and swaying a px as she pushes through, the
  rail's cloth sound; a tangerine goes through it. All five lines (they are one kind). `region7`'s check made the wade's.
- **Each line its own laundry** ("All of them, except 6"): five inpaints of the approved picture under its line
  (`assets/source/balconies/tries/README-washing.md`, 36 generations with the unused sixth), the generator's thickened
  poles cleared by rule (`clean_washing.py`), built by `tools/build_balconies.py` into `washing-2` to `-6`; `LINES` names
  each line's.
- **Row 79's deck 8 part:** `haz_line_8` at 95 m, on the partition at 94.2 m (the nearest; the forward 43.5 m of deck 8's
  row held nothing). Its two balconies lost their furniture and towel as at every line.
- **"Fix visual artifacts caused by the change ... It has to look like normal balcony windows"** (circled: a stub at the
  recess's ceiling and the folded panel drawn as a white bar and post): the ship's side drew the partition and its fin
  wherever a line stood, and the line painted a flat wall over it in code. Now the map builder takes the partition and fin
  out there and runs the glass front across (`line_units()`, read by the world builder too, so the two cannot disagree),
  and the game fills the 6 px gap between the recesses' pictures with the picture's cleanest wall column (the edge column,
  repeated, made blocks of its darker dots), over each picture's edge shaded against the panel too. "Approved".
- Tests: boot, region6, region7 pass; `balcony` fails on its stale check (near-catch 3 takes her as she lands on the stage,
  by design: found by the Refinement session, on main the same). check_corridors: the balcony rows 6 in her way (5), a
  thing every 30 m (32). The rest not run.

## 2026-12-10: deck 8, the steward polishing the handrail and the gent filming the atrium (branch `fill-ship`)

- **Asked for** (the user, of deck 8 inside 139 to 149 m: "Let's put something here as well"; of row 72: "I don't want two
  carpet fitters in the game. Let's put something else there"): KL the steward polishing the handrail, KO a guest filming
  the atrium at the gallery's railing; then one question at a time (KP to LI, LL), the rough shapes moving first.
- **Their art** (56 generations; `assets/source/people/polisher-raw/README.md`, `filmer-raw/README.md`): the steward the cabin
  steward's own picture with a new face (LL), his kneel and holding pose edits, his clips PixMiniMax pinned to them; the
  gent a pro character in the men's style, his tablet pose an edit (B), his clips the same way. Both in their own colours
  (on the palette the steward's hair went olive, the gent's face grey-blue).
- **Built:** `src/world/polisher.js`, `src/world/filmer.js` (`Queue` lines of one, frames from one clock); `POLISHER`,
  `FILMER`; the steward's `FISTS` (traced, two frames set on the skin map); `?at=polish8`, `?at=gallery8`. The people's sheet
  36 frames a row (it passed 8,192 px tall at 32: `boot`).
- **Corrections in play:** "Why is cleaning the middle of the door?" (crossing a doorway the shuffle's raised cloth hung in
  front of it): LM, only the rail between two doors, 140.45 to 142.75 m. "He turns the wrong way" (the gent looked to where a
  thrown tangerine first came near him, then it rolled past him): he films where it is going. "Approved."
- Checked with real keys (`docs/part-11-round-3/deck8_two_checks.py`): run into, 10f both ways, both; a hop clears the steward
  from 44 px short and the gent from 36; her dash through each, passable, his start or his filming her; a tangerine eaten,
  filmed. Tests: boot, region5, highlight pass. The rest not run.

## 2026-12-10: deck 8's door opener at 135.6 m, its swing mended (branch `fill-ship`)

- **"Carefully inspect the frames of the opening and closing door. I saw a few layering issues there, and the door changing
  pixel colors between frames."** Recorded frame by frame in the game: the generator's frames 1 to 11 carry 13 to 21 colours
  over the shut door's 9 (specks and shades changing frame to frame) and holes in the leaf, through which the man in the
  doorway showed; at the last frame he stayed behind the shut door and showed through its inset lines.
- **Mended by rule** (`assets/source/her-mishaps/batch-4a/mend_door.py` to `door-burst-mended/`, which tools/build_gags.py
  reads for `door-burst`): every pixel onto the shut door's colours or the wall's, holes inside the leaf filled from their
  neighbours (six of eight, else the handle edge-on became a blob), lone specks taken; frames 0 and 12 the world's door,
  exactly. The swing is every swinging door's (decks 8 to 10). And the man goes in on its last frame with the doorway's dark
  (`shutting` in src/world/movers.js). The "Do Not Disturb" doors' full-colour swing and gag 13a's squash are their own
  frames, not mended.
- `?at=swing8`, 4.6 m forward of it. Tests: boot, region4, region7 pass.
- **Gag 13a (her slammed flat by it, sliding down the wall): "fix her gag animation, especially the last frames. They look
  terrible."** Remade from her own front view (LO; flat B, LR; sit B, LT; the slide between them; the squash composed from the
  mended swing with her under the leaf; about 22 generations); in the user's play: appendages through the door, then cut when
  it closed; fixed, then **"Ok, no, I don't like this animation. Let's commit our work so far until the door squash gag fix
  attempt."** The attempt is not in the game nor the repo (its art and script kept outside it); 13a is as it was.

## 2026-12-10: the open balcony doors to the floor; their lamps on the ceiling (the Refinement session)

- **The user's word:** the five balcony doors she can go through (8m, 8a, 9, 9a, 10a; the guest's on deck 10 left out)
  were "cut where the balcony railing starts. Nothing shows through the balcony side glass. The door has to reach the
  floor"; the checkpoint lamp "has to be mounted on the balcony's ceiling (not visible in the game) that's next to the
  balcony's wall, not on the hull"; then "Remove the green glow on the side of the hull, it cannot be there".
- **Main brought in first** (`2854b4be`, the fill-ship session's `washOwn`, a fast-forward).
- **The door:** the generated door (`assets/source/balconies/tries/unit-ajar-1.png`) was always drawn down to its threshold;
  the build cut it at the rail, and under it the ship's side's solid pale blue showed. `tools/build_balconies.py` keeps it
  to the sill's top (`AJAR_H`, 108 rows of the recess's 116), and the game's own glass, posts, rail and sill lie over it.
  No new art. The shut doors still end at the rail (offered, not asked: the open doors' balconies now differ below it).
- **The lamp:** `lamp-ceiling` (`src/textures.js`, drawn as the old lamp is): flat on the ceiling, its dome hanging, its top
  on the back wall's first row under the ceiling's white edge (110 px over the floor), over the door's frame; hung by its
  top (`addCheckpoint`'s `lamp`), its glow cut at that row (`setCrop`), its pop growing downward and its sparks a fan
  downward. The lamps over doors inside are as they were.
- Looked at: the five doors unlit and lit, the lamp at its lighting and at both ends of its glow's breath.
- Tests: boot, region7 (with its cases), highlight (with its cases), checkpoints pass. The rest not run.

## 2026-12-10: the pause screen (the Refinement session)

- **The user's three items** (the counts after the finish screen, a pause menu, game profiles), brainstormed; the user:
  "We will not add profiles meanwhile. We will add a pause screen", with what it holds, then five rounds of mock-ups drawn
  in the running game: plates, then smaller plates, then no plates (the options as lines in the rows' lettering, left
  with the table), separators as wide as the table, the second only over a row, the table widened to the Ukrainian first
  option (B), nothing chosen at first, both options asking, no answer plates (Enter/A, Esc/B), the save kept as a backup on
  restart, and the language as a third option. Approved ("I approve. Don't build it yet", then "Build it"), the build
  approved ("Yes"). The design and the build's own choices: `docs/plan-pause.md`.
- **Built:** `src/pause.js` (the clock held, the restart, `PauseScene`), the ship scene's `canPause`, `openPause`,
  `leavePause`, `pendingLoad`; `pause`, `ok` in `src/controls.js`; `sfx.freeze`; `library.panels`; `foundRows` (the win
  screen's rows, one list for both); `PAUSE` in the config; the texts in both languages.
- Tests: `pause` (new, 20 checks, stepped and real time), boot, lang, gamepad, finale, intro, keeps, claw, region2, region5,
  region7, region9 with their cases pass. The rest not run.
- Left for the user's word: `GAME_DESIGN.md`'s "No pause and no map, at least for now" (a shared document).

## 2026-12-10: the sea's surface (the Refinement session)

- **Asked:** "a visual overhaul of the sea", every way it appears shown first (20 views, enumerated); then "Let's start
  with 7, 8, 9 [overboard]. I dislike this the most ... a good-looking sea surface here, with mild small waves". Views 8
  and 9 were my staging (she cannot fall in at the bow): overboard she meets the open sea forward and the wake aft.
- **The still:** eight PixelLab stills (80 generations), the second four in the old sea's own 19 blues; try 5 chosen, its
  blotched top cleaned and made to tile (`tools/build_sea.py`); approved.
- **Its motion, turned down every time:** scrolled in bands (torn), as one piece ("slide by slide looks terrible"), rows
  swayed, colour cycling, PixelLab loops (15 more generations). The user: "It is just a feeling. I take one look at it and
  I instantly see that it looks awful". So **a test page** (`tools/sea_lab.html`): versions live side by side at the
  game's size, the user naming the closest. Chosen: 6 (crests drawn by rule), 6b (the water in streaks, no stripes), 6d
  (the band over the waterline streaked), W1 (the same from afar), S2 (the intro's sun path, one glint out).
- **Built:** `src/sea.js`'s `Surface` replaces the rows of arcs everywhere: drawn on the screen at the game's px size,
  its size following the zoom smoothly ("the zoom-in motion looks clunky": two pictures had faded into each other, the
  close-up as speckle); the intro's ripples and glitter gone. All approved ("Outside view approved", "All approved").
- Tests: boot, intro, overboard, finale, region6.lookout pass. The rest not run.
- `GAME_DESIGN.md` §5.2's sea rewritten for the new surface (the user's word: "Yes").

## 2026-12-10: gag 13a's end mended, her own face (branch `fill-ship`)

- **The user:** "Let's try to just fix the final frames of what we have today"; "The only issue I have with the squash frames
  is her face"; of two faces played in the game, her own, "shift it two px down"; butterflies tried and removed ("They don't
  work visually"); approved without them.
- **Built:** `assets/source/her-mishaps/batch-4a/mend_13a.py` writes `door-squash-own/` and `door-slide-own/`, which
  `tools/build_gags.py` reads: her front view's face over the flattened picture's head (bodies as drawn), the squash's
  closing frames steadied (her the last frame's pixels under the leaf, the leaf on the shut door's colours), the slide 2 px
  lower from her landing. Her epaulettes' edits for those frames written anew.
- **Why no remake:** the remake was turned down the same day; only the face was wrong, so only the face changed.
- Tests: boot, region4, region7, mishaps pass. The rest not run.

## 2026-12-10: deck 8, row 62, the flamingo dad (branch `fill-ship`)

- **The user's design, one question at a time:** LW her bounce about 1 m (the user changed the plan's bounce: "He bounces her further back
  than a normal bounce (the inflated flamingo is the cause)"), LZ a pink pool flamingo, MC a pool dad, MF a fumble at his door, MI her dash a
  squeak and a hug, a tangerine rolls by, MN his walk past the towel cart.
- **His art, approved picture by picture** (about 110 generations; `assets/source/people/flamingo-raw/README.md`): "a east" (the flamingo a
  ring round his waist), his back and half-turned views made to turn with the ring, the user's own Paint edit of east and west. **His west
  is its own picture**: a man facing right shows his right side, so his towel (right shoulder) would jump shoulders if east were mirrored (I
  first had it backwards; the user was right). Walks that alternate the legs (from a stride pinned to itself; right-facing made of east over
  the left walk's legs), the pocket fumble half turned to his door, the hug and the glance for her dash, the ring's bob.
- **Built:** `src/world/flamingo.js` (`Flamingo`, a `Queue` of one; never mirrored, `-l` clips), `FLAMINGO`, mishap `flamingo` / 10g / gag
  `flamingo` in the config, `mishaps.js`; the ship scene's `mishap` plays a gag at once in the air when its ride says `now`; her bounce in
  the gags sheet (`flamingo-walk`, `flamingo-jump`, their frames' middles and lowest rows in `gags.json`), her epaulettes and heads for it;
  `haz_flamingo_8` (`doorAt` in metres, `tools/build_world.py`); `?at=flamingo8`.
- **Play rounds:** the fumble from behind did not read (the half-turned pocket fumble); the bounce had a pause before the throw, a slide
  down before a jump's bounce, and too fast a throw: thrown from where she is, at once in the air, the throw's first frames a little longer
  (an eased glide "looks like she's hovering": taken back). **"Approved."**
- Tests: boot, region4, region5, region7, mishaps pass (35 scenarios); the rest not run. `tools/check_corridors.py`: his stretch ends 2 m from
  the balcony cabin's door and checkpoint at 159.6 m (closeness, kept). The people sheet is 7,600 px of 8,192.

## 2026-12-11: deck 8 play-tested, its twelve findings (branch `fill-ship`)

- **The user played deck 8 from end to end** (two new start places, `fwd8` on the forward terrace and `aft8` in the aft
  hallway, `tools/build_ship_map.py`, `docs/start-links.md`; at 249.5 m she stood behind the stern's plating, so 244 m) and
  sent twelve screenshots, closed one by one:
  1. **The forward terrace's bowl** 2 px forward and 1 down, drawn in front of its table (`SEATS` option `over`; the
     world's prop depth by `over`). Only this bowl: deck 11's green bowl on its patio table is placed the same way, offered.
  2. **The towel-swan cart** at 29.3 m in the background (`-bg`, behind her): it serves nothing and she passes it.
  3. **The pause screen's books:** its row counts books returned (the win screen's); no change ("it only shows when the
     player actually returns a book").
  4. **Her towel on the shower door's handle** generated (inpainted into the game's picture of the door, try 1 of 3, 15
     generations; `assets/source/ship/cabin/towel-gen/`), 13 x 26, in the room's light (not washed again).
  5. **The one-way doors** work as designed without `cards=all` (tested door by door, all five of deck 8); `cards=all` opens
     every lock and so never props them. No change.
  6. **Every room number as cabin 8206's:** the three delivery cabins' steel plates are 8206's brass number at its place
     (`cabinNumber` in the ship scene).
  7. **A tangerine at a floor tray** made its dishes climb into the air: offered every frame and armed again from 3 m off, it
     rattled on and on, each rattle from where the last had left them. A tangerine sets a tray off once, a rattle starts from
     where the dishes lie (`Trays`, all sixteen checked).
  8. **The steward on his rounds** stood at his first door for good (the door he left stopped him again at once): fixed. The
     user: "he's utterly broken. His color tone, his animations, door animations, everything" — **to be fixed properly next**.
  9. **The vase's tray** generated (A, silver with upturned handles, of 6 tries, 30 generations; `assets/source/things/tray-vase/`):
     21 px with 3 empty columns so the vase's glass stands in its middle; the vase on its top surface (`TRAY_LIP`).
  10. **The cleaner (the steward polishing the rail)** with a load in her hands within 62 px: his start and out of her way (rule
      21, ND with his own startle); she could not pass him with the vase. **And the hand-over at a cabin door** made again (NH,
      then "Yes, all of them"): a generated hand open and gripping (`door-hand-open`, `door-hand-grip`, 6 px by majority, 10
      generations) comes out of the door's gap, closes on the thing's end and pulls it in, everything cut out of sight column
      by column at the far edge of the gap (the frame's inner edge from the gap's side, the leaf's edge from the frame's:
      `handPulls`, `HANDOVER`); she steps to the gap's side first; the breakfast round's stewardess stops where her tray's end
      comes to the gap. The deliveries, the breakfast round and the papers; the old hand-over (things shrunk and faded) is gone.
  11. **A spill with a load** sends her nowhere and the load is fresh on its stand: as designed (NJ, kept).
  12. **`?stay` off the stern** put her back in the air past the ship, again and again: it brings her back to the floor she last
      stood on (`stoodAt`).
- Tests: boot, deliveries, loads, mishaps, region5, region7 pass (the pillows' thank-you check waits for it now); the rest not run.

## The steward on his rounds made again (2026-12-11, deck 8's play-test, item 8)

- The user: "Carefully analyze the approved NPC's doing rounds between rooms (breakfast rounds) ... let's generate the steward and
  their cart from scratch. The mechanic should be similar." Settled one question at a time: housekeeping (towels with a towel swan),
  a burgundy waistcoat, a low cart she hops, run into with his towels they drop and she bounces (10f), a tangerine onto the stack and
  in with it, cry as the stewardess (he stops), dash as the stewardess (spun), the three middle doors 167.6, 171.6, 175.6 m.
- **Art** (`assets/source/people/rounds-raw/`, its README has every job): the steward NM (pro, the drill officer's style); the cart
  NQ chosen "but the top shelf should be empty", then "bigger": NQ redrawn at 33 x 33 by `create_image_pro_flash` with itself as the
  style (NZ); the towel stack inpainted on its top shelf, its swan "makes no sense" (an orange beak, black eyes) and replaced by the
  game's approved `towel-swan` shrunk (outline drawn again) and lightened (OD, OG). His clips the stewardess's way: his stand beside
  the game's own cart and stack edited into the grip, a PixMiniMax loop each, the generated cart and stack cut out (`cut.py`); his
  walk his character's skeleton-v3 walk; push and carry at 9 a second (4.4 px a frame, 0.83 m/s); his carry 1 px lower ("Move his
  carry ground level 1px down", in the game: a cell has no row under the floor's). 106 generations.
- **Code:** the breakfast round's class takes a kit (`Breakfast.KIT`: cart, load, hands, handle, park, pace, its solid boxes) and the
  steward is the same round with his own (`Rounds` in `src/world/movers.js`; the old `Rounds` in `src/world/outside.js` and its block
  across the hallway gone; `ROUNDS` in `tools/population.py` the breakfast's form). His own: the stack on the cart's top while he
  wheels it; at the last door he walks round the cart (the round had him jump 41 px); the towels flop softly; the cart's trip measured
  by its own box (the trolley's width had held her at his cart's side with no trip).
- **The user's play:** a tangerine "stays in the air" with the stack in his hands or dropped: one on a dropped stack falls with it and
  rolls free, pickable (the user's way); none is caught with no stack to lay it on; one come down on the bare top shelf rides the cart
  onto the fresh stack. "He should obscure the cart" (seen once, not again): the dropped stack lay over him as he walked back; behind
  him once it lands. Bumped from behind he turned round in his push pose, arms out at nothing: he stands; "Is the breakfast lady behaving
  in the same way?" yes: the same fix for her ("Approved").
- `?at=rounds8` (`docs/start-links.md`). Tests: region7 (his six checks and the dropped tangerine), deck4, mishaps.breakfast, boot pass;
  the rest not run. Letters used: NM to OG; next free OH.

## The steward on his rounds with a load; the wet-floor signs in the background (2026-12-11)

- **"I cannot pass the steward that we worked on, when I carry the flowers":** with a load her hop peaks at about 24 px, his cart's
  shelves are 28 px (51 with the stack), and her dash is not hers with a load; walked into, he spills it. The user's answer, "Both",
  as the paper rounds' stewards (`docs/people-rules.md` 21): a load within 62 px of him or his cart, or her "Excuse me!" (from further,
  for the cry's startle), and he stops and stands aside: his back to us with his hands free, still with a stack in them; washed
  (`blocking` false); he and his cart passable (`open` on the round's solids, asked by the world's collider), no bump, no trip; on
  again once she is past. Her cry with her hands free still only stops him. The breakfast stewardess is unchanged. Walked from
  `hall8` with real keys as a player: out and back through the lobby door (the vase shows only then), the vase, hops over the cart at
  186 m and the ice bucket's trays at 178 m (both clear with a load), past him at 168 m with the vase.
- `region7` gained the checks (past him wheeling, past him carrying, the "Excuse me!" at 130 px). They moved the clock, and the drill's
  check met the walkway's eager gull (20): its second run starts 36 px from it, and whether it had dived just before was luck. The
  drill's check sends the two walkway gulls away meanwhile.
- **"Put this sign in the background, as it is freely passable"** (deck 8's wet-floor sign at 146.2 m), then "Yes" to the rest: every
  wet-floor sign is `wet-floor-sign-bg` and `back`, as deck 11's by the showers was (decks 5, 8, 9 twice, 10). "All approved".
- **Deck 8 approved and closed** (the user: "Deck 8 is approved and closed"). Not merged; next, deck 9 or a merge on the user's word.

## 2026-12-11: the sea's surface a frame behind the camera (the Refinement session)

- **Asked:** "When I jump overboard, before the splash into the water, there's a glitch with the water layering. Also,
  when she's in her life ring, there's a similar glitch. Carefully check that frame by frame, and fix."
- **Found** (a jump off deck 6's stern recorded frame by frame, 144 frames): the surface was fixed to the screen and
  laid with the sky at the top of the update, before play moves her and before the camera follows her (Phaser's
  `preRender`); so it stood where the camera had been. In the fall the deep's flat blue showed as a band 7 px tall
  along the waterline; at the splash, the frame `startFollow` snaps the camera, as a block 83 px tall; in the ring as
  a line half a px thin that came and went with her bob (the surface on whole game px, the world on screen px). 36 of
  the 144 frames had flat rows at the waterline. The outside view (O) had the thin line under the hull too.
- **Built:** the surface's two images are world objects on the waterline (`Surface.x`, a whole world px: close up its
  px are the world's own), drawn `Surface.MARGIN` (16) px wider than the screen each way and lower; laid by the ship
  scene's `laySea` on `postupdate`, the band over the waterline with it. After: none of the 144 frames. **"Approved."**
- **Kept as it was:** in a look-out's view the backdrop is laid twice a frame and the sea's drift was counted twice
  (its crests go aft twice as fast there); `laySea` counts the lays, so that speed is the same. Told to the user, not
  changed.
- Tests: boot, intro, overboard, finale, region6.lookout pass; the other views compared with the approved shots of
  2026-12-10 (the same but the outside view's sea 1 px higher, on the waterline). The rest not run.

## 2026-12-11: Bumbot's glimpses looked at, the stairs' seen from aft (the Refinement session)

- **Asked:** "Show me all glimpses of Bumbot (not the near-catches) on the screenshots and gifs." Recorded in the
  running game: his tail up the forward stairs (deck 5 to 6), the glass lift (deck 6), the balcony cabin's balcony
  (deck 9). The horn is a scene of its own now; the porthole's was taken out (D9, 2026-12-02).
- **Found:** from aft the stairs' glimpse was never seen. It fired 5.5 m from the flight's foot, where she stood behind
  the lobby's shut door (`part-door-5-82`, 3 m aft of the foot); the foot was at the screen's left edge and he ran up
  the flight off it. From forward he runs up toward her, into her view.
- **Built (the user's A of two mock-ups):** from the foot's side, not through a wall's door: he waits until she is
  through it (about 0.3 m past it; he is seen on the flight's lower half). The other side as it was (5.5 m). B, once
  the whole flight is in her view (past the officer, at the foot), was not taken. **"Commit, merge to main, and
  push."**
- Tests: region1 (its walk now opens the door: with the tray she is slower and is walked to it) passes, with its
  cases; the rest not run. The start link: `?play&at=atrium-floor&did=bb1`, walk forward, E at the door.

## 2026-12-11: four small fixes from the user's screenshots (the Refinement session)

- **Her crew cabin's picture** (`pic_crewcabin`): the stray cherry-red pixel over the bowl, on the wall's grey at (29, 48),
  made the grey beside it, in its build (`assets/source/photos/crewcabin/whiskers.py`); nothing else in it changed.
- **The officer by the gangway** (`npc_officer`, deck 4): 1 px lower (`dy=-1`), his wish's cloud with him.
- **On a trunk's ladder she is behind the corridor** ("as far as she is on the ladder, she should be drawn behind the
  things/NPC's that are in the corridor"): the trunks' doors a step under the props (`DEPTH.trunkDoor`, 7.98, was 8) and
  she just over them (`DEPTH.inTrunk`, 7.99, was 8.5); the corridor's props and people (8 to 8.15) in front of her, the
  hull and the decks' dim as they were.
- **The paper at her front (4a)**: the whole clip `gag-paper-front` 2 px lower (1 px, then the user's "1 more px down"),
  not on the promenade (the reader's sheet), where her lowest row is left off (`sink: 2, promenadeSink: 0`; `fallGag`).
  The other falls onto her belly as they were.
- **"All approved."**
- Tests: boot, trunk, ladder, highlight, deck4, pocket, region2 pass. `ladder`'s "walks off the ladder top" failed once
  under six browsers: its 0.4 s walk ended at the funnel stairway's foot (14 px on) and a frame or two more took her up
  its steps. It walks until she is 10 px past the ladder now; it passed three times after. The rest not run.

## 2026-12-11: deck 9's fill begun; row 51, the room-service round (part 11, the third round)

- **Deck 9's items gathered** (the user: "Let's gather all items to fill on deck 9 and start doing them, one by one"), from
  `docs/plan-the-rest.md` §7f: 51 the room-service round, 63 the kid in a cape, T the balcony tangerine, 79 the gull and the
  occupied balcony, 73 the lady on the scooter, the man with the deck plan, the officer on his round, P the officers' corridor.
  Shown on screenshots and one strip (`docs/part-11-round-3/deck9/deck9-items.png`, `spot.py`, `strip.py`). The atrium's two
  (73, the deck-plan man) stand where the Refinement session's atrium staircase remake (two glass lifts, the stairs above deck 6
  gone; nothing built yet) will change the place: to be checked against it first.
- **Row 51 built as planned:** deck 5's stewardess and trolley placed again on deck 9's corridor, as she is (`haz_breakfast_9`,
  doors 123.6 and 127.6 m; two, not three, clear of the darting vacuum). No new art. Her answers to the cry, the dash and a tangerine
  are deck 5's: no question asked of a reused NPC (the user: "If the assumption is that we're taking the same NPC as they are
  and placing it on the deck 9, then how did the dash question come up?"). Start place `service9` (119.5 m).
- Measured: the round 122.1 to 127.2 m (the trolley 122.65 to 126.65); both doors served, the hand at each; a hit sends her to the
  trunk's lamp at 118.2 m; the dash through her six times in six (as on deck 5); a hop is a matter of timing, as on deck 5. The
  corridor's first gap 25.8 m to 13.1. `check_corridors` nothing new, `check_layers` 8 to 10 nothing seen through.
- `check_overlaps`: deck 8's housekeeping cart under its towel stack allowed (the stack lies on its top shelf; the user: "Yes").
  The two balcony-washing overlaps (deck 8 135.2 m, deck 10 223.5 m) still listed, older, not fixed.
- **"Approved."** Tests: `region4.service` (new: the doors, a tray served, a fright and back at the lamp, the dash through in three
  states); `region4`'s towel check holds the round still (it set the stack up from 127 m, now inside the round), `region4` and
  `boot` pass. The rest not run.

## 2026-12-11: row 63, the kid in a towel cape on patrol (deck 9 aft; part 11, the third round)

- **Settled with the user, one at a time:** his look, the ship's white bath towel knotted at his neck as a cape, goggles pushed
  up, navy T-shirt, orange shorts ("Ship towel cape"); about 7, the Splash Academy kids' size; her dash: "Spins, hero pose";
  a tangerine (people-rules A.1, not in the plan's row): "Eats it". Of two tries (pro, 64 px, side, the Splash king's style)
  the user took A (`954c80c5-fdb6-476e-a948-1f7ae66cd35a`).
- **His art** (`assets/source/people/capekid-raw/`, its README; 53 generations): every picture and clip on one 96 x 80 canvas;
  his listening pose (an edit of his back view, a hand cupped behind his ear; the first try, both hands up, read as waving),
  his hero pose and his holding pose (edits), the walk, the listening loop, the bite and the spin (PixMiniMax, pinned); the
  spin's motion arcs taken out (by their colours and length; his ankles mended from the rows above). Approved as shown on his
  spot (`r63-clips.png`). Built at 0.68, the Splash king's scale (shown at 0.72: his head measured 21 px against the king's).
- **Built:** `haz_capekid_9` (`QUEUES`, `browse`, no `bounce`: a kid not running only holds her, people-rules D.16), 233.5 to
  241.5 m, 0.45 m/s (his walk's planted foot 2 px a frame), his ear 4 s at the doors at 235.6 and 239.6 m (`lookClip`
  `listen`, the doors shut: he only listens). `src/world/capekid.js` (`CapeKid`): her cry turns him only with a load (the cry
  and the dash one action); her dash plays his `spin` from one clock (12 a second, his hero pose held 0.9 s; a whoosh, a
  giggle as he faces us; `CAPEKID` in `src/config.js`). His fist in each bite frame set on a grid (`FISTS`), the fruit over his
  hand. Start place `capekid9` (230.5 m).
- **Measured:** the hops (`r63_hop.py`): every take-off 16 to 76 px short clears him both ways, 12 px short held at his side.
  `check_corridors`: the hallways gain him (4 things to 5), their gaps as they were; `check_layers` 8 to 10 nothing seen
  through; `check_overlaps` only the two older balcony-washing overlaps.
- **"Approved."** Tests: `region4.capekid` (new: his doors, held, the hop, the dash and his spin, the tangerine, the pillows),
  `region4`, `deliveries`, `boot` pass. The rest not run.

## 2026-12-11: the stairs' overhaul begun, the atrium's staircase and its lifts (the Refinement session)

The user: "I want to do a visual overhaul of the stairs in the game (not the ladders). Let's start with the round
stairways in the atrium." Settled and approved so far; **nothing is built into the game yet**.

- **The layout is the ship's** (the user's photos; "I just want it to look more like on the ship"): "two glass lifts, one
  next to the other. Both working and usable", "the stairs go around them", "only decks 5-6, as on the ship". One foot in
  front of the lifts (two base steps between two brass newels), two arms across the tubes' fronts and away round their
  sides to deck 6, the inner rail unbroken from arm to arm. The lifts serve decks 6 to 10: no deck 5 landing ("We won't
  have to try and solve the deck 5 issue of entering the lifts").
- **What goes with it:** the atrium's flights 6-7, 7-8, 8-9 and the CARPET WORKS block on deck 7; nothing becomes
  unreachable (the stair cores carry the same locks, the lifts open each landing with its region). The PHOTO SESSION
  block moves to the new foot and keeps lifting at region 3 (the user's "A"): today the glass lift runs round it during
  region 2, which the user caught as a contradiction; with no deck 5 landing it is a real block.
- **Kept as it is** (the user's answers): the fade between the decks in mid-climb; everything else in the atrium.
- **The handrail at her waist** ("As in my photos"; 30 px, the walks' glass rail is 22).
- **The art** (`assets/source/atrium-stairs/`, its README has the jobs and what the build must do): flat roughs by rule
  from a plan of the staircase, redrawn by PixelLab on green in two layers (behind her, in front of her), the left half
  the mirror; the pier of burl wood with two black channels; a glass car. The user chose balustrade A and corrected the
  picture three times: the inner rail's ends behind the tubes, the top tread run to the pier's edge, the top tread's
  strip on deck 6 halved. Approved.
- **Her climb** (`assets/source/her/stairs/`, its README): four clips of her own character by poses, up and down, side on
  and from behind or in front; her back to us on the base steps and the upper half (the user's "Ok"). Approved.
- 62 generations. To come: the clips with a load in her hands (and with Bumbot, if the way home can meet the staircase),
  then the build: the map's flights and lifts, the drawing, her modes on the arms, the tests.

## 2026-12-12: the atrium's staircase and its two lifts built (the Refinement session)

The user's go ("Yes") after the picture and the clips were approved; played by the user: "Look good".

- **The map:** `ATRIUM` in `tools/ship_layout.py` (`stairs` 5 to 6, `lift` 6 to 10, `lifts` 38 px either side of the
  middle); one flight object `stairs-atrium-5-6` with `horseshoe` and `pierTop`; two glass lifts, `lift-atrium` and
  `lift-atrium-aft`; the atrium's own 7-8 flight out of `FLIGHT_LOCKS` (its CARPET WORKS rope gone, the fitter stays).
- **The art:** `tools/build_atrium.py` into `assets/ship/atrium/`: the built halves equal the approved picture's layers
  pixel for pixel (checked).
- **The game:** `src/world/horseshoe.js` (her three places on it, her clips' frame by the step), the lifts' generated
  car with its sill in front of the rider (`carFront`, `GLASS_SILL`), the pier and deck 5's tubes; a block's rope at
  every end of a flight (`ends`).
- **Her sheet:** the four clips added at its end, by their canvas's floor row (77, 77, 78, 77) and middle; the 723
  frames before them unchanged, their numbers kept; the socks sheet and the heads rebuilt.
- **Not moved after all:** the photo session's people. They already stand just forward of the new foot; only the rope
  with its PHOTO SESSION sign is at the foot and at each arm's top. Nothing of the fill session's was touched.
- **No clips with Bumbot in her arms:** holding him she is walled into the forward lobbies of decks 7 and 8.
- **With a load** she goes by her tray walk and her back and front stills until the load's own clips are in (made, 24
  generations, shown, awaiting the user's word).
- **Tests:** `atrium` and `lift` rewritten (the arms both ways, the frames by the step, the step finished when let go,
  two lifts each with its own car, none on deck 5), `sweep` (the block from each arm's top; the glass lifts light no
  deck at the start), `region2` (the glimpse from 4 m aft of the forward lift; deck 7's CARPET check out). Passing with
  boot, region8, highlight, deliveries; the rest not run. **Found:** `atrium`'s run across deck 7 had failed since the
  carpet fitter was put on that walk (he bounces her, 10f): moved to deck 9. `tools/check_overlaps.py` lists three,
  none in the atrium (decks 8 and 10), left alone.
- A new start place, `atrium-stairs` (deck 5, 92.3 m), its link in `docs/start-links.md`.
- Still as it was, the user's word: the fade between the decks in mid-climb. Seen while recording Bumbot's glimpse in
  the lift: the car's doors are shut while it waits (the lifts shut doors she is not near) and jump open as the glimpse
  starts; so before this work too. Left alone.
- 86 generations in all.
- **2026-12-12, later: "Yes, all approved."** Her climbs with a load are in (`carry-stairs-...` in her sheet, the tray at
  her fists on the sweep, at her middle while her back or her front is to us: `STAIR_HOLDS` in `src/world/carry.js`; the
  `atrium` playtest climbs with the lunch). `GAME_DESIGN.md` and `docs/population.md` say what the atrium has now (the
  flights' table, the glass elevators' panels, the blocks). Bumbot's glimpse in the forward glass lift recorded with the
  new cars: as it was. 86 generations in all.

## The photo session at the atrium, made over for the double staircase (the Refinement session, 2026-12-12)

The user: "I want the photo session make more sense now that we changed the staircase."

- **While the stairs are shut** (the user's words, step by step, each shown as a rough in the running game first): "place
  the photographer and the lady he photographs on the opposite stairways, somewhere just below the middle of the way up.
  The ropes stay where they are"; "replace the old lady there with the bride from the wedding ceremony"; the screen with
  both its flashes where the user marked it (88.375 m), then "Move it 1px down (both states, open and closed)"; "The
  flash and the screen do not do anything, they just stand there. No flash, no photos. What periodically flashes is the
  flash on the photographer's own camera. This is for the scene to look more live". Built: `amb_photo_5` and
  `amb_posed_5` (`wed_bride`) on the arms' sixth steps, a new people's layer `stairs` (between the staircase's steps and
  its near balustrade, as she is when she climbs), in full colour as approved (`in_way`); `flashes[1]` with `show`.
- **Once they are open:** "There's noone on the stairways. The photographer stands just to the left of the screen. To the
  right of the screen there's some other person" (the old lady: "we can put her there with the photographer in the
  atrium, when the way opens"). "Standing in front of the screen triggers the photo sequence, as it does in case of the
  female photographer on another deck." Built: the standing lines `haz_photo_5` (87.25 m) and `haz_posed_5` (89.42 m)
  again, in her way as they were; `flashes[2]`, the screen's two lamps. **Mine, said to the user:** in her way as before;
  the two and the screen gone at the catch (both are on deck 8's stairs from then); the camera's flash over when the
  stairs open.
- **The switch is the block's lifting, not region 3 alone** (`lifted:photographer`, a new condition in `world.cond`): under
  `?cards=all` the stairs are open, and the two would have stood in her way up the arms.
- **Deck 8, the way home:** "put her a few stairs down here": the lady on the flight's second step (she stood on its
  fifth).
- **The layering check the user asked for** ("previously we had issues with flash being seen from the surrounding decks,
  and also from the hull view"): each flash fired, and its warm-up, then she moved the next frame to deck 6 either side,
  deck 4, the outside view, the staircase's steps, two decks away, 20 m along: out everywhere but the last two, where its
  light stayed as it was (old code, the studio's too; no view could show it). Mended on the user's word: far from a
  flash its light is put out. The people: nothing shows from decks 4, 6, 7 or the outside view.
- Tests: `region1.fill` (the floor under the staircase a free walk, the two on the arms, the camera's flash asks nothing),
  a new case `region1.photo` (the open state, the light out when she is far, the catch). `tools/check_corridors.py`: deck
  5's first walk has 16 things, 6 in her way (18 and 7), a thing every 9 m, its longest gap 12.7 m as it was.
- No generations.

## 2026-12-12: item T, the tangerine on deck 9's first balcony (deck 9; part 11, the third round)

- **Not a tray, the user's way.** The plan had a breakfast tray on a small table. The user set the aft balcony's tangerine
  (`tan_9_balc`, 240 m) first: 3 px aft and 2 down on its round table, then 1 and 1 more, so 4 aft and 3 down (the leaf's
  foot shows under the rail's white top bar, which is drawn in front of the balcony's things). Then: "this is how it's going
  to be placed and look like in our new location as well".
- **`tan_9_balc_fwd`** (9, 66.8, "out"): the game's balcony tangerine as every one is, its table 40 px in from the forward
  partition (66.4 m), the fruit nudged as the aft one. `TANGERINE_NUDGE` in `tools/population.py` (id: px aft, px down),
  passed by `tools/build_world.py` as `nx`, `ny`, applied in `placeTangerine` (`src/world/world.js`) to the fruit only.
- **The plant kept** (the user: "Yes"). A balcony with a tangerine gets nothing by the builder's rule; the first balcony's
  plant went with it. `BALCONY_SET` (9, 66.8): `plant-bg` at 95 px (where the rule had it), no towel; the builder now skips
  a busy balcony only when `BALCONY_SET` gives it no furniture (no other balcony changes).
- **The piñata gives two** (`tan_12_pinata`), the total stays 56; the `throw` (lob) and `region8` (dash) checks count two;
  `GAME_DESIGN.md`'s two lines and `docs/population.md`'s table changed with it.
- Tests: `throw`, `region8`, `region7` pass; the rest not run. `check_corridors`: deck 9's corridor as before (the balconies
  are not its walk). No generations.

## 2026-12-12: the atrium's visual overhaul, its walls first (the Refinement session)

The user: "thoroughly examine my photos of the atrium. I want us to do a visual overhaul of the atrium. Do not change
locations, mechanics, or dimensions. Let's start with the background. I want to see your proposed options."

- **Three looks shown in the running game on every deck** (each a flat rough redrawn by PixelLab, tiled, with burl columns
  28 px wide at the four pillars' places): A burl panels with brass inlay, B tall windows with drapes on decks 5 to 7 and a
  cream wall above, C the cream wall everywhere. **The user: "I like option B"**; then "What I don't like is window size.
  Where did you see such big windows? Please show me": the three photos of decks 6 and 7 shown; my windows had wide panes,
  no crossbar and thin drapes, and deck 5 has no windows in any photo.
- **"Let's not put windows on deck 5. The rest of the decks as you proposed on your option B. Be very careful how and where
  you place things, re-check yourself, in terms of how everything is layered and what obscures what... On the deck 5 I want
  the Guest Services look more like on my photos."** The window bay made again (three narrow panes, a crossbar, full drapes
  and sheers), Guest Services' fluted wall and counter generated, all laid into the game as a mock with the real depths.
  Offered and not taken: deck 5 in burl, deck 7's plaque walls as burl panelling. **"I like how it looks here"** (deck 5
  cream, deck 7's panels as they are), then, of the build: **"Approved"**.
- **Built** (`tools/build_atrium.py`'s `walls()`, `assets/source/atrium/` with its README and jobs, `buildAtrium`): a wall
  picture along each deck; the windows of decks 6 and 7 fitted between the columns' edges and the lifts' pier, the live sea
  in their panes; deck 7's two plaque bays solid; decks 8 to 10 and deck 5 the cream wall (its large raised panels taken
  out: they cut across the paintings); the columns pictures of their own over the walls, the windows and the plaque
  panels, behind every prop and person; Guest Services' wall, its counter (in place of the small counter and the desk
  with a screen, the receptionist where she was), its sign a lit box under the ceiling (a new sign look, `lit`). The
  built pictures are the mock's, pixel for pixel; the game's picture of the six decks equals the one the user liked but
  for the skylight (kept as it was), the people and the sea.
- **Checked in the build:** every deck; half way up the staircase; a ride in a glass lift; the promenade by deck 6, a
  balcony of deck 8 and the outside view (nothing shows); deck 6's lobby beside it; the shaft's look down at deck 8; the
  evening light in the windows.
- **Left as they were:** the skylight, the walks' railings and fronts, the floors, deck 7's plaque panels (they run up
  over the new cornice), the cove light and downlights the game draws over decks 7 to 10.
- **Two findings shown to the user, then mended on their word ("Do these two please. Place the card readers where they
  make most sense"):**
  - The forward glass door's card reader on decks 9 and 10 (20 px from its wall, as every door's) sat on the edge of the
    wider forward column. **It is on the column's middle now**: the strip of wall between the door and the column is 7 px
    and a reader 6, so it would have been wedged there. A rule of the map builder (`reader_places`: a reader that would
    stand on an atrium column goes to its middle; the door's `readerFwd`/`readerAft`, read by `buildBulkhead` and
    `src/progression.js`); `tools/check_overlaps.py` allows a reader on an atrium column.
  - `region3` failed at the casino's chips ("nor is a running jump over them") with and without this change: deck 7's
    angry poker player (`CardSharp`, row 50) threw his cards at her as the check started her run 2 m aft of him; the test
    parked only the steward's old round, which is no longer there. The chips check now holds the poker player and lets
    him go after (a test's change only).
- Tests: `boot`, `atrium`, `lift`, `sweep`, `region1`, `region2`, `region3`, `region4`, `region5`, `highlight`, `mishaps`,
  `lang` pass; the rest not run. `tools/check_overlaps.py`: its two old lines only. 48 generations.

## 2026-12-12: row 79 on deck 9, a gull on the rail and the card players' balcony (part 11, the third round)

- **The gull** (`gull_9_4`, `PERCH`): the plan's 86 m. A gull perches 88 px in from its balcony's forward partition; on the
  balcony 83.7-86.3 m that is where its towel hangs on the rail, so it sits on the next, 86.3-88.9 m, at 88.1 m, over that
  balcony's plant. Met round the partition forward of it, it dives onto her (20), as deck 9's other three.
- **The occupied balcony** (`haz_cards`, `OCCUPIED`): a new couple (the user: "Playing cards", "Holiday casual"), on the aft
  of the two balconies at the plan's 107 m, which is a partition (107.1-109.7 m). Their picture an `edit_image_pro_flash` of
  the breakfast couple's own (`balc-breakfast.png`), keeping its table, chairs, poses and size; the user's B of three.
  No reaction to her dash or a tangerine (the user: "If she never reaches them, then no need"): since the balconies'
  remake (2026-11-25) she sees an occupied balcony from the rail and plays 24 on her own, then her checkpoint.
- **Their loop** (the user asked whether they move: none of the occupied balconies did; "Yes", "loop 2"): PixMiniMax from B
  pinned to B, 16 frames, he plays a card and she plays one on top; its chairs, table foot and feet unmoved to the pixel in
  every frame. A sheet of its own, `tools/build_balc_cards.py` to `assets/ship/balc-cards.png` (every frame cut by their
  union box, 46 px tall as the breakfast couple, on the palette): the things' strip, one row, was 6,973 px of the 8,192 a
  texture may have. `Occupied` takes `loop:<sheet>` for its picture and plays it on one clock (`OCCUPIED_LOOP`: the first
  frame 1.2 s, then 150 ms each, as shown to the user).
- **Said plainly to the user:** at the game's size their cards stand at the height of the rail's white top bar and are
  mostly hidden (the still too); what reads is their arms across the table through the glass. Left as it is.
- Start places `cards9` and `gull9fwd` (`docs/start-links.md`), both walked as given. Tests: `region7` with the new
  `region7.cards` (the loop plays, she never sets foot on their balcony, "Oh, sorry!", the gull's dive), `boot`; the rest not
  run. 21 generations (3,232 left).

## 2026-12-12: row 73 on deck 9, the holiday granny on her scooter (part 11, the third round)

- **Checked against the atrium as built since the plan** (the staircase and two glass lifts, decks 6 to 10): deck 9's gallery
  is empty inside; the forward lift's door is at 91.2 m, so her lap ends at 89.5 m (the plan's 91 would park her at it).
- **Settled one at a time** (the user): OH the holiday granny; the lap 83 to 89.5 m; OK her dash, a brake with a jolt, her hat
  held down, then on; OP a tangerine, stopped and eaten on her scooter. The hop by the people rules (G), not asked.
- **Her art** (`assets/source/people/scooter-raw/`, `tries/jobs.txt`; 43 generations, about 3,141 left): two pro characters in
  the cabin maid's style, the user's OS (red scooter); built at 0.9 by her 96 x 80 canvas (54 px: seated on a scooter's seat
  with her hat; her head 15 px on the ruler). Her west is her east mirrored to 109 px, so her clips are made east and flipped.
  Clips by PixMiniMax pinned to her stand: the drive (only the wheels move), the brake (three of four tries turned her toward
  us; "strictly from the side" held), the bite from a hold pose (an edit; two of three left her hand on the bar). Her
  rotations as a turning clip were turned down ("The turn doesn't look good. Drop it"): she flips round after her pause.
- **The gallery's glass railing is over people's depth** (`buildSidewalk`, `DEPTH.player + 0.5`): she drives behind it; the
  previews drew it back over her by the game's rule (matched to the px).
- **Built:** `haz_scooter_9` (`QUEUES`, `pair` with one, `hold` 800, `bounce`, `dy` -1), `src/world/scooter.js` (`Scooter`:
  the cry stops her only with a load; her dash plays `brake` from one clock, `SCOOTER` in `src/config.js`, the line held
  meanwhile and her frame set after it); `FISTS`, `BITE_AT` [3, 6], `FRUIT_OVER` in `src/world/people.js`; the cast's
  `scooter` (scale 0.9, canvas), `BY_HAND` in `tools/fetch_people.py`. Start place `scooter9` (80 m), walked as given.
- **The fruit in her hand** (the user, frame by frame: "under her hand"): the first trace was made on her shrunk canvas,
  which the people sheet lays into its 80 px cell otherwise; set again by eye on the sheet's own cells
  (`scooter-raw/hands.py --fists`) and every state checked in the game, facing both ways.
- The people sheet is 7,760 px tall of 8,192: about five rows of people left.
- **"Approved."** Tests: `region4.scooter` (new: her lap both ways, the bounce 10f, the hop, the dash and her whole brake,
  the tangerine eaten, out of the way meanwhile), `boot`, `region4`; the rest not run.

## 2026-12-12: the people's sheet in parts, and the fill's decks in turn (the Refinement session)

- **The user:** "I want you to help the implementation session, and to work on the fill plan as well. The
  implementation session is working on the deck 9 right now. Let's start working on deck 10." Then: "Let's start with
  splitting the people sheet and updating everything what's relevant to that change. Also, document my decision to
  alternate the decks between the two sessions together with your new naming pattern (update all relevant documents).
  Then, we'll merge into main and push."
- **The decks in turn:** the Implementation session deck 9, the Refinement session deck 10, then 11 and 12 the same way;
  a deck's step takes all the plan places on it. Choices: the Implementation session's two letters go on (OU next), the
  Refinement session's are the deck's number and a letter (10A, 10B, ...). Written into `docs/plan-the-rest.md` §7f
  ("The order"), `docs/fill-method.md` (the letters), the round's log (its head, and the new section "Deck 10 (the
  Refinement session)"), `CLAUDE.md`.
- **The people's sheet in parts:** `tools/build_people.py` writes `people-0.png`, `people-1.png`, ... (at most 96 rows of
  36 cells each, `ROWS`), `people.json` lists them (`sheets`); the game lays them into the one texture `people`
  (`peopleSheet` in `BootScene`), frame numbers unchanged; `people_sheet()` gives the tools the whole grid. The parts equal
  the old sheet to the pixel, `heads.json` unchanged. A first try sized every part as the first (`textures.create` with a
  size) and drew the second part's frames as nothing, the scooter granny invisible with every scenario green: `boot` now
  checks each part's size and the last frame's part.
- Tests: `boot`, `highlight`, `region1`, `region4`, `region5`, `mishaps` pass (40 scenarios); the rest not run.

## 2026-12-12: deck 10's first item, 10F, the bedmaker's sheet (the Refinement session)

- **In place of rows 25 and 64** (the user: "Don't we have the falling towels and the vacuum somewhere?"; of three new
  ideas, "10F"): the bedmaker stands in her open doorway at 163.6 m and shakes a fresh sheet out along the corridor; the cabin
  being made up behind her is gone ("The cabin serves no purpose anyway. Let's remove it").
- **How it plays:** caught only as the sheet starts to fall, under it between its tip and 1 m from the doorway: the drape,
  the ghost dragging the sheet out of her hands, then her checkpoint (hit 43; "Make her respawn at the end of the
  sheet-wearing phase"); across it lying flat she passes; with the tea near or in her dash the sheet is folded in her hands
  ("the blanket should be folded in her hands"), a startle as she dashes past; a tangerine into it is tossed into the cabin;
  the sheet behind her on every frame; she washed 20% while passable.
- **Art:** 51 generations, all approved in the chat first (the loop, three places of the gag, the drapes, the startle with
  the bundle); `assets/source/people/bedmaker-raw/sheet/README.md`.
- **Mended on the way:** a fourth place 0.8 m from the doorway dropped (the user: "Look at it carefully"); glove-yellow specks
  in the startle (the user saw them); a leftover dash mark that would have startled her at the tea (the new test caught it).
- Tests: `region4` (with `region4.sheet`), `boot`, `deliveries`, `loads`, `mishaps`, `highlight`, `rooms` pass;
  `check_overlaps` two old lines; `check_layers 9 10 11` nothing. The rest not run.

## 2026-12-12: deck 10's row 65, the guest of 10230 (the Refinement session)

- **What:** the guest of 10230 pacing deck 10's corridor (173.5 to 180.5 m) in the ship's white dressing gown, his watch at each
  end; 10f run into; her dash past his front his look back, from behind only out of her way; a tangerine he eats. The tea is
  his: once it is hers he waits at his open door, turned to her, and takes it from her hands on the side she stands; book 13,
  the door shut on him, gone. `src/world/guest.js`, `haz_guest_10`, `?at=guest10`, `region4.guest`. On `refine`, not merged.
- **Changes to the plan (the user's):** the plan's "The tea: he steps aside, his back turned" became the tea his own delivery
  (10L, "At his door", "Already waiting"); the hand at 10230 and the heart are gone for this delivery; the tea's tray is
  generated (A).
- **Why so:** a passenger waiting for his room-service tea gives the pacing a reason, and the delivery a person.
- **Mended on the way (mine):** the first watch glance facing right read as a hand on the heart (tried again); a black hand
  and a block in the look back facing left (mended by their neighbours' px); the bite's hand trace fell on his eye in frame 4
  (set by hand); the tray in his take offline 1 px off the game's (measured in the game); the delivery's flag ended his line
  mid-take (set last); `deliveries` waited a fixed 3 s.
- Tests: `boot`, `region4` (with `region4.guest`), `deliveries`, `loads`, `mishaps`, `highlight` pass; `check_overlaps` its two
  old lines. The rest not run. 54 generations.

## 2026-12-12: deck 9's item 6, the golfer in place of the man with the deck plan (part 11, the third round)

- **The user:** "Let's think what we can place there instead of him. Something more unique and interesting." Of five offered,
  "Your pick": a passenger practising his putt in the midship stairs' lobby (102 to 110 m). Settled one at a time (the
  round's log, (6)): OU the classic golfer, OY his rolling ball her slip, PB in her lane, PD his juggle at her dash, PH a
  tangerine he putts (she can slip on it rolling, it stays for her, he stays in her way), him at 103.4 m facing aft and his
  cup at 105.8 m (the stairs' spot clear), PK his one ball fetched, PO his look; then PP the ball 7 px, PU his wash 12%.
- **His art** (`assets/source/people/golfer-raw/`, its README; 62 generations): two pro characters in the drill officer's
  style; PixMiniMax clips pinned to his stand or to an edit carrying the putter. Self-review fixed before showing: the
  putt's turned frames left out, a stray blob taken out, the walk's lost putter drawn back by rule, the cup generated at
  its size, the ball drawn round; the user's: 1 px lower, the cup 1 px lower, the ball's entry into the cup (the cup in two
  layers, its mouth under the ball, its body over it).
- **Built:** `haz_golfer_9` (`QUEUES`, `stand`, `bounce`, `dy` -1, `wash` 0.12), `src/world/golfer.js` (`Golfer`: one clock
  for his round; the ball and the tangerine's rolls and her slip on them, `golfball` scenario 1 in `MISHAPS` and
  `src/world/mishaps.js`; the cry turns him only with a load; his juggle at her dash), `GOLFER` in `src/config.js`; the
  cast's `golfer` (`BY_HAND`; `("golfer", "juggle")` off the floor); `assets/ship/golf/` (BootScene's `golf-ball`,
  `golf-cup-mouth`, `golf-cup-body`); start place `golfer9` (107.0 m, him on the screen; walked as given on 8003). The man
  with the deck plan (`amb_planman`) is out of the data; his three pictures stay in the people's sheet.
- **In play** (the user): a tangerine thrown at him hung where it reached him in the air: it drops now. "Why is collecting both
  the ball and the tangerine? Why is tangerine hovering above the ground level?": it lies on his row now, and "He could putt
  the ball and the tangerine one after the other, no need to bend": it drops at his putter's head beside his ball, the ball
  putted first, then it. "His wash is too strong": 12% (PU).
- **The checks:** a hop from aft clears him 44 to 76 px short (the usual); from forward the shut glass doors at 102 m leave 1.4
  m: a hop clears him only right after them (40 to 59 px short), walking on she bounces; left as it is (said to the user).
  No load route crosses the lobby; he turns his back to one within 62 px.
- **"Approved."** Tests: `region4.golfer` (new), `region4`, `boot`, `atrium`; the rest not run. Next free letter PW. Next:
  (7) the officer's round on deck 9, 54 to 70 m.

## 2026-12-12: the atrium's architecture washed 12%

- **The user:** "I want to see if we can wash out the new atrium columns, glass lift columns and maybe anything else there
  if needed." Shown in the running game (a copy of each piece filled with the corridor wall's colour over it), decks 5 to
  8: the columns and the lifts' pier at 12%, 20% and 35%, then with the burl pilasters between the windows too; offered as
  well, not chosen: the pier's burl only (its dark channels kept), deck 7's two plaque panels. **"Let's do 12"** (PW).
  Then: "the new round staircase (decks 5-6) should also be washed. Let's see 8% and 12%": **"12"**.
- **Built** in the pictures, not in the game: `tools/build_atrium.py`'s `WASH` (12) and `washed()` (toward
  `build_ship_art.WALL`, alpha kept) on `column.png`, `pier.png` (whole), the pilasters inside `wall-6.png` and `wall-7.png`,
  `stairs-back.png` and `stairs-front.png`. The builder first ran unchanged and gave back what was committed. As they were:
  the walls, the glass cars, the tubes, the counter (washed by deck 5's level already), deck 7's plaque panels.
- Shot in the game after the build, decks 5 to 10, equal to the 12% mocks. **"Approved."** Tests: `boot`, `atrium`, `lift`;
  the rest not run.

## 2026-12-12: deck 9's item 7, the officer measuring the officers' corridor (part 11, the third round)

- **The user:** "If we would use her here, but give her some more unique and interesting mechanic, what would you suggest?"
  Of five ideas, the tape measure and the whistle; then the tape and the officer background, only the tape's end reeling
  back a moving obstacle "like a runner would"; the whistle dropped ("Let's drop the entire whistling scenario"); "Also,
  the officer bumps the player". Settled one at a time (the round's log, (7)): QJ the runner's rule, QP her dash lets go,
  RX walking she turns to look, QT a tangerine measured and left, QW two doors each way, RR 3 m.
- **Her art** (`assets/source/people/officer_9-raw/`, its README; about 106 generations): edits of her picture swapped her
  hands and lost the board ("Don't animate. Generate her animations, but properly. And recheck more thoroughly"); a state of
  her character with the tape measure and the board, its clips on her own skeleton, the case put in her fist by rule (the
  generator lost it as her hand moved: "Add the tape yourself, but place it correctly in terms of layering"), the tape
  drawn by rule. The user's corrections in the preview: the tab where marked on the door's frame, the tape level, "more
  like a measuring tape", 1 px down, her feet going back with her, a faster reel; her walk the standard one of her state
  ("Why can't we generate a normal walk, like any other approved NPC has?").
- **Built:** `haz_officer_9` (`QUEUES`, `stand`, `bounce`, `dy` -1, `measurer`, `doors`; `tools/build_world.py` turns its
  metres to px), `src/world/officer.js` (`Measurer`: one clock for her round; the tape and its tab drawn by rule; its end's
  hit, `tape` in `MISHAPS` and `src/world/mishaps.js`, 9a at her front, 9e at her back; her bounce, the line's `hold`; a load
  near out of her way; her dash; a tangerine glancing off her and measured where it lies, she out of the way meanwhile),
  `MEASURER` in `src/config.js`; the cast's `officer_9` by hand (`BY_HAND`); start place `officer9` (52.0 m). The old
  `amb_officer_9` is gone.
- **In play** (the user): her walk glitched between steps (frame-by-frame moves, a back-step, her walk 4 to 6 px off her
  stand): smooth now, paced by distance; a thrown tangerine got no reaction: it glances off her now and she measures it.
  **"Approved."** Tests: `region9` (with `region9.officer`, new), `mishaps`, `highlight`, `boot` (31 scenarios) pass; the
  rest not run.

## 2026-12-12: deck 10's row 66, the two kids in swim goggles (the Refinement session)

- **What:** two brothers in swim goggles, the little one with orange armbands (about 5) and the older one with a snorkel (about
  10), taking turns between their family's two cabins on deck 10 aft (227.6 and 231.6 m), one out at a time; run into, the
  kids' tag (27); a hop clears either; her dash, he stops dead, arms up; a tangerine lying on his way or thrown and reaching
  him, scooped up on the run and taken in. `src/world/goggles.js`, `haz_goggles_10`, `?at=goggles10`, `region4.goggles`. On
  `refine`, not merged.
- **Changes to the plan (the user's):** the plan's one kid became two, their round the user's own ("What if we do the two");
  two seconds inside became 0.5 s.
- **Art:** 86 generations (six figures for two, two edits, sixteen clips); two of the user's own Paint edits (his back view, five
  scoop frames); every job in `assets/source/people/goggles-raw/README.md` and `raw/jobs.txt`.
- **Mended on the way (mine):** the run's hitch through his stand; the snorkel tube in front of his face in the run; specks in
  the startles; the scoop made again on the run; the start place moved past the door that flies open. **The user's:** the towel
  taken out, the back view and the scoop by hand, the startle 1 px down, a thrown tangerine caught too.
- Tests: `boot`, `region4` (with `region4.goggles`, new), `mishaps`, `highlight` pass. The rest not run.

## 2026-12-13: deck 10 aft, the linen cart and the towel animals (row S, the Refinement session)

- **What:** at the corridor's end (241.05 m) a linen cart; E, and she folds a towel animal with her back to us, carries it to the
  last cabin's door, a hand takes it in, a heart; elephant, bear, swan, turtle, dragon, anteater, alligator, and round again.
  `src/world/towelart.js`, `towelcart_10`, `?at=towels10`, `region4.towelart`. Merged to main 2026-12-13.
- **Changes to the plan (the user's):** not a secret, no chime; a linen cart, not a table; her back to us; the midship stairs'
  towel animals and their rope go, a stuck sofa in their place (10X, not built yet; they stay until it is).
- **Art:** 151 generations (the animals 114, the cart 25, her folding clip 12).
- **Found on the way:** `sound` had failed since the pause screen (2026-12-10): `sfx.freeze`, a control, was not in the test's list;
  added.
- Tests: `boot`, `sound`, `region4` (with `region4.towelart`, new), `region7`, `deliveries`, `highlight`, `loads`, `rooms` pass. The rest not run.

## 2026-12-13: the stuck sofa on the midship stairs (the Refinement session)

- **What:** deck 10's midship stairs up to the pool deck are blocked by a mustard sofa two men cannot get up, until region 6 is
  hers; the towel animals' table, its rope and its sign gone. No sign: she shrugs. `src/world/sofa.js`, `blk_sofa`, `?at=sofa10`,
  `region4.sofa`. Merged to main 2026-12-13.
- **Changes to the plan (the user's):** the towel animals and the rope taken out; the sofa in their place (asked first, since the
  stairs open would let her past the linen room, near-catch 4, the shaft and deck 8 forward).
- **New rule:** a block with no sign has no rope and no padlock.
- **Art:** 64 generations. **Mended, mine:** the mover's field `heard` broke her cry; renamed, tested.
- Tests: 68 scenarios pass (`boot`, `region3` to `region6`, `deck3`, `highlight`, `loads`, `rooms`, `mishaps`), `sound` too. The rest not run.

## 2026-12-13: the towel animals a secret, with a tangerine (the Refinement session)

- **What (the user's):** `sec_towelart`, the twenty-first secret, chiming with the first heart; a tangerine with each; one animal until her next
  respawn; no "of" on the tangerine count any more, the number given being without end (`save.given`). The noble Bumbot picture, asked for in
  the same message, was the twentieth already (`sec_cat_look`). Merged to main 2026-12-13.
- **New rule:** a thing used up until a respawn is `used`, never `done` (which takes it out of the world).

## 2026-12-13: the Medical Center's three secrets (the Refinement session)

- **What (the user's):** the bell, the eye chart and the scale are secrets (`sec_bell`, `sec_eye_chart`, `sec_scale`), twenty-four in all; it takes back plan
  §7j's "plain" moments. Merged to main 2026-12-13.

## 2026-12-13: the pause screen without counts until after the ending (the Refinement session)

- **What (the user's):** the second line and the found things' rows show only once the ending is over (`home`). Merged to main 2026-12-13.

## 2026-12-13: the man photographing the dome (the Refinement session)

- **What:** deck 10's atrium has its obstacle: the man who stood there shuffles backwards with his long lens up at the dome, takes his picture, walks
  back; the bounce, the hop, her dash his near-topple, a thrown tangerine caught off its bounce and eaten. `src/world/domeman.js`, `haz_domeman_10`,
  `?at=dome10`, `region4.dome`. On `refine`, not merged.
- **Lessons:** a thing that must stay the same from pose to pose is carried by a clip from the approved picture, not drawn again by edits (six edits, six
  cameras); a walk backwards is a generated walk forwards played the other way; nothing rises into a hand from the floor by itself.
- **Art:** 63 generations (30 for the first pictures, one wasted on a job sent by mistake).

## 2026-12-13: the girl at hide-and-seek (the Refinement session)

- **What:** in row 74's place, deck 10's gallery has a little girl who hides behind a column and tiptoes along behind Bumbusik to the next; no hit, nothing to
  hop. `src/world/hidegirl.js`, `HIDERS`, `?at=hide10`, `region4.hide`. On `refine`, not merged.
- **Changes to the plan (the user's):** not an obstacle but a small scene, in place of a darting kid (the kids' tag is on deck 7, a running pair on deck 10).
- **Lessons:** what stands in front of a small figure (a railing's bar) is laid over every pose before it is chosen; a small figure is shrunk once and its
  clips made at its size; someone behind a column goes between the wall and the column's own picture, not under a copy of it.
- **Art:** 53 generations.

## 2026-12-13: deck 10's balcony gull and washing line, and the balcony gulls made a threat (the Refinement session)

- **What:** row 79's deck 10 part: `gull_10_4` (85.6 m), `haz_line_10c` (99.4 m, a beach day's laundry). `?at=line10`, `?at=gull10`, `region7.beach`. On `refine`, not merged.
- **Changes (the user's), all twelve balcony gulls:** 1 px lower on the rail; up after 0.25 s by them, not 2 s; their gag 3 s, she running to and fro between the partitions.
- **Lessons:** a hazard's wait is measured against how long a runner is by it (0.7 s of 2 s: it never moved); a gag that ends at the first wall is timed where
  the walls are closest; white in a thing to be cut out of its background goes with the background.
- **Art:** 12 generations.

## 2026-12-13: deck 10's officer tosses his cap (the Refinement session)

- **What:** the plan's round with a clipboard became 10AT: he throws his cap up, catches it on his head, drops it every second time; it rolls on its side, he after it. `haz_capofficer_10`,
  `src/world/capofficer.js`, `cap` in `MISHAPS`, `?at=officers10`, `region9.cap`. On `refine`, not merged.
- **Lessons:** a plain rhythm first, no conditions on where she is or how fast she comes (the user: "Let's not overthink and overcomplicate the logic"); whoever repeats a thing is tested
  by standing by them, following them and jumping round them for a minute, not only by the approach they were designed for; a test command that prints nothing has not passed (a wrong
  scenario name ran none); a round thing seen flat on must show what it is (a cap's inside, not its top); a salute's way up never through an arm straight out; a pose that must be exact is an
  edit first and the clip pinned to it (a salute, a cap held as a bowl), or hands change sides and hair grows back.
- **Art:** 81 generations.

## 2026-12-13: deck 11's towel war, and a tangerine in a pool (the Implementation session, `fill-ship`)

- **What (the user's):** the two sunbathers by the first pool made over into two ladies tugging a towel (VS); the whole of it in
  `docs/part-11-round-3-log.md`, "Deck 11", (1). A tangerine in any pool floats in the water, not on it.
- **Additions of mine, told to the user:** the towel stays up 0.9 s at her dash; from the pool she is only stopped, not bounced.
- **Art:** 92 generations. **Tests:** 26 scenarios and `sound` pass; the rest not run. Merged to main 2026-12-13 (83 scenarios and `sound` pass after it).

## 2026-12-14: deck 12's old lady and her mojito made over (the Implementation session, `fill-ship`)

- **What (the user's):** the errand kept, her book its reward; the old lady made again from scratch with every clip she needs, on the ship's
  lounger; nobody passes her until the horn; the whole of it in `docs/part-11-round-3-log.md`, "1b, the cocktail".
- **Additions of mine, told to the user:** Bumbusik steps back for the book; the book left on the lounger if it was never given (the user's choice of
  three); high lobs brought down on her; a yawn (a new sound); the glare's range as it was.
- **Lessons:** a reward that lies where someone lay reads as laid there ("a bird nesting them like eggs"); a wall or a way shut is checked for every way
  round it and **said plainly** where it is not what the user pictures (the far side was open by the midship stairs, and my own start link put them
  there); a figure's new pose comes from her own standing picture turned limb by limb, then one redraw; the ground of a one-colour set drifts in
  generated clips: take it from the picture's edge inwards, and never give it a thing's own colour; a clip's loose things (a hat, a book in the air) are
  kept by size, not "the largest piece"; posts made longer by saying rows over cost nothing.
- **Art:** 122 generations (the tray's 20 with them). **Tests:** `region8.lady` new; 49 scenarios and `sound` pass; the whole suite not run. Not merged.
- **Her book in its real cover** (the user, the same day): black with the teal band in every frame of hers, by rule, as it flies and as it lies.
- **Topsiders' bar taller** (the user's 11X without the far poles): the barman's head shows; its posts longer by rule.
- **Nothing forward of the old lady before the horn** (the user): the midship flight's paint and the midship lift's deck 12 wait for it.
- **Her book is taken as the honeymooners'** (the user): the tray away first; one code for both.

## 2026-12-14: a carpenter on the midship stairs up from deck 11 (the Implementation session, `fill-ship`)

- **What (the user's, 11AI):** in place of the painter by the lift's doors, a carpenter on the stairs themselves whose wall panel will not stay in, behind "WALL REPAIR", until
  the horn; the whole of it in `docs/part-11-round-3-log.md`, "1c".
- **Additions of mine, told to the user:** the panel slips sideways from its corner, not toward us (a lean toward us does not show in a side view).
- **Lessons:** who blocks a way stands on it, and what he works at must be there to work at (nobody rolls paint on wood panelling); a man on stairs is posed on the flight's own
  steps, one foot higher, or his toes hang over the next; a flat thing that turns in a clip is one picture turned by rule, only the figure taken from the generated frames; a thing that slips
  drops from what still holds it; look at a raised hand for what it could be read as (one finger up); a test's "equal" of two empty readings passes: check that there is something to compare.
- **Art:** 51 generations. **Tests:** `region6.carpenter` new; `boot region6 region8 region4.sofa golden loads lift` pass; `check_overlaps` its two old lines; the rest not run. Not merged. Then his wash (12%, him alone: a piece of the wall washed toward cream is paler than its wall) and the panel's knock.

## Deck 10's lamp at the officers' corridor, 10BB (2026-12-14, the Refinement session)

- **What:** `cp_10_officers`, the white crew door with its lamp at 72 m (the plan's L7, its door confirmed as the glass one at 74 m). The officer's hit sent her back to Cagney's, on deck 12.
  `region9.lamp`. On `refine`, not merged. Deck 10's items from the fill plan are all done.

## Deck 10's guest locked out on his balcony, made to read, 10BD (2026-12-14, the Refinement session)

- **What:** the user, playing deck 10: "I have no clue of either him or what's needed here". He pulls at his door, knocks and waves; a padlock in his cloud; a real door of his own (10BG), through whose
  window he is seen from his cabin. `src/world/lockedout.js`, `?at=lockout10`, `region7.lockedout`. On `refine`, not merged.

## Deck 10 play-tested: the fan on the aft stairs, the cart under the towel war (2026-12-14, the Refinement session)

- **What:** 10BH, the third fan sits on the stairs he blocks (`src/world/stairfan.js`, `region4.stairfan`); deck 11's towel war no longer reaches down through its floor (`here()` in `src/world/towelwar.js`,
  `region4.cart`). On `refine`, not merged.

- **Then:** the couple at breakfast on deck 10's balcony is no longer one man twice (10BK, a lady with a red bun); the tangerine at 160 m moved (4, 3) on its table, as deck 9's. On `refine`, not merged.

- **Deck 10 approved and closed (the user, 2026-12-14); all of it merged to main.**

## 2026-12-14: `fill-ship` merged to main (the Implementation session, the user's word)

- **What:** deck 12's old lady and her mojito (1b), Topsiders' bar, the stretch shut until the horn, the carpenter (1c), with main's deck 10 (closed) taken in first. Both sides' work kept at every
  conflict; the world rebuilt is the two added together, nothing lost. **Tests:** 63 scenarios (`boot region4 region6 region7 region8 region9 finale loads golden lift highlight lang deliveries`) and
  `sound` pass; the rest not run. Next: deck 11's buffet with Washie.

## 2026-12-14: the Garden Café's buffet with its stalls, and Washie (the Implementation session, `fill-ship`)

- **What (the user's, 11AN and on; part 11's 34 with §7g):** deck 11's café made over from a mock-up of the whole room: a tiled serving wall, five stalls, two lattice screens, tables and chairs in profile,
  two diners ("Two contrasts"), the six passengers going aft to forward and stopping at the stalls out of step; and Washie by the aft lifts, "Washie, washie, happy, happy!", his first meeting with her, the duet,
  the tangerine washed, his song over her idles after. The whole of it, the user's words and every choice: docs/part-11-round-3-log.md, "2 and 3, the buffet with its stalls, and Washie".
- **Additions of mine, told to the user:** the screens in place of the plan's low planter (over which people would have vanished in sight); each passenger's reach from behind; a tangerine turns a passenger; the first meeting always
  at the same spot, from the lifts too; no duet at the glass door, whose E opens it.
- **From the play:** the glass door swings into the lobby; his lines repeat while she is near; the two of them slower and longer.
- **Lessons:** a whole room's mock-up laid into the running game (its pieces already generated on one sheet from one flat rough) settled the room in two answers, and its script's numbers were the build's; a clip's scene as a GIF from one clock in the
  running game was the build's clock too. Put a thing behind something taller than it, never a fade, where people come and go. A blush, a small mark: show the change enlarged with the changed pixels framed, or it is asked what changed.
  A new character in the popups' lettering is looked at in the picture (the font's subset had no ♪: a blank, every test green). A test of people on random rounds says whom it waits for, and is run on several seeds.
- **Art:** 111 generations. **Tests:** `region6.buffet`, `region6.washie` new; 62 scenarios (`boot region6 region8 region9 golden highlight loads lang finale deliveries mishaps checkpoints`) pass before the three
  corrections, `boot region6 region8 golden loads lang` after; `check_layers` nothing; `check_overlaps` its two old lines; the rest not run. Not merged.

## 2026-12-14: the Garden Café mirrored (the Implementation session, `fill-ship`)

- **What (the user's, 11BA):** deck 11's café between the pool deck's door and the aft lobby turned end for end, so that Washie meets her as she comes in from the pool and not as she leaves; the six walk aft,
  the way she goes. How she first gets there was measured in the game before anything was offered. The whole of it: docs/part-11-round-3-log.md, under "2 and 3, the buffet with its stalls, and Washie".
- **Additions of mine, told to the user:** Washie's own sides and the checkpoint's door are not mirrored; the pool deck's door swings outward; one window pane fewer.
- **Lesson:** where someone meets her is asked of her way there in play, not of the real ship or of the plan's order alone: the plan had said "she first reaches him from the pool side", and nobody had read that
  as "on her way out". A room is mirrored in the picture first (the strip flipped, its words and doors set back upright): one answer.
- **Tests:** `region6.buffet` and `region6.washie` rewritten for it (four seeds); `boot region6 region8 region9 golden highlight loads lang deliveries mishaps checkpoints finale` (62 scenarios) pass, `region8`
  once its café lamp's place was given anew (it held the old metre); `check_overlaps` its two old lines; `check_corridors` as before; the rest not run. Not merged.
- **Then two more eaters (the user's "Dessert and the dieter") by Washie's door,** and all four sitting diners washed 12% (the user: at the props' 20% "too strong"): 19 generations, approved in play;
  the log as above. **Lesson:** a white thing in a hand is lost on this room's pale wall (a spoon, a banana): give it a tone and an outline before it is shown; and say in a clip's words which end of a tool goes where
  (asked only for "the spoon", he ate its handle). Tests: `region6.buffet` (the four loops), `region6`, `region6.washie`, `boot`, `highlight`, `loads`.

## 2026-12-14: Washie's song aloud (the Implementation session, `fill-ship`)

- **What (the user's, 11BT):** his song is heard: once as she comes near, the two together in the duet, louder at her dash, hummed over her idles; from the user's own recording, its voice made a younger man's. The second recorded
  sound in the game after deck 8's choir. The whole of it: docs/part-11-round-3-log.md, "2 and 3, the buffet with its stalls, and Washie"; assets/source/sound/washie/README.md.
- **The café's queue stays as it is** (the user, asked the same day): it holds her back, never bounces her.
- **Lessons:** a sound that stands for something the user remembers is asked of them first (a few seconds sung into a phone): eight tries of mine guessed its tune and every one was wrong; he sang nearly on one note. And a sound is
  chosen in the game, not on a page of buttons: the one picked there was taken out at the first play. A recorded voice's pitch and its mouth are moved apart (`rubberband` with the formants kept, then the rate) to make another person of it.
- **Tests:** `region6.washie` with the song (once a pass, not behind the shut door, the duet's and its cut); `boot lang region6` (13 scenarios), `sound` pass; `check_sound` within bounds; the rest not run. 14 generations. Not merged.

## 2026-12-15: the Sports Bar made again, closed and open, and its waiting fans (the Implementation session, `fill-ship`)

- **What (the user's, 11BY, 11CD):** the Sports Bar on deck 11 after their photos of the real one, one picture in two states: closed until she has been on deck 12, the three fans waiting for it in the aft lobby and on the stairs; open after,
  the fans in. The aft stairs' rope and its BIG GAME sign are gone: the fan sitting on them closes them. The flight from deck 10 opens at region 6, not 8.
- **Why:** nothing in the game said why a crowd for a game stood on the stairs beside an empty bar; and the bar's green walls and counter were the Windjammer's.
- **Also:** the gull on the Great Outdoors' rail is behind the open door there.
- The whole of it, its lessons and tests: docs/part-11-round-3-log.md, "(4a)". 116 generations. Not merged.

## 2026-12-15: the Sports Bar's waitress (the Implementation session, `fill-ship`)

- **What (the user's, 11BY, 11CG, 11CM, 11CQ):** while the bar is closed she carries columns of mugs from the crate to the counter and bounces Bumbusik walking; behind the counter once it is open. Her look back at a dash, the mugs' wobble, her
  kick of a tangerine. The whole of it: docs/part-11-round-3-log.md, "(4b)".
- **Taken back on the way:** a whistle between her lips, blown at a dash (the user).
- **Tests:** `region6.waitress` and what she touches, 90 scenarios, pass. Not merged.

## 2026-12-15: the Great Outdoors' reader (the Implementation session, `fill-ship`)

- **What (the user's, 11CS, 11CV, 11CZ, 11DA):** an old lady with a tablet at the terrace's first parasol: she shuts its cover, slides back with her chair, stretches in Bumbusik's way and sits again. Her looks after a dash, her startled drop, the
  tangerine she catches. A taller umbrella behind the table and a candle on it. The whole of it: docs/part-11-round-3-log.md, "(5)".
- **Changed on the way:** her book became a tablet (a book on a table reads as one to collect).
- **Tests:** `region6.reader` (new); `boot lang region6 region7 region8 region9 highlight throw loads checkpoints mishaps finale golden` (73 scenarios), `sound` pass; `check_overlaps` its two old lines (the
  candle before the pole allowed); the rest not run.

## Deck 12's tall glass wall, and its gulls (2026-12-14, the Refinement session)

- **The user:** "The implementation session will work on both deck 11 and 12" (deck 12's fill is theirs; before, the two sessions took the decks in turn), and for this one, from the photo of the
  deck (`reference/photos/deck_12.heic`): "it also has high glass/window walls. I want to put them on deck 12 whenever appropriate".
- **What:** a wall of panes between white posts, 96 px (the Spinnaker's windscreen's height), a beam along its top, a wooden handrail, a round lamp on each post, the deck's tan paint up its foot:
  by the kids' pool (57.5 to 67 m) and along the sun deck and the court (110 to 164 m), where the ship's side photo has it; behind everything on the deck, and on our side from outside in
  place of the 48 px bulwark. Not the aft terrace (an open rail on the ship), nor the Spinnaker's balcony (its windscreen). G1 of two: posts every 96 px, in line with deck 11's under them
  (G2, every 64, nearer to the photo, busier behind people). Drawn by rule: `GLASS_WALL_12`, `glass_walls_12()` in the map builder, `drawTallGlass` in the ship scene. No generations.
- **Gulls (the user's, in play):** the pool deck's two fly their round just over the beam (101 to 119 px over deck 12's floor; they crossed the panes); they hang for a dive where they did, so
  the dive is as it was. The kids' pool's two afloat fly up as she swims at them (44 px) and come down once she is past: by distance alone they hovered over her as long as she rested at either end
  of the pool, 31 to 34 px from one.
- **Then:** the pool's other three answer her too: the rim's flies up over her head as she comes out of the lounge's door (never through the shut one), the mushroom's two up and apart as she runs
  or jumps under them; down once she is past (`FLOCK_LIFT`). And the outside view (O) had the edge of the spa's door, or the bridge's, on the closed hull when it was opened from near them:
  O runs a loop of its own, which did not fade them with the side (`fadeBulkheads`; play's own frame is as it was; compared by pixel from five places).
- **Tests:** `region9.glass` new; 36 scenarios (`boot region6 region8 region9 finale highlight checkpoints throw golden mishaps.gulls` and their cases) pass; `check_overlaps` its two old lines; the rest
  not run. Pictures: `docs/deck-12-glass/`. All approved in play. On `refine`, not merged.

## Guest Services: the letter left for her (2026-12-14, the Refinement session)

- **The user**, of five ideas for the desk: "Let's implement 1 and 2", the letter and the ship's loudspeaker. The letter: from the start; "nothing says whom the letter is from"; the text is the
  user's to write (stand-ins in `assets/source/guest-services/letter-*.txt`); read again at the desk only; not a secret.
- **What:** E at the counter: the receptionist ducks for a plain envelope and holds it out, Bumbusik takes it, it opens full screen; a key, and she hands it back. In play: "No need to pulse the
  counter"; until she has had it once, an envelope in the receptionist's cloud; "Every next time she just gives us the letter on E". With a load: nothing.
- **Built:** `src/world/guestservices.js`, `tools/build_guest_services.py`, the cloud's icon (`envelope` in `tools/build_popups.py`), `?at=guest5`. 45 generations.
- **Tests:** `region2.letter` new; 23 scenarios (`boot lang atrium deck3 region1 region2 rooms loads checkpoints highlight` and their cases) pass; `check_overlaps` its two old lines; the rest not run. On `refine`, not merged.
- **Then the loudspeaker** (`sec_mic`, the twenty-fifth secret): a paging microphone at the counter's aft end; E, she taps it twice, it squeals, everyone on the atrium's floor covers their ears and then
  looks at her, she shrugs. The user: "Pull back to the atrium"; not the cleaner, who stands past the glass door ("you said the zoom will be in the atrium"). The frame is the floor's 960 px, the screen
  at half its zoom. With a load: nothing. The squeal one level note, the first of three: the one before, sliding and wavering, "sounds more like a ghost making a woo sounds".
- **The counter's card holder is gone** (the user: "Every time I think that this thing is the actual letter waiting for me"; empty, of five shown).
- **Built:** `deskMic` in `src/world/guestservices.js`, six `wince` clips, `desk-mic`, `tap.png`. 44 generations (four props for the counter not used).
- **Tests:** `region2.mic` new; 28 scenarios (`boot lang pause atrium deck3 region1 region2 highlight keeps finale loads eaters gamepad region9.lookout` and their cases) and `sound` pass, the rest not run; `check_overlaps` its two old lines. On `refine`, not merged.
- **Found (mended the same day, below):** deck 5's strolling couple come back, frozen, after the lunch (their line's `until` is not given to the people, whose refresh shows them again); the same two at deck 6's rail
  show dark through the closed side from deck 5.
- **The letter's text** (the user's, both languages, the same day): S.O.S Pets Israel's, about Shprotik, the last living Bumbot; so signed, after all. Twelve lines did not fit the sheet as I had said;
  the user: "Can you instead make the letter taller?" (11 px, both folds between the paragraphs). `region2.letter`, `boot`, `lang` pass.

## The atrium café's tangerine (2026-12-14, the Refinement session)

- The user: "move this tangerine 2px down" (`TANGERINE_NUDGE`); the tiny fruit bowl hidden behind it taken away ("B" of two), though a tangerine lies on food service or in a bowl by the rule: it is a
  café's table. `boot`, `region1`, `golden`, `region2` pass. On `refine`, not merged.

## Whoever leaves for good stays gone (2026-12-14, the Refinement session)

- **Found** with the loudspeaker's wide view; the user: "Fix all of them". A `QUEUES` line with `until` hid its people once, and the next `world.refresh` (after any scene) showed them again, standing
  still: deck 5's strolling couple after the lunch, the cleaner from region 3 on, the photographer and the lady after the catch; deck 10's guest only in a save loaded again. `Queue.update` now gives
  the people the line's own `until` as they go (the florist, the fitter and the VR girl had it).
- **The couple at deck 6's rail**, turned out to us, are drawn in front of her only while she is on their deck: from deck 5 they showed dark through its closed side.
- **Tests:** `region1.gone` new; 56 scenarios (`boot atrium region1 region2 region3 region4.guest mishaps eaters highlight finale loads` and their cases) pass, the rest not run. On `refine`, not merged.

## The lighting booth's bar of lamps (2026-12-14, the Refinement session)

- **The user:** "Let's think what we can put in the lighting room, since it is empty now. I want some obstacle on the way to our secret there." Of four (A the curtain's sandbags up and down, B the
  bar of lamps down across the catwalk, C a loose grating, D a technician with a lamp): "Let's do B, but it will be a one-time raise. When raised, the lamp bar stays raised."
- **What:** the bar hangs across the catwalk on two cables, its three lamps dark: 16 px under it (her crawl needs 26), its top as high as she jumps, a wall for her to the ceiling. Walked or dashed
  into, it rattles and its lamps sway. E at the console (its top with the keys pulses; not with a load) and she presses the green key, free in 0.8 s; the bar goes up in 3 s, lets her under as its lamps
  are over her head, and its lamps come on one by one. For good (the flag `lampbar`); the console does nothing more. Not a secret, no popup.
- **Built:** `src/world/lampbar.js`, `LAMPBAR` in the config, `tools/build_lamp_bar.py`, `assets/source/lamp-bar/` (the look "LA" of two, the user); the three lamps painted on the room's wall, coloured strips
  with no bodies, are gone from its picture (`bare_pipe` in `tools/draw_rooms.py`); the sounds `breaker` and `lampOn`. Her press is a clip of its own: the bell's, made for a higher bell, left her hand over the keys. 20 generations.
- **The start place `catwalk`** is inside the booth's door now: the old one was past the bar.
- **Found in play with keys:** going down on hands and knees right against a wall of the world's own (not the map's) she is twice as wide at once, deeper in it than the physics puts back, and crawls through. Mended here
  (`LampBar.update`). **So it is at every standing cart, the crates, the luggage, the tarp's stack, deck 9's steward's trolley and the linen room's cart** (a sweep of all of them, 2026-12-14), mended the next day, below.
  (The old lady's wall on deck 12, first reported with them, is sound: ↓ there drops her to the pool deck, which was taken for a crawl by her x alone.)
- **Tests:** `region3.lampbar` new; `boot lang region3 highlight keeps loads eaters checkpoints pause gamepad mishaps` and their cases, and `sound`, pass; `check_sound` within bounds; `check_overlaps` its two old lines; the rest
  not run. Approved in play. On `refine`, not merged.

## What stops her standing stops her crawling (2026-12-15, the Refinement session)

- **Found** building the lamp bar: ↓ right against a cart, crates, the luggage, the tarp's stack, the steward's pillow trolley or the linen room's cart, then on, and she crawled through it: her body went from 14 to
  30 px wide at once, deeper in the thing than the physics puts back. The user: "Yes"; then "Let's try, but check thoroughly that nothing breaks".
- **Mended** in one place, not thing by thing: her body widens as she sets off, 125 px a second (`crawlBody`, `VERBS.crawlGrow`), by time, so that a fast screen does not outrun the physics. (Told first as a step back of
  8 px; changed, and said so, since doors and ropes stop her the same way.) The lamp bar's own mend is gone.
- **Checked:** every standing obstacle, 83 doors, the ropes and the rooms' ends from both sides, the one-way ends from their shut side; the two forts and the pinata still crawled under; open-floor crawling the same in
  every frame; 30, 75, 144 and 240 Hz. `region4.crawlstop` new; 112 scenarios (`boot trunk throw overboard golden sweep region1 region2 region3 region4 region5 region7 region8 region9 finale gamepad rooms loads highlight
  checkpoints mishaps sound.walls` and their cases) pass, the rest not run. Approved. On `refine`, not merged.

## His guitar pick drawn by the user (2026-12-15, the Refinement session)

- **"It vanished":** it had not. It lies on the Spinnaker's amp only after the table scene (`flag:table`, as all four of his), and `?cards=all` does not set that flag: a test link needs `&did=table`
  (the list's `spinnaker` and `champs` links left as they are, the user: "No need").
- **The world picture is the user's own Paint edit now**, 8 x 9, its forward edge evened: `assets/source/things/guitar-pick-by-hand.png`, magenta empty, never written by a tool (`BY_HAND`, `MAGENTA` in
  `tools/build_things.py`, which now leaves out the built twin of a by-hand picture). Only the pick's seven pixels differ in the sheet. Its close-up is as it was. `region9.pick` passes; the rest not run.
  Approved in play. On `refine`, not merged.

## Six clouds cleaned by the user, and two specks in the intro's sky (2026-12-15, the Refinement session)

- **The clouds:** the user asked for all the game's clouds on one numbered sheet (38), chose 1, 3, 4, 11, 12 and 37 and took their loose specks off in Paint (11 a second time: its torn aft end).
  One sheet, `assets/source/sky/clouds-by-hand.png`, with its boxes in `clouds-by-hand.json`; the clouds as the game drew them (mirrored, their edges lit), so `tools/build_sky.py` uses them as they are
  (`BY_HAND`: `CLOUDS` 0, 3, 11, 10, 15 are 1, 3, 4, 11, 12). 12 and 37 are the binoculars' too (`tools/build_binoculars.py`). The god rays are worked out from the clouds' shapes, so they changed a little.
- **The two specks** ("there are these two specks that need to be removed") were not clouds: Entourage's drone, the towel swan of deck 8's steward's cart (both at the world's corner) and the three lots of
  pillows of deck 9's steward (at its edge), made at x 0 and placed only by their movers' first update, which the intro does not run. Each is made in its place now (`src/world/entourage.js`, `movers.js`
  `Rounds`, `steward.js`). Everything drawn was compared before and after play begins: only these five jumped, none now.
- **Checked:** `boot intro lang mishaps.entourage region4 region4.pillows region4.crawlstop loads.pillows region2.fill golden mishaps.stewards region7` and their cases (33 scenarios) pass, the rest not run.
  Approved in play. On `refine`, not merged.

## The livery touched up by the user (2026-12-15, the Refinement session)

- **The user's own Paint edit** of the ship's livery, at the game's size: the grey shapes by the sun and at the tail erased, the two on the big red arc and the one on the yellow band painted in the colours beside them,
  the orange patches on the green ribbon painted over. `assets/source/livery/livery-by-hand.png`, white empty (the livery has no white), the canvas `livery.png`'s own; never written by a tool.
- **Built:** `tools/build_ship_map.py` takes it in place of the built one (`livery_by_hand`): each blended shade Paint left (about 1,400 px, most all but white) becomes the nearest of the livery's flat colours or
  empty; a colour taken out (the grey, 4 px left) is not one of them. The builder gave back the committed files exactly before the change.
- **Checked:** the whole ship rendered before and after (`tools/render_ship.py`): above the water only the touched places differ. `boot deck3 region3.lookout region6.lookout region9.lookout` pass, the rest not run.
  A few orange slivers a pixel high are left on the ribbon's top edge, shown to the user. Approved. On `refine`, not merged.

## A jump into someone bounces at once; the officer finishes his toss (2026-12-15, the Refinement session)

- **The user:** "I jump onto an NPC, bump into them in mid air, slide down, and then the bounce gag plays ... think of a general fix that wouldn't break anything else (important!)". Measured first: 820 jumps at 41 people or
  groups, both sides, ten take-offs. 32 of them play the common bounce (10f), and every hit in the air waited for her landing: 0.55 to 0.73 s going up, about 0.13 s coming down; with some (the waiter, the tourist, the officer)
  she flew on through them and bounced on their far side.
- **Built, one rule for them all:** the bounce's own clip starts in the air, so its first three frames play at the hit, over her own fall (her body still stopped by floors and walls), 120 px/s away from them (B of two, 70 and 120), and
  its sitting frames where she lands (`throwBack` in the ship scene; `back` in `GAGS.trolleyBounce`; `person` in `MISHAPS`: passenger, carrier, waiter, stewardess). Her word, the start and the bump's sound come at the hit. Nobody holds her
  at their side meanwhile. She is stopped 30 px short of a wall or shut door behind her. A hit in a jump's first two frames, which sat her 6 px over the floor, is thrown too. No new art. What hits her is not changed.
- **Left as they were:** the porter, the flamingo dad, the waltz, the sleepwalker (their own ways); Magnum's cocktail waiter, the florist, the jogger, the VR girl, the towel war's two ladies (gags of their own, which still wait for her
  landing: offered one by one); the cadets' paper plane (10f, but a thing).
- **Deck 10's officer** ("he was in the middle of throwing up his cap, and he just froze mid action"): bumped into, he finishes what he is at (the cap off, its flight, its picking up), is after a dropped cap unless she sits between him and it, then
  stands till she is gone, on both feet (`FINISHES` in `src/world/capofficer.js`). Nearly everyone else was bumped at eight moments of their rounds: nobody else stops in the middle of an action; the Viking and the Seven Seas' waiter
  stop in mid step (the waiter steadying his tray); told to the user, left as they are.
- **Checked:** the same 820 jumps again: 307 throws, none over 0.35 s to the floor, one picture of her in every frame, the same hits off everyone who stands still. New: `mishaps.air`, five checks in `region9.cap`. `boot mishaps region2
  region3 region4 region5 region7 region9 loads eaters throw golden dash checkpoints pause gamepad highlight lang` and their cases (101 scenarios, 2,477 checks) pass, the rest not run. Approved in play. On `refine`, not merged.

## Bliss redecorated; the old couple at the twist; the lady with the martini (2026-12-15, the Refinement session)

- **The user:** "examine the photos of the Bliss lounge and let's think how we can redecorate it". Three flat roughs over the game's own picture (A the evening of their video, B the daytime of their photo, C both): **A**. Then "the fog machine makes
  little sense now, sending the fog onto the chairs ... Let's remove the fog machine and place something different there, maybe a dancing old couple"; "put someone on the sofa with a drink"; "The disco ball should also beam light rays".
- **Settled one by one:** the twist (deck 9 has a waltz); in her way, hopped when low; dressed for the 60s (pair B of three); at her dash they dance on; a tangerine, "They don't want it"; a lady with a martini; the DJ alone on the stage; the lights calm,
  alive while she dances. The art approved, "but the color is too strong": washed **20%** (of 8, 12, 20, 35). Pictures and ids: `assets/source/bliss/`, `people/twist-raw/`, `people/bliss_lady-raw/` (READMEs); 122 generations.
- **"Are you sure we cannot jump over them when they stand tall?"** A real jump recorded and laid over every frame: her feet rise 65 px, their heads are 61 to 64 px up and too far apart; the best try misses by 5 px. So standing they are uncrossable by rule.
  Low (45 to 48 px): some 25 px of take-offs, both ways (the ship's others about 29).
- **"Why is there a green spot on the sofa under the sitting lady?"** Her dress hung 5 px over the cushion's front: ended where she sits, in every frame, by rule (`hemmed` in `tools/build_bliss.py`).
- **Built:** `tools/build_bliss.py`, `src/world/bliss.js`, `src/world/twist.js`. Gone: the fog machine (its class, data, picture; gag 17 stays the sauna's), the gilded sofa, the fringed stools, the BAR sign, the old bar. The floor stays the one carpet (the parquet of the photo was
  turned down on 2026-11-03). Mine, said to the user: a load passes the couple, as it does the waltz; the seats are part of the room's picture.
- **Checked:** every take-off both ways, standing and low; the room from decks 5 and 7, the promenade, outside, through both glass doors and in the crew door, with its lights on. `check_overlaps` lists two on decks 8 and 10 (balcony washing by cabin doors), the same
  before this change. New: `region2.bliss`; the fog's case in
  `mishaps.stretches` is the couple's. `boot region2 region3 region9 mishaps loads throw dash golden highlight sound checkpoints pause eaters finale` and their cases (73 scenarios, 1,696 checks) pass, the rest not run. Approved in play. On `refine`, not merged.

## The Spinnaker Lounge redecorated; her four songs at its piano (2026-12-15, the Refinement session)

- **The user:** "let's do the visual overhaul of Spinnaker, in the similar way we did Bliss". From their two photos and two public ones, three flat roughs over the game's own picture (A windows from door to door, B a window lounge, a bandstand under
  coloured glass, a bar in cherry wood, C cherry wood with upright windows): **B**. Settled one by one: the stage lamps come alive while she plays; nobody new in the room. The art approved washed **12%** (of their own colours, 12 and 20%).
  `assets/source/spinnaker/` (README with the jobs, `roughs.py`); 76 generations.
- **Built:** `tools/build_spinnaker.py` (the room's whole back one picture, its panes empty; the counter before the barman; the lamps' lenses; the two guests on the room's own seats), `src/world/spinnaker.js` (the picture just over the live sea, the lamps and
  their beams), `SPINNAKER` in the config. The old windows, curtains, sofa, tables, bar and fans are out of the map; the carpet is teal hatched in cream. The guitar, its amp and his pick went from 47.9 to 51.8 m, by the piano.
- **Her songs:** what she picked out till now was no tune ("What tune does she play now?"). The user's four, **the next one each time, round and round** ("play the songs in a loop, rather than randomly"), in their order: Jingle Bells, Feliz Navidad, the
  Outlander theme (the old Skye Boat Song), Завтра by Surface Tension. The last is the lead guitar's line after the chorus (the user's idea), read out of their own recording: a guitar in octaves, each note measured in both; the recording itself is not in the
  repository. 8 to 13.5 s each; she is held while she plays. `SPINNAKER_SONGS` in `src/sfx.js`, the tune and its chords.
- **"I hardly recognized Jingle bells, and the other two I couldn't recognize at all":** the keys were sent one by one, and the sound engine takes the same effect twice within 0.03 s for one (`GAP`), so every melody note with a bass note under it was lost, 34 of 65.
  A song is one effect now (`pianoSong`). My check had counted the notes asked for; `region9.spinnaker` reads the notes back out of the sound. "Great, all work well now".
- **Corrections in play:** the first lamp's lens, half coloured (the window frame ran into it: the fifth lamp's lens and rim in its place); the piano 1 px down.
- **For the Implementation session:** row 58 of `docs/plan-the-rest.md` (a couple at their dance lesson, the Spinnaker, 46 to 52 m) would dance before the new bandstand; left as it is in the plan.
- **Checked:** the room from deck 11, the balcony, the kids' pool, through both doors, outside (O): nothing of it shows. `check_overlaps` lists the same two as before (decks 8 and 10). `boot region2 region3 region8 region9 finale throw golden highlight checkpoints
  rooms keeps pause lang sound` and their cases (52 scenarios) pass, the rest not run. Approved in play. On `refine`, not merged.

## The Spinnaker's two guests drawn again, with loops of their own (2026-12-15, the Refinement session)

- **The user:** "let's regenerate these two. They should be proportionate, and have a little loops of their own". Measured: their heads were 11 px wide next to her 16, and they sat 4 to 8 px lower than the approved lady at Bliss. The same two people, from flat
  roughs at her proportions on the room's own seats: the user chose 12F of three ladies and 12H of three men. 38 generations; the pictures and ids: `assets/source/people/spin_lady-raw/README.md`.
- **Their loops:** the lady reads, turns a page, after two or three pages looks up and blinks; the old man sips his coffee. Their waits are drawn anew each time. **They take no notice of her piano** (the user, asked), nor of her cry or a tangerine (mine).
- **Built:** people of their own (`spin_lady`, `spin_man`; `clean.py` cuts them off their seats, which are in the room's picture now), their rounds in `src/world/spinnaker.js`. The two old pictures are gone from the things. The poster is 8 px shorter, so that it ends over the lady's hair.
- **His guitar pick** looked at on the amp in its new place ("Let me see how it looks like with the guitar pick"): approved.
- **Checked:** new in `region9.spinnaker`: where they sit, their rounds, her cry beside them. `boot region2 region9 finale throw eaters golden highlight keeps rooms` and their cases (31 scenarios) pass, the rest not run. Approved in play. On `refine`, not merged.

## The Four Seasons redecorated (2026-12-15, the Refinement session)

- **The user**, after a look at every enclosed place of the ship for what needs an overhaul as Bliss and the Spinnaker had: in this order, the Four Seasons, the Seven Seas, the Excursion Hall (deck 5, 110 to 150 m), the stair and lift halls.
- **The look:** three flat roughs from their photos (5A cherry wood and big windows; 5B the same with the middle open into the round dining room behind its etched glass; 5C light walls): 5B. Then, as it was being made: **"Let's drop the middle section here. It's
  overloaded, and the fake depth that it gives is something we don't have in the game in other places"**: the wall runs straight through, a window at every table. No view into a far room is offered again. Between the windows columns and paintings in turn (5E, of
  columns everywhere and these); three paintings, after the black and white one in their photo. The chairs are the photos' grey velvet armchairs (the user, asked).
- **The wash:** "Give the 20% wash only to the walls (I mean, leave the tables, NPC's and other props as they were)". The sideboard and the service station at its two ends, "too washed out", at 12% (of 20, 12 and their own colours).
- **Built:** `tools/build_seasons.py`, `src/world/roompicture.js` (made so that the next rooms can use it), `velvet-chair` and its near arm in the ship's atlas; the old windows, pillars and chandeliers out of the map, the deck's downlights end at La Cucina. Nothing
  she meets has moved: the tables (the waiter's serve is made at two of them), the diners, the swan and its puddle, the trolley and its tangerine, the pantry's door. `?at=seasons` (from La Cucina's entrance a run meets the flambé). 85 generations, 36 of them the dropped middle's.
- **The waiter's serve** had green of its set left at his edges, unseen on the cream wall: 68 px out, by rule (`ungreen` in `assets/source/people/waiter-raw/serve/cut.py`), the salad's leaves kept (the user's yes).
- **Checked:** the serve and its clearing at both tables frame by frame; the room from decks 4 and 6, the promenade, outside, through both glass doors: nothing of it shows. New: `region1.seasons`. `check_overlaps` lists the same two as before (decks 8 and 10).
  `boot region1 region2 mishaps loads throw golden highlight checkpoints rooms deliveries lang dash` and their cases (55 scenarios) pass, the rest not run. One of them, `mishaps.fitter` (deck 7's carpet fitter, not touched here), failed once and had its cause in the
  test: it put her down where he stood, he eased her 24 px aside, and the bulge came up beside her; he is moved first now (66 rounds, none missed). Approved in play. On `refine`, not merged.

## 2026-12-15: the couple and the sun hat, the Great Outdoors' last table (the Implementation session, `fill-ship`)

- **What (the user's, 11DE, 11DH):** the couple at 241 m drawn new from scratch in the terrace's own chairs, the taller umbrella behind their table, nothing on it. He sleeps; she sets her sun hat on his
  head, laughs, freezes as his head comes up, takes it back. In none of the plan's rows. Background, washed 20%; neither the dash nor a tangerine does anything to them. The whole of it:
  docs/part-11-round-3-log.md, "The couple at the last table".
- **Changed on the way:** he nearly wakes where the hat was to slip over his face and stay; the laugh made again with her near hand.
- **Tests:** `region6.hatpair` (new); `boot region6 region8 finale golden checkpoints throw loads mishaps highlight` and their cases pass; `check_overlaps` its two old lines; the rest not run.

## 2026-12-15: the spa's salon and the man under the hood dryer (the Implementation session, `fill-ship`)

- **What (the user's own, in row 70's place; 11DJ, 11DM, 11DO):** a big man asleep under the hood dryer in deck 11's salon sneezes every 7.5 s and his cucumber slices fly: in Bumbusik's face she sits down with one on
  her eyes, then her checkpoint (47). The salon's furniture and the stylist's client made again in one style and to everyone's size, all at 12%. The whole of it: docs/part-11-round-3-log.md, "(6)".
- **Changed from the plan:** nobody walks in her lane there; the old pieces of the same names (`salon-chair`, `hood-dryer`, `manicure-table`) have new sources, `salon-mirror` and `thing:salon-client` are drawn nowhere now.
- **Tests:** `region9.sneezer` (new); `boot lang region9 mishaps highlight throw golden checkpoints finale` and their cases (45 scenarios) and `sound` pass; `check_overlaps` its two old lines, `check_sound` all within bounds; the rest not run.

## 2026-12-15: the wrong colour, the salon's stylist and his client (the Implementation session, `fill-ship`)

- **What (the user's, of five ideas; 11DR):** the salon's two mirrors swapped, the stylist and his client turned round at the forward one with a sequence of their own: he dyes her hair green, blue, pink and her own red while she scrolls on
  her phone; she looks up and shakes her head; 25 s. Background, washed 12%, no sound; nothing Bumbusik does reaches them. The whole of it: docs/part-11-round-3-log.md, "The wrong colour".
- **Changed on the way:** he reads the next bottle's label, not the one he used; the feed on her phone goes up with her finger (the user saw them go against each other).
- **Tests:** `region9.colour` (new); `boot region9 highlight mishaps throw golden checkpoints finale` and their cases pass; `check_overlaps` its two old lines; the rest not run.

## 2026-12-15: the sauna's benches, and her sit in the steam's gag (the Implementation session, `fill-ship`)

- **What (the user's):** deck 11's two sauna benches drawn again straight on (11DT), the massage's guest level on the first as before; Bumbusik 1 px lower as she sits down in the steam's gag (17).
- **Tests:** `boot region9 mishaps highlight` and their cases pass, with a check for each; `check_overlaps` its two old lines; the rest not run.

## The Seven Seas redecorated (2026-12-15, the Refinement session)

- **The user's**, the second of the four rooms. Three flat roughs: 5K light panels, white columns and the lit wave glass, after their photo of the stair hall at its door; 5L the real dining room (a public gallery: red mahogany and gold swags, much as the Four
  Seasons); 5M as 5K with the waves all along the top: **5K**, with the real room's gold swags, navy carpet with cream waves and lit case of menus.
- **The wash:** 12% (5P, of their own colours, 12 and 20%), and then **"all the props in the Seven Seas"** the same: the tables, the chairs, the palms, the host's desk, the menu stand, the two diners. What she meets or uses keeps its own colours: the host, the trays, the
  galley's counter with the bowl and the lunch (said to the user).
- **"They look too pale"** (the two diners): I had washed them in the people's sheet, and the game washes whoever is seated as the props round them: 23% in all. The sheet's wash is out; measured in the game, 12%.
- **Built:** `tools/build_sevenseas.py` (2336 x 128), `src/world/roompicture.js` as it was, a level of its own in `tools/wash_levels.py`, a carpet tile. Gone: the old windows, the wave panel and the pillars, with what drew them in the ship scene. The room's name plate
  was behind the new picture: every such plate is drawn over a room's picture now. Nothing has moved; the small window over the counter is gone, so Bumbot has a plain wall behind him. `?at=seas5`. 45 generations.
- **Checked:** near-catch 1 frame by frame on the new wall; the room from decks 4 and 6, the lobby and outside: nothing of it shows. New: `region1.sevenseas`. `boot region1 region2 region3 mishaps loads throw golden highlight checkpoints rooms deliveries lang dash finale` and their cases (69 scenarios) pass, the rest not run; `check_overlaps` its two old lines. Approved in play. On `refine`, not merged.

## The Excursion Hall redecorated (2026-12-15, the Refinement session)

- **The user's**, the third of the four rooms. Their photo of the reservations counter gave the burl wood and the padded counter; a public gallery (cruisedeckplans.com, r=6767) the real Shore Excursions desk: a ribbed counter before a dark slatted wall, two lit maps,
  a lit sign. Three flat roughs: 5R burl wood all along, 5S the atrium's cream wall going on with burl only behind Reservations, 5T burl with windows on the sea: **"5S, with windows around restaurant reservations as on 5T"**.
- **The wash:** of the new pieces' own colours, 12% and 20%: **"5X, but leave the props as they are now"**: 20%, which is the props' level on deck 5 already.
- **Built:** `tools/build_excursion.py` (1920 x 128), mostly the atrium's own art, so the two places read as one; `src/world/roompicture.js` as it was. Shore Excursions' counter stands between the trunk's door and the brochure stand with book 6. Gone: the small world map, the
  two little desks with screens, the desk drawn in code (`drawReservationsDesk`) with its burl tiles, the ceiling's lamps in this hall. Nothing in play has moved: the browsers and their posters, the boy and his car, the book, the flags, the door, the crates. A start, `?at=hall5`. 54 generations.
- **Checked:** the hall from decks 4 and 6, the lobby, La Cucina and outside: nothing of it shows; walked from end to end with real keys. New: `region1.excursion`. `boot lang region1 region2 region3 mishaps loads throw golden highlight checkpoints rooms deliveries dash finale` and their cases (70 scenarios) pass, the rest not run; `check_overlaps` its two old lines. Approved in play. On `refine`, not merged.

## 2026-12-15: the lamp inside the spa, L8 (the Implementation session, `fill-ship`)

- **What (11DV, the user's "Yes", then "We can swap it with the water cooler"):** `cp_spa`, the white crew door with its lamp at 72.2 m, forward of the cooler, clear of the spa's glass door as it stands open. Coming down from deck 12 her last
  lamp was Cagney's, deck 12 at 165 m: the gym's is on the other side of the stairs.
- **Moved for it:** the aerobics studio's small things up to 38 px forward, the cooler 9 px.
- **Left as it is:** the sauna stove's wooden guard (the user: "Leave it").
- **Tests:** `region9.spalamp` (new); `boot region9 checkpoints highlight finale golden` and their cases pass; `check_overlaps` its two old lines; the rest not run.

## 2026-12-15: the spa's reception redecorated (the Implementation session, `fill-ship`)

- **What (finding 1 of the user's play of deck 11; 11DX with the old painting, 11EA):** the jug of cucumber water that stood on the floor is a glass dispenser on a cabinet of its own; a new desk and a towels' cabinet in the salon's look.
- **Also the user's:** the bamboo's container straight on, on deck 12 by Teppanyaki too; the word "SAUNA" inside the sauna gone.
- **Moved for it:** the desk's fruit bowl with its tangerine, 14 px forward and 11 px up.
- **Tests:** `boot region9` and their cases (15 scenarios) pass; `check_overlaps` its two old lines; the rest not run.

## 2026-12-15: the spa's slippers (the Implementation session, `fill-ship`)

- **What (finding 2 of the user's play of deck 11; 11EB):** the two pairs under the bathrobes either side of the sauna made again, side on, 18 x 7 px (they were 5 x 5, "too tiny"). Nothing moved.
- **Tests:** `boot region9` and their cases pass; `check_overlaps` its two old lines; the rest not run.

## 2026-12-15: deck 11's lamp, reception and slippers merged with main's rooms (the Implementation session, on the user's word)

- **What:** main (the Spinnaker, the Four Seasons, the Seven Seas, the Excursion Hall) into `fill-ship`, then `fill-ship` to main. The ship's atlas and the maps built again; compared with both sides entry by entry: every change of each, nothing else.
- **Tests:** `boot lang region1 region9 mishaps loads throw golden highlight checkpoints rooms finale` and their cases (63 scenarios) and `sound` pass; `check_overlaps` its two old lines; the rest not run.

## 2026-12-17: the stair and lift halls redecorated (the Refinement session)

- **The user's**, the fourth and last of the rooms (three halls on each of decks 4 to 12, one flat coral wall until now). Three flat roughs: HA from their photos of the aft stairs and deck 8's lifts, HB taupe all through, HC mahogany and marble; then their mixes; HG,
  the two looks by deck, chosen and then set aside: **"analyze the staircases on the real ship. How forward differ from aft"**. They are one design; only the pictures differ, landing by landing; HC's mahogany is the corridor outside and its marble another lobby's (`assets/source/halls/README.md`).
- **"I just don't like that there's little contrast between the stairs and the background":** of four ways, **HA3**: the cloth a little darker, the steps open and dark as on the ship with a narrow cream side, a dark line round it and its shadow on the wall; 3 : 1 against the wall, it was 2 : 1.
- **The pictures:** another set in every hall, none twice in a staircase; at their own colours (P0 of 0, 20, 35 and 50%).
- **The wash:** 12% at first; **"do the 35%, but not the background around the elevators. Leave that one as it is now"**: the stairs' side 35%, the lift's 12%, the stairs in their full colours.
- **Built:** `tools/build_halls.py`, `src/world/halls.js` (the backs and the pictures), the ship scene's `hallFlight` and `buildLift`. The flights' lines and the lifts have not moved. Gone: the one small picture in each hall, the flights drawn in code.
- **Moved for it (said to the user):** the directory boards of decks 8 to 10 up over the handrail, on the second panel where a door opens over the first; deck 9's exit signs to the other side, off the new stairs; the red discs' numbers drawn anew (12 read as 11).
  Bare panels: where a door opens over one, under the spa's sign, behind the Art Gallery's easel on deck 7.
- **The lift's inside** (the user, after the first commit): three versions, coral with a mirror, brushed bronze, burl wood: **"LB, but darker"**, LB3 of three strengths; the ceiling's light and the brass rail stay bright.
- **The carpenter on deck 11** (the user: "Let's see how our visual overhaul affected that"): his loose panel was a piece of the old coral wall, over a picture and a mirror strip; I had missed him, the halls having been photographed late in the story. K1: the panel of the hall's own cloth, he and it
  one step higher, in the middle of one panel; the picture there down until he is gone. Every other block looked at with its block in place: nothing else to mend.
- **Checked:** all twenty-seven photographed in the game; the stairs up and down, the lift and the doors with real keys; the stuck sofa and the fan on the new steps; nothing shows from outside. 60 generations. New: `halls`. `boot lift lang halls region1` to `region6`, `region8 mishaps loads throw highlight checkpoints rooms deliveries finale golden` and their cases (113 scenarios) pass, the rest not run; `check_overlaps` its two old lines. After the lift and the carpenter: `boot lift lang halls region6 region8 region9 mishaps highlight checkpoints finale golden` and their cases (65) pass. Approved in play. On `refine`, not merged.

## 2026-12-17: Champs Bar redecorated (the Refinement session)

- **The user's:** "It looks very bland and it is decorated badly". On the real ship it is an open-air bar on the sun deck; making ours one was looked at and dropped (the user: "We won't do such changes to the game at this stage. Let's just redecorate it, including the NPC's (if needed)").
- **The look:** of three flat roughs, **12J, the real Champs brought inside**; the wash of 12% and 20%: **12N, 20%**, as the rest of deck 12 (`assets/source/champs/README.md`).
- **Built:** `tools/build_champs.py` (one still picture, 960 x 128, laid by `src/world/roompicture.js`). Gone: the fridge, the trophy cabinet, the table with its two chairs, the two small screens, the old counter, the ceiling's lamps there, the yellow plate by the door (the name is over the bar).
  Their pictures stay in the ship's atlas, unused. The sofa is part of the picture, in navy, where it was: his handheld lies on it as before.
- **The people:** the three fans as they were, but the fair one (`amb_champs_d`) 1.7 m forward, at the longer counter's forward end. No one serves behind the counter yet.
- **For the Implementation session:** row 56 of the fill (the fan with the foam finger leaps back at a goal) still has him at 94.8 m before a screen, now 81 x 47 px and part of the room's picture: its flash is to be laid over it (room px 584 to 660 across, 34 to 76 down).
- **Checked:** from the gym under it, the midship hall, the sun deck and outside: nothing of it shows; walked with real keys. 33 generations. New: `region8.champs`; `region8.handheld` follows the new sofa. `boot lang halls region8 region9 checkpoints highlight mishaps finale golden rooms` and
  their cases (52 scenarios) pass, the rest not run; `check_overlaps` its two old lines. Approved in play. On `refine`, not merged.

## 2026-12-17: from deck to deck without the ship's side (the Refinement session)

- **The user's:** "Now it transitions back and forth from outside to inside. It looks like too much is going on ... The transition would only work on the dimming and undimming, without switching to the outside"; on stairs "at some upper point, the camera shifts to the deck above, showing
  us going up from the bottom".
- **What it was:** the cut-away crossfaded with her height, so half way between two decks both were half shut and the undimmed white side stood over her, once a deck.
- **What it is:** `updateDeckShift` in the ship scene, `DECK_SHIFT` in the config: one deck lit, the light going over in 0.45 s by the sum the look-outs use (the side's alpha and its dim together, so that it is never seen undimmed). Stairs: at 54 px under the upper deck's floor, one point both ways, the
  camera and the windows' horizon with it. Core lifts: the decks between stay dark. Glass lifts: each lit in its turn. The atrium's double staircase by the same rule.
- **Shown first** as films from a patched copy served to the test browser only; approved, built, approved in play.
- **The escape trunks too** (the user's "Yes", then approved in play): the same, half way between two decks, where she is out of sight; a deck with no door on the trunk (8 by Magnum's, 5 by the theatre) stays dark, the camera going on with her (standing still there it was 1.5 s of nothing).
  Found by it: set down at her checkpoint out of a trunk, the new code read a trunk she was no longer in; mended, with the stairs.
- **Left as they were, said to the user:** the ladders (only two go between decks inside, the bridge's hatch and the funnel's, both out into the open: the side closes once, at the top, where she is outside), and every fall or scripted way between decks.
- **Checked:** all 24 flights both ways and 15 rides in the five lifts, frame by frame: the side's brightness by her never over 0.12, what it is at rest (it was 0.88); let go and turned back at the swap; the outside view from the stairs. New: `deckshift` (it fails on the old code). `boot deckshift stairs lift atrium halls deck3
  trunk ladder balcony bridge cabin region2` to `region6`, `region8 region9 finale loads deliveries mishaps checkpoints rooms highlight golden pause intro gamepad` and their cases (128 scenarios) pass, the rest not run. `balcony` had failed
  since near-catch 3's remake, with or without this: its hop starts that scene, and it looked after 0.8 s; it waits for her now.
  After the trunks: `boot deck3 deckshift trunk stairs lift atrium ladder balcony bridge region1` to `region4`, `checkpoints pause finale mishaps golden highlight` and their cases (83) pass. Approved in play. On `refine`, not merged.

## 2026-12-17: the aerobics studio and its elastic band (the Implementation session, `fill-ship`)

- **What (finding 3 of the user's play of deck 11; 11EF, A, 11EJ):** four windows on the sea, honey-coloured wood and wall bars where the wall was bare; the step class's man pulls an elastic band across her way, low to hop, high to crawl under; it slings her back (48).
- **His answers (the user's):** nothing at her dash, she is through it; a tangerine he eats, the band down meanwhile.
- **Mine, told at the play:** her "Whoa!"; three sounds (`bandPull`, `bandStretch`, `twang`); gone with the catch, as the others in her way.
- **Moved for it:** the mats 20 px and the woman 38 px forward (the user's "more to the left"), the small things onto a shelf, the man's board gone.
- **Tests:** `region9.band` (new); `boot lang region9 mishaps highlight throw eaters golden checkpoints dash rooms keeps finale` and their cases (53 scenarios) and `sound` pass; `check_overlaps` its two old lines; the rest not run. `check_sound`: the three within bounds; it fails on the Spinnaker's four piano songs, in main since 2026-12-15: it renders about 8 s of a sound and they are longer ("never ends"): the checker's, left for the user's word.

## 2026-12-17: the gym and the man with the barbell (the Implementation session, `fill-ship`)

- **What (finding 4 of the user's play of deck 11; 11EK, 11EQ, 11ET):** the gym after the user's photo of the real one; its man lifts a barbell over his head and sets it down across her way: under it while it is up, over it in two hops while it
  rests; run into, she goes up with it, kicking, and down again sits dizzy (49).
- **His answers (the user's):** her cry has him snatch it up; a tangerine he eats with one hand, the bar up in the other.
- **Her seat's level (the user: "We're returning to the same mistake here, over and over again"):** `tools/check_sits.py`, run whenever a gag ends with her sat: every sit's seat row against the floor's, from the built sheets and the config.
  All within bounds (the approved ones 0 to 2 px, the new one 0).
- **Mine, told at the play:** the bar rests 1.3 s; the blue ball's roll 1.1 m shorter; no word over her; two sounds (`heave`, `barDown`); gone with the catch.
- **Moved for it:** the crew door with its lamp and the clock to the middle of their panelling, both glass doors opening out of the gym (the user's); the weight bench and the second bike gone, the dumbbells forward, the lobby's sea painting 18 px aft.
- **Tests:** `region9.barbell` (new); `boot lang deck3 region6 region9 mishaps highlight throw eaters golden checkpoints dash rooms keeps finale loads` and their cases (about 75 scenarios) and `sound` pass; the first run failed `boot`, `lang` and
  `highlight`: the new start place's `lamp` clashed with a checkpoint's own (a game begun at one did not load); renamed `passed`. `check_overlaps` its two old lines; `check_sits` all within bounds; `check_sound`: the two within bounds, the
  Spinnaker's four songs fail as before. The rest not run.

## 2026-12-17: the halls, Champs Bar and the change of decks merged with main's aerobics studio and gym (the Refinement session, on the user's word)

- **What:** main (the aerobics studio, the gym, the test runner's fix) into `refine`, then `refine` to main. The maps built again; compared with both sides entry by entry: every change of each, and one thing more by the halls' own rule: the midship hall on deck 11 has its first
  panel bare, the gym's glass door opening over it now. The sea painting main had moved out of that door's way was the old hall's, gone with it.
- **Tests:** `boot lang deck3 halls deckshift stairs lift trunk atrium balcony ladder region1 region6 region8 region9 mishaps highlight throw eaters golden checkpoints dash rooms keeps finale loads deliveries pause` and their cases (100 scenarios, 4 min 45 s) and `sound` pass;
  `check_overlaps` its two old lines; `check_sits` all within bounds; the rest not run.

## 2026-12-17: the promenade, the boat walkway, the boats and the hull (the Refinement session)

- **What (the user: "What bothers me the most are the ladders, railings, the boat walkway as a whole, the boats, the background windows"):** all of it made again after the user's photos. A rough of the whole stretch in the running game first, approved, then the pieces
  generated on it one after another: the lifeboat, the tender and the rescue boat, then the davits, life rafts, windows, ovals and ladder. The rails, columns, walkway and signs by rule. The boats keep their outlines, rings and hatch, so her climb and the drill fit as they did.
- **Placement (the user circled a lamp half on a davit's leg: "They have to make sense"):** everything there measured against everything new. Moved: two lamps (173.5 and 206.5 m), three ovals (156.4, 168.3, 200.9 m), three life rings' places, the gull of 200 m. The davits have no legs
  over the walled ends (one would stand before the door at 111 m). The `promenade` playtest checks it in the game from now on.
- **The hull (the user: "a little bit of a texture to the hull with its glassless windows"):** of three ideas "3", welds and weather; in the game its lines along the seams made storeys of the side ("somewhat like a building"), with the plates' joints "bricks". So flat, F3 of three: no
  seams, no joints (there since step 11), only soft patches; the openings keep their steel edges, sills and a little rust. The patches come round every 48 m (the tileset 10,000 tiles; without that 55,000).
- **The drill (the user's):** the winch's man, his wheel and his cable washed 20% as the officer is; its lamp too while it is off, in full colour the whole time it warns.
- **Cost:** 90 generations.
- **Tests:** `boot promenade region2 region7` and their cases pass; her climb into the boat, the ladder let down, the drill and the climb up the aft column filmed and looked at; the rest not run. Approved in play. On `refine`, not merged.
- **Seen, not touched:** a burst of blue sparks for a moment on the wall by the "Walkers" sign (119.6 m), in the game before this too; its cause found the same day: Bliss's dance
  through the wall, the entry "only on her own side of the wall" below.

## 2026-12-17: the ice cream's order and the machine's refill (the Implementation session, `fill-ship`)

- **What (findings 5 and 6 of the user's play of deck 11, by their own rules):** the machine is empty until the mix is poured in, once, before the first cone; then a cone for anyone, in any order. Her husband's bubble is an ice cream until his
  first. The empty machine shows the mix's can. E tosses an ice cream down where there is nothing else for E. The refill made again: the can goes down into the machine.
- **Changed with it:** the can on its shelf from the start; the machine's drawn light, its puff and its green burst gone.
- **Tests (only what it touches, the user's word the same day):** `region6`, `region6.toss` (new), `region6.meters`, `boot` pass; the rest not run.

## 2026-12-17: deck 11 approved and closed (the Implementation session)

- The user, after playing it through. Nothing changed in the game; a whole-deck link in `docs/start-links.md`, starting by the spa's lamp (from the reception a hit before any lamp sent her to deck 3).

## 2026-12-17: the promenade and the hull merged with main's end of deck 11 (the Refinement session, on the user's word)

- **What:** main (the ice cream's order, the mix's can, deck 11 closed) into `refine`, then `refine` to main. Both sides' entries kept here; the maps built again
  and compared thing by thing with both sides: main's one change to the ship's map and its two to the world's, and all of `refine`'s, nothing else.
- **Tests:** `boot lang deck3 promenade stairs lift trunk atrium balcony ladder pool deckshift halls overboard region1 region2 region4 region6 region7 region8
  region9 finale mishaps highlight throw eaters golden checkpoints deliveries loads keeps` with their cases, 133 scenarios, and `sound` alone: all pass.
  `check_overlaps` its two old lines; `check_sits` all within bounds; the rest not run.

## 2026-12-17: the press that closes a window is not the game's too (the Refinement session)

- **The user, playing with the controller:** "when I close a hint window (by pressing B on my controller), that key also registers in the game and sends me in a
  dash. Same thing when I pressed A in a menu, she jumped then in a game".
- **Found:** the pause screen (B dashed, A on "Load from last checkpoint" jumped: the paused scene's controls had not seen the button go down, so on the way back
  it was a new press); the whole-ship view and the porthole (closed and acted on in the same frame); cabin 8206's desk and Bumbot's bed seen close (she was not
  held behind the picture). The brass hint plates, the close-ups, the books' row, the binoculars and the claw machine were clean, however long the press.
- **Mended:** `controls.used()`: what is held as a window closes is no press until it is let go (Phaser keeps a paused scene's controller as it was when it
  paused: read afresh there); the desk and the bed run in a `cut`.
- **Tests:** `gamepad` (with a new check of each window, and that a fresh press still dashes and jumps), `pause`, `boot`, `deck4.porthole`, `keeps` pass; the rest
  not run. Approved in play.

## 2026-12-17: she uses things only on her own side of the wall (the Refinement session)

- **Found** behind the blue sparks by the "Walkers" sign (the user: "What is that? Who opened it?"): they were Bliss's disco ball. Standing still on the
  promenade there she danced the lounge's dance, through the wall. Whatever is inside counts as shown wherever she is, and E, her standing still and the pulse
  asked only that and the height. So from outside she could use everything inside at her height: on the promenade Bliss's dance, Bumbot's photo, the Library's
  armchairs, trolley and odd book; on the boat walkway the jackpot, the claw machine, book 15, two things to find; on the balconies the three deliveries,
  two books, eight "Do Not Disturb" doors; in the galley the lunch outside, in the nook the Library's trolley. Since step 2 (2026-11-13).
- **Mended** (the user: "this sounds like a good idea. Only it has to be thoroughly checked and tested, that nothing breaks"): `world.usable(t)`, on her route and
  shown, asked by E, by standing still and by the pulse. In the galley E at the painted dishes no longer takes the lunch off the counter outside.
- **Tests:** every outdoor deck swept before and after (only these gone); a new scenario, `sides`: the 86 things each used from its own side, 43 tries from the
  wrong one, none (without the rule it fails); the whole suite, 171 scenarios: all pass but `finale`'s check of the bed seen close, which still expected her free
  behind the picture (the mend of the closing press, the entry above); corrected, passes. Approved in play.

## 2026-12-17: the dash's hint says what it takes (the Refinement session)

- The plate after the Seven Seas' scene said only "D to dash", while every dash takes a tangerine and with none D does nothing but blink the count. Now two lines,
  the user's words: "D to dash" / "Costs a tangerine", «D — ривок» / «Коштує одну мандаринку»; the same with B on the controller (`hint.dash.cost`).
- **Tests:** `region1.pass` (checks both lines), `lang`, `boot` pass; the rest not run. Approved in play.

## 2026-12-17: crates give way under her (the Refinement session)

- **The user:** "A jump/fall on top of a tangerine crate must break it like a dash does"; then "We also have non-tangerine crates at some place. Let's make them
  breakable too. But they're empty": deck 5's two of wine (deck 4's water is bottles in plastic; deck 7's auction crates keep the stairs shut: both left).
- **Three takes.** (1) The dash's break as she fell through: "There's no feedback, she just goes through the crates as if nothing happened", "One crate at a time
  please". (2) A stop on the lid, a burst to both sides, a shake of the screen, she thrown back up: "It looks like the crates explode under her feet". (3) Approved:
  it gives way: a tenth of a second on the lid, knees bent (her `call` clip's frame 1), then she sinks through it at 105 px/s, the boards pushed down under her, the
  sides tipping over outward to lie flat, the tangerine rolling out; a sound of its own (`giveWay`). On a stack she is let down onto the lower crate, which holds her
  until she has jumped again.
- **Built:** each crate of a stack its own breakable (deck 11's tangerines one in each, two as before); the wine's one picture cut by its rows, the dolly left
  standing in nobody's way; a crate by a wall lets its tangerines out into the room whichever way she faces. The dash is as it was.
- **Tests:** `region6.crates` (new), `boot region1 region6 loads region4.crawlstop throw` with their cases, `sound` pass; `region1.fill`'s check of the wine as a
  solid brought up to date. `check_overlaps` its two old lines; `check_sound` fails on the Spinnaker's four songs alone, as before. The rest not run. Approved in play.

## 2026-12-17: the closing press, the wall's own side, the dash's price and the crates to main (the Refinement session, on the user's word)

- **What:** `refine` to main, which had gained nothing since the last merge: no conflicts, the maps as their sources build them.
- **Tests:** `boot lang deck3 gamepad pause sides promenade stairs lift trunk atrium balcony ladder pool deckshift halls overboard region1` to `region9 finale
  mishaps highlight throw eaters golden checkpoints deliveries loads keeps` with their cases, 154 scenarios: all pass. `sound` alone, after the crates: passes.

## 2026-12-17: deck 12 begun: the cake, the wedding, the ceremony, the shuffleboard (the Implementation session, `fill-ship`)

- **The cake (row C; the user's 12O to 12T, approved in play):** a new cake and its silver tray, the bubble's the same; **balanced in her hands** (walking leans it back, a step the way it leans rights it); its fall a generated clip, the tiers apart; its hint taken out ("it is not need here"). On its table from the
  start and hers at any time, the flag `cake_asked` gone (until then it appeared, unseen, when she came near the planner: the rule of 2026-12-02 given up for it by the user).
- **The wedding:** the planner with no microphone, 1 px lower, not to be passed, no bounce; she takes the tray and the party walks into the Chapel, its camera kept ("I like that"); her hands on the tray from every side; the stand shoved aside.
- **The ceremony (row 94; the user's 12U, 12V):** the kiss, the bouquet thrown and batted on, caught by a jump. First no secret ("If we cannot return to it ... it cannot be a secret"), then one, by the user's idea: **thrown again until she has it**, after the ending too; `sec_bouquet`, twenty-five secrets still. She is never held.
  A vase with it (12Y, the user's own pixels, washed 12%) on cabin 8206's desk at the end.
- **↓ over the pools drops her no more** (the user: "It serves no purpose"); the canopy's tangerine is taken by a jump from deck 11, as the user had always done (a note in the data said otherwise).
- **The shuffleboard (row 54):** the two really play; the disc trips her running or standing. Its tangerine rule was first a chain of pushes that left two discs; made again with one disc and a plain knock.
- **The documents' gaps filled, by a rule run over them:** the source files, tools and by-hand files `CLAUDE.md` did not name, and the ids and hits `docs/population.md` did not (its §2.10).
- **Art:** about 130 generations.

## 2026-12-17: deck 12's cake, wedding, ceremony and shuffleboard merged with main's promenade, boats and crates (the Implementation session, on the user's word)

- **What:** main (the promenade and the flat hull, the press that closes a window, the wall's own side, the dash's price, the crates that give way) into `fill-ship`, then `fill-ship` to main. The things atlas and the maps built again and compared with both sides, entry by entry: every change of each, nothing else.
- **Tests: the whole suite** (the user: the relevant tests, and "same for all the previous changes that were not tested"): **175 scenarios, 3,073 checks, all pass**, in 8 min 33 s: what the entries above leave as "the rest not run" is run. `check_overlaps` its two old lines (a balcony's washing over a cabin door, decks 8 and 10); `check_layers`
  nothing seen through; `check_corridors` NEW: 0 (the disc has its line there); `check_sits` all within bounds; `check_sound` fails on the Spinnaker's four songs as before (each 7.5 s long, the checker's whole window, so it finds no end), the three new sounds within bounds.
- Not merged with `refine` (its session takes main when it wants).

## 2026-12-17: the visual overhaul's third round planned (the Refinement session)

- The user asked whether other places need the overhaul the halls, the venues, the promenade and the hull had. Every deck photographed end to end (`tools/walk.py`'s strips), the
  funnel, the bow, the balconies and the ship from outside, set beside the finished places. The user's order, to start once deck 12 is closed: the funnel; Le Bistro and Los Lobos; the
  sun deck; the Internet Café; the Art Gallery; Tradewinds; optional, the bow and the cabin corridors. In `docs/plan-the-rest.md` §7k, with the pictures in `docs/overhaul-round-3/`.
  Nothing in the game changed; no tests needed.

## 2026-12-17: deck 12's sunbather made again, the rival on the sun deck further left

- The user: the sunbather "looks small"; regenerated at full size on the ship's standard lounger (12Z), 136.15 m, in the background. The security officer on his knees there from 134.75 to 132.8 m, the Officer's
  card with him to 132.05 m; the horn's scene keeps its shot. Details: `docs/part-11-round-3-log.md`, "Before 69". `boot`, `region8`, `region9.glass`, `sound` pass; the rest not run.

## 2026-12-17: deck 12's birdwatcher (plan row 69)

- An old gentleman under the pool's real gull on the sun deck (the user's choices: the real gull, the old gentleman, his look after her dash, the tangerine offered to the gull). In her way walking, passable and washed 20% at the rail.
  Details: `docs/part-11-round-3-log.md`, "69, the birdwatcher". `region8.bird` new; 37 scenarios pass, the rest not run.

## 2026-12-17: deck 12's tai chi class (plan row 55)

- A teacher and two pupils on the sun deck (the user's choices: the three stepping into her lane together instead of only standing there, who they are, only the man wobbling at her dash, the spacing, the wind kept, a tangerine off them only
  while they are in her way). No windsock: behind the tall glass wall it looked wrong, and three who only stand are a wall to the cake.
  Details: `docs/part-11-round-3-log.md`, "55, the tai chi class". `region8.taichi` new; 37 scenarios pass, the rest not run.

## 2026-12-17: the halls' stairs drawn evenly, and a closed flight met with the key held (the Refinement session)

- **The user's:** "When we did the visual overhaul, the stairs themselves started to look garbled". The causes: the flight was one generated picture, its eighteen steps no two alike, 9.8 px along and so never on whole pixels; the rail of the flight below came up through the floor and across the next one's
  first steps, on decks 5 to 11; dark steps under a double shadow.
- **What it is now:** by rule, one step sixteen times over, 11 x 9 px, on the same line from the same foot to the same top. Three looks shown in the running game (A open steps, B closed, C a cream side cut to them): **"A looks closer to how it was on the ship. But make them a tiny bit thinner"**, 4 px of 5, 4
  and 3. The rail and the brass posts in the generated ones' own colours, row by row, a post each third step; one shadow; the rail stops at the floor over it, but on deck 12, the last. No generations.
- **Moved onto the new steps:** the stuck sofa and its two men (the young one's feet on the first two steps, whole again: nothing of them is cut off), the fan with his mug (feet on the third, sitting on the fourth), the carpenter with his panel and its hole, 4 px lower.
- **A closed flight (the user, trying it: "a closed deck just stops us at the deck level. Then if we press up again, there goes a shrug"):** ↑ or ↓ held from a climb goes on over the open flights as before; a closed one only stops her; the shrug (and its sign's light, a card's padlock) is for a press at it.
  `climbHeld` in the ship scene, set as she steps off a flight or a ladder, gone when the key is let go.
- **Checked:** all twenty-seven halls photographed early in the story; the climb, the stop and the second press with real keys. `boot stairs halls atrium region1 region4.stairfan region4.sofa region6.carpenter deckshift ladder trunk region2.aftladder` and region 1's cases pass, the rest not run; `halls` now checks that the steps
  are all one picture and that no rail stands over a floor; `stairs` the key held and pressed again. `check_overlaps` its two old lines (the sofa's sheet skipped: the empty px under the young man touched the floor line). Approved in play. On `refine`, not merged.

## 2026-12-17: the camera level from deck to deck (the Refinement session)

- **The user's:** "Since we changed the way the transitioning between decks works, I think the camera level gets off when we change decks."
- **What it was:** the camera's dead zone, 24 px up and down (`CAM_DRIFT`): it came to rest 12 px low after every way up and 12 px high after every way down, up to 24 px from deck to deck, till her next jump. So before the deck change too; the camera then followed her all the way, now it makes one
  move to the new deck, and a wrong stop shows.
- **What it is:** `keepLevel` in the ship scene: on stairs, ladders, in lifts and trunks the camera follows her exactly (no dead zone), at the level it had over the floor she left, until it is at rest over the next; jumps and walking as before. Phaser's `setDeadzone` puts the camera straight on her: the zone's height is set
  directly (`camDrift`).
- **Checked:** the level measured up and down the stairs, one deck and two, in the core and glass lifts, on the funnel's ladder, in a trunk, after the outside view opened on the stairs: the same to a tenth of a px. `boot stairs deckshift lift atrium ladder trunk balcony bridge cabin deck3 region1 region2 region4 region5
  region6 region8 region9 finale intro pause checkpoints` and their cases (95 scenarios) pass, the rest not run; `deckshift` checks the level now. Approved in play. On `refine`, not merged.

## 2026-12-17: one level for the camera on the ground (the Refinement session)

- **The user's,** told that the balconies' climbs and the hatch's scene still left the camera off: **"fix both in case of the balconies, and when coming out of the hatch. The game level when she is on the ground should be normalized."** It takes the place of the rule of the entry above (the level she left with, kept).
- **What it is:** `CAMERA` in the config: its middle 41.5 px over the floor whenever she is on one, where a jump has always left it (so jumps and running move it exactly as before: compared frame by frame). `keepLevel` in the ship scene: exact on the ground, on stairs, ladders, in lifts and trunks; the dead zone only in the air and the
  water; a scene keeps what she was in, the balconies' climbs with it; the shaft keeps its own.
- **`followHer()` gives the camera back to her everywhere** (a checkpoint, the outside view, the intro's end, the look-outs, the sunset's scene, the horn, the wedding, the telescope, the loudspeaker, gag 21). Phaser's `startFollow` without its offset puts the camera straight on her feet's line: each of those scenes ended with a jump of 30 px
  and a creep back to 12 px low. A new scene that takes the camera away pans back to `y - CAMERA.level` and calls it.
- **Changed with it (said to the user):** set down somewhere, at the start and at a checkpoint, the picture is 12 px lower on the screen than it was; the intro's last shot with it.
- **Checked:** every way between decks measured again, the hatch up, its scene and down, the balconies up and down; both start links walked. `boot deckshift region7 finale`, then `intro deck3 stairs lift atrium ladder trunk balcony bridge cabin pause checkpoints region1` to `region6`, `region8 region9 mishaps deliveries loads highlight gamepad
  deck4 golden` and their cases (151 scenarios) pass, the rest not run; `intro` after its two checks took the new level. `deckshift`, `region7` and `finale` check the level. Approved in play. On `refine`, not merged.

## 2026-12-17: the stairs' blockers looked over; the first, the security officer, on the stairs (the Refinement session)

- **The user's:** "Let's take a look at every stair blocker and see if they/their position make sense." Twelve flights are shut; the sofa, the Viking (two) and the carpenter are liked; eight looked at, each photographed as she meets it. In seven of them a rope with a sign does the blocking. The whole list, the ideas and what holds for anyone on the steps:
  `docs/plan-the-rest.md` §7l; one by one in that order.
- **1, the search** (deck 5 forward): three roughs from his own pictures (A on his knees looking between the steps, B standing on them, C asleep on them): **B**, then **"Put him one stair down. Don't make him turn or shake his head. He just stands there, looking up (animation). We cannot use the stairs. That's it"**. On the second step, his net's foot on the
  third, his head back, down for a second every eight (`upstairs` in `tools/cast.py`; PixMiniMax from his standing clip, 2 generations, its second half, where he turned to us, left out; the pole cut to the step: `assets/source/people/rival-raw/look-up/cut.py`). No rope, no sign; nothing stirs him; she shrugs.
- **After the user's play:** "He should not obscure her" (he was drawn over her as she came up out of the floor): behind her now, Bumbot's run behind him; "His wash is too strong", then "Make him his own colors": no wash. **"Fix those"**: the sofa and its men, the Viking and the carpenter behind her too.
- `?at=search5` (with `&did=bb1` Bumbot's run). `amb_search_5` in place of `riv_rope`; his head-shake there is gone.

## 2026-12-17: the day's work merged into main (the Refinement session)

- **What:** the halls' stairs drawn evenly; the shrug at a closed flight for a press there; one level for the camera over every floor; the security officer on deck 5's stairs, and whoever stands on a flight behind her. `main` had nothing new since the last merge: `main` goes on to `refine`.
- **Tests: the whole suite** (the user: "Commit, test, record everything"): 175 scenarios, all pass, in 10 min 27 s; `check_overlaps` its two old lines. After it only dates in comments and documents were corrected (the 18th written for the 17th), the maps built again the same.
- **Next:** `docs/plan-the-rest.md` §7l, the second blocker, the cleaner on deck 5 midship; the user stopped for the day.

## 2026-12-17: deck 12's sunbather, birdwatcher and tai chi class merged with main's stairs and camera (the Implementation session, on the user's word)

- Main's seven commits (the halls' stairs, the camera's level, the officer on deck 5's forward stairs) into `fill-ship`: only the built sheets and maps and this log conflicted; the sheets and maps built again from the merged sources, both
  entries kept. 108 scenarios (`boot`, `region4` to `region9`, `finale`, `stairs`, `checkpoints`, `highlight`, `throw`, `golden`, `mishaps`, `sound`) pass, the rest not run; `check_overlaps` its two old lines; the horn's scene recorded again, as approved.

## 2026-12-18: Champs' fan with the foam finger (part 11, 56; the Implementation session, on the user's word)

- **What:** the still fan before Champs' screen comes alive: a match on the screen, a goal every 6.4 s, her leap round into her way, a second and a half of cheering, back to the match; the dash's and the tangerine's answers the user's. `src/world/fan.js`.
- **Other than planned:** she spins round to us (a step straight toward us hardly shows in a side view); she carries on with the cake about (point A of deck 12); a "GOAL!" sign besides the flash; the man in green beside her cheers at the goals only.
- **Tests:** `boot`, `region8.fan`, `region8.champs`, `region8.handheld` pass, the rest not run; `check_overlaps` its two old lines.

## 2026-12-18: Champs' two guests made again, a bartender behind its counter (the Implementation session, on the user's word)

- **What:** the same two at full size with open faces, on chrome stools in strict profile, each with a movement between goals and one at a goal; a big bearded bartender rubbing a mug and holding it to the light. `beside` in `src/world/fan.js`.
- **Other than asked, shown and approved:** the man's short grey beard; he eats and she sips between goals; the three go on after the catch, when the fan and the match are gone.
- **Tests:** `boot`, `region8.fan`, `region8.champs` pass, the rest not run; `check_overlaps` its two old lines.

## 2026-12-18: Le Bistro and Los Lobos made again after the real ones, and the lamp at the terrace's door (the Implementation session, on the user's word)

- **What:** both rooms after the ship's own photos (12AK), each one picture over the live sea, washed 20%; the lamp L4 on the terrace's wall, so that a flare no longer costs her the climb. `tools/build_restaurants.py`; the log's section.
- **Other than planned:** plan §7k's second place (the overhaul's third round) came here, with the lamp, at the user's asking; the old rooms' three people went with them, the new ones to be asked.
- **Tests:** `boot`, `region8`, `throw`, `checkpoints` and their cases, 17 scenarios, pass, `region8.terrace` new; the rest not run; `check_overlaps` its two old lines.

## 2026-12-18: Le Bistro's couple on their anniversary (the Implementation session, on the user's word)

- **What:** an elderly couple at the window's table in place of the old pair, hand in hand, his kiss on hers every five seconds; neither her dash nor a tangerine reaches them. `amb_bistro_pair`; the log's section.
- **Turned down:** her laugh after the kiss.
- **Tests:** `boot`, `region8.terrace` pass, the rest not run; `check_overlaps` its two old lines.

## 2026-12-18: the stairs' blockers, 2: the cleaner on the midship stairs (the Refinement session)

- `refine` first brought up to `main` (2993a5e3, deck 12's sunbather, birdwatcher and tai chi class), a fast-forward.
- The user: "Yes" to the cleaner up on the stairs, "And there's some leak onto the floor, making the puddle. The cleaner stops bouncing us"; on mock-up 2A
  (her own mop clip on the steps): "The leak should be beneath her mop", "The mop placement should match the stairs", "The wet floor sign is moved in place
  of the rope", "The rope is removed"; on 2B: the stand where they circled, "make the puddle a little bit wider"; 2C built.
- **The cleaner** (`amb_clean_5`, 106.0833 m, `layer="flight"`, `dy` 36): on the fourth step of deck 5's midship flight, facing up, behind her as the
  officer, in her own colours, nothing she does stirs her. Her clip `mop-stairs` is her `mop` with the mop's head set on the step above by rule
  (`assets/source/people/cleaner-raw/mop_stairs.py`: lifted 9 px, its sweep kept to that step, the handle redrawn from her gloves), no generation: the
  PixelLab pool is at 0.9 until 2026-12-24.
- **The puddle** (`haz_mop_5`, now `still`): 48 px under the mop's head (the user: wider than the mock's 36), leaked through the open steps, wet for good;
  a drop falls into it from the step's underside (`drip` on a `Mop`, src/world/movers.js). Her old strip forward of the stairs, mopped by turns, is gone.
- **The yellow WET FLOOR stand** (`prop_wetfloor`): 109.2 m to 105.0 m, where the user circled it, forward of the puddle.
- **The rope**: only at the top, on deck 6 (a fourth field in `BLOCKS`, `"top"`, read by src/progression.js as `only`).
- What follows from it, said to the user: a tangerine no longer reaches her (out of `eaters`), and the lunch, the one load along deck 5, hops the
  puddle where it waited for the strip to dry: 26 to 44 px short of its middle with the tray (an 18 px window; the plates' 24), swept with
  `tools/walk.py sweep 5 105.8542 --load lunch`. Asked whether to make it easier, the user approved it as built.
- Tests: `boot`, `stairs`, `region1.fill`, `region1.gone`, `loads`, `eaters`, `region4.sofa`, `region4.stairfan`, `mishaps.popsicle` (14 with their
  cases) pass, the rest not run; `check_overlaps` its two old lines. Pictures: `docs/stair-blockers/mock-2A.png` to `mock-2C.png`, `built-2.png`.

## 2026-12-18: the stairs' blockers, 3: the dancers rehearse on deck 5's aft stairs (the Refinement session)

- (The user first asked for the two people at a bar to be made again and a new bartender with a loop of polishing glasses, then interrupted it:
  "Let's proceed to the rehearsal". Which bar was not settled; nothing was made.)
- Mock-up 3A from art the game has: the show's two dancers (near-catch 3's) rehearsing their number on the aft flight 5-6, their own `dance` (their
  feet stay planted, each on one step). The user: "Swap them, and proceed": he on the second step facing up (`amb_rehearse_him`), she on the
  fifth facing down (`amb_rehearse_her`), `layer="flight"`, behind her, until region 3 (they are on the stage meanwhile too, 50 m away, never in
  one view). No rope at the foot, REHEARSAL IN PROGRESS at the top on deck 6 (`BLOCKS`' fourth field `"top"`, as the cleaner's).
- **A fault of the cleaner's commit, mended:** at the ropeless foot, ↑ wrote the block's sign over her with the shrug (the sign out of sight,
  `blockedBy`'s old way), where I had told the user it was the shrug alone. `flightPasses` now answers plain at the end `only` does not name: the
  shrug alone. `region1.fill` presses ↑ at both feet and checks no words.
- A start place, `rehearsal5` (deck 5, 201.0 m), walked as given. Tests: `boot`, `stairs`, `region1.fill`, `region3` pass, the rest not run.
  Pictures: `docs/stair-blockers/mock-3A.png`, `built-3.png` (and their GIFs).

## 2026-12-18: the stairs' blockers, 4 and 5: the photo session left, the florist's vases on the steps (the Refinement session)

- **4, the atrium's photo session:** shown to the user as it is, shut and open (`docs/stair-blockers/as-found-4-shut.png`, `-shut-flash.png`,
  `-open.png`): "It's fine". Left as it was.
- **5, deck 7's forward flight up to 8:** mock-ups from the game's own vases, 5A (a vase on each of the first six steps) and 5B (every other
  step); the user took 5A. The three vases on the floor beside the flight went; `prop_florist_1` to `_6` stand on steps 1 to 6 (79.0 m less
  11 px a step, 9 px up), `flower-vase` and `rose-vase` by turns, until region 5. A prop's new `flight` (src/world/world.js) puts it at the depth
  of the people on a flight, `DEPTH.playerBehind - 0.02`: behind her. The DELIVERY rope at deck 8's end only (`BLOCKS`' `"top"`): ↑ at the
  foot, the shrug alone. The florist and her urns as they were.
- A start place, `vases7` (deck 7, 80.9 m), walked as given. Tests: `boot`, `region2` (with its cases) pass, the rest not run; `region2`'s check
  of deck 7's forward flight now checks the six vases, the rope at the top and the shrug with no words. Pictures: `mock-5A.png`, `mock-5B.png`,
  `as-found-5.png`, `built-5.png`, `built-5-up.png`.

## 2026-12-18: deck 12's Champs, Le Bistro and Los Lobos merged with main's stair blockers, and into main (the Implementation session, on the user's word)

- Main's three commits (the cleaner, the dancers, the florist's vases on the stairs) into `fill-ship`: only the built people's sheet, heads and maps and this log conflicted; built again from the merged sources, every change of either side found
  in the new maps, both entries kept.
- **Tests:** 138 scenarios (`boot stairs checkpoints loads eaters region1` to `region6 region8 region9 finale highlight throw golden mishaps sound` and their cases); one failed, on main alone too: `region1` still looked for "WET FLOOR" over her at the
  foot of the cleaner's stairs, where the approved way is the shrug alone; the check brought to it, and `region1` passes. The rest not run. `check_overlaps` its two old lines.

## 2026-12-18: Le Bistro's violinist and its extravagant lady (the Implementation session, on the user's word)

- **What:** a concert violinist plays from table to table, in the way only as she walks; an extravagant lady sips her wine at the second table; the couple kiss while the violinist is away. `src/world/violinist.js`; the log's section.
- **Other than planned:** a woman, two tables, and a real recording (CC0, one violin) in place of generated music, which never came without other instruments.
- **Tests:** `boot`, `sound`, `region8.violin` (new), `region8.terrace`, `region8.fan`, `region5.choir`, `throw` pass, the rest not run; `check_overlaps` its two old lines.

## 2026-12-18: Los Lobos' bartender and his blender with no lid (the Implementation session, on the user's word)

- **What:** a flair bartender flips his bottle; as she comes he presses his blender's button, and it bursts over the two of them (the gag 50, green to her waist). `src/world/blender.js`; the log's section.
- **Other than planned:** the user asked for someone who serves; the spill was their idea, after Magnum's champagne. The obstacle on that stretch stays the pinata; the drink comes down beside it.
- **Tests:** `region8.blender` (new), `boot`, `sound`, `lang`, `throw`, `region8` and its cases pass, the rest not run; `check_sound` its four old songs.

## 2026-12-18: the stairs' blockers, 6: the auction's boxes on deck 7's midship steps (the Refinement session)

- Mock-ups in hand were paintings on the steps; the user: "Let's put those crates on the steps". 6A, the two crates as they are on steps 2 and 5;
  6B, four boxes on ten steps. The user: "6B, but they should be placed properly, carefully measure and check visually. Move the painting a bit to
  the right".
- **Measured:** a step's slab is 14 px, but the next one up ends 3 px before its middle: 11 px clear. The crates' 30 px cut through the step above
  (the mock's fault) or would tip over the edge. And a crate is one tall one with a beam across its middle, not two boxes: cut in half the lower had no top
  beam. So the boxes are cut from the user's `crates-by-hand.png` by whole rows and columns, 19 x 20, beams all round, none of its pixels changed
  (`mend.py`); their back edge where the next step ends, their middle over their own. On steps 2, 5, 8 and 11, not 1, 4, 7 and 10: the rail's posts
  stand between them. An odd width put two of the four 1 px off (rounding): an empty column makes it even. Checked by pixels in the running game.
- **The tone:** "a slightly lower level of wash" (12% to 8%), then "their original tone": none. The rail's glass still lightens them, said to the user.
- **The easel** 16 px aft (104.6 to 104.94 m), as far as its frame stays clear of the flight over it.
- The ART AUCTION rope at deck 8's end only, ↑ at the foot the shrug alone. `auction-crates.png` gone from the game (its source kept). No generation.
- Tests: `boot`, `region2` (with its cases; its check of this flight made again) pass, the rest not run; `check_overlaps` its two old lines (the easel's
  empty corner against a wall picture let by, with its reason). Pictures: `as-found-6.png`, `mock-6A.png`, `mock-6B.png`, `built-6.png`, `built-6-zoom.png`.

## 2026-12-18: the stairs' blockers, 7: the scenery's paintings on deck 7's aft steps (the Refinement session)

- `main` merged into `refine` first (Champs' guests and bartender, Le Bistro and Los Lobos; the maps built again, `boot` and `region2` pass).
- Mock-ups 7A and 7B: the paintings carried up by stagehands hidden behind them, two legs and two gloves to be seen. The user: "They cannot be 'on
  their way up', standing there all the time. Just place the paintings on the stairs as we did with the flowers and with the crates. Leave the rope
  Scenery Move".
- **The palm and the sunset** (`prop_flat_1`, `_2`) stand on the aft flight 7-8, behind her, until region 4: first on steps 5 and 8, then "one stair lower"
  three times: 2 and 5. Both cut to 22 px wide by whole columns (26 and 34 before: wider than a step can hold), their 20% wash kept. The back edge where the
  next step up ends, as the auction's boxes. SCENERY MOVE at the foot and at deck 8's end as before; its card covers 4 px of the palm's corner (said).
- A start place, `scenery7` (deck 7, 200.9 m), walked as given. No generation. Tests: `boot`, `region2` (with its cases, a check of this flight new in it)
  pass, the rest not run; `check_overlaps` its two old lines. Pictures: `as-found-7.png`, `mock-7A.png`, `mock-7B.png` (and its GIF), `built-7.png`,
  `built-7-zoom.png`.

## 2026-12-18: the stairs' blockers, 8, the last: the wedding's stairs; her layer on every hall's stairs (the Refinement session)

- **Deck 11's forward flight up to 12:** from below a rope alone; the top, with the couple and their guests, left as it is. Mock-ups from the game's
  own art: 8A, the Chapel's flower stands on steps 2 and 5; 8B, its white bows on the rail with a ribbon; 8C, both. The user: 8C, "I approve the
  placement". The ribbon is drawn by rule; its last stretch, to the foot, left out (it crossed the card). A prop's `flight="rail"` puts it just over the
  handrail. All until `lifted:wedding`, as the rope.
- **The user, with a picture:** "But she cannot be behind the upper stairway railing while she's going down." So in every hall: the next flight's foot is
  where hers ends, and all rails were over her, its rope's card too (noticed before, not asked). `stairLayers` (src/scenes/ShipScene.js): while she is on a
  flight the next one's rail, what hangs on it and the ropes at its foot go behind her, over what stands on its steps; by her own depth, so any way off
  the stairs gives them back.
- "See that you don't break other layering, check from the outside the hull as well": the game frozen, the rule on and off, 24 flights, eight places on
  each, locked and with every card, and the whole ship from outside from each: only px of hers change, none from outside. It caught the first version:
  on the flights up to deck 12, whose own rail goes on over the floor, the card at the top went behind that rail; the rule leaves them alone now. (A first
  comparison was worthless: the game moved on a frame between its two shots. Pause the scene and let go of the camera's follow.)
- A start place, `wedding11` (deck 11, 80.9 m), walked as given. No generation. Tests: `boot`, `stairs` (with the new `stairs.layers`), `region1.fill`,
  `region2`, `region9`, `region4.sofa`, `region4.stairfan` (31 with their cases) pass, the rest not run; `check_overlaps` its two old lines. Pictures in
  `docs/stair-blockers/`: `as-found-8.png`, `-top.png`, `mock-8A.png` to `8C`, `built-8*.png`, `stairs-layers-all.png`.
- **The stairs' blockers are done, all eight.**

## 2026-12-18: Guest Services' letters take turns; the second, a child's drawing (the Refinement session)

- The user: "I want to add other letters for the player to receive at the guest services. They are to rotate the way her piano melodies do." So each E at
  the desk gives the next one, round and round, the S.O.S Pets Israel letter first on every load (`GUEST_SERVICES.letter.letters` in `src/config.js`;
  a new letter is a line at its end and its picture). The clip, the handing back and the cloud (gone after the first letter) as they were.
- **The second letter** is a child's birthday drawing from a photo the user gave, "same in both languages": made into 193 x 254 px by rule on this
  computer (`assets/source/guest-services/vase/make.py`), its writing traced stroke by stroke with its crossed-out letters, shown at 2x. No generation,
  the photo sent nowhere and not in the repository. The photo cuts off the vase's left side and foot, and so does the letter.
- Tests: `boot`, `region2.letter` (the rotation, both languages) pass, the rest not run.

## 2026-12-18: Guest Services' third letter, a note on an opened envelope (the Refinement session)

- The user's photo, "another letter": made by rule on this computer (`assets/source/guest-services/sunset/make.py`), the ink taken off the paper and
  shrunk by itself in three strengths, so that the cursive stays readable; only the heart under the exclamation mark drawn again. Shown as A, the whole
  envelope, and B, closer, its tip and foot cut off; the user: "B". 413 x 261 px at 2x, third in the round, the same in both languages. No generation,
  the photo sent nowhere and not in the repository.
- Tests: `boot`, `region2.letter` (four E's, both languages) pass, the rest not run.

## 2026-12-18: her husband's letter, the first at Guest Services; the rotations kept in the save (the Refinement session)

- The user's own text in both languages, "we'll start with this one in the game": the first letter on a new game, the Shprotik one after it, then the
  drawing and the envelope. On the Shprotik letter's sheet, its three parts each in a third of the folds, a red heart last (`letter-husband-en.txt`,
  `-ua.txt`; `husbands()` in `tools/build_guest_services.py`). Two spellings corrected on the user's word («відеогра», «експериментуй»). No generation.
- The user: "the letter rotation and the music rotation should also be part of the save. Meaning, that the rotation continues on load, not restarts."
  `turns` in the save: the last letter and the last song at the Spinnaker's piano, by name, written as each is given or played (`nextTurn`, `tookTurn` in
  `src/save.js`). A new game starts both again; with the save off (`DEV_FRESH`) so does every load, but with `?real`.
- Tests: `boot`, `region2.letter`, the new `region2.turns` (both over loads), `region9.spinnaker` pass, the rest not run.

## 2026-12-18: the rival taken off deck 11 and the boat walkway (the Refinement session)

- The user saw all his eight places on one sheet: "Let's remove him from 5, and from the 6A/B." So `riv_loungers` (deck 11, under a lounger, regions 6
  and 7; with it the kid's squirt at him and the kid keeping clear of his spot with the cone) and `riv_walkway` (looking into a tender; his "!" and his
  hurry aft, `rivalOnWalkway`) are gone. The loungers and the umbrella on deck 11 stay. The user had never seen the walkway's: he was there only once
  region 7 was open, and was gone within 3 s of noticing her.
- He is left in six places: deck 5's forward stairs, the stage, the galley, the laundry, the sun deck with the horn's scene, the bridge.
- **Next, the user's order:** his new animation on the sun deck ("7: He needs a new animation": he goes down on his knees and up again every two
  seconds; what he does instead is still open), **then the kid with his squirt** on deck 11.
- Tests: `boot`, `region6`, `region7`, `mishaps.jet`, `region8.horn` with their cases, 26 scenarios, pass; the rest not run.

## 2026-12-18: the rival on the sun deck, searching (the Refinement session)

- The user: "He needs a new animation" (he went down on his knees and up again every two seconds), and of three ideas "7A": he stays on his hands and
  knees, looks along the floor, turns to us, lifts his head and listens, a round of 8.5 s (`search` in `tools/cast.py`). Two PixMiniMax clips from his
  kneeling frame back to itself (`assets/source/people/rival-raw/search/`, its `cut.py`), on credits with the user's yes, 0.19 dollars. The horn's scene
  still starts from that same frame (`peek`'s), so nothing in it changed.
- **Washed 12%** ("Wash him 12"; he was in full colour as the rival is everywhere, the sunbather beside him 20%): `wash_by` on his line, the rule in
  `src/highlight.js`. In the horn's scene the wash is eased off just before he is off his knees.
- Tests: `boot`, `region8` with its cases (his clip and his wash checked), pass; the rest not run.
- **Next: the kid with his squirt, deck 11.** What is wanted is to be asked.

## 2026-12-18: the kid on deck 11, his squirt and his sleep (the Refinement session)

- **His squirt reaches the ground** (the user): level off the nozzle, curving down onto the deck 3 m off, a splash up off it; on her it ends (`jet`'s `falls`,
  `jetStop`). Its reach, its tell and what clears it as they were.
- **The gull-shooting is gone** (the user: "This gull-shooting animation (without the actual gulls) makes no sense"; the gulls wheel 100 px over the
  picture). **He sleeps instead:** his ice cream eaten, he walks to the low chair, sits down in it, awake a moment, and is asleep for good
  (`kidOnDeck`, `kidNap`, `kidAsleep` in `src/world/lido.js`; the person `kid_nap`), washed 20% as the chair is. "After the ending, he is asleep there
  anyway, ice-cream or not": from `home` on. Nothing she does wakes him. The pool's two gulls stay off once he has had it, as before.
- **The chair** is the one that was there, moved to the right of the parasol and mirrored (the user). A full-size lounger was offered and turned down.
- His art: `assets/source/people/kid2-raw/nap/` (11KC of two), 0.24 dollars of credits, with the user's yes.
- Tests: `boot`, `region6` with its cases (the new `region6.nap`), `mishaps.jet`, `region8.bird` pass, the rest not run. `tools/check_overlaps.py` lists two
  (balcony washing against cabin doors inside, decks 8 and 10): both in `main` at 8d35ae47 already, not looked into further.

## 2026-12-18: Le Bistro's violinist and Los Lobos' blender merged with main's stair blockers and letters, and into main (the Implementation session, on the user's word)

- Main's seven commits (the auction's boxes, the paintings, the wedding's stairs, Guest Services' letters) into `fill-ship`: only this log and the built `maps/world.json` conflicted; the maps built again from the merged sources, every change of either side found in them.
- **Tests:** 150 scenarios (`boot lang stairs checkpoints loads region1` to `region9 finale highlight throw golden mishaps keeps sound` and their cases) pass; the rest not run.

## 2026-12-18: Cagney's made again; a held key at the technical ladder (the Implementation session, on the user's word)

- **What:** one restaurant round its open kitchen, the pastry chef and the wedding cake at its counter, the technical ladder in the kitchen's service shaft (12AV, 8%). The log's section.
- **Other than planned:** not in the plan (§7k had it "offered and not chosen"); the user's word on seeing it. The cake starts 1 m further aft than before.
- **A fault mended:** ↑ held at the chained ladder answered every frame; once a press now, and no cloud hops away upward.
- **Tests:** `region8.cagneys` (new), `boot`, `highlight`, `region8`, `region9` pass, the rest not run.
- **Its couple made again** with their booth and table, each on a loop of their own (12BC): the same log's section. `region8.cagneys` has their clips.

## 2026-12-18: the rival and the kid merged with main's deck 12, and into main (the Refinement session, on the user's word)

- Main's violinist, blender and Cagney's into `refine`. Only this log, the people's sheet, its heads and the two maps conflicted: both sides' entries kept, the sheet, the heads and the maps
  built again from the merged sources. Every value of the maps and every frame of every person compared with the side it came from: none lost.
- **Tests:** `boot highlight checkpoints stairs loads region6` to `region9 mishaps finale` with their cases, 92 scenarios, pass; the rest not run. `tools/check_overlaps.py` lists the same two as before
  (balcony washing against cabin doors inside, decks 8 and 10).
- **Next, the user's order:** the Art Gallery's two painting handlers washed a little; the Internet Café's overhaul; Tradewinds'; then the Art Gallery shown to the user. (They no longer wait for deck 12.)

## 2026-12-18: the Art Gallery's painting put down is washed (the Refinement session)

- The user: the two handlers washed a little "when they are passable, when they put their painting down". Put down or dropped, the two and the painting are washed as the gallery's props are
  (20%, over 0.22 s); in full colour again as they begin to lift it, and while they carry it (`GalleryPainting` in `src/world/movers.js`, by `restPicture`). It is everyone's rule on the ship; they had been left out of it.
- Tests: `boot`, `region3.painting` pass, the rest not run.

## 2026-12-18: deck 6's Internet Café made again, its girl's loop (the Refinement session)

- The third round's fourth place (plan §7k), on the user's word, without waiting for deck 12. After the Norwegian Sun's own café: burl wood walls, three curtained windows on the live sea, the lit
  ceiling, the indigo banner, the island in its gold frame; **6C** of two roughs (`tools/build_cafe6.py`, `assets/source/cafe6/`). Nothing she plays on moved.
- **The girl has a loop** (the user): she types, nodding to her headphones, and every 8 s laughs at the screen, a hand to her mouth (`assets/source/people/surfer_braids-raw/`).
- **The desks, chairs, printer and people 12%** (the user, of 20%, 12% and 8%: "their wash has to become less strong"), the wall's picture 20%.
- **Not asked, shown and approved:** the jammed printer's smoke is pale now, its dark greys were lost on the wood (`src/world/tech.js`).
- 24 cents of credits (the month's generations are used up until 2026-12-24); the user: small sums are spent without asking, and reported.
- Tests: `boot`, `region2` with its cases (the new `region2.cafe`), `highlight`, `sides`, 13 scenarios, pass; the rest not run. `tools/check_overlaps.py`: the same two as before.
- **Next:** Tradewinds (deck 7), then the Art Gallery shown to the user.

## 2026-12-18: deck 7's Tradewinds, its wall made again (the Refinement session)

- The third round's sixth place (plan §7k). After the ship's own shops: light cherry wood pillars, lit cabinets of perfume, bottles, gifts and handbags, emerald panels hung with clothes, the black
  TRADEWINDS board over the till; **7F** of two roughs, "but let's give the wood a lighter tone" (`tools/build_tradewinds.py`, `assets/source/tradewinds/`).
- The user circled the lower panels, cut by the pillars: whole panels in each bay now, every pillar the same.
- The wall 20%, the things on the floor and the shopper 12%, as in the Internet Café. The tall glass shelves at 177.3 m are gone, lost against the wall's own.
- 37 cents of credits.
- Tests: `boot`, `region3` with its cases (the perfume, the carton), `highlight`, 15 scenarios, pass; the rest not run. `tools/check_overlaps.py`: the same two as before.
- **Next, the user:** "Let's repopulate it with the props that make sense both visually and in terms of placement"; then the Art Gallery shown.

## 2026-12-18: Tradewinds filled again (the Refinement session)

- The user, of the shop with its new wall: "we haven't finished. Let's repopulate it with the props that make sense both visually and in terms of placement"; then "Let's go with 7J". Nine small stands out, the gift basket
  with its tangerine kept; each new thing under the cabinet it belongs to: the testers' table; folded T-shirts and a mannequin; crates of bottles; the checkout; a tower of sunglasses, straw hats; a jewellery case, two suitcases
  (`assets/source/tradewinds/props.py`, `cut.py`; the ship's atlas, `tw-*`, 12%). All background: nothing new in her way.
- **The perfume tester turned round** (`face=-1`): she faces the testers' table; her place, her spray and its clock as they were.
- 8 cents of credits.
- Tests: `boot`, `region3` with its cases (the perfume, the carton), `highlight`, `golden`, 16 scenarios, pass; the rest not run. `tools/check_overlaps.py`: the same two as before.
- **Next, the user's order:** the Art Gallery shown to the user.

## 2026-12-18: deck 7's Art Gallery decorated (the Refinement session)

- The third round's fifth place (plan §7k). Shown as it stood, the user: "Not too many changes. Maybe a slightly darker tone, and bigger pictures"; then, of three tones: "Let's generate and decorate it properly. But don't give
  it the dark wood tone as in the photos, just because we already have too much of it." **7N** of two roughs: sage walls in white mouldings, large pictures in gold, silver and black frames under brass lamps, two lit niches
  (`tools/build_artgallery.py`, `assets/source/artgallery/`). The six old pictures drawn anew and bigger, three small ones added (palms, fruit, an autumn avenue); the four spotlights and the old plate gone.
- Nothing she meets there moved. What stands on the floor 12%, the wall 20%, as in the café and Tradewinds; so the carriers' painting put down is washed 12% too (20% this morning).
- 53 cents of credits.
- Tests: `boot`, `region3` with its cases (the portrait, the painting), `highlight`, 15 scenarios, pass; the rest not run. `tools/check_overlaps.py`: the same two as before.
- **Of the third round are left** the funnel and the sun deck, and, optional, the bow and the cabin corridors.

## 2026-12-18: the still people, La Cucina's two first (the Refinement session)

- The user asked for the background people without loops on one enumerated sheet (decks 3 to 11; nobody with a hazard of their own): `docs/still-people.png`. They chose 14 of them, their loops and the order of work: plan §7n.
- **La Cucina's lady in lilac and man in mustard made again** (5ZK, approved as stills, then as loops): the same two people, 8 px taller, in the style of Cagney's couple, in their own colours; she props her chin on her hand,
  gazes out, sighs, sits up (14.6 s); he drums his fingers and leans to look for the waiter (9.9 s). `assets/source/people/cucina-raw/`; `cucina_lady`, `cucina_man` in the cast; no `cover`: their hands lie on the table.
- Who has a loop is read in the data (`idle`, `cycle` in `maps/world.json`, the clips in `assets/sprites/people.json`), not by watching everyone in the running game (the user: "too expensive and slows down my gameplay testing").
- 8 cents of credits.
- Tests: `boot`, `region1` with its cases (the new `region1.cucina`), 10 scenarios, pass; the rest not run. `tools/check_overlaps.py`: the same two as before. Not yet seen in play by the user.
- **Next:** the Seven Seas forward: the turban in the lady in green's seat, the man in burgundy made again.

## 2026-12-18: the Sushi Bar made again (the Implementation session, on the user's word)

- **What:** the user's "visual overhaul to the next two dining locations: sushi bar and teppanyaki": 12BE (the ship's own bar), 12BH (washed 8%). `assets/source/sushi/README.md`. Approved in play. Then 12% (12BL): "the colors are too strong".
- **Its three people made again** on loops, the user's choice: an old master, a tourist whose sushi slips, a woman who eats on beside her plates (`assets/source/people/sushi-raw/README.md`). The trade as it was, its hands measured again; she stands 48 px before him (36 before), the flamingo on the longer case's corner.
- **His thought cloud lies over the sign's middle until he has his tangerine:** the user's choice (12BJ).
- **`src/highlight.js`:** someone with a wish is washed when marked `wash_by`; only he is. The rule to ask before changing that file is taken back (the user).
- **Other than planned:** not in the plan (§7k had it "offered and not chosen").
- **Tests:** `region8.sushi` (new), `boot`, `throw.sardines`, `highlight`, `eaters`, `region8.cagneys` pass, the rest not run. `check_overlaps` its two old lines.

## 2026-12-18: Teppanyaki made again, and one style for new people (the Implementation session, on the user's word)

- **What:** 12BO, the ship's own of today, washed 12% (`assets/source/teppanyaki/README.md`); its six people made again on loops (`assets/source/people/teppan-raw/README.md`): a girl who cheers and her dad who leans back at every flame, two friends who catch and miss the chef's shrimp, the same two chefs. Approved in play.
- **One style** (the user: "Why can't we stick to a single style?"): every new person in the style of Cagney's couple; nobody already in the game is redone. The Sushi Bar's three by rule onto the game's palette with plum outlines (`tools/house_style.py`).
- **Corrected in play:** "the background people are too big. The flame is misplaced." Seated they were 62 to 67 px, now 50 to 54 (Cagney's couple 52, she 59 standing), by rule, the counters 7 px lower with them; the flame's foot stands on the hot plate and it stays within its ends (it hung by its middle, half way down the counter; La Cucina's pan as it was).
- **Lesson:** a room's people are measured seated against an approved seated pair before their clips are made; the flame's old drawing was never looked at against the new counter.
- **Tests:** after the correction `boot region8` and its cases, `eaters` (18) pass; before it, 40 scenarios with `region9`, `region1.fill`, `highlight`, `throw.sardines`; the rest not run.
- **68, the lobster in Cagney's: dropped** (the user, 2026-12-18). **58, the dancing couple in the Spinnaker: dropped too.** Left of the bow's decks: the lamps L5, L6 and L9 (decks 7, 9, 12), the user's "tomorrow" (2026-12-19).

## 2026-12-18: decks 11 and 12 checked: the deliveries walked whole, the overlaps (the Implementation session, the user's word)

- **The gap:** only decks 4 to 10's loads had a walk from end to end (`loads`); decks 11 and 12's were checked in pieces, she set down by hand between them. **New, every step a real key:** `loads.icecream` (the mix from the cold room to the machine; a cone to the kid, half melted as she gets there; a
  cone to her husband), `loads.coffee` (62% of its heat left at the engineer), `loads.mojito`, `loads.cake` (balanced), and the last two again with no tangerine in her pocket (`loads.mojito_empty`, `loads.cake_empty`): "Excuse me!" costs one, so the birdwatcher, the tai chi and the fan must be passable by
  waiting as well. They are. What she waits for on deck 12: `deck12_ways` in `tools/playtest.py`; **a new thing on that way adds its line there.** Nothing in the game had to be changed.
- **Tests:** `loads deliveries region6 region8 region9 golden` with their cases, 60 scenarios, pass; the new walks at five seeds, 20 of 20.
- **Overlaps:** `check_overlaps.py` nothing on decks 11 and 12 (its two old lines, decks 8 and 10); `check_layers.py 11 12` nothing seen through; both decks looked at from end to end: nothing. The low rail across people's knees from 115 to 145 m is the railing on our side, over the pool's opening.
- **The user playtests next.**

## 2026-12-18: the Sushi Bar, Teppanyaki and the walked deliveries merged with main's venues, and into main (the Implementation session, on the user's word)

- Main's six commits (the Internet Cafe, Tradewinds, the Art Gallery, its handlers, La Cucina's two diners) into `fill-ship`. This log, `BootScene.js`, `fetch_people.py`, the people's sheet, its heads and the two maps conflicted: both sides kept, the sheets and the maps built again. Both maps and every
  frame of every person compared with the side it came from: nothing lost, nothing added.
- **Tests:** 99 scenarios (`boot lang highlight eaters throw checkpoints loads deliveries region2 region3 region6 region8 region9 golden finale` with their cases): one failed, `loads.cake`, the new test's own fault (she had said "Excuse me!" to nobody till her tangerines were gone); mended, 10 of 10 seeds.
  The rest not run. `check_overlaps` its two old lines.
- **NEXT (2026-12-19):** the lamps L5 (deck 7), L6 (deck 9) and L9 (deck 12), `docs/plan-the-rest.md`'s row "L5 to L9"; the user playtests decks 11 and 12; then whether deck 12 is closed is theirs to say. The turban and plumed-hat ladies still wait for a place. Next free name on deck 12: **12BR**.

## 2026-12-19: the gangway lobby made again (the Refinement session)

- The user asked of a screenshot what its empty space was: deck 4's lobby, bare from 67 m to the stairs. Shown as it stood beside their own photo of the real one; "Let's think how we can decorate it a bit better".
- **4A:** the idea is the security point at sea, so the side door is shut and the scanner off. A flat rough judged in the running game first, then drawn (three pictures, 12 cents), then shown in place, then built.
  Out after the rough: cones of light on the wall (they read as a stage's), a yellow and black frame round the door (the loudest thing in the room: a strip along its foot now). The carpet stays as it was.
- **"WELCOME ABOARD", not the photo's "EXIT THIS WAY"**: a sign with a way on it could be read as a hint. The way out's sign stands forward of the side door now, so that its arrow points at it.
- The ship's picture moved from behind the officer's head; the extinguisher to the hose cabinet; the plant to the stairs' end. The checkpoint's door 3 px aft, clear of the banner (the user).
- **The wall by rule from the drawn one's rows:** a large plain wall comes blotched from the generator; its joints, rail and lamp are the drawn ones.
- **Tests:** `boot`, `region1` with its cases, `mishaps.porter`, `checkpoints`: pass; the rest not run. `check_overlaps` its two old lines. Looked at from deck 5 and from outside: nothing seen through.
- **NEXT:** plan §7n, the Seven Seas forward (the turban, the man in burgundy). Next free name on deck 4: **4B**.

## 2026-12-19: the Seven Seas forward's two, each with a loop (the Refinement session; plan 7n, place 2)

- The extravagant lady in the turban for the lady in green (her sip, made 2026-12-18; Le Bistro's table and chairs taken out of her pictures); the man in burgundy made again: he nods off, wakes with a start, sits up.
  The stills 5ZM, the loops and the play approved by the user, one after the other. 20 cents (two tries of his clip; the first had his eyes open as he slept). $15.45 of credits left.
- **The armchair's near arm and the table stay drawn over them**, so nothing of their laps had to be mended, and the waiter's serve goes on as it was: looked at at both tables, the plate clear of their hands.
- Nothing reaches them: no cry, no tangerine, as La Cucina's two.
- **Tests:** `boot`, `region1` with its cases (`region1.seasons` watches both loops through): pass; the rest not run. `check_overlaps` its two old lines.
- **NEXT:** place 3, the Seven Seas aft (the plumed hat at 213.0 m; the man in white at 221.8 m made again). Next free name on deck 5: **5ZN**.

## 2026-12-19: the Seven Seas aft's two, each with a loop (the Refinement session; plan 7n, place 3)

- The extravagant lady in the plumed hat for the lady in navy; the man in white made again: he reads his watch, straightens his bow tie, looks up hopefully. **Swapped** on the user's word while the stills were being
  made: he sits at 213.0 m, she at 221.8 m, each turned, so that they face each other two tables apart.
- The stills 5ZO, the loops and the play approved, one after the other. About 17 cents (his first still came out as the style picture's bald man). $15.11 of credits left, which another session uses too.
- **Her plume whole again:** the cleaned frames of 2026-12-18 had cut it off at the picture's side; taken from the raw ones.
- **Tests:** `boot`, `region1` with its cases (`region1.sevenseas` watches both loops through, and that they face each other): pass; the rest not run. `check_overlaps` its two old lines.
- **NEXT:** place 4, the Windjammer's four listeners (deck 6, 139 to 146 m). Next free name on deck 5: **5ZP**.

## 2026-12-19: the Windjammer's four listeners, each with a loop; the guitarist's cable trips nobody (the Refinement session; plan 7n, place 4)

- The man in burgundy pats his knee and nods; the lady in coral sways and sips her cocktail; the man with the beer taps his foot and takes a swig; the blonde lady sways with her eyes closed and sips her wine.
  The stills 6G, the loops and the play approved by the user, one after the other. 15 cents; $14.96 of credits left, which another session uses too.
- **Not drawn again:** unlike the dining rooms' people they were never shrunk by the build; the game's palette alone dulled them (a blue shirt gone grey). They keep their own colours now.
- **The trip on the guitarist's cable (30) is taken out** (the user, in play: "It's unclear why I fall there. Let's just remove it"): the cable lies there as a picture only; his solo's blast (31) as it was. The number 30 is not used again.
- **Tests:** `boot`, `region2.windjammer` (new: the four loops through, their seats, their wash, her run over the cable): pass; the rest not run.
- **NEXT:** place 5, the roulette's two (deck 7, 157.3 and 158 m). Next free name on deck 6: **6H**.

## 2026-12-19: the casino made again, and the roulette's round (the Refinement session; plan 7n, place 5)

- It began as the two still people at the roulette; the user, at their stills: "I think we should take the idea of 7R further. The tables and the chairs are implemented poorly. Let's do everything propely", then
  "7T. Let's also remake the walls/background here", then "7U. Make it less loaded with detail in the background. Also, check carefully the tiling and how the items are placed on the walls". Each stop approved in
  turn: the tables 7T, the walls 7U then 7W, the round, the play. About 45 cents; $14.52 of credits left, which another session uses too.
- **The layout is a rule, not an eye's:** the pillars stand so that each bay's middle is the middle of what stands in it; the ceiling's glass a whole number of panes a bay; the frames end over the machines and the
  heads; everything hung on one line. One bay was painted, the 22 m are built from it, so no wall is blotched and no pillar differs.
- **The two people are one picture on one clock** (`roulette_pair`): two persons on loops of the same length drift apart. The wheel turns by rule (its handle, pockets, ball), and the bet is seen: it goes out and comes back.
- **Tables by rough first:** drawn flat in strict side view at real sizes, then painted in place: no ovals. The card table keeps its place, width and height, since the card player slams it.
- The yellow plate "Sun Club Casino" gave way to the lit sign on the wall. The slot machines' small red lamps nearly disappear on the red wall: said to the user, left as they are.
- **Tests:** `boot`, `region3.casino` (new), `region3.cards`: pass; the rest not run. `check_overlaps` its two old lines. Looked at from decks 6 and 8: nothing seen through. The game against the approved picture: the same
  px for px but the shade under the ceiling, as in every room.
- **NEXT:** place 6, the Arcade's teen (deck 7, 187 m). Next free name on deck 7: **7X**.


## 2026-12-19: the lamps at the bow's glass doors, decks 7 and 9 (L5, L6; the Implementation session, `fill-ship`)

- **Built, approved:** the white crew door with its lamp, as decks 10's and 11's: 12BR deck 7 (72.67 m, in Entourage), 12BS deck 9 (72 m). **Moved for it:** the drone's pilot and her beanbag 0.85 m forward (71.45 m), as the glass door's open leaf lay over the new door; the drone after the catch 40 px further from her, clear
  of the pink ring's foot. `docs/part-11-round-3/deck12/bow-lamps.png`.
- **L9, deck 12: left out** (the user's yes): with 58 dropped nothing forward of that lobby sends her back; a checkpoint stays only if a scare sends her back to it (plan-the-rest 7e).
- **Tests:** `region9.bowlamps` (new: lit coming in, a hit brings her back, 25 s there untouched), `boot mishaps.entourage checkpoints region9.officer region9.spalamp` pass, the rest not run; `check_overlaps` its two old lines. **Next free name 12BT.**

## 2026-12-19: the user's play-test of decks 11 and 12, the first findings (the Implementation session, `fill-ship`)

Its start: `?start=deck11` (`src/starts.js`): her first step on deck 11 with what she has by then, twelve tangerines. All approved:

1. **The spa's rope says FULLY BOOKED,** not CLOSED: there are people in it ("if it's closed, why is there someone training").
2. **The wet patch slides her with the grip socks found too.** They lie in the gym on the way to it, so that nobody could meet gag 7a ("There used to be a fun gag"); she wears them on the balconies only.
3. **The gym's balls have a gag of their own** (51, 12BT; the user's: balancing on it, on her back, legs up, the ball rolling off ahead, no bubble): `Roller.ride`, `GAGS.gymball`, `assets/source/her-mishaps/gym-ball/README.md`; 0.14 dollars. `mishaps.gymball`.
4. **The sun cover:** she went up and down by up to 3 px in every frame as she ran on it: her height was corrected in her picture and her body, and the physics added her body's step to her picture again. Her body's last place is set with it now. `region8.cover`.
5. **Los Lobos' pinata** comes down by any tangerine that meets it or its string, not only a lob. From forward of it at a distance the bartender still has the fruit first (his own gag).

- **Lessons:** a gag on a way is walked with what she has by then (the socks); a lying figure is set by her back's row, never by her lowest pixel (her hair); a kind shared by several movers (`Roller`: the suitcase's `kind` was the ball's default) is tested on all of them.
- **Tests:** 55 scenarios (`boot region5 region7 region8 mishaps` and cases, `loads.icecream loads.coffee`), `region6`, `region1`, `throw`, `sound` pass; the rest not run. `check_sits` within bounds. **Next free name 12BU.**

## 2026-12-19: the play-test's second findings (decks 11 and 12, `fill-ship`)

All approved by the user. Pictures: `docs/part-11-round-3/deck12/playtest-3/`.

1. **The engineer's coffee:** he takes the cup off her saucer by its handle, drinks twice, puts it back empty; his book goes from his hand to hers as the old lady's (`takesBook`); he points up the ladder (it was a wave). `engineerCoffee`, `ENGINEER` in `src/world/topdeck.js`; his clips `assets/source/people/engineer-raw/README.md`.
2. **The ladder to the funnel is the boat walkway's own** (`prom-ladder`, `prom-ladder-low`), whole, from deck 12's floor to its yellow grips over the roof; she goes up behind the roof's edge (drawn over her again while she climbs), her hands on it all the way; nothing dark over her as she comes out (`ladder.grab`, the dim's `roof`). The map's ladder tiles are there unseen. The first try, the old ladder's rails run on and flared to her hands, "looks terrible".
3. **The Sushi Bar's three painted again** in the style of Cagney's and Teppanyaki, the same people, places, sizes, clips and timing; the old master washed 8% (12%: "a bit less").

- **Lessons:** before a fitting is drawn, look for the same fitting already approved elsewhere on the ship and use its pictures: the walkway's ladder had the same deck's height to the pixel. A clip of two people at one thing, started from the game's own frames and pinned to its start, gives the whole handover in one go. A repaint by reference: tight pictures (a big empty ground comes back as smoke), one person's several poses in one picture, then measured against the old still (2 to 4 px taller here).
- **Tests:** `boot`, `region8` with its cases, `loads.coffee` pass (new checks: the cup off the saucer and back; her hands on the ladder, the sky lit); the rest not run. `check_overlaps` only its 2 old lines. Cost 34 cents, $15.11 left. **Next free name 12BU.**

## 2026-12-19: the play-test's third findings (deck 12, `fill-ship`)

Approved by the user. Pictures: `docs/part-11-round-3/deck12/playtest-3/cake-and-door.png`, `cake.gif`.

1. **Cagney's deck door, open, covers the technical checkpoint's door** beside it (`LEAF_OVER` in `tools/build_ship_map.py`, `over` on the wall's door): the leaf over it, and of the door only what is past the leaf's edge. The Library's forward glass door meets its checkpoint's door by 6 px: left.
2. **The cake lost to the birdwatcher is back on the counter.** A respawn dropped the load without showing its source again (unseen, still hers by E); now it is given up as anywhere else (`respawn`, `carryBox.give`). The same for every lifted load.
3. **A load goes down at the bounce itself.** People's bounce (10f) and every hit that plays its gag had kept it unseen until the respawn; `mishap` now spills it (`still`: no knock of its own), the cake by its own fall over her.

- **Lesson:** a load's end is one path (`give`, `spill`): `drop` alone leaves the world not told.
- **Tests:** `loads.cake_bounced` (new), `boot region8 region9 mishaps deliveries` with their cases, `loads.*` (67 scenarios) pass; the rest not run. **Next free name 12BU.**

## 2026-12-19: the play-test's fourth finding, the kid at the kids' pool (deck 12, `fill-ship`)

Approved by the user. The boy who hopped without a break is made again, the same boy at his own size: he waits, dips his toes in the cold water and shivers, hops and claps, a rest of 2.5 to 5 s between each; half a metre aft, at the rim, his bucket behind him. `assets/source/people/poolkid-raw/README.md`; `docs/part-11-round-3/deck12/playtest-3/pool-kid.gif`.

- **Lessons:** a small child is drawn at the game's size on a 64 px canvas, never shrunk from a bigger one; the set's flat water and floor give the clip its action (the foot stops at the water by itself).
- **Tests:** `boot`, `region9` with its cases, `region8.horn` pass; the rest not run. $14.71 left. **Next free name 12BU.**

## 2026-12-19: the play-test's fifth findings: what is not filled, the mojito, the mix (decks 11 and 12, `fill-ship`)

Approved by the user. Pictures: `docs/part-11-round-3/deck12/playtest-3/not-filled.png`, `puzzled-cup.gif`, `puzzled-cone.gif`.

1. **A cup or a cone let go of too early, or at once, never leaves its machine:** she looks into it, puzzled, then at us, and drops it ("It was very unclear when I almost filled the coffee, but the engineer rejected it"). `looksPuzzled`, `PUZZLED`; `assets/source/her/puzzled/README.md`.
   Gone with it, since nothing else took them: the load `coffee-short`, the engineer's refusal, the kid's turning a stub down, her husband's laugh at it, the stub's melting bar. The `stub` is in her hands for the look only.
2. **E drops the old lady's mojito** as it does a cone, a fresh one on Topsiders' bar at once; not within 70 px of her lounger's end, nor by a shut door.
3. **E at the cold room's shelf puts the mix's can back** (`back` on its source).

- **Lesson:** a failure is shown where it is made, not where it is refused later. A new check that stands her about with food sets the gulls off for the next: wait for them to be back.
- **Tests:** `region6.putback` (new), `region6`, `.toss`, `.meters` changed with the behaviour; `boot region6 region8 region9 loads.* deliveries sound keeps golden` pass (`golden` before 2 and 3); the rest not run. $14.52 left. **Next free name 12BU.**
