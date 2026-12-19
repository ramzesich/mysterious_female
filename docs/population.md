# Populating the ship: the spec

Every object, item, person, hazard, secret and scene the plan of `GAME_DESIGN.md` §6.1 puts on the
ship, in place, with its behaviour. A spec to build from (2026-11-10), not code: positions are metres
from the bow on the deck named (the builder's `x_of(m)`), and the build snaps them to the map's tiles
and to the rules of `CLAUDE.md` (a cabin door is never within 2 m of a crew door or a trunk; nothing
floats; human-sized things are sized to her). Where this spec and §6.1 differ, this spec is the later,
finer word, and §6.1 was patched to match (the funnel's door, the balcony partitions, the tangerines).

Each entity has an **id** for the layout file (`tools/ship_layout.py`) and the map builder:
`npc_` a person, `amb_` scenery people (no collision, no bubble), `haz_` a hazard or obstacle, `blk_`
a block on a flight, `rdr_` a card reader on a door or flight, `door_` a one-way or scripted door,
`tan_` a tangerine, `book_` a library book, `item_` another pickup, `src_` a tray source, `cp_` a
checkpoint, `sec_` a secret (the twenty-five of GAME_DESIGN.md §6.1.11, the bouquet's `sec_bouquet` in the ceremony's place since 2026-12-17; the user, 2026-12-05; Guest Services' `sec_mic` 2026-12-14; the chute's `sec_chute` and the cat portrait's `sec_cat_look` 2026-12-09, the towel animals' `sec_towelart` and the Medical Center's `sec_bell`, `sec_eye_chart`, `sec_scale` 2026-12-13), `quirk_` a quirk that is
none, `prop_` a thing only to look at, `slot_` a photo slot, `room_` an enterable room, `bb_` a Bumbot
beat, `riv_` a rival appearance, `scn_` a scripted scene, `sign_` a sign, `gull_` and `gust_` the
weather.

## 1. The behaviour catalogue

Behaviours are named once here and referenced by the tables. Distances in metres, times in seconds,
speeds in m/s (her run is about 4 m/s; a cabin door every 4 m).

| Behaviour | Meaning |
|---|---|
| `static` | Stands or sits in place with an idle clip. A bubble shows its pictogram when she is within the range given and the errand is open |
| `loop(a, b, v)` | Walks between a and b at v, turning at the ends; a collision is the effect named (a bump, a spill, a block) |
| `patrol(a, b, v, act)` | Like loop, with an action `act` fired when she is in range in front of it |
| `platform(a, b, v)` | A moving thing she can stand on; it stops and beeps while she is within 2 m ahead of it on the floor |
| `timed(T, t, span)` | Every T seconds it is active for t seconds over the span named; contact while active is the scare named; the tell shows 0.7 s before |
| `random(T1-T2, t)` | As timed, with a random period between T1 and T2 |
| `reactive(r, d)` | Fires when she comes within r, after a tell lasting d; then rests 4 s |
| `trap(r)` | Hidden: fires on contact or on passing within r at running speed; its tell is a muted background prop |
| `block(lift)` | A thing or person across a flight with a rope and a sign; `lift` is the event that removes it for good |
| `oneway(from)` | A door shut from one side until she has come through it from `from`; then open both ways |
| `pickup` | E takes it (books, cards, the socks, the parasol); tangerines are taken by touch |
| `source(thing)` | E takes a tray of `thing`; it always has more |
| `machine` | The soft serve: hold E, release in the band (§6.1.2) |
| `room` | An enterable room shown in the corridor's place, the deck dimmed round it (`ROOM_DIM`); E at its door goes in and out |
| `quirk(trigger)` | A moment with no reward: `still(s)` after standing still s seconds on the spot; `E` on the thing |
| `scene` | Scripted, input locked, steps listed in §9 |
| `glimpse(when)` | Bumbot or the rival seen in the background once, unreachable, under the condition named |

Scares follow §5.6: contact with a hazard plays the fright named, she runs off the screen, and she
steps out of her checkpoint, the lamp she passed last (§5.5, since 2026-11-30), everything kept. A hazard that would get her
while she carries a tray spills the tray instead (never a scare) unless the table says otherwise.

## 2. The global tables

### 2.1 The cards and the verbs

| Id | What | Where | How | Opens |
|---|---|---|---|---|
| `item_card_deck` | Deck card, blue | Deck 4, 66, the gangway officer | Given for his lunch | §6.1.5 |
| `item_card_ent` | Entertainment card, red | Deck 6, 246, the stage manager | Given for his pills: the bottle (`item_pills`) or the strip (`item_strip`) | §6.1.5 |
| `item_card_hk` | Housekeeping card, green | Deck 9, 170.9, the steward | Given for his round | §6.1.5 |
| `item_card_off` | Officer's card, gold | Deck 12, 132.05, on the sun deck | Dropped by the rival at the horn; a glint; E | Every reader |
| `item_dash` | The lunge (with the cry, which is hers from the start; the save's verb is still `dash`) | Deck 5, 247, the fruit bowl | The scream at near-catch 1 | §3.2 |
| (`item_push`) | Pushing carts | (Nothing to get or learn: the steward's trolley and the linen room's cart are hers to push from the start; the user, 2026-12-13) | E at the cart's end, then walk | |
| `item_crawl` | Crawling | Deck 9, the family's cabins: the children's fort (2026-12-13; at the linen room's near-catch before) | ↓ at either side of it, then on | The shaft, laundry lines, the pillow fort |
| `item_socks` | Grip socks | Deck 11, 96, the gym's rack | E | Wall jumps |
| `item_parasol` | The parasol | Deck 12, 130, the old lady's sunbed, after the horn | E | The glide |

(No glyph and no hint shows how any of them is used, here or in the tables and scenes below that
still name one: the user, 2026-11-14, "part of the game is figuring things out". GAME_DESIGN.md §7.1.)

### 2.2 The books (ten here; fourteen in all)

Pocket items; the HUD counts them. Returned at `src_trolley` (deck 6, 167); read at `chair`
(deck 6, 172). The titles are the user's, given 2026-11-18: GAME_DESIGN.md §6.1.2 has the table
(fourteen books with the four of docs/plan-three-uses.md §4.1), and where a title shows (the cover
over the screen when she gets a book; ~~the shelf seen close, E at `sec_shelf`~~, dropped 2026-11-22). ~~Each book's page,
read in the chair, hints at the hidden thing named (drawn, no words).~~ Since 2026-11-21 each book's page is its real
opening (text only, `assets/source/pages/README.md`), read in any of the Library's seven armchairs or on her bed; the
last column is what the drawn pages hinted at until then.

| Id | Region | Where | How she gets it | Its page hints at |
|---|---|---|---|---|
| `book_6` | 6 | Deck 5, 134, in the shore excursions' brochure stand, the bottom row's middle pocket (the user, 2026-11-23; book 1's place at the Atrium Café's table till then) | Pickup, before she knows what it is for | The galley's crate behind the Seven Seas' crew door |
| `book_2` | 2 | The lifeboat at 143 on the boat walkway, on the bench left of its ladder (since 2026-11-21) | Pickup inside `room_lifeboat` | The trap door in the stage |
| `book_3` | 3 | Deck 6, 254, the dressing room's make-up table | Pickup inside `room_dressing` (the stage door, red) | The jackpot machine's glint |
| `book_4` | 4 | Deck 9, 134, the honeymoon couple | Their thanks for their picture | The pantry passage between the kitchens |
| `book_5` | 5 | Deck 8, cabin 8206, on the bed | Pickup (a book like the rest since 2026-11-21: the bed is one of the places she reads, E on it) | Deck 7's stern strip |
| `book_1` | 1 | Deck 11, 216, her husband (*Atomic Habits*, since 2026-11-23, the user: "switch the book to the Atomic Habits one"; from his fist, his `give` clip) | His thanks for a perfect cone | Los Lobos' piñata |
| `book_7` | 7 | Deck 10, 235, the balcony guest | His thanks for his door | The telescope on the funnel |
| `book_8` | 8 | Deck 12, 128.5, from the old lady's hand for her mojito; on her lounger after the horn if she never had one | E at her; pickup | The lighting bridge over the stage |
| `book_9` | 8 | Deck 12, 166, the engineer at the technical door | He hands it over with his thanks for the coffee (since 2026-11-27; he lent it on the funnel's top after the horn) | The chapel's moment |
| `book_10` | 9 | Deck 10, 38, the bridge's chart table | Pickup | The odd book on the library's top shelf |
| `book_11` | 11 | Deck 7, the boat walkway's aft end, past the drill, on the lid of a life-jacket box (`prop_lifejacket_box`, 2026-11-21) | Pickup | (no hint: every page its book's opening since 2026-11-21) |
| `book_14` | 14 | Deck 9, the officers' corridor's forward end (27.6 m), between its end wall and the captain's door, on a half-moon console table (`prop_console_9`, 2026-11-21) | Pickup | (no hint) |

### 2.3 The tangerines (45 here; 58 in the game, and the towel animals')

Placed where food is; by touch. Trim to taste; §6.1 says about 40. (The table is the plan as first
written; `TANGERINES` in `tools/population.py` is what the game has: 53, and since 2026-11-15 the
three in her crew cabin's bowl, 56; 57 since 2026-12-06, the jackpot's three instead of two; 58 since 2026-12-13, the pillows' delivery's. Not in the table,
having no end: one for each towel animal at `towelcart_10`, 2026-12-13, `save.given`. Every press of D costs one: GAME_DESIGN.md §3.2.)

| Deck | m | Id | On what | Count |
|---|---|---|---|---|
| 3 | 90 | `tan_3_bowl_1` to `_3` | The bowl on her crew cabin's desk, each where it was painted (the user, 2026-11-15) | 3 |
| 4 | 30 | `tan_4_30` | On a room-service tray on its stand, by the luggage stack (2026-11-25, plan-the-rest §7d) | 1 |
| 4 | 112 | `tan_4_laundry` | A shelf in the laundry (`room_laundry`), the laundress at her table clear of it | 1 |
| 4 | 165 | `tan_4_store` | Crates in the dry store (`room_store`) | 2 |
| 5 | 83.6 | `tan_5_cafe` | On the Atrium Café's table, 2 px into its top (the user, 2026-12-14; its fruit bowl, hidden behind it, gone) | 1 |
| 5 | 190 | `tan_5_dessert` | The Four Seasons' dessert cart, on its plate | 1 |
| 5 | 244-245 | `tan_5_bowl_1` to `_3` | Out of the Seven Seas' fruit bowl as Bumbot knocks it off the pass's counter: each where it rolls to rest (2026-11-24) | 3 |
| 5 | 253 | `tan_5_galley` | The crate in the galley (`room_galley`), breakable: `sec_crate_galley`, a secret (2026-12-05); 18 px from its left wall since 2026-12-06 (was 36), its own picture; broken, its two hop out and are hers after a moment (`src/world/crate.js`) | 2 |
| 6 | 26 | `tan_6_high` | The fire-hose cabinet's top, reached from the delivery robot's roof | 1 |
| 6 | 142 | `tan_6_windjammer` | The Windjammer's bar | 1 |
| 7 | 160 | `tan_7_jackpot` | The jackpot machine (`sec_jackpot`): out of its tray onto the carpet ahead of her (2026-12-06) | 3 |
| 7 | 182.7 | `tan_7_tradewinds` | A gift basket in Tradewinds (moved with the basket for row 31, 2026-12-06) | 1 |
| 8 | 41.4 | `tan_8_8206` | On cabin 8206's desk, right of the phone (the welcome basket: prop B, §7d); still there on the day after if not picked up (the user, 2026-11-22) | 2 |
| 8 | 246 | `tan_8_aft` | A room-service tray on its stand, deck 8 aft, side by side (two since 2026-12-14: one was the old lady's) | 2 |
| 8 (out) | 100 | `tan_8_balc_fwd` | A balcony table | 1 |
| 8 (out) | 245 | `tan_8_balc_aft` | A balcony table | 1 |
| 9 | 150 | `tan_9_balcabin` | The balcony cabin's basket | 1 |
| 9 | 169.6 | `tan_9_cart` | A standing room-service cart, on its plate | 1 |
| 9 | 185.6 | `tan_9_luggage` | On a room-service tray on its stand, past the family's far door (behind the luggage stack until that went, 2026-12-13) | 1 |
| 9 (out) | 66.4 | `tan_9_balc_fwd` | A balcony table on the row's first balcony, forward of its plant (part 11's T, 2026-12-12: one of the piñata's three) | 1 |
| 9 | 243.6 | `tan_9_pillows` | Cabin 9245's thanks for the pillows (`dlv_pillows`): tossed out of the door's gap into her hands (the user, 2026-12-13) | 1 |
| 9 (out) | 240 | `tan_9_balc` | A balcony table (the tangerine 4 px aft and 3 px down into its top, the user, 2026-12-12) | 1 |
| 10 | 182 | `tan_10_mid` | A room-service tray on its stand | 1 |
| 11 | 32 | `tan_11_spa` | The green fruit bowl on the spa reception's desk | 1 |
| 11 | 145 | `tan_11_topsiders` | The green fruit bowl on Topsiders' counter | 1 |
| 11 | 166.8 | `tan_11_fruit` | The green fruit bowl on the Garden Café's table, before the queue (2026-11-25; at 187.2 until the room was mirrored, 2026-12-14) | 2 |
| 11 | 232.38 | `tan_11_crates` | Behind stacked crates between the Garden Café's two palms, aft of her husband's table, breakable (at 209, then 217.9 by the build, they stood on the cone's way to him: moved 2026-11-23, the user; two of the galley's crate since 2026-12-06, moved forward one crate width from 232.8: `src/world/crate.js`; one in each since 2026-12-17, `tan_11_crates_top` the upper one's, at 232.95) | 2 |
| 12 | 54 | `tan_12_spinnaker` | The Spinnaker's bar | 2 |
| 7 | 51.8 | `tan_7_ballpit2` | In the ball pit, 0.6 m from its first one (the old lady's other one, the user, 2026-12-14) | 1 |
| 12 | 72.6 | `tan_12_restroom` | The restrooms' counter by the Chapel, right of the tap (was `tan_12_cagneys`, balanced on Cagney's trolley; moved 2026-11-24, the user) | 1 |
| 12 | 211 | `tan_12_pinata` | Los Lobos' piñata, broken by the lunge | 2 |
| The funnel | 186 | `tan_funnel` | The engineer's lunch box | 1 |
| | | | **Total** | **41** |

### 2.4 The photo slots (8: seven pictures and the engraving)

A framed picture; E opens it full screen; the picture is the user's (§6.4).

| Id | Where | Needs |
|---|---|---|
| `pic_lifeboat` | Inside the lifeboat at 143, standing on its bench aft (336 px in; 2026-11-25, the user's "I ❤ BAT YAM") | `room_lifeboat` |
| ~~`slot_lighting`~~ `sec_engraving` | The lighting catwalk's end, over the stage | `room_lighting` (red). **Since 2026-12-02 no picture:** the words of the user's photo, "ФСБ ПАСУТ СУКИ!", scratched into the handrail where the railing now ends at a post; E shows its close-up (`assets/source/closeups/engraving/`) |
| `slot_stern` | Deck 7's stern strip, 253, on the stern structure | A drop from deck 8's stern terrace; the socks to climb back |
| `pic_balcony` | Deck 8's first balcony of all, 74.17 m (the plan's `slot_stern` moved there) | **A painting on an easel** standing on the balcony's floor behind its glass front, seen in profile (2026-12-02; it was a small frame on the door's glass); she is stopped 20 px aft of it, as at her crew cabin's mirror; E opens the painting: the user's sturgeon swimming in the sea (`assets/source/photos/balcony/`) |
| ~~`slot_chapel`~~ `pic_sushi` | The Sushi Bar's wall, deck 12, 180.04 m, right of the chef's counter (the Chapel's until 2026-12-06: the user, "I'm taking the photo out of here") | From the start: the user's photo of Bumbot eyeing a packet of crab sticks; washed 12% at rest, pulsing up to full colour |
| `pic_nook` | The reading nook's wall, over its table | All fourteen books, the odd book (her armchair at home, the user's photo) |
| `pic_plaque` | Deck 7's forward plaque wall, 84.03 m: the lower piece of the second column, at her chest, the map's own piece, pulsing (plan-the-rest row 90, the user, 2026-12-05: "It should behave as a picture frame"); since 2026-12-06 the user's watercolour small in a gold frame in the certificate's place (`plaque-reader`, at the wall's 20%) | Nothing; E opens the user's watercolour of a reader |
| `pic_cucina` | La Cucina's wall, deck 5, 154.25 m, between its entrance and its first window | A perfect cone for him: the photo of the two of them at La Cucina's window table (the user's), on its wall from the start (since 2026-12-02, the user: "The picture always hangs there"; till then up once the table scene was done; it stood on his table till 2026-11-23: "I would leave only the book") |
| `pic_crewcabin` | Her crew cabin (deck 3), over her bed: the small picture of Bumbot by the fruit bowl drawn into the room (`inroom`, pulsing by its frame) | From the start (the user, 2026-12-09): E opens the user's photo of him by the bowl, blurred round him and the bowl, redrawn (`assets/source/photos/crewcabin/`) |

### 2.5 The checkpoints (21 places, 25 as the game counts them)

Since 2026-11-26 (`docs/plan-the-rest.md` §7e, the user's nineteen of 2026-11-19, built and approved in play): a
checkpoint stays only if a scare sends her back to it and taking it away would cost her hazards to do again. Since
2026-11-30 she has one checkpoint, the lamp she passed last, none switched while she carries a load (§5.5), 2 s of
blinking after a respawn; deck 4's midships trunk's lamp is deck 5's pantry's now (`cp_5_pantry`, 191.5 m). Each door is its place's own; the green lamp over it says
checkpoint. In the code: `CHECKPOINTS`, the rooms' `checkpoint`, `BALCONY_CPS` in `tools/population.py`. (A twentieth, the user,
2026-11-28: the galley's door behind the Seven Seas' pass, `cp_galley`, lit as near-catch 1 ends. A twenty-first, the
user, 2026-11-28, built 2026-11-29: the lamp over the midships trunk's door on deck 5, `cp_5_trunk`.)

| Id | Deck | m | Door | Region |
|---|---|---|---|---|
| `cp_crew` | 3 | 90 | Her crew cabin's door, deck 3's crew corridor (the start, lit from the start: the user, 2026-11-14) | 1 |
| `cp_gangway` | 4 | 72 | The gangway lobby's crew door (the start until 2026-11-14) | 1 |
| `cp_laundry` | 4 | 111.6 | The lamp over the laundry's door | 4 |
| `cp_5_trunk` | 5 | 125.2 | The lamp over the midships trunk's own door, above its arrows (part 11's third round) | 1 |
| `cp_library` | 6 | 160.9 | A walnut door, centred in the Library's panelling beside its promenade door | 2 |
| `cp_foyer` | 6 | 205.3 | A burgundy padded theatre door, a metre aft of the Stardust Lounge's marquee | 3 |
| `cp_7_aft` | 7 | 189.15 | A navy padded theatre door in the Arcade, a clear metre each side | 3 |
| `cp_8206` | 8 | 43.3 | The lamp over cabin 8206's door | 5 |
| `cp_9_arrive` | 9 | 118 | The lamp over the crew trunk's own door, above its arrows; lit as she steps out | 4 |
| `cp_9_mid` | 9 | 190 | A crew door at the corridor's aft end | 4 |
| `cp_7_entourage` | 7 | 72.67 | The white crew door in Entourage by its glass door (L5, 12BR, the user, 2026-12-19): the drone's, the cans' and the kids' hits come back here; the drone's pilot 0.85 m further forward for it | 9 |
| `cp_9_officers` | 9 | 72 | The white crew door at the officers' corridor's aft end, as deck 10's (L6, 12BS, the user, 2026-12-19): the measuring officer's, the planes' and the waltz's hits | 9 |
| `cp_10_officers` | 10 | 72 | The white crew door at the officers' corridor's aft end, 2 m past the glass door her Officer's card opens (L7, the Refinement session's 10BB, 2026-12-14): a hit by the officer who tosses his cap comes back here, not at Cagney's | 9 |
| `cp_bridge` | 10 | 43 | The crew door by the bridge (the finale's retry) | 10 |
| `cp_gym` | 11 | 82.6 | The crew door between the forward lobby and the gym's windows | 6 |
| `cp_spa` | 11 | 72.21 | The white crew door inside the spa, forward of the water cooler (L8, 11DV, the user, 2026-12-15): off the forward stairs or the lift she never passes the gym's, and the sauna's steam sent her back to Cagney's | 9 |
| `cp_12_terrace` | 12 | 214.25 | On the outer face of the wall over the terrace's door, where she arrives from the climb (L4, the user, 2026-12-18): Teppanyaki's flare sent her back down to deck 11's café |
| `cp_pool` | 11 | 140.81 | The pool attendant's hut, wholly on the deck's wood (10 px aft, the user, 2026-11-26) | 6 |
| `cp_garden` | 11 | 193.354 | The Garden Café's service door, its window run ending short of it (192 until 2026-12-14) | 6 |
| `cp_technical` | 12 | 165 | A mahogany door at Cagney's forward end, the roof ladder's foot | 8 |
| `cp_balc_9` | 9 (out) | 150 | The balcony cabin, its balcony door only | 7 |
| `cp_hall_8m`/`cp_balc_8m`, `cp_hall_8a`/`cp_balc_8a`, `cp_hall_9a`/`cp_balc_9a`, `cp_hall_10a`/`cp_balc_10a` | 8, 9, 10 | | The four hallways' cabins with an ajar balcony door, both sides | 7 |

Gone (§7e): `cp_6_fwd`, `cp_4_aft`, `cp_station`, `cp_officer`, `cp_hall_guest`/`cp_balc_guest`, `cp_chapel`,
`cp_funnel` (a scare on its stairway or its top comes back at the technical door), `cp_balcabin`.

### 2.6 The locks

Readers (`rdr_`) sit beside crew doors and trunks only, lit in their colour: public stairs and doors
are never card-locked (the user, 2026-11-11). Blocks (`blk_`) stand across a flight or a doorway with
a rope and a sign. Every stair core has its own: forward 74-82, midship 102-110, aft 194-202, the
atrium 82-102. The build's lists are in `tools/ship_layout.py` (`FLIGHT_LOCKS`, `BLOCKS`,
`DOOR_LOCKS`, `END_WALL_LOCKS`).

| Id | Where | Kind | Opens or lifts |
|---|---|---|---|
| `blk_search` | Forward core, flight 5-6 | **The security officer on the second step**, looking up the stairs (`amb_search_5`, deck 5; the user, 2026-12-17); no rope, no sign | Region 2 opens |
| `rdr_midships_trunk` | Decks 4 and 5, 125, the midships crew trunk's doors | Blue | The Deck card: region 1's way up into Bliss |
| `amb_clean_5` (was `haz_cleaner_5`, `blk_cleaner`) | Midship core, flight 5-6 | **The cleaner on the fourth step**, facing up, mopping the step above (`mop-stairs`; the user, 2026-12-18), behind her, out of her way; under the mop her puddle (`haz_mop_5`), forward of it the yellow WET FLOOR stand (105.0 m); no rope at the foot, "WET FLOOR" on a rope at the top (deck 6). From 2026-11-29 to 2026-12-18 she stood in her way at the foot, a standing line of one | Region 3 opens |
| `amb_rehearse_him`, `amb_rehearse_her` (was `blk_rehearsal`) | Aft core, flight 5-6 | **The show's two dancers rehearsing on it** (the user, 2026-12-18): he on the second step facing up, she on the fifth facing down, their `dance`, behind her; no rope at the foot, "REHEARSAL IN PROGRESS" on a rope at the top (deck 6). A rope alone until then | Region 3 opens |
| `amb_photo_5`, `amb_posed_5` (were `haz_photo_5`, `haz_posed_5`; `blk_photographer`) | The atrium's stairs, 5-6: **on the double staircase itself since 2026-12-12** (the user): the photographer on the forward arm's sixth step of sixteen, the wedding's bride on the aft arm's, facing each other, behind the near balustrade; the rope with its sign at the foot and at each arm's top on deck 6; the session's screen with its two flashes forward of the staircase at 88.375 m, 1 px down, standing idle | The photographer photographing the bride on the staircase, his camera's flash every 6 s only to be seen (`flashes[1]`, `show`); out of her reach, in full colour; the floor under them a free walk | Region 3 opens (`lifted:photographer`, so under `?cards=all` too): nobody on the staircase; the photographer (87.25 m) and the old lady (89.42 m) either side of the screen, in her way, `haz_photo_5`, `haz_posed_5`; until the catch |
| `blk_florist` | Forward core, flight 7-8 | The florist's six vases on its first six steps (`prop_florist_1` to `_6`, since 2026-12-18), "DELIVERY" at deck 8's end only | Region 5 opens |
| `blk_auction` | Midship core, flight 7-8 | The Art Gallery's four auction boxes on its steps (`prop_auction_box_2`, `_5`, `_8`, `_11`, since 2026-12-18, cut from the generated crates of 2026-12-06: `assets/source/things/tries/auction-crates/`), "ART AUCTION" at deck 8's end only | Region 4 opens |
| `blk_scenery` | Aft core, flight 7-8 | The theatre's scenery paintings on its steps, the palm on the second, the sunset on the fifth (`prop_flat_1`, `_2`, since 2026-12-18; generated 2026-12-09, cut to 22 px wide, washed 20%: `thing:flat-palm`, `thing:flat-sun`), "SCENERY MOVE" at both ends | Region 4 opens |
| `blk_carpet` | (Gone 2026-12-11 with the atrium's own flights above deck 6: it stood on the 7-8 flight, on deck 7 at 88) | The sign "CARPET WORKS" (the fitter kneeling by a red roll until 2026-12-07; he is `haz_fitter_7` now, and stays) | |
| `rdr_fwd_9_lobby`, `rdr_fwd_10_lobby` | The forward lobbies of decks 9 and 10: their doors at 74 and 82 | Gold | The Officer's card; the flights pass through untouched |
| `blk_sofa` | Midship core, flight 10-11 | **A sofa stuck on the stairs** (the user, 2026-12-13, 10X to 10AD; a table of towel animals until then): a skinny newcomer heaves it up three times, wipes his forehead, listens; the old hand, sitting over it, scratches his head, then points the other way. No rope, no sign: she at the foot only shrugs. Washed 12%. No dash, no tangerine: they are up on the stairs | Region 6 opens |
| `fans10`, `fans` | Aft core, flights 10-11 and 11-12 | The bearded fan sitting on the stairs, waiting for the Sports Bar, his mug empty; no rope, no sign (11BY, 2026-12-15, `src/world/stairfan.js`) | 10-11: region 6 opens (he moves up a flight); 11-12: region 8 opens |
| `blk_carpenter` (block `panel`) | Midship core, flight 11-12 | **The ship's carpenter and his loose wall panel**, "WALL REPAIR" (the user, 2026-12-14, 11AI; a painter by the lift's doors until then): on the stairs' fourth and fifth steps (one higher since the hall was redecorated, 2026-12-17, the panel its own cloth), behind the rope and the glass railing, he admires the panel, it slips off its corner, he catches it, heaves it back, presses it in and is pleased again (6.2 s, a knock as it drops; he washed 12%; `src/world/carpenter.js`, `tools/build_carpenter.py`). In the background: no hit, her dash is nothing to him, a tangerine flies as if he were not there. Gone with the hole at the horn. The midship lift's deck 12 is dark as long (`LANDING_FLAGS` in `tools/ship_layout.py`). `?at=carpenter11`; `region6.carpenter` | The horn (region 8 until 2026-12-14) |
| `blk_wedding` | Forward core, flight 11-12, and deck 12's lobbies 67-82 | The wedding party; from below, since 2026-12-18, the flight dressed for it: the Chapel's flower stands on its steps 2 and 5 (`prop_wedding_stand_2`, `_5`), white bows and a ribbon on the handrail (`prop_wedding_rail`), "PRIVATE EVENT" at both ends | The cake |
| `blk_magnums` | Deck 7, 110, the midship lobby's door into Magnum's | A rope, "CLOSED" | Region 3 opens |
| `rdr_entourage` | Deck 7, 74, the forward lobby's door into Entourage | Gold | The Officer's card |
| `rdr_trunk_bliss` | Deck 6, 118 and deck 7, 118, the Bliss/Magnum's trunk's doors | Red | The Entertainment card |
| `rdr_stagedoor` | Deck 6, 254, the stage door | Red | `room_dressing` |
| `rdr_booth` | Deck 7, 241.65 (206 till 2026-12-05), the lighting booth | Red | `room_lighting` |
| `rdr_gate` | The promenade, 125, the lifeboat station's gate | Blue | The ladder to the boat walkway |
| `rdr_balcabin` | Deck 9, 150, the balcony cabin's door | Green | `room_balcabin_9` |
| `rdr_guest` | Deck 10, 235, the balcony guest's door | Green | `room_guest_10` |
| `rdr_pantry_5a`, `rdr_pantry_5b` | Deck 5, 167 and 169 | Green | `room_pantry` (both ends) |
| `rdr_store` | Deck 4, 165 | Green | `room_store` |
| `rdr_laundry` | Deck 4, 112 | Green | `room_laundry` |
| `rdr_linen` | Deck 9, 115.4 (one cabin door aft of 111.4 since 2026-11-23), the linen room's crew door | Green | The linen room (the shaft) |
| `rdr_chute` | Deck 9, the linen room's hatch | Green | The chute |
| `rdr_coldroom` | Deck 11, 170.5, the Garden Café's cold room | Green | `room_coldroom` |
| `blk_spa` | Deck 11, 74, the spa's door | A rope, "FULLY BOOKED" ("CLOSED" until 2026-12-19: there are people in it) | Region 9 opens |
| `rdr_bridge` | Deck 10, 40, the bridge's door | Gold | The bridge |
| `door_library_aft` | Deck 6, 194 | Shut by `blk_quiet` (a rope, "QUIET PLEASE"); it swings aft, into the stair lobby (2026-11-24) | Bumbot knocks the rope stand into it (`bb_2`): open for good, the stand lying in its doorway |
| `door_8_fwd_lobby` | Deck 8, 74 | `oneway(the corridor)` | The duct drops her inside |
| `door_8_mid_lobbies`, `door_8_aft_lobbies`, `door_9_aft_lobbies`, `door_10_mid_lobbies`, `door_10_aft_lobbies` | Each hallway's doors at its lobby ends. **Each has a push bar on its free side and a plain face on the other (built 2026-11-18; docs/plan-three-uses.md, step 4a): it swings away from its free side, and once she has come through it stays propped open** | `oneway(the corridor)` | A balcony door, or the pool's hatch |
| `door_theatre_trunk` | Deck 4, 240 | `oneway(deck 6)` | The theatre's trunk, as built |
| `door_midships_trunk_6` | Deck 6, 125 | `oneway(deck 6)` | Opens from Bliss first |
| `door_mooring` | Deck 7, 21.4 | Shut; opens from the mooring deck after the catch | The way home |
| `door_hatch_bridge` | Deck 10, 27, the ceiling | Shut until the alarm (`scn_alarm`) | The ladder drops |
| `door_hatch_pool` | Deck 11, 128.5, the pool's floor | There from the start, washed out under the water; used once the pool is drained (`scn_drain`) | Down its ladder, out of deck 10's ceiling panel |

### 2.7 The glass elevators' panels and the cores' panels

(Two glass elevators side by side since 2026-12-11, decks 6 to 10, no deck 5 landing: the user's stairs overhaul.)

| After | Each glass elevator lights | The cores' elevators light |
|---|---|---|
| The start | none | 4, 5 |
| Region 2 | 6, 7 | 4-7 |
| Region 4 | 6-10 | 4-10 (8 and 10 at their midship lobbies) |
| Region 6 | 6-10 | 4-11 |
| Region 8 | 6-10 | 4-12 |

### 2.8 The HUD and the save

The HUD: four card slots (lit when held); the tangerine count; the dash's countdown; the books'
count; the carried thing with its bar under her (a melting cone, a cooling cup or pot, the cake's balance). (No key glyph: every hint
was taken out on 2026-11-14.) The save keeps: the cards, the verbs, the regions opened, each block lifted, each
one-way door opened, each book (found, returned, read), each tangerine taken, each secret and quirk
seen, each errand's state, each Bumbot beat done, the machine refilled, the kid's ally state, the old
lady's doze, the wedding, the horn, the alarm, the catch, the way home; the towel's place (§8).

### 2.9 The hits: each hazard's scenarios, gag, sounds and checks (as built, 2026-11-19)

Every hazard that can hit her, with its scenarios of `docs/plan-three-uses.md` §1.6 (`MISHAP_SCENES` in
`src/config.js`; which one by the side and who was moving, `src/world/mishaps.js`), the gag each plays
(**whatever she carries**: only a gull, 20 to 22, takes a tangerine instead, 1.2a), the sounds on top of
the fright's (`sfx.scare`; a gag's own are played on its clips' frames, `GAGS[...].sounds`), and the
playtests that make the hit and check it (`mishaps` makes each through its own code, with none on her and
with two). A start place by each: `docs/start-links.md`.

**Part 11's third round, deck 5 (2026-11-29), all checked by `region1.fill`, none on her and two:** `passenger` (the two
strolling `haz_stroll_5`, the four at the posters `haz_line_5`): 10f (`gag-cart-bounce`) however she meets them (until the user's play of 2026-11-29 a head-on meeting
with one walking was 9a, the spin: "the spin will be played when only someone runs into her, or something approximately
her size or bigger, moves relatively fast into her. And the lamp in the theater"); `mop` (`haz_mop_5`, the cleaner's puddle since 2026-12-18): 1, the built slip; `car` (`haz_car_5`): 25a at her front, 25b at her
back, the built falls; `haz_flare_5`: 19, as Teppanyaki's. A load: spilled by the car, the wet floor and the flame; the
passengers let it by. The flash is no hit: her pose (`flashes[2]`, the atrium's screen once its stairs are open; before that
`flashes[1]`, the photographer's camera up on the staircase, is only to be seen).

| Hazard | Where | Scenarios | Gag | Sounds | Checked in |
|---|---|---|---|---|---|
| The shuffleboard's disc (54, 2026-12-17), sliding, she running or standing | 12 | 25a at her front; 1 at her back | none: the built trip and fall; the built slip (sit). A load spilled, the cake forward or back as she would go | `discPush`, `discSlide`, `discClack`, `slip` | `region8.shuffle` |
| The birdwatcher (`passenger`; `haz_bird_12`, the sun deck, 140.35 to 144.65 m; 69, 2026-12-17), run into as he walks under the gull | 12 | 10f | she bounces off and sits; he stands while she is down | `thump` | `region8.bird` |
| The tai chi class (`passenger`; `haz_taichi_12`, the sun deck, 116.5, 119 and 121.5 m; 55, 2026-12-17), run into in their pose | 12 | 10f | she bounces off and sits; they hold the pose while she is down | `thump` | `region8.taichi` |
| Champs' fan with the foam finger (`passenger`; `haz_fan_12`, 94.8 m; 56, 2026-12-18), run into as she cheers a goal | 12 | 10f | she bounces off and sits; the fan cheers on while she is down | `thump` | `region8.fan` |
| `haz_chips` (the slots' spills) | 7 | 1 | none: her slide, then the built fall (sit) | `slip` | `region3` |
| `haz_popcorn` (the man with the tub's spills, 2026-11-27; on the Stardust balcony since 2026-12-05) | 7 | 1 | none: her slide, then the built fall (sit) | `popcornRustle`, `popcornSpill`, `slip` | `mishaps.popcorn` |
| Deck 10's officer's cap, rolling (`haz_capofficer_10`, `cap`, 2026-12-13) | 10 | 25a, 25b | none: the built falls | `knock`, `oh` | `region9.cap` |
| Deck 9's golfer's ball, or a tangerine he putts, rolling (`haz_golfer_9`, `golfball`, 2026-12-12) | 9 | 1 | none: her slide, then the built fall (sit) | `slip`, `knock`, `plop` | `region4.golfer` |
| Deck 9's officer's tape measure, its end reeling back (`haz_officer_9`, `tape`, 2026-12-12) | 9 | 9a at her front, 9e at her back (the runner's rule) | the spin; the shove onto her belly | `knock`, `swish`, `clink` | `region9.officer` |
| The dog's lead (`haz_dog_4`) | 4 | 2 | the built fall, then the dog's lick | `bark` | `deck4` |
| Room-service trays (`haz_trays_*`; the Seven Seas' `haz_trays_5a` to `5c` until the lunch, §7f) | 5, 8, 10 | 3 | her ride on a tray | `crash` | `region6`, `region7`, `mishaps.things`, `mishaps.stretches` |
| The papers (`haz_papers_5`, `5b`) | 5 | 4a, 4b | her leg up behind (belly) / in front (bottom) | `paperSlide` | `deck4`, `pocket` |
| The paper rounds' stewards themselves (`carrier`; in her way since 2026-11-29, the user's play) | 5 | 10f | she bounces off and sits | `thump` | `mishaps.stewards` (run into, hopped, stood in their way, with the lunch) |
| The man photographing the dome (`passenger`; `haz_domeman_10`, deck 10's atrium, 84.5 to 89.5 m; 2026-12-13), run into as he shuffles backwards or walks back | 10 | 10f | she bounces off and sits; he stands until she is gone | `thump` | `region4.dome` |
| The guest of 10230 (`passenger`; `haz_guest_10`, deck 10, 173.5 to 180.5 m; row 65, 2026-12-12), run into as he paces | 10 | 10f | she bounces off and sits | `thump` | `region4.guest` |
| The flamingo dad's ring (`flamingo`; `haz_flamingo_8`, deck 8, 153.2 to 157.3 m; row 62) | 8 | 10g | thrown about 1 m back off the ring onto her bottom, his ring bobbing; walked or run into (`flamingo-walk`), or in a jump at once from the air (`flamingo-jump`) | `boing`, `thump` | in the game: `deck8/fl-game` recordings (no playtest case yet) |
| The robot vacuums (`haz_vacuum_4`, `_9`; deck 4's second, `vacuum-2`, 225.5 to 239 m, §7f) | 4, 9 | 5a, 5b | she rides it off | `vacRev`, `vacDart`, `thump` | `vacuum`, `region4`, `mishaps.stretches` |
| The suitcases (`haz_suitcase_4`; `haz_suitcase_5`, red, deck 5's atrium 93.4 to 97 m once the lunch is delivered, §7f) | 4, 5 | 6a, 6b, 6c | she rides it, tipped off (the red one's own red clips) | `creak` | `deck4`, `mishaps.stretches` |
| The night watch's door and tray (`haz_dnd_10f`, 45.6 m; `haz_trays_10f`, 47.0 to 48.4 m; §7f) | 10 | 3, 23 | his tray ridden off; his door, he shrieks in its doorway, she tiptoes off | | `mishaps.stretches` |
| Splash Academy's pillow (`haz_siege`, 2026-11-27) | 7 | 26 | her gag: it drops on her head, she plops down, her dazed sit (no butterflies) with it on her head | | `mishaps.stretches` |
| Splash Academy's tag (`haz_tag`) | 7 | 27 | the built sit, dazed with no butterflies | | `mishaps.stretches` |
| Deck 10's two brothers in swim goggles (`kid`; `haz_goggles_10`, 227.6 to 231.6 m; row 66, 2026-12-12), run into as one runs | 10 | 27 | the built sit, dazed with no butterflies | | `region4.goggles` |
| The Art Gallery's painting (`haz_painting`, 2026-11-28) | 7 | 28 | the built sit, dizzy; they drop the painting | `frameDrop`, `frameDown` | `region3.painting` |
| The gym's balls (`haz_gymball_1`, purple, 90.6 to 94.2 m; `haz_gymball_2`, blue, 96.3 to 98.2 m since the man with the barbell; §7f) | 11 | 51 | up on the ball, tipping like an aeroplane and swinging back, then on her back with her legs in the air as it rolls off ahead of her, no word (2026-12-19; 25a, 25b before) | `bounce`, `oh`, `yelp`, `slip`, `thump` | `mishaps.gymball` |
| The deck chair (`haz_deckchair`, `haz_wet`) | 11 | 7a; **7b unreachable** (it stands still) | face first onto it, she sleds on it | `scrape`, `creak`, `thump` | `region6` |
| The porter's cart (`haz_porter`) | 4 | 8a, 8b, 8c, 8d | on her feet: bounced off his bags, pushed, tripped forward (the built fall), bounced off his back; in a jump onto his bags: draped over them (facing him) or sat on them and wheeled on (her back to him) | `cartBump`, `thump` | `region1`, `mishaps.porter` (the four on her feet, three jumps, his cart where it stood, his colours) |
| The jogger (`haz_jogger`) | 6 | 9a, 9b, 9c, 9d | spun like a top, bowled back, shoved onto her belly, bounced off his back | `spin`, `thump`, `bellyFlop` | `region2`, `mishaps.jogger` |
| The breakfast round (`haz_breakfast_5`; the lady in her robe until 2026-11-29: she is a `passenger` now) | 5 (4) | 10a to 10f | on her bottom by the tray; over the trolley, back off it, bounced off the stewardess; 10e the built fall | `crash`, `trolleyRattle`, `bellyFlop`, `thump` | `deck4`, `mishaps.breakfast` |
| The steward on his rounds (`haz_steward_rounds`, made again 2026-12-11; his cart as `trolley`, he as `carrier`) | 8 | 10c to 10f | over his cart, back off it, its wheel into her back; bounced off him, his towels on the carpet (`towelFlump`) | `trolleyRattle`, `bellyFlop`, `thump`, `towelFlump` | `region7` |
| The kid's jet (`npc_kid`, after `bb5`) | 11 | 11a, 11b | the wet gag (16's) | `jet`, `splashSmall`, `herSneeze` | `region6`, `mishaps.jet` |
| The stage's light (`haz_lights`, after `bb3`) | 6 | 12a, 12b | 9a's spin, 9c's belly-flop | `bonk`, `spin`, `bellyFlop` | `region3`, `mishaps.light` |
| The swinging doors (`haz_swing_*`) | 8 to 10 | 13a; **13b unreachable** (it hits her only facing it) | flat on the wall, sliding down it | `doorBang`, `thump`, `doorShut` | `region4` |
| The court's basketballs | 12 | 14a, 14b | stiff onto her back / her face, lying dazed | `bounce`, `headBonk`, `bellyFlop` | `region8`, `mishaps.ball` |
| The boat drill (`haz_drill`) | 7 | 15 | Ouch!: onto all fours, dizzy, the boat down to her back, she crawls away through the fade (since 2026-11-21) | `boatThump` | `region7`, `mishaps.things` |
| The sprinklers | 8 to 10 | 16 | soaked, a sneeze, she squelches back | `herSneeze`, `splashSmall` | `region4`, `mishaps.things` |
| The sauna's steam (and Bliss's fog machine, `haz_fog`, until 2026-12-15) | 11 | 17 | her hair a puff, she fans herself and swoons | `steam`, `plop`, `herCough` | `region9` |
| Bliss's old couple at the twist (`passenger`; `haz_twist_6`, deck 6, 116.5 m; 2026-12-15), run or jumped into; too tall to hop standing, hopped when low | 6 | 10f | she bounces off and sits; they dance on | `thump` | `region2.bliss`, `mishaps.stretches` |
| The towel stacks (`haz_towels_9`; `haz_towels_4`, 169.6 m, §7f) | 4, 9 | 18 | buried, up in a towel turban | `towelFall`, `cloth`, `towelFlump` | `region4`, `mishaps.things`, `mishaps.stretches` |
| The elastic band across the aerobics studio (`haz_band_11`, 70 m, 2026-12-17) | 11 | 48 | held at the waist, her feet scrambling, slung back onto her bottom | `bandPull`, `bandStretch`, `twang`, `thump` | `region9.band` |
| The barbell across the gym (`haz_barbell_11`, 100.4 m, 2026-12-17) | 11 | 49 | both hands on it, up, kicking, down, sat dizzy; no word | `heave`, `barDown`, `yelp`, `thump` | `region9.barbell` |
| The man under the hood dryer's cucumber slices (`haz_sneezer`, 64 m, 2026-12-15) | 11 | 47 | at her face: the built sit, a slice on her eyes; at her back they bounce off | `splat`, `breathIn`, `sneeze`, `plip` | `region9.sneezer` |
| Teppanyaki's flares | 12 | 19 | sooty, blinking, a cough | `flare`, `yelpHot`, `herCough` | `region8` |
| The gulls on the rails (the boat walkway's two, `WALKWAY_PERCH`, go up the moment she is near, §7f) | balconies, the walkway, 12 | 20 | on her head; with a tangerine, it takes one | `gullDive`, `flap` | `region7`, `region8`, `pocket`, `mishaps.gulls`, `mishaps.stretches` |
| The funnel's gulls | the roof | 21 | on her bottom down the stairway; with one, it takes it | `gullDive`, `land` | `region8`, `mishaps.gulls` |
| The crossing gulls | the finale | 22 | the parasol inside out, she drops; with one, it takes it | `gull`, `parasolShut` | `finale`, `mishaps.gulls` |
| "Do Not Disturb" doors (`haz_dnd_*`) | 8 to 10 | 23 | hands over her eyes, she tiptoes off | `knock`, `door`, `oh`, `tiptoe` | `region4`, `pocket` |
| The occupied balconies (`haz_sunbather`, `haz_breakfast`, `haz_cards` since 2026-12-12), seen from the rail since 2026-11-25: she goes back and the gag is hers on her own balcony | 8, 9, 10 | 24 | as 23, to the partition | `hey`, `tiptoe` | `region7`, `mishaps.balcony` |
| The Great Outdoors' coffee station (`src_coffee`, `MISHAPS.coffee`, 2026-12-06): E let go in the meter's red, or held to the top, it overflows; the cup falls and breaks | 11 | 34 | her burnt gag, the station's own (`thingGag`; tools/build_coffee_burn.py): the coffee over the rim, she jerks back, the cup falls and breaks, she shakes her hand and blows on her fingers, a little smoke off her hand ("Ouch!") | `pour`, `crash` | `docs/coffee/pour_check.py`, `docs/coffee/burn_record.py` |
| The casino's angry poker player (`haz_cards_7`, row 50), every card of his in the air | 7 | 36, 37a, 37b | a thrown card on her face: she gropes about and sits; any other, thrown back onto her bottom; from behind, flat on her belly; the card stuck where it hit, then dropping off; no word | `page`, `thump`, `bellyFlop` | `region3.cards` |
| Entourage's racing drone (`haz_entourage`, the play-test's 3, 2026-12-07) | 7 | 38 | the jogger's spin with it on her head, from the hit in a jump too; her sit with it on her head, then it wobbles off; no word | `droneBuzz`, `whirrDown`, `spin`, `thump` | `mishaps.entourage` |
| Entourage's vending machine's cans, rolling or lying | 7 | 1 | none: her slide, then the built fall (sit); the can shoots out from under her | `rattle`, `plop`, `clink` | `mishaps.entourage` |
| The forward lobby's florist (`haz_florist_7`, the play-test's 3, 2026-12-07), into her bouquet | 7 | 39 | the bounce (as 35); the bouquet up out of her arms and down on Bumbusik's head, stems up; no word; a jump is knocked back | `whoosh`, `gasp`, `flump`, `popcornRustle`, `thump` | `mishaps.florist` |
| The florist's back | 7 | 39b | the bounce alone | `thump` | `mishaps.florist` |
| The bulge under the atrium walk's carpet (`haz_fitter_7`, the play-test's 4, 2026-12-07), popping up under her standing | 7 | 40 | bumped up and over onto her bottom (the jogger's 9b frames) | `bounce`, `thump` | `mishaps.fitter` |
| The bulge, popping up under her running, or run into | 7 | 40b | over it, forward, flat on her belly, dazed | `bounce`, `bellyFlop` | `mishaps.fitter` |
| The Arcade's girl boxing in a VR headset (`haz_vrgirl_7`, the play-test's 7, 2026-12-07), a punch or bumped into, facing her | 7 | 41 | thrown back onto her bottom (the jogger's 9b frames), dizzy as at the funnel stairway's foot (21's end); no word; the girl jumps for joy | `headBonk`, `cheer`, `thump` | `mishaps.vrgirl` |
| The same at her back | 7 | 41b | the jogger's shove (9e) | `headBonk`, `bellyFlop` | `mishaps.vrgirl` |
| Deck 10's bedmaker's sheet (`haz_bedsheet_10`, 10F, 2026-12-12), under it as it starts to fall (between its tip and 1 m short of her doorway; never with a load, never in her dash) | 10 | 43 | the sheet drapes over her, she staggers about as a ghost dragging it out of the bedmaker's hands, then her checkpoint (`src/world/bedsheet.js`, the ship scene's `thingGag`) | `whoosh`, `cloth` | `region4.sheet` |
| The shaft's four spiders (`SHAFT["spiders"]`, 2026-12-07), crawled into or down on her | 9 | 42 | it jumps into her hair, she tears at it with both hands (`src/world/shaftwind.js`) | `scare`, `cloth` | `region4.wind` |
| Magnum's cocktail waiter (`haz_cocktails_7`, row 32) | 7 | 35 | the bounce, no word; head on his tray lands on her head, from behind on the floor; the glasses smash; he scratches his head | `thump`, `whoosh`, `crash`, `headBonk`, `trayClang` | `region3.cocktails` |

**Hits added since the table, by their name in `src/world/mishaps.js` (written up 2026-12-17):** `railgull` (a balcony rail's gull) 20; `funnelgull` 21; `crossgull` (across her glide) 22; `lampsparks` (the Stardust balcony's lamp, row 93) 29, the shock;
`cork` (Magnum's champagne) 33; `blender` (Los Lobos' blender) 50; `floristBack` (into the florist's back) 39b; `bulgeRun` (the bulge under the atrium walk's carpet, run onto) 40b; `vrgirlBack` (the VR girl's back) 41b; `waltz` (the waltzing couple) 45;
`planeHead` (a cadets' paper plane on her head) 44, `plane` (into a cadet) 10f; `techroll` (the Internet Café's technician rolling on his chair) 9a head on, 9d into his back, 9e from behind.

### 2.10 The ids the decks' tables do not name (written up 2026-12-17)

Each is in `tools/population.py` by this id; its story is in the part-11 log or in its file's head.

| Id | Deck, m | What |
|---|---|---|
| `haz_board_ride_4` | 4, 212.5 | A skateboard left outside a crew cabin: stepped on at a run she rides it (3) |
| `haz_board_4` | 4, 188.3-190.2 | The electrician's power board: its sparks shock her (29) |
| `haz_hurry_4` | 4, 207.6-211.6 | The housekeeper hurrying between two doors |
| `haz_lost_4` | 4, 24.1-27.6 | The lost tourist with his map |
| `haz_minibar_4` | 4, 85.2-87.6 | The minibar stewardess and her dolly of water |
| `haz_pillows_4` | 4, 151.6-155.6 | Two children in pyjamas at a pillow fight |
| `haz_rail_4` | 4, 137.0-138.2 | The garment rail she wades through |
| `haz_towelman_4` | 4, 172.4-180.4 | The towel steward behind his pile |
| `amb_clean_5` | 5, 106.08 (the midship stairs' fourth step) | The cleaner whose mop leaks `haz_mop_5`'s puddle (until 2026-12-18 `haz_cleaner_5_1`, on the floor) |
| `haz_papers_5b` | 5, 57.5-72.0 | The second paper round (4a, 4b) |
| `haz_trays_5b`, `haz_trays_5c` | 5, 226.1 | Trays on the floor (3), until the officer's lunch |
| `haz_assistant_6`, `haz_books_6`, `haz_stool_6` | 6, 169.95-178.8 | The Library's assistant shelving, the pile of returned books, the rolling stool (25a, 25b) |
| `haz_reader_6` | 6, 170.8-177.0 | The newspaper reader whose sheet slides off (4a, 4b) |
| `haz_dust_6` | 6, 164.2 | The Library's cleaner and her dust (32) |
| `haz_basket_6`, `haz_rack_6` | 6, 127.9; 130.6 | The gift shop's towel basket and its dress rack |
| `haz_studio_6`, `haz_modelguest_6` | 6, 131.7; 148.3 | The studio's photographer and the guest posing |
| `haz_guitar_6`, `haz_blast_6` | 6, 144.1 | The Windjammer's blues guitarist: his solo's blast (31); his cable no longer trips her (30 taken out, the user, 2026-12-19) |
| `haz_couple_6`, `haz_walkers_6` | 6, 84.3; 194.5-203.5 | The couple at the atrium's rail; the strolling pair |
| `haz_viking_6` | 6, 95.6-100.9 | The guest dressed as a Viking, marching |
| `haz_sleeper_6` | 6, 55.4-62.65 | The sleepwalker in his duvet (`src/world/sleeper.js`) |
| `haz_doorjet_6` | 6, 40.9-44.2 | The sticker door and the kid's water jet (row 87) |
| `haz_tech_6` | 6, the Internet Café | The technician rolling between his desk and the printer |
| `haz_usher_6` | 6, 212.8-219.4 | The theatre's usher with her torch |
| `haz_popcorn2` | 6, 233.2 | The second guest's popcorn (1) |
| `haz_cup_6` | 6, 221.0-224.5 | A rolling cola cup (25a, 25b) |
| `haz_hose_6` | 6, the promenade, 149.0-152.0 | The hose and its wet deck |
| `haz_chips_3` | 7, 166.79 | The casino's chip machine (1) |
| `haz_cork_7` | 7, 111.2-115.0 | Magnum's barman's champagne cork (33) |
| `haz_blender_12` | 12, 208.5-210.5 | Los Lobos' bartender's blender with no lid (50): its drink in front of the bar |
| `haz_cart_8_186`, `haz_cart_10_237` | 8, 186; 10, 237.7 | Service carts, hopped |
| `haz_dnd_8a1`, `haz_dnd_8a2`, `haz_trays_8a1` to `8a6` | 8, 204.9 on | The breakfast rush: two "Do Not Disturb" doors (23), six lots of trays (3) |
| `haz_planes_9` | 9, 44.0-52.0 | Two cadets and their paper planes (44) |
| `haz_waltz_9` | 9, 31.0-40.0 | The officer and his wife waltzing (45) |
| `haz_line_10a`, `10b`, `10c` | 10, 125.4; 224.4; 99.4 | Washing lines across a balcony's partition |
| `haz_trays_10a1`, `10a2` | 10, 205.4; 208.4 | Trays by a "Do Not Disturb" door |
| `haz_crates_11` | 11, 232.4 | Two pine crates, broken or hopped |
| `haz_balls_a`, `haz_balls_b` | 12, 146.9; 154.4 | The court's two hoops and their players (14a, 14b) |
| `haz_flare_a`, `haz_flare_b` | 12, 185.4 on | Teppanyaki's two grills (19) |
| `keep_flag`, `keep_wool`, `keep_owl`, `keep_pad`, `keep_plant`, `keep_snack` | 5, 140.7; 5, 24.2; the promenade, 140.6; 7, 240.3; cabin 6, 48 m; the dry store | Her flag; Bumbot's wool ball, owl; her massage pad, plant; his cat sticks |
| `npc_bride`, `npc_groom` | 9, 135.0, 135.75 | The honeymooners, until their photo (`src/world/honeymoon.js`) |
| `npc_guest_in` | `guest10` | The balcony guest, in again |
| `npc_kid_tub` | 11, 132.96 | The kid in the hot tub, until near-catch 5 |
| `npc_husband_home` | cabin 8206 | Her husband, at the end |

## 3. The decks, bow to stern

Columns: metres, id, what, behaviour, needs (art or a room). Ambient people (`amb_`) never block
or scare. Venues' spans are the layout's (`tools/ship_layout.py`).

### Deck 4 (region 1)

**Forward cabins 20-60, "arrivals".** Calm, one lesson, one breakable.

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 24 | `amb_lost` | A passenger in a bathrobe studying the deck plan upside down | `static`, scratches his head | A character |
| 30 | `haz_luggage_4` | A stack of delivered suitcases across the corridor, `tan_4_30` behind | Breakable (the dash); hoppable otherwise (it is low) | Suitcases (atlas has one) |
| 50 | trunk `fwd-cabins` | The trunk's door, decks 4-5, free | As built | |
| 56 | ~~`sign_lockdown_1`~~ | (Taken out 2026-11-30, the user: on the porter's stretch "it doesn't make any sense there") | | |

**Deck 3's crew corridor 82-98 (the start; the user, 2026-11-14).** A bulkhead at each end; no
stairs and no lift come down to it.

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 83.3, 84.1 | | The fire point: a hose cabinet, an extinguisher | Dressing | Atlas |
| 85.5 | `room_medical` | The Medical Center's door (NCL's plan), its plaque over it; a first-aid cabinet, a seat to wait on. **A room since 2026-12-07** (plan-the-rest §7j): 80.8 to 88.8 m, nobody in it; a counter, a couch, a scale, the door (px 227 of 384), a desk, an eye chart, a porthole with the live sea. `?at=medical` | `room` | Generated |
| 85.5, inside | `sec_bell` (a secret since 2026-12-13, as the next two), `sign_nurse` | The desk's bell (px 282), the notice RING FOR NURSE over it | `quirk(E)`, along the desk: she rings, waits 0.9 s, looks round, shrugs | `bell-tap` |
| 85.5, inside | `sec_eye_chart` | The eye chart (px 330; its letters are `ROWS` in `tools/draw_eye_chart.py`) | `quirk(E)`: her back to us, her hand at the back of her head, then she turns and shrugs | `head-scratch` |
| 85.5, inside | `sec_scale` | The scale (px 184) | `quirk(E)`: she steps on, the needle swings (further by 6 degrees a tangerine, to its stop at 30), she reads it and steps down backwards | `lean-read` |
| 85.5, inside | `item_strip` | A strip of tablets standing on the counter (px 36, 37 px up), from the start | Pickup into her pocket, shown on the HUD; gone once the stage manager has his pills | Generated |
| 88.5 | | The crew's notice board | Dressing | Atlas |
| 90 | `room_crewcabin`, `cp_crew` | The door marked CREW: her own crew cabin (patterned wallpaper; her standing mirror forward of the door: she stops in front of it and, turned to it, fixes her hair once or twice; a desk under Ukraine's flag with the trident; a bed for one, over it a picture of Bumbot by a bowl of fruit, from the user's photo) | The start; `room`; checkpoint, lit from the start | Drawn |
| 91.3, 92.3 | | A clock, the water cooler | Dressing | Atlas |
| 93.2 | | The way out's sign, toward the ladder | Dressing | Atlas |
| 95.6 | `trunk-crew` | The service ladder's door, up to deck 4 (it comes out among deck 4's cabins, between the forward and the midship stairs) | An escape trunk, decks 3 and 4, no card | Built |

**The gangway lobby 60-74 (the start until 2026-11-14).** Made again 2026-12-19 after the user's photo (4A, `tools/build_gangway.py`): cream panels and a low ceiling, the steel side
door shut at sea with the live sky in its portholes, the officer's desk with its card reader, the bag scanner and its trays, the orange banner, the plant by the stairs. All scenery.

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 72.06 | `cp_gangway` | The crew door (3 px aft of 72 m, clear of the banner) | Checkpoint | Built |
| 66 | `npc_officer` | The gangway security officer at his post by the shell door | `static`; bubble (a tray) within 4 m; E with the lunch tray: she steps to arm's length, his palm comes up under the tray and has it, he lifts the lid (gone behind him), eats the sandwich, the tray gone, his arm down (4 s: `OFFICER_LUNCH`, his `take` and `lunch` clips; the user's F9, 2026-11-29), hands `item_card_deck` (`scn_card_deck`) | Idle, take, lunch, hand over |
| 67 | spawn | Her start | As built | |
| 62-72 | `haz_porter` | The porter pushing a loaded luggage cart | `loop(62, 72, 1.0)`; a bump: "Bumped"; hop it (the cart is 1 m high) | The porter, the cart |

**Cabins 82-102, under the atrium.** Quiet; one cart to hop at 90 (`haz_cart_4_90`, standing).

**Cabins 110-194, "the service deck".** (Part 11, §7f, 2026-11-26: the towel stack `haz_towels_4` at 169.6 m, midway between the cabin doors at 167.6 and 171.6, which stand 8 px nearer to it, alone as the lesson: stop short and it falls in front of her; it stays fallen.) 

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 112 | `room_laundry` | The laundry behind a green crew door (`rdr_laundry`, `cp_laundry`): washers, dryers, carts, steam, the chute's outlet coming down out of the ceiling over the cart heaped with towels (both generated, 2026-11-24), `tan_4_laundry` on a shelf, `amb_folder` folding towels | `room`; she lands here from the chute (`scn_chute`) | Drawn by hand |
| 118-150 | `haz_vacuum_4` | The robot vacuum (built) | `loop(118, 150, 1.2)`; contact "Іііі!"; the dash shoves it spinning into a doorway for 6 s | Built |
| 130 | `haz_robe_4` (was `amb_robe`) | A passenger in a bathrobe looking for the spa | A standing line of one since 2026-11-29 (F8): bounced off (10f), cleared over the head, her back turned to a load, which she lets by | A character; her back view her character's own |
| 156-162 | decor | Doors with vacation stickers (built) | | |
| 165 | `room_store` | The dry store (`rdr_store`): shelves, `tan_4_store` in crates | `room` | Drawn by hand |
| 182 | `haz_cart_4_182` | A standing room-service cart | Hop | Built |
| 188 | `sign_board` | The crew notice board: rosters, a lost-cat notice with no picture | Decor, a wink | A sign |

**Cabins 202-255, "crew quarters".** (Part 11, §7f, 2026-11-26: a second robot vacuum, `vacuum-2` in the map, 225.5 to 239 m, past the stage manager's door, turning short of the theatre trunk's door: the pills' test.) 

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 220 | `haz_cart_4_220` | A standing cart | Hop | Built |
| 224-236 | `sign_names` | Crew cabin name plates (the user's in-jokes, §6.1.15) | Decor | Plates |
| 232 | `room_sm_cabin` | The stage manager's cabin: a bunk, show posters, a shelf; `item_pills` on the shelf once he has asked, until he has his pills (this bottle or deck 3's `item_strip`) | `room`; E at the shelf takes the pills | Drawn by hand |
| 240 | trunk `theatre` | The trunk's lower door | `oneway(deck 6)`, as built | |
| 250 | `look_wake` | Look-out 2: a brass porthole by the aft end wall, the live sea in its glass (the corridor's picture there out) | E: she turns her back to us at it and the outside view (O) shows; a movement key brings her back (built 2026-11-23) | The atlas's porthole |

### Deck 5 (region 1)

**Cabins 20-74, "morning".** 30 a standing cart (`haz_cart_5_30`); 44 `amb_breakfast`, a steward
with a breakfast tray knocking at a door (ambient); 50 the trunk's upper door; 62 an open cabin door,
a guest in a bathrobe at the window (`amb_robe_5`, a peek, no room).

**The forward core 74-82.** `blk_search`, the 5-6 flight, shut by the rival security officer himself, `amb_search_5`: on its
second step (78.54 m, 18 px up), his net's foot on the third, his head back, looking up the stairs, down for a second every
eight; nothing stirs him, and she shrugs (the user, 2026-12-17; past the lift, behind a rope with "SEARCH IN PROGRESS", shaking his head, until then;
`?at=search5`); gone once region 2 opens (his next appearance is the stage's; `riv_prom` on the promenade was taken out, the user, 2026-12-05). Needs the rival's
character, built in step 1 (the user, 2026-11-13).

**The atrium floor 82-102.** (Part 11, §7f, 2026-11-26: the second runaway suitcase, `haz_suitcase_5`, red, a guest's case by Guest Services between the glass lift and the palm, 93.4 to 97 m, only once the lunch is delivered: a tray's low hop does not clear it.) 

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 99.55 | `npc_reception` | Guest Services' receptionist (`amb_reception` until 2026-12-14) | `static`; an envelope in her cloud until she has handed over the first letter (`flag:letter`); every E the next of her letters, round and round, on from the last after a load (four since 2026-12-18, her husband's first) | A character |
| 99.75 | `gs_letter` | **The letter left for her** (the user, 2026-12-14): from the start, E at the counter with empty hands, every time; the receptionist ducks for a plain envelope, it opens full screen, she hands it back; from S.O.S Pets Israel, about Shprotik | `quirk(E)`; no chime, no count, no pulse | `tools/build_guest_services.py`; its text is the user's, in both languages |
| 100.79 | `sec_mic` | **The paging microphone** at the counter's aft end (the user, 2026-12-14): E with empty hands, any time; two taps, a squeal, the view out to the atrium's floor, glass door to glass door; everyone there covers their ears (`wince`: the receptionist, the strolling couple, the photographer, the bride or the lady), then looks at her; her shrug | `quirk(E)`; a secret, its chime the first time | `desk-mic`; `tap.png` |
| 87.25, 89.42 | `haz_photo_5`, `haz_posed_5` | The photographer and the lady he photographs either side of the session's screen (88.375 m), **from the atrium stairs' opening until the catch** (the user, 2026-12-12; while the stairs are shut he and the wedding's bride are on the staircase's arms, `amb_photo_5`, `amb_posed_5`, and the floor is free); both in her way (2026-11-29: "one of the people, whom he photographs, should go") | after `lifted:photographer`, until `flag:catch`; two hops in a row; her pose in the screen's flash between them | Two characters |
| 88-100 | `amb_trio` | A string trio on the atrium floor (optional) | `static`, a play loop | Three characters |
| 83.6 | `tan_5_cafe` | On the café's table | | |
| 92 | `sec_lift_glimpse` | (Until 2026-12-11: the glass elevator at deck 5, the car's panel lighting 5 only. The two glass elevators start at deck 6 now; here stands the double staircase's foot, its two glass tubes behind it) | | Gone |

**Part 11's third round on deck 5 (built 2026-11-29; `docs/part-11-round-3-log.md`):** `haz_bag_5` (84.6 m, a cabin
bag, a solid), the photographer's flash (`FLASHES`; since 2026-12-12 the screen's two lamps, 87.73 to 89.02 m, once the atrium's stairs are open, and before that his camera's up on the staircase, only to be seen), `haz_stroll_5`
(93 to 97.5 m: `atriumwoman` and `railman` strolling until the lunch; at their rail on deck 6 after it), `haz_mop_5`
(105.35 to 106.35 m since 2026-12-18, the puddle under the cleaner's mop on the midship stairs; 103.7 to 105.3 m and mopped by turns before), `haz_line_5` (111.8 to 123 m: `agent`, `line_a`, `line_b`, `line_c`
browsing the posters), `cp_5_trunk` (125.2 m), `amb_rc_boy` (129.3 m) and his car `haz_car_5` (127.6 to 132 m),
`haz_wine_5` and `haz_wine_5_top` (148.2 m, two crates on a dolly, empty, breakable one at a time since 2026-12-17, the user; the dolly stays), `amb_cucina_waiter` at his cheese trolley and `haz_flare_5`
(157.6 m); La Cucina's barrel moved to 153.7 m; the start place `atrium-floor` at 82.7 m.

**Shore excursions, reservations 110-150 (the Excursion Hall).** (Its back one picture since 2026-12-15, `tools/build_excursion.py`: Shore
Excursions' counter at 128 to 133 m, Restaurant Reservations' at 140.3 m; nobody and nothing in play has moved.) Decor; the man who stood at the desk (`amb_agent`) browses the posters
with the three others since 2026-11-29, and nobody stands at the desk. `book_6` (134 m): the book in the
brochure stand's bottom row, the middle pocket, its foot behind the pocket's lip (the user, 2026-11-23; till then on a
table at the Atrium Café, book 1's place).

**La Cucina 150-168.** `amb_cucina_her` and `amb_cucina_him`, each at a table with a loop of their own (2026-12-18, plan §7n); `rdr_pantry_5a` at 167.

**The pantry 167-169 (`room_pantry`).** A passage with shelves, crates; doors at both ends (green);
a shortcut past the waiter; built as a short room. Drawn by hand.

**The Four Seasons 168-194.** (Redecorated 2026-12-15, `tools/build_seasons.py`: cherry wood, a window and a chandelier at every table, grey velvet armchairs; everyone and everything on their old places.)

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 169 | `rdr_pantry_5b` | The pantry's other door | Green | |
| 170-192 | `haz_waiter` | The waiter with a tray, the only one in the game | `loop(170, 192, 1.5)`; forward he serves table 2's diner, aft table 4's, the next visit clears it (2026-11-28); bumped into: 10f, he steadies his tray; with her tray a spill | Walk with tray, his serve clip |
| 175.4, 184.2 | `amb_7s_green`, `amb_7s_burgundy` | The waiter's two diners (2026-11-28; made again 2026-12-19, 5ZM) | The lady in the turban sips her wine every 7 s; the man in burgundy nods off, wakes with a start, sits up, every 10 s. The armchair's near arm and the table drawn again over them | |
| 180 | | The ice swan | A background piece (its E, her shiver, taken out: the user, 2026-12-05) | |
| 190 | `tan_5_dessert` | The dessert cart | | |

**The Seven Seas 202-255.** (Part 11, §7f, 2026-11-26: Bumbot's knocked-down trays, `haz_trays_5a` to `5c`, at 219.4, 226.8 and 236.4 m between the tables and palms, from the start until the lunch is delivered; no door behind them; a low hop with the lunch clears each.) (Redecorated 2026-12-15, `tools/build_sevenseas.py`: light panels, white columns, a window at each table, the lit glass of the waves at 230 m; everyone and everything on their old places, the small window over the counter gone.)

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 205.3 | `haz_host_5` (was `amb_host`) | The host at the welcome counter, **in her way** (the user, 2026-11-29: "Yes, the host is an obstacle too") | A standing line of one: a hop, 10f, his back to a load | A character |
| 213.0, 221.8 | `amb_7s_him`, `amb_7s_her` | Two diners two tables apart, facing each other (made again 2026-12-19, 5ZO, swapped) | The man in white reads his watch, straightens his bow tie, looks up hopefully, every 12 s; the lady in the plumed hat sips her wine every 7 s. The table drawn again over them | Built |
| 247.2 | `prop_bowl_7s`, `tan_5_bowl_1` to `_3` | The fruit bowl on the pass's counter's forward end, knocked off it by Bumbot | Its clip of the fall; three tangerines roll to 244.1, 244.7 and 245.3 during `bb_1` | |
| 249.4 | `src_lunch` | The pass's counter by the galley's door (246.8 to 249.6 m): the officer's lunch under its cloche, there from the start | `source(lunch)` hers after `bb_1`; off the counter while she carries it, a fresh one if she is left without it, none after `lunch` | A tray |
| 250 | `bb_1` | Bumbot eating the lunch on the counter | `scene` §9.1 | His `eating` |
| 253 | `room_galley` | The galley behind the crew door: the pass, a chef (`amb_chef_7s`), `tan_5_galley` in a breakable crate, the trap door's landing at 248 (`scn_trapdoor`) | `room` | Drawn by hand |

### Deck 6 (region 2; the theatre region 3)

**Cabins 20-64, "the robot".**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 24-60 | `haz_robot` | The delivery robot, a tall tray-carrying robot | `platform(24, 60, 0.8)`; its roof is 1.4 m up: a hop onto it; it carries her; it stops and beeps while she is within 2 m ahead on the floor | An object, two frames |
| 26 | `tan_6_high` | On the fire-hose cabinet's top, 2.2 m up | Reached from the robot's roof | |
| 48 | `amb_maid` | A cabin being made up, its door open, a stewardess inside | A peek | A character |

**The Internet Café 64-74** (made again 2026-12-18 after the ship's own, 6C: `tools/build_cafe6.py`). `amb_surfer` at the second terminal: she types, nodding to her
headphones, and every 8 s laughs at the screen, a hand to her mouth. `haz_tech_6` rolls between his desk and the jammed printer. The desks, chairs and people 12%, the wall 20%.

**The atrium walk 82-102.** `amb_couple_6` at the balcony rail; the forward glass elevator's car (`bb_lift`,
§9.2); the double staircase's two arms come up either side of the two elevators (no stairs up to 7 here since 2026-12-11).

**Bliss 110-124.** Redecorated from the user's photos 2026-12-15 (`assets/source/bliss/README.md`): the room one picture, washed 20%: the sofa, two tub
chairs and their table, two columns, two paintings, the BLISS sign, the stage with its star curtain, the bar's hatch.

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 112.6 | `amb_bliss_lady` | A lady with a martini on the sofa, watching the couple | Behind her way; her foot to the music, a sip now and then | Built 2026-12-15 |
| 116.5 | `haz_twist_6` | **The old couple at the twist**, between the two speakers (the user, 2026-12-15, where the fog machine was) | 3 s standing (no jump clears them), down, 1.5 s low (the hop), up; run or jumped into, 10f; her dash and a load pass; they do not want a tangerine | Built (`src/world/twist.js`) |
| 119.6 | `sec_dance` | Under the disco ball, before the star curtain | `still(1)`: she dances 10 s (with her husband after his book); the stage's lamps, their beams and the ball's rays come alive | Built (`src/world/bliss.js`) |
| 121.3 | `amb_dj` | The DJ in his booth | Stands; plays along while she dances | A character |
| 118 | `rdr_trunk_bliss` | The crew trunk's deck 6 door, red (the way to region 4) | As built, decks 6-7-9 | Trunk art built |

**The shops, Perspectives 124-136.** 125 the midships crew trunk's deck 6 door (blue, where she comes up from region 1); 132
`haz_flash`: the studio's camera on its tripod, `timed(6, 1, 130-134)`: in its flash she stops and
poses for 1 s, the screen whites softly and one of her nine photos shows in its gold frame (no scare). The flash comes from the
two softboxes' faces (`lamps` in `tools/population.py`: they warm as the tell, burst, light the place; 2026-12-02).

**The Windjammer 136-150.** `amb_barman_wj`; the guitarist's four listeners, each on a loop of their own (2026-12-19: `amb_wj_burgundy` pats his knee, `amb_wj_guest` sways and sips, `amb_wj_beer` taps his foot, a swig, `amb_wj_wine` sways with her eyes closed, sips); `amb_model_ship` a guest with the model ship; `tan_6_windjammer` at 142.

**The Photo Gallery 150-160.** Decor; `sec_cat_photo` (the secrets' refinement 21, 2026-12-06): the upper photo of
its last column, 158.8 m, is Bumbot sitting on a deck. Standing under it a second, or ↑ there: she looks at it, her back
to us; he yawns and strolls out of the picture to the right; the chime; she turns to us and shrugs. Empty until her next
respawn or a reload (src/world/catphoto.js). The browsers (`haz_gallery`) keep off its column.

**The Library 160-194, her place.**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 162-166 | `sec_shelf` | The shelf with fourteen gaps over the bookcases behind the desk | Fills as books come back | Its board generated |
| 164 | `npc_librarian` | The librarian at her desk | `static`; bubble (a book and the gapped shelf) within 4 m while any book is out; shelves each book (`scn_shelve`); a finger to her lips when she runs past | Shelve, idle, shush |
| 167 | `src_trolley` | The return trolley, "RETURN" | E with a book: returned | A trolley |
| 172 | `chair` | The red reading chair by the window (and `chair_1` to `_6`, the armchairs at the three reading tables; `bed`, her bed) | E: she sits facing us, the books she carries in a row, she chooses one and its first page shows (§2.2, 2026-11-21) | Her two reading clips, fourteen pages |
| 191 | `bb_2` | Bumbot asleep on top of the return trolley (2026-11-24, the user; he was on the reading table at 181) | `scene` §9.3 | His `asleep` |
| 184-190 | `sec_ladder` | The rolling ladder on the bookcase | Pushed along 170-192 (the push verb); climbable (ladder) | Drawn |
| 186 | decor | The chess table, the globe | | Built |
| 188 | `sec_oddbook` | The odd book on the top shelf | E with all fourteen shelved: the bookcase slides aside (`scn_nook`) | |
| 186-192 | `room_nook` | The reading nook behind the bookcase: an armchair, a lamp, a porthole on the sea, `pic_nook`; the reading idle | `room` after `scn_nook` | Drawn by hand |
| 160.9 | `cp_library` | The walnut door beside the promenade door | Checkpoint | Built |
| 194 | `door_library_aft` + `blk_quiet` | The aft door and its rope stand | Shut until `bb_2` | A rope stand |

**The theatre 202-255 (region 3).**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 205.3 | `cp_foyer` | The foyer's burgundy padded door | Checkpoint | Built |
| 206-240 | decor | Rows of seats (built); `amb_audience` three seated | | |
| ~~226.54~~ | `haz_popcorn` | **On the Stardust balcony's first seat since 2026-12-05 (deck 7, below); his seat here empty.** The man with the popcorn tub (`amb_audience_3`) tips it (part 11, §7f 12, 2026-11-27) | `random(8-14 s)`: his tub tips 1 s with a rustle (the tell), the popcorn pours and lies 17 to 79 px ahead of him for 4 s: a slip ("Slipped"), her slide first | His clip `tip`, generated; `assets/source/people/aud_popcorn-raw/tip/` |
| 242 | `haz_pit` | The orchestra pit in front of the stage (not built: the rival goes down the stage's hatch) | A one-deck drop for the rival only (she can hop it) | Drawn |
| 244-254 | `haz_lights` | The stage lights, swinging after `bb_3` (as built: one, at 245.9 over the drum kit since 2026-11-19, the user's swap with the stage manager; a generated lantern since 2026-11-24, let down by the rival's weight on it in `bb_3`) | `timed(4, 1.2, 244-254)` over the stage, two lights alternating; contact "Bonked" | Drawn |
| 246 | `npc_stagemanager` | The stage manager (as built: at 248.5, aft of centre stage, turned to his dancers, his back to the cat, since 2026-11-24: the user, "switch places: the stage manager and the dancers"; turned to the hole after `bb_3`) | `static`; sneezes every 5 s from his first sneeze in `bb_3` (not before: the user); bubble (two loose pills; a bottle until 2026-12-07) after `bb_3`; E with the bottle in her hands or the strip in her pocket: `item_card_ent` (`scn_card_ent`); 20 px forward once the stage is cleared for her bow (`stage_clear`, the user, 2026-12-05) | Sneeze, flap, talk |
| 248 | `haz_trapdoor` | The trap door, a square seam (as built: at 246.56, its picture made again in the new stage's boards, 2026-11-24) | `trap`: standing on it drops her into `room_galley` (one deck, no scare) | Drawn |
| 249 | `sec_spotlight` | On the stage at 248.95 m, aft of the trap door, where the dancers stood (moved from centre stage, the user, 2026-12-05); after `bb_3` the spotlight on it once the stage is cleared (`stage_clear`) | `quirk(still 1)`: she bows | A clip |
| 249 | `bb_3` | Bumbot washing in a spotlight of his own (as built: at 247.29, centre stage, where she bows afterwards) | `scene` §9.4 | His `wash`, `stand-up`, `leap`, `rope` |
| 250 | decor | The fly rope he rides (as built: at 247.63, its loop over his spot; the other end of the hanging lamp's line) | | Drawn |
| 251 | `amb_dancers` | Two dancers rehearsing (as built: at 249.33 and 250.25, at the aft curtain; made again 2026-11-24, she in a silver dress with blue feathers, he in a silver shirt with a blue sash) | A loop until `bb_3`; they stop at the rival's entrance and stay where they stood, turned to the hole | Two characters: `dance`, `startle`, `idle` |
| 254 | `rdr_stagedoor` + `room_dressing` | The stage door (red) and the dressing room: a make-up table with bulbs, costumes on a rail, `book_3` | `room` | Drawn by hand |
| 240 | trunk `theatre` | The one-way trunk's upper door | As built | |

**The promenade 100-231 (outside deck 6).**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 111, 138, 162, 186 | doors | The promenade doors (built) | | |
| 116-210.6 | `haz_jogger` | The jogger on the JOGGING lane | `loop(116, 210.6, 2.2)` (turning short of the rope since 2026-11-28); a bump "Bumped"; hop him, or stand on the WALKING lane by the wall as he passes (a 1 m strip where he never runs) | Run clip |
| 125 | `rdr_gate` | The lifeboat station's gate in the railing and its ladder up the column to the boat walkway | Blue; the ladder free from above | A gate |
| 208.7 | `ladders.aft` | A ladder up to the boat walkway past the drill (part 11's P1, 2026-11-28) | Its lower part folded up over her head: ↑ under it, a shrug; ↓ at its top from the walkway lets it down for good (`ladder_aft`), then both ways | Drawn by rule |
| 211.67 | `ropes` | A rope across the promenade, "MAINTENANCE", short of the enclosed aft end (212-231: she was hidden behind the side, V5) | A wall to under the walkway; pushed into, a shrug and the card lit | The rope barrier |
| 150, 175, 200 | `gull_prom` | Gulls perched on the railing | Flap up when she is within 3 m, settle again; harmless | Gulls |
| 190 | ~~`riv_prom`~~ | ~~The rival peering up under a boat with his net~~ (taken out 2026-12-05, the user: "Not needed") | ~~`glimpse(region 2, once)`~~ | Gone |
| 150 | ~~`bb_glimpse_window`~~ | ~~A black shape passing behind a promenade window~~ (built at 168.3 m's porthole; taken out 2026-12-02, the user's D9: "Remove it completely, it is not needed") | ~~`glimpse(region 2, once)`~~ | Gone |

### Deck 7 (regions 2, 3, 9, 10)

**The mooring deck 0.5-21.4 (region 10).** Bollards, cleats (built); `scn_catch` at the tip;
`door_mooring` at 21.4.

**Splash Academy 21.4-45 (region 9).**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 24.0 | `book_15` | The fifteenth book, on top of the dark bookshelf (2026-11-27; its title, text and cover to come) | E from the floor | |
| 27.7, 38.4 | `haz_siege` | The pillow siege (2026-11-27, the toddlers and the counsellor out): the knight by the kids' table and the king by the teddy lob one pillow over the castle to each other | It comes down on her: 26, her gag with the pillow on her head; her cry or dash: the nearer ducks | `splash_knight`, `splash_king` |
| 30.54-34.66 | `haz_fort_7` | A pillow castle across the room (since 2026-11-27, §7f P6): two cushion towers, a quilt, a red crawl tube through each tower's foot | Crawl through (the crawl verb); the openings layered as the shaft's mouth | Generated, `assets/source/things/tries/pillow-fort-3/` |
| 32.6 | `prop_pillow_pile` | After the catch: the castle taken down, the king and the knight asleep on it under its quilt (one picture, 65%, washed 20%; 2026-11-27) | | Generated, `assets/source/things/tries/pillow-pile-2/` |
| 41.3-44.6 | `haz_tag` | Two kids playing tag: laps, the tagged one counting and chasing back | Into her: 27, on her bottom (no butterflies); a hop clears them; her cry or dash: they freeze 3 s | `splash_chaser`, `splash_runner` |
| 60 (Entourage) | `haz_ballpit` | The ball pit, 50-58, across Entourage | She sinks to the waist and wades at half speed; no scare; a jump gets her out at its ends | Drawn |
| 57.7 | `keep_feather` | Bumbot's feather toy on the air hockey table (since 2026-12-09, the user: in his car's place, mirrored; it had been on deck 4's climb's shelf): its handle along the top left of the post, its tip past the forward edge, the cord and feathers hanging off that end | E from the floor; the car goes into the Arcade's claw machine | `flip` in `ITEMS` |
| 58.9-63.1 | `haz_entourage` | The jammed vending machine at 61.0 (2026-12-07): it shudders 0.6 s, then spits a can either way, 2.1 m at most | A can, rolling or lying, trips her (1); a hop clears it; until the catch | Generated |
| 65.0-71.5 | `haz_entourage` | The racing drone, flown through two rings (66.5, 70.3) by a girl in a beanbag (71.45; 72.3 until 2026-12-19), its route random | It meets her standing or in a jump (38); never lower than her crawl; until the catch | Generated |
| 54.6, 63.2-64.6, 68.4 | decor | Foosball; a snack table and two stools; the drone's camera on the TV, a beanbag | | |
| 74 | `rdr_entourage` | The door to the forward lobby | Gold | |
| 75.5-80.95 | `haz_florist_7` | The florist, carrying one huge bouquet to and fro between two marble urns, unable to decide (2026-12-07) | In her way walking, too tall to hop (39, 39b); at an urn, her back to us, washed and passable; until the catch, the bouquet then in the forward urn | Generated |

**The forward lobby 74-82, the atrium walk 82-102 (region 2).** (`blk_carpet` at 88 on the 7-8
flight until 2026-12-11, gone with the flight.) `haz_fitter_7`, 86.6 to 95.6 m, the carpet fitter jumping on a bulge under the carpet that pops up elsewhere (40, 40b; he
himself the bounce), until the catch; the couple reading the ports' plaques, both on the aft plaque wall since row 90 (`haz_plaques_7a`, each walking
between two plaques of its half, their backs to us at each; walking, they bounce her; each eats a tangerine).

**Magnum's 110-130 (region 3).** `blk_magnums` at 110 (a "CLOSED" rope until region 3); `rdr_trunk_bliss` at
118 (the trunk's deck 7 door); `amb_barman_mag`; `amb_pianist_mag`, the pianist and his grand piano one picture at 115.35 m (made again 2026-12-05,
`PIANIST`, `tools/build_pianist.py`), his music within 12 m. `amb_magnums_sitters`, a gentleman at the forward table (121.2) and a couple at the aft one
(125.6), facing us; **`haz_cocktails_7`, the cocktail waiter** between them (row 32, 2026-12-07): serving, his back to us, passable; walking, a bounce (35),
his tray onto her head (from behind, onto the floor) and the glasses smashed.

**The Art Gallery 130-150** (decorated 2026-12-18, 7N, a sage salon: `tools/build_artgallery.py`; its nine pictures, two niches and plate are the wall's; what stands before it 12%). Decor; `prop_cat_painting` at 140: Bumbot painted as a Renaissance nobleman, on an
easel; a second still in front of it, or ↑ (`sec_cat_look`; a secret since 2026-12-09, the user: its chime the first time, as she shrugs): she looks at it, her back to us, scratches her head,
turns to us and shrugs, as at the Medical Center's eye chart (`eyeChart` in `src/world/medical.js`; until 2026-12-07 a double-take). `haz_painting` (part 11's item 10,
2026-11-28): two art handlers carry a lighthouse painting to and fro, 134.2 to 145.5 m, setting it down against the wall
at each end (the way free); her cry or dash sets it down; bumped into or landed on while they carry it, they drop it and
she sits dizzy (28); a well-timed hop clears it (`GalleryPainting`, `tools/build_painting.py`).

**The casino 150-172.**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 166 | `haz_chips` | The chip machine (the two either side of the jackpot's pair taken out, the user, 2026-12-06): the casino lady (who played roulette) on the pair's stool, her back to us, pulls its right lever (`src/world/chips.js`, `SLOT`) | her pull, the reels stop one by one; half her pulls win, at random: three green sevens, the lights, 60 chips poured out of the tray (behind her) over the 1.8 m in front of the pair, each a bounce and a roll; 4 s on the floor, then gone; her next pull 1.5 s after the reels' stop (a loss) or the chips' going (a win). Running on them, a slip ("Slipped"); a tangerine is nothing to her | Drawn by the jackpot's pieces; her clip `assets/source/people/slotlady-raw/` |
| 153 | `sec_jackpot` | The jackpot machine (the pair under the MONEY JACKPOT sign, its right one) | E once: she pulls its lever from its side, its reels stop on three tangerines, lights and bells, `tan_7_jackpot` out of its tray (refinement 16, 2026-12-06; src/world/jackpot.js) | Its pulse (its glint taken off, 2026-12-06) |
| 162.4 | `haz_cards_7` | The angry poker player (row 50, 2026-12-07): the cowboy (`amb_player_cowboy`) at the card table, his back to us | as she comes within 200 px: 0.8 s of shaking and steam, he slams the table and 13 cards fly up and come down within about 2.5 m either side; then he turns and throws up to three at her, low (hop it) or high (stay down), to 157.0 m forward and 165.6 m aft; sighs, 3.5 s before the next. Each card in the air hits her, lying on the floor none | `CardSharp`, `CARDSHARPS` |
| 158, 162.4 | `amb_croupier`, `amb_player_cowboy` | The croupier and the old lady at the roulette, one picture (made again 2026-12-19 with the tables, the chairs and the room, 7T, 7W); the angry card player at the second table (`haz_cards_7`) | Their round of 12 s: the bet, the spin, she leans in, loses, slumps | Characters |

**Tradewinds 172-186** (its wall made again 2026-12-18 after the ship's own shops, 7F: `tools/build_tradewinds.py`; its things and the shopper 12%). On its floor, each under the cabinet it belongs to (7J): the testers' table, folded T-shirts, a mannequin, crates of bottles, the checkout, sunglasses, the gift basket, straw hats, a jewellery case, two suitcases. `tan_7_tradewinds` at 182.7 in a gift basket; `amb_shopper` at 173.8, facing the testers' table forward of her (172.9) under the PERFUME cabinet, **`haz_perfume_7`, the perfume tester** (row 23, 2026-12-06): about every 3.7 s the bottle at arm's length, the spray back at her and a cloud over her 28 px each way; caught in it, the dust's coughing fit (32); while the carton rolls by she holds it and faces us tapping her foot, stopped in front of her it blocks her; **`haz_carton_7`**, the duty-free carton on its wheeled cart at 180.5 (row 31, 2026-12-06): every hop onto it rolls it 2.5 m the way of the hop, she held standing on it until it almost stops; the glass doors at 172 and 186 its only limits, where from its top E opens the door (laid out again for it: the counter 173.0, the perfume 174.6, the liquor 175.9, the shelves 177.3, the till 179.0, the sunglasses 181.6, the basket 182.7, the handbags 183.8, the chocolates 185.0).

**The Arcade 186-194.** Made over 2026-12-07 (`tools/build_arcade.py`): two cabinets (187.0, 190.9), the claw machine (`arc_claw`, 188.0 since 2026-12-09: its own picture, E plays it on its close-up, a mini game whose prize is Bumbot's toy car, `keep:cat:car`; src/world/claw.js), a sunset on the wall; `amb_teen` at the first cabinet; `haz_vrgirl_7`, 191.2 to 192.9 m, a girl boxing in a VR headset (41, 41b; passable in her breather; a tangerine punched back, or eaten in the breather; until the catch); `cp_7_aft` at 189.15 (since 2026-11-26).

**The aft lobby 194-202.**

**The Stardust balcony 202-254.**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 241.65 | `rdr_booth` + `room_lighting` | The lighting booth (red), its door at the balcony's aft end by the parapet since 2026-12-05 (the user: a catwalk "not above the stage makes zero sense"; at 206 till then): the room 240.4-250.4, the console, a window on the stage's front, the catwalk over the stage (its own floor there, `plat_booth`), `sec_engraving` at its end; **across the way to it a bar of three lamps** (2026-12-14, `src/world/lampbar.js`: room px 251 to 353, 16 px over the grating, a wall for her to the ceiling) until E at the console (`booth_console`, the flag `lampbar`) | `room` | Drawn by hand |
| 204.2 | `haz_popcorn` | The man with the popcorn tub (`amb_audience_3`) in the first seat (from deck 6's stalls, 2026-12-05, the user: "put him at the first forward row"; the seat still dealt, its draw thrown away): his tub tips 1 s after she is within 800 px, then 6 to 9 s after each spill is gone (`POPCORN.first`, `again`, as the woman's on deck 6); the spill lies 204.5 to 205.8 m, a slip (1) | `Popcorn` | Built |
| 211.45-217.14 | `haz_seller_7` | The popsicle seller (row 91, 2026-12-05): an old-time vendor in a white jacket and cap, a tray of popsicles on a strap; walks between two seated guests (210.85, 216.54 m: their seats held, `SELLER_SEATS`) at 0.75 m/s and stops 0.6 m on the stage side of each, his back to us, a popsicle held out (`hand`) 2.6 s; walking, he bounces her (10f), a hop clears him; hands full, at a tangerine he turns his back | `QUEUES` `browse`, `bounce`, `fed: 'turn'` | Built |
| 219.625-220.125 | `haz_popsicle_7` | A popsicle dropped from the seller's tray (row 92, 2026-12-05), between the little girl's seat and the next: the seller's own popsicle laid on its side in lime (`popsicle-lying`, the things atlas), in a melt puddle drawn as the ice swan's in the palette's limes (`Mop`'s `look: 'lime'`, `thing`, `glints`); wet for good (`still`): run onto, a slip (1), standing or hopped nothing | `MOPS` | Built |
| 234.5-238 | `haz_cup_7` | The rolling cup, as deck 6's (2026-12-05, the user: "the same rolling coke cup, somewhere in the aft part"): 2 m short of the massage pad's seat, 3.4 m of the booth's door; 25a/25b | `ROLLERS` | Built |
| 226.05-227.95 | `haz_lamp_7` | The stage tech on his ladder (row 93, 2026-12-06, the user's own): the two sitters either side of the empty seat at 227.0 m out of theirs (three empty seats; `CLEARED_7`, their draws kept); a bearded stage tech in a grey t-shirt with a headlamp on a step ladder in front of them, he and the ladder centred on the middle seat, his hands at a lamp flush on the ceiling (11376 px); every 3.5 s sparks out of the lamp for 0.8 s (his flinch), then two thin orange bolts to the floor for 1.2 s: under it (within 14 px of the lamp's middle, on the floor or in the air), her shock (29); a load spilt; washed 10% | `LAMPS`, `LampSparker` | Built |
| ~~224.8~~ | ~~`haz_light_7`~~ | The second lamp of the stage's rig (§7f 13), taken out 2026-12-05 (the user: "doesn't make any sense there") | | |
| 204-240.3 | `amb_balcony_seats` | The seats, 0.95 m apart, closed up toward the entrance (2026-12-05: none missing at 206 m, one taken out by the new door; the last, with her massage pad, 240.3); the named two at 219.4 and 231.76 | | |
| 243.5 | `look_stardust` | Look-out 1 at the rail: still half a second, the camera eases to the stage from above (built 2026-11-23) | `LOOKOUTS` | |
| 244-254 | the rail | The railing over the stage: hop it and drop onto the stage (built); both decks stay open as she falls (the look-out's `drop`) | | |

**Deck 7's stern strip (behind deck 8's end, 252-254).** `slot_stern` at 253 on the stern structure.
In: a drop from deck 8's stern terrace. Out: a wall jump up the stern plating (the socks), or a scare.

**The boat walkway (outside, deck 7's height, 100-231).**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 100-103 | `src_hammock_7` | **The crew's hammock** (row H, 2026-12-06, the user's CY, CW, DC, DE, DG): striped navy and white canvas at the walkway's forward end, its forward end tied inside behind the hull's outer wall, its aft end on a strap from the ceiling (the first two boats and the column between them moved 3 m aft for it). E anywhere along it: she runs to its middle, gets in and reads her books as at the armchairs; Esc gets her out | `HAMMOCKS`, `Hammock` (src/world/hammock.js), tools/build_hammock.py | Built |
| 125 | ladder top | From `rdr_gate` | | |
| 104-230 every 9 | boats | The lifeboats, tenders, rescue boat (built) | | |
| 136.2-141.6 | `haz_tarp_7` | **The tarp** (row 78 made over, 2026-12-06, the user's BW): deck chairs stacked under an olive-khaki canvas tarp in the walkway's empty bay (131.5-142.2 m), its forward end at 138.6 m, one corner loose. At rest the corner lies on the deck; a gust lifts it and it flutters out 2 m forward at her head's height (36-52 px), then settles (2 s lying, a 4.8 s round). Run into it aft while it is out, it wraps her head: a nuisance, not a hit (no mishap, no checkpoint, no word): held 2.7 s (the wrap, her stagger, the pull-off, her hair smoothed), she goes on from where it leaves her; a load spilt. It answers her coming (the flap fully out as she reaches it; while she runs at it, it starts no round of its own and flutters on); it waits while she stands within its reach. Jumped over, cleared. The stack is solid, 44 px: hopped onto, walked along; from aft the stack alone (CL) | `TARPS`, `Tarp` (src/world/tarp.js), tools/build_tarp.py | Built |
| 143 | `room_lifeboat` | The one lifeboat she enters (2026-11-21, the user's): through a hatch on its roof, climbing up behind the boat (E at it, a faint glow); inside the whole boat, a ladder down from the hatch, benches, oars and a boathook, nine portholes (round windows outside at the same columns), `book_2`, `pic_lifeboat` | `room`, `door: roof`; out up the ladder | Drawn by hand and redecorated (A, 2026-11-25), its oars and boathook and the hatch generated |
| 185-194 | `haz_drill` | The boat drill: two crew at the davit winch, a rope and a "DRILL" sign (2026-11-21: the winch and its crewman one generated clip turning with the boat, a wire rope up from its drum, a generated warning light; down, the boat a floor she can stand in; 15 remade: on all fours, she crawls away) | `timed(10, 3, 185-194)`: the boat swings out across the walkway and back; contact "Bumped". **As built:** lowered onto the walkway and hoisted, its falls from the davit's arms to the boat's posts; running at it she sets it off (the lamp first, `DRILL` in `src/config.js`, 2026-11-19); under it as it comes down, 15: stiff onto her back (14a's), the boat down over her until her checkpoint. The winch and its crewman at 184.6 m (from 184.9, 2026-11-19: she lies clear of it) | Two characters, the boat's swing |
| 210 | ~~`riv_walkway`~~ | ~~The rival looking into a boat~~ (taken out 2026-12-18, the user) | ~~`glimpse(region 7, once)`~~ | Gone |
| 110-231 | the wall | The recess's wall: wall jumps up to deck 8's balconies (the socks) | | |

### Deck 8 (regions 5, 7)

**The forward corridor 21.4-74 (region 5), "calm, hers".**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 18.7-21.4 | the terrace | The forward terrace past the wall (built) | | |
| 30 | `amb_swan_cart` | A steward's cart with a towel swan on it | Decor, in the background (`-bg`, behind her: it serves nothing and she passes it; the user, 2026-12-11) | A towel animal |
| 35.3 | `ear_choir` | **The choir door** (the user, 2026-12-09): a plain cabin door, the first aft of the sunset picture; notes come out of it while she is near (`src/world/choir.js`) | E: she leans in at its edge, hands cupped at her face, and a Chinese choir sings (the user's video) until any key of play; nothing to find, nothing counted | Her `listen` (`assets/source/her/listen/`), `assets/sound/choir.mp3` |
| 41.4 | cabin 8206 | Her cabin (built): `tan_8_8206` on the desk, `book_5` on the bed, the shower (§8); `desk`: E at the desk shows it close, her four things and his four as found; `bb_home` (the day after): E by Bumbot on the bed, from the floor, he purrs and the bed shows close with his eight as found (2026-11-22) | `cp_8206` | Built |
| 56 | `amb_peek_sea` + `sec_peek_sea` | An open cabin door, the sea in its window, nobody in; its inside washed 30% toward the wall (2026-11-18). **Moved to deck 10 midships, 139.6 m (2026-12-03, the user's), in the corridors' own cabin door frame; its door here is a shut one** | E (X): she steps in and bounces on its made-up bed, seen through the door (cut to its opening, her head under the lintel at each bounce, washed as the room is), then out, straightening her badge; one of her finds (the user, 2026-11-18: standing still there had played only her look-around) | Her own clips |
| 66 | `door_duct_exit` | The shaft's last grille in the ceiling: the cover of its mouth again, shut; hanging open once it has given way | She drops out of it (`scn_duct`) | `tools/build_shaft.py` |
| 56.8-64.5 | `haz_conga_8` | **The party's conga line** (row 52, the user, 2026-12-09): three party guests in paper hats (a boy in a bow tie, a girl in a yellow dress, a small boy in dungarees; one height, their own colours), hands on the shoulders ahead, the leader's up, three steps and a kick, to and fro at 0.6 m/s; at each end the line snakes round, the leader back past the others on our side (`src/world/conga.js`) | **She is swept in, a nuisance, not a hit:** into the last kid from behind she takes its shoulders and goes with the line to the stretch's end, lets go there with a dizzy shake; head-on the leader turns 40 px short of her and the line walks away her way, she takes the tail; pressed against a kid otherwise, held; a tangerine at the leader: the three share it, backs turned; **in her dash she passes through them** (the user, 2026-12-09: "We just pass them"); `until flag:catch` | Three generated kids (`assets/source/people/conga-raw/`), her step (her lean over her character's walk) and shake (`assets/source/her/conga/`) |
| 70-73 | `amb_balloons` | The party's balloons drifted across the corridor, eleven on the floor (part 11's item 14, 2026-11-28) | Wading at half speed within 4 px of one lying; they roll aside; a hop onto them pops one; no fright; the popped ones back at her next respawn or a reload (2026-12-06, the user's "22. Respawn"); `until flag:catch` | Generated balloons (`tools/build_balloons.py`) |
| 72 | `amb_party` | A cabin's door with balloons spilling out (its bunch tied to the handle, two against the ceiling: the generated balloons since 2026-11-28), music, the birthday girl (`amb_birthday`); **over from the catch** (the user, 2026-12-05): the girl gone, the door shut (`amb_party_shut`, a corridor cabin door), no balloons, no music | Decor; a grille of the shaft over it shows it from above, its beat coming up | Balloons |
| 74 | `door_8_fwd_lobby` | The lobby door | `oneway(the corridor)` | |

**The atrium walk 82-102, the midship lobby 102-110 (region 4).** Built; `blk_florist`, `blk_auction` on the flights' first steps on deck 7.

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 97.6-100.4 | `haz_filmer_8` | **An older gent filming the atrium** from the gallery's railing (the user, 2026-12-10, in the place of row 72's carpet fitter: KO, KZ, LI): grey hair, a burgundy cardigan, a tablet held out over the rail | Facing us, filming, a side step along the rail now and then; in her lane, run into he bounces her (10f), a hop clears him; a tangerine near him he films where it is going (LC); her dash, he films her going (LE) | `filmer` (`src/world/filmer.js`) |
| 84.2-90.4 | `haz_bagslady_8` | **The lady with the bags** (plan-the-rest §7f, the six checks; the user, 2026-12-09, KB): an older lady, silver hair, dark glasses, coral blouse, two shopping bags, along the gallery's glass railing | To and fro at 0.7 m/s, 1.8 s at each end; in her lane in full colour, run into she bounces her (10f); a hop clears her from about 44 to 76 px short (32 going aft). A tangerine reaching her bounces into her red bag (0.45 s, still in her way meanwhile); from the moment it is in the bag she is passable and washed 20% (her own level, `wash`): she sets the bags down, looks, searches the red one, looks, picks them up (6.8 s, `BAGS`) and walks on. A load: she turns her back. Her dash: the lines' own | Her `bagsdown`, `bagslook`, `bagssearch` (`assets/source/people/bagslady-raw/look/`); `region5.bags` |

**The midships hallway 110-194 (region 7), "the hotel at full swing".** Entered from its balcony
cabin at 150 or from the lobbies once opened.

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 110, 194 | `door_8_mid_lobbies` | The lobby doors | `oneway(the corridor)` | |
| 166-176 | `haz_steward_rounds` | A housekeeping steward on his rounds (made again 2026-12-11, the user's design: burgundy waistcoat NM, his cart NZ, a towel stack with a towel swan OG; `assets/source/people/rounds-raw/`) | The breakfast round's pattern (`Rounds` in `src/world/movers.js`): door to door, 167.6, 171.6, 175.6 m, he wheels his cart a step short of a door, carries the stack from its top shelf to the door, the hand pulls it in (`handPulls`); back to the cart, a fresh stack, on; at the last door he walks round the cart and wheels it back. The cart is hopped (a running jump clears it from 28 to 94 px); run into, 10c to 10e. Run into him, the towels flop to the carpet and she bounces (10f, `carrier`), he goes back for a fresh stack; bumped from behind he turns round to her, standing. Her cry: he stops a while. **With a load** (2026-12-11, "I cannot pass the steward ... when I carry the flowers"): within 62 px of him or his cart, or at her "Excuse me!", he stops and stands aside (his back to us, or still with his stack), washed, he and his cart passable; on once she is past. Her dash: through him and his cart, he spins round. A tangerine thrown to him onto the stack he has (in his hands or on the cart) and in with it; with no stack it rolls on by; come down on the bare top shelf it rides the cart onto the fresh stack; on a dropped stack it falls with it and rolls free, pickable. (Until then: a block across the hallway that pulled his cart into a code-drawn doorway, "utterly broken".) | Generated (106 generations) |
| 124-128 | `haz_trays_8m` | A room-service tray on the floor (one, the breakfast stewardess's own: the user, 2026-11-18; it was three flat bars) | `trap`: run or jumped onto, she rides it off the way she was going (3); the door opens after on the guest looking after her | Trays |
| 126 | `haz_dnd_8m` | A "Do Not Disturb" door | Opens on the clatter, or on E: a startled guest in a towel: "Startled" if she is within 2 m. It swings open and shut in its full colours, its frame kept (2026-11-18); its guest seen only through the doorway | A character |
| 136 | `haz_swing_8m` | A cabin door that swings open (its swing's frames mended 2026-12-10: one door's colours in every frame, no holes; whoever looked out goes in as it shuts) | `reactive(3, 0.6)`, **no tell** (the user, 2026-11-18: the rattle taken out): it bursts open toward us flat against the wall and slams shut (generated, muted, `gags` sheet). Coming at it from aft past its hinge, it waits for her and slams her flat on the wall (13a); from forward it never hits her, and bursts once she is clear of its swing | Generated |
| 140.45-142.75 | `haz_polisher_8` | **A steward polishing the handrail on his knees** (the user, 2026-12-10: KL, KP, LL) | Along the rail between two cabin doors, polishing at stops, shuffling on his knees between them, turning back at each door; in her lane, run into he bounces her (10f), a hop clears him from about 44 px short; a tangerine he eats (KR); her dash, a start (KU); a load in her hands within 62 px, his start and out of her way (rule 21; the user's ND, 2026-12-11: with the vase she could not pass him) | `polisher` (`src/world/polisher.js`) |
| 146 | `sign_wet_8m` + `haz_sprinkler_8m` | A wet-floor sign (in the background, washed and behind her, 2026-12-11, as every wet-floor sign) and the sprinkler in the doorway at 148 | `timed(5, 2, 147-149)`; contact "Drenched"; the open parasol passes; whatever she carries (every hit since 2026-11-19), 16: soaked, a sneeze, back the way she came | Drawn |
| 153.2-157.3 | `haz_flamingo_8` | **The flamingo dad** (row 62, the user, 2026-12-10: MC, LZ, MF, MI, LW, MN) | A pool dad, a pink pool flamingo ring round his waist, walks to and fro; at his door (155.6 m) half turned to it he fumbles in his side pocket for his card; run or jumped into, his ring throws her about 1 m back (10g); no hop over him; her dash: the ring squeaks, he hugs it (glances back if she passed behind him); a tangerine rolls by; a load: his back | `flamingo` (`src/world/flamingo.js`) |
| 150 | `room_balcabin_8m` | The balcony cabin whose balcony door stands ajar (housekeeping airing it): the way in from outside; its corridor door opens from inside | `room` | The generic balcony cabin, drawn by hand |
| 115.6 | `dlv_vase` | Cabin 8215, delivery 1's door: its number cabin 8206's brass one beside it (every room number alike, 2026-12-11); E with the vase, she steps to the door's gap, a hand grips the tray's end and pulls it in past the frame (`handPulls`, 2026-12-11), book 12 | `DELIVERIES` (2026-11-23) | |
| 178 | `haz_trays_8ice` | An ice bucket and two glasses on a tray outside a door (`tan_8_mid` in the bucket): a trap as the room-service trays since 2026-11-23 (the user), its things and its tangerine flying off; it was decor (`amb_ice`) | `trap` | |
| 193 | `src_vase` | Delivery 1: the vase of flowers on its narrow tray on a low table by the aft lobby door, its tag 8215 | `SOURCES` (2026-11-23) | Generated |
| 184 | `haz_cart_8_184` | A standing cart | Hop | |

**The aft hallway 202-251.5 (region 7), "the breakfast rush".**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 202, 251.5 | `door_8_aft_lobbies` | The lobby door and the terrace wall's doorway | `oneway(the corridor)` | |
| 206-226 | `haz_trays_8a` | Six trays on the floor every 3-4 m | `trap` as above, each opening the nearest of two DND doors (210, 222) | |
| 230 | `room_balcabin_8a` | The ajar balcony cabin | `room` | |
| 238 | `haz_swing_8a` | A swinging door | `reactive(3, 0.6)` | |
| 246 | `tan_8_aft` | A tray with a tangerine | | |
| 251.5 | the terrace | The aft terrace (built); the drop to the stern strip; the stern tiers' wall jump up to deck 9's terrace | | |

**Deck 8's balconies (outside, 73-251).**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| all | partitions | Solid partitions, taller than a jump, running to the rail: going along a deck needs a wall jump off the partition (the socks); up a deck, a wall jump up it onto the balcony above; down, a drop onto the balcony below (one deck, fine) | | The partitions are drawn |
| all | `gust_balc` | Gusts along the ship's side | Every 7 s, 1.5 s, a push aft of 1 m while airborne; the towels on the rails flap 0.7 s before, then a line of spray | Code, a towel sprite |
| 100, 245 | `tan_8_balc_fwd`, `tan_8_balc_aft` | Balcony tables | | |
| 120, 160, 200, 240 | `gull_8` | Perched gulls | Within 2.6 m of one a quarter of a second, it goes up and hangs over where she was for 1 s, then swoops (every balcony gull, decks 8 to 10, the user, 2026-12-13; two seconds' lingering until then, "I basically just pass them"); keeping on the move is the way; with none on her she runs to and fro between the balcony's partitions with it on her head, 3 s (20); contact "Swooped" (with a tangerine on her it takes one and flies off with it, out of sight); a cone held up takes it away | Gulls |
| 94.2, 135, 215 | `haz_line_8`, `haz_line_8a`, `haz_line_8b` | Laundry lines on two poles across two balconies made one, each its own laundry (the one at 94.2 m part 11's row 79, 2026-12-10) | Wade through at half her speed, the washing in front of her, as deck 4's garment rail (the user, 2026-12-10; hopped until then, crawled under until 2026-11-25) | Generated |
| 150, 230 | balcony doors | The ajar doors of `room_balcabin_8m`, `room_balcabin_8a` | In | |
| 180 | `haz_sunbather` | A sunbather behind a "Do Not Disturb" sign on his balcony | Entering it: "Startled" (she backs out) | A character |

### Deck 9 (regions 4, 7, 9)

**The forward corridor 23.6-74 (region 9), "officers' country".** Calm. 30 `sign_captain`: the
captain's cabin door with its name plate (the user's in-joke; E: it is locked, a polite knock; nobody answers, and she turns to us and shrugs, no words: secrets' refinement 12, 2026-12-05); 40-70
**the officer measuring the corridor, 54 to 70 m** (`haz_officer_9`, part 11's deck 9, item 7, 2026-12-12;
`src/world/officer.js`): at the doors at 56.25 and 64.25 m going aft, 68.25 and 60.25 m going forward, her tape measure's
tab hooked on the door's frame, 3 m let out as she backs away bent over it, read, let go: its end flies back to her case
(the hit, `tape`: the spin at her front, the shove at her back; a hop clears it); run into, she bounces her (10f); a
load near, out of her way; her dash, she lets go (tape out) or turns to look (walking); a tangerine thrown at her
glances off and she measures it where it lies, out of her way meanwhile, and leaves it;
the forward terrace past 23.6.

**The midship lobby and the atrium walk 82-110 (region 4).** Built; the trunk from Bliss comes up in
the corridor at 118, not here. 83-89.5 `haz_scooter_9`, the holiday granny on her red mobility scooter (part 11, §7f row 73,
built 2026-12-12): to and fro along the gallery at 0.6 m/s, clear of the glass lifts (the forward one's door at 91.2 m),
0.8 s at each end and flipped round (no turning clip); run into she bounces her (10f), a hop clears her; her dash: through
her, she brakes with a jolt and holds her hat down, washed 20% (her `washBy`, as deck 9's other four; the user, 2026-12-13); a tangerine she eats on her scooter (`src/world/scooter.js`).
103.4-105.8 `haz_golfer_9`, the golfer in the midship stairs' lobby (part 11's deck 9, item 6, built 2026-12-12, in place of
the man with the deck plan who stood at 104.7 m): at 103.4 m facing aft, putting into a paper cup on its side at 105.8 m
(the stairs' spot, 106.7 m, clear); his round: the putt, the ball into the cup, up to carrying the putter, his walk to the
cup, the ball picked out, back, the ball at his feet again (about 11 s); in her way (10f), a hop clears him; his ball
rolling is her slip (1, `golfball`); her dash, his putter juggled; a load near or "Excuse me!", his back to her; a
tangerine reaching him drops at his putter's head beside his ball, he putts the ball, then it, short of the cup, where it
lies for her (her slip while it rolls); out of her way washed 12% (`src/world/golfer.js`, `?at=golfer9`). The glass doors
at 102 m are 1.4 m forward of him.

**The midships corridor 110-194 (region 4), "housekeeping hour": the designed gauntlet.**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 115.4 | the linen room (mirrored 2026-11-23: its door at its aft end, the room forward of it) | Built (§8): `bb_4` asleep on the wide rack's bottle shelf (36 px up, 63 px in); the laundry cart (the generated one, solid in her way, pushed forward from in front of the chute's hatch to the shaft's mouth); the shaft's mouth on the forward wall (its cover until he knocks it off; crawl, `scn_duct`); the chute hatch, straight over the laundry's cart on deck 4 (`rdr_chute`, `scn_chute`) | `scene` §9.5 | The vent's inside |
| 118 | `rdr_trunk_bliss` | The trunk's deck 9 door, red, where she arrives | | |
| 122-128 | `haz_breakfast_9` | The room-service round (part 11, §7f row 51, built 2026-12-11): deck 5's stewardess and trolley placed again, as she is | `BREAKFASTS`, the breakfast round (`Breakfast` in `src/world/movers.js`): door to door, 123.6 and 127.6 m (two, not three: at 131.6 m she would be in the darting vacuum's ride), the trolley between 122.65 and 126.65 m, the hand pulls each tray in (`handPulls`). Her trolley hopped; run into, 10c to 10e; run into her, 10f, with a tray 10a, 10b; her cry stops her a while; her dash is through her and the trolley, she spins round; a tangerine thrown to her goes in with the next tray. Back at the trunk's lamp (118 m) after a hit | Built (no new art) |
| 134 | `npc_honeymooners` | The honeymoon couple at their door, a camera held out | `static`, their camera in the bride's hands; bubble (a camera) within 3 m; E: `scn_photo`, `book_4`; then they go in (made again 2026-12-13) | Two characters |
| 140 | `room_cleanup` | The cabin mid-cleanup, its door open: the bed stripped, a cart inside | `room` (`keep_bookmark`, her clock, on the chest of drawers left of the door, 2026-12-13; a painting of melting clocks; the hazards are at its door) | The inside cabin, drawn by hand, redecorated |
| 139 | `haz_vacuum_9` | The vacuum on the corridor's floor, just forward of the cabin's door (in the doorway until 2026-12-13) | `reactive(2, 0.3)`: it darts 2 m at her and back; none of it as she comes out of the cabin, until she has been out of its reach; contact "Іііі!" | Built |
| 141.6 | `haz_towels_9` | (The cabin doors beside it 8 px nearer to it and its heap drawn over them, the vacuum's open cabin with them: 2026-11-26, §7f.) The towel stack by the doorway (once fallen it stays fallen until her next respawn, when it stands again, nothing saved (2026-12-06, the user's "19. Respawn"; deck 4's the same); kept with what she broke till then, so that the way back from the steward crossed its heap: 2026-11-18), midway between two cabin doors (2026-11-18: its heap reaches 90 px the way it falls; the doors' frames are 159 px apart) | Coming at it (100 px, middle to middle) it wobbles hard; the moment she is past it, it falls on her as she runs on: "Buried", her head up in a towel turban with a towel swan; she gets past by stopping as it wobbles and waiting (at most 1.1 s) while it falls in front of her, then crossing the heap, which is behind her (the user, 2026-11-17 and 18; `TOWELS` in movers.js); a jump landed beside it or the dash brings it down too. The corridor's picture that it hid hangs in the nearest empty gap | Built, generated |
| 146 | `sign_wet_9` + `haz_sprinkler_9` | The wet-floor sign and the sprinkler at 148 | `timed(5, 2, 147-149)`; "Drenched"; whatever she carries, 16: soaked, a sneeze, back the way she came | |
| 150 | `rdr_balcabin` + `room_balcabin_9` | The balcony cabin (green, the card's first use): the generic balcony cabin; `tan_9_balcabin` in its basket; its balcony door out onto the balcony (a dead end until the socks: the partitions); its checkpoint on the balcony side only, `cp_balc_9` | `room` | Drawn by hand |
| 158 | `haz_swing_9` | A cabin door that swings open | `reactive(3, 0.6)`; "Bonked" | |
| 166 | `haz_dnd_9` | A "Do Not Disturb" door | E: "Startled"; otherwise nothing | |
| 169.6 | `haz_cart_9_172` + `tan_9_cart` (at 172.6 until 2026-12-13) | A standing cart with a tangerine | Hop | |
| 176, 184 | `room_adjoin_a`, `room_adjoin_b` | Two adjoining cabins with a connecting door between them | `room`: in at 175.6, on hands and knees through the children's fort (`haz_fort_9`, its picture 1 px lower since 2026-12-13; two tangerines in it), out at 183.6: the way behind the steward's trolley. Crawling is learned there, with its hint (`fortHint`) | The inside cabin, with a connecting door |
| 182 to 172 | `cart_steward`, `npc_steward` | **The steward's round** (the user's VJ and VN, 2026-12-13; `src/world/steward.js`, `STEWARD`): his trolley, heaped to the ceiling with six pillows, he at its handle forward of it, both in her way (no hop, no lunge clears it) | Bubble (a cart) until she takes hold; from aft, E and forward: she 33 px from its middle, he walking backwards; at the doors at 179.6, 175.6 and 171.6 m it stops 1.4 s: he steps aside, the door opens a little, an arm takes the bottom two pillows in, the rest drop; then his thanks, the card tossed (`scn_card_hk`), the trolley wheeled aft in at the crew door (191.6 m), gone for good (`steward_gone`) | His own trolley, its sack off (`steward-trolley-bare`), the pillows (`tries/linen-load/`), the arm (`tries/pillow-hand/`), his clip `wheel` |
| 188 | (the corridor's own) | No small housekeeping cart along the trolley's way, and the wall picture there hangs in the nearest empty gap (by rule, `drawCabinDoors`) | | |
| 190 | `cp_9_mid` | A crew door (drawn at 191.6) | Checkpoint | |
| 194 | the lobby door | `oneway(the corridor)`, as on decks 8 and 10 (2026-11-18): shut from the aft lobby until she opens it from the corridor, so that she cannot come up behind the steward by deck 7 and the aft stairs; opened once, it stays open (`door_9_aft_lobbies`) | | |

**The corridor is the way (the user, 2026-11-18; built the same day)** (GAME_DESIGN.md, region 4): the steward
near its aft end, so that the card is earned past everything and brought back; the way back is the
corridor changed (the towel stack fallen, till her next respawn since 2026-12-06).

**The aft hallway 202-249.5 (region 7), "the sprinkler test".** 205.2 `src_pillows`, delivery 3: three pillows on the laundry
cart emptied of its sheets, its tag 9245 (2026-11-23); 243.6 `dlv_pillows`, cabin 9245, the last door: E with the whole
stack, a hand takes it, "Thank you!" from the crack and a tangerine tossed out of it to her (`DELIVERIES`; 2026-12-13). 206 `haz_swing_9a`; 214 and 222
`haz_sprinkler_9a`, `haz_sprinkler_9b`, two sprinklers 8 m apart out of phase (`timed(5, 2)` each,
offset 2.5 s): a rhythm to run; 225 `room_balcabin_9a` (the ajar door, the way in); 230
`haz_cart_9_230`; 233.5-241.5 `haz_capekid_9`, the kid in a towel cape on patrol (part 11, §7f row 63, built 2026-12-11):
between the doors at 235.6 and 239.6 m, his ear to each with his back to us 4 s (out of her way), walking 0.45 m/s; run into
he only holds her (no fright), a hop clears him, the pillows: he turns to his door; a tangerine he eats; her dash: through him,
his spin into a hero pose (`src/world/capekid.js`); 240 the terrace wall's doorway; the aft terrace (built).

**Deck 9's balconies (outside).** As deck 8's: `gust_balc`; `gull_9` at 88.1 (part 11's row 79, 2026-12-12: on the
balcony 86.3-88.9 m, the one forward of it having a towel where a gull perches), 130, 170, 210; `tan_9_balc_fwd` on the
first balcony (66.4, its plant kept, part 11's T); 107.1-109.7 `haz_cards`, the occupied balcony of a couple playing cards
(part 11's row 79, 2026-12-12: their loop played, `loop:balc-cards`, `tools/build_balc_cards.py`; seen from the rail, 24; no
reaction to her dash or a tangerine, she never reaches them); `haz_line_9`
at 195; `tan_9_balc` at 240; the ajar door at 225; the balcony cabin's own balcony at 150 (region 4's
view: from it, `bb_glimpse_balcony` on the next balcony's rail aft, beside a gull: as built since 2026-11-25).

### Deck 10 (regions 4, 6, 7, 9)

**The bridge 25-40 (region 9).**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 27 | `door_hatch_bridge` | The emergency hatch in the ceiling and its ladder (drops at the alarm) | `scn_alarm` | Drawn |
| 31 | `haz_alarm_panel` | The alarm station at the console's aft end: one big red button, a beacon (the scene's own piece, `tools/build_bridge.py`; the old panel's cabinet is gone) | The officer's hoop comes down on its button | Built |
| 30.5 | `bb_6` | Bumbot washing on the console's aft end | `scene` §9.9, `src/world/bridge.js` | |
| 29.7 | `riv_bridge` | The security officer frozen mid-creep, his net raised (the scene's own, not one of the people; sat under his net after) | Part of `bb_6` | |
| 33 | decor | The captain's chair (the rival slumps in it after) | | Built |
| 38 | `book_10` | On the chart table | `pickup` | |
| 40 | `rdr_bridge` + `cp_bridge` | The bridge's door (gold) and its crew door checkpoint | | Built door |

**The officers' corridor 40-74 (region 9).** 54-70 `haz_capofficer_10`, **the officer who tosses his cap** (the Refinement session,
2026-12-13: 10AT; `amb_officer_10`, background, until then): he strolls, stops, throws his cap up and catches it on his bald head (10BA); **every
second throw he drops it** and it rolls off ahead of him on its side, he after it, bent: at her feet she trips over it (`cap`, 25a, 25b), one hop
clears the cap and him; run into, 10f; he picks it up, brushes it, puts it on. Her dash: he salutes. A tangerine: caught in the cap and eaten; while the
cap is off him it bounces off him, and on the rolling cap it stops it. A load near, his back to her (`src/world/capofficer.js`). (60
`cp_officer` went, §2.5); the lobby's gold doors at 74 and 82 (`rdr_fwd_10_lobby`).

**The midship lobby and the atrium walk 82-110 (region 4).** Open over the atrium (built). 84.5-89.5 `haz_domeman_10`, **the man
photographing the dome** (the Refinement session, 2026-12-13: 10AE, 10AJ; he only stood at 86.6 m before): facing the dome he
leans back with his camera up and shuffles backwards, forward along the gallery, 0.4 m/s; at the end he takes the picture (a
click, no flash), lowers the camera, walks back and begins again. Run into, 10f; a hop clears him; he never backs into her
standing (he stops a step short and takes his picture there), nor walks into her; her dash: he nearly topples; a tangerine
thrown at him bounces up off him, he drops the camera to his belt, catches it and eats it, one on the floor he does not
notice; a load near, his back to her (`src/world/domeman.js`). 97.1 and 101.4, the gallery's last two columns: `amb_hidegirl_10`,
**the girl at hide-and-seek** (the Refinement session, 2026-12-13: 10AL, 10AO): behind a column, her braid with its red bow out,
now and then a peek; once Bumbusik is past with her back to her she tiptoes along behind her to the other column; stopped, she
crouches; turned round to, a finger to her lips (the shush); her dash: a start, and to the nearer column; a tangerine going by:
she looks after it. Never in her way, never a hit (`HIDERS`, `src/world/hidegirl.js`).

**The midships hallway 110-194 (region 6), "the hallway from the hatch".**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 110, 194 | `door_10_mid_lobbies` | The lobby doors | `oneway(the corridor)` | |
| 118 | `haz_cart_10_118` | A standing cart | Hop | |
| 128.5 | landing | Where the pool's hatch drops her (`door_hatch_pool`), out of a ceiling panel, a metre short of the tray on the floor | | |
| 128-131 | `haz_trays_10m` | Trays on the floor | `trap`, opening `haz_dnd_10m` at 130 | |
| 130 | `haz_dnd_10m` | A "Do Not Disturb" door | As deck 8's | |
| 145 | `haz_swing_10m` | A swinging door | `reactive(3, 0.6)` | |
| 154 | `sign_wet_10m` + `haz_sprinkler_10m` | The sign and the sprinkler at 156 | `timed(5, 2)` | |
| 170 | `haz_dnd_10m2` | A second "Do Not Disturb" door | E only | |
| 173.5-180.5 | `haz_guest_10` | **The guest of 10230** (row 65, the Refinement session, 2026-12-12: 10L to 10O) | In the ship's white dressing gown he paces, his watch at each end; run into, 10f; never walks into her standing; her dash past his front, his look back after her, from behind only out of her way; a tangerine he eats; once the tea is hers he waits at his open door (187.6 m) turned to her and takes it from her hands there (`dlv_tea`), then he is gone | `guest` (`src/world/guest.js`) |
| 113.2 | `src_tea` | Delivery 2: the pot of tea and its cup on its tray on the vase's low table by the forward lobby door, its tag 10230; gone from the table while she carries it. **Its tray generated since 2026-12-12** (the user's A: silver, small looped handles, 28 x 5; `assets/source/things/tray-tea/`, `assets/ship/tray-tea.png` as `tray-22`, the pot on its rim) | `SOURCES` (2026-11-23) | Generated, set by hand |
| 182 | `tan_10_mid` | A tray | | |
| 187.6 | `dlv_tea` | Cabin 10230, delivery 2's door: its number on a steel plate beside it; E with the tea (still warm: 45 s), book 13. **Since 2026-12-12 its guest takes it** (`haz_guest_10`): waiting at his open door, E within 40 px, he takes it from her hands on the side she stands (his `take`, `take-l`), book 13 hers, the door shut on him; no hand, no heart | `DELIVERIES` (2026-11-23) | |

**The aft hallway 202-247 (region 7), "the balcony guest's".**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 202, 247 | `door_10_aft_lobbies` | The lobby door and the terrace doorway | `oneway(the corridor)` | |
| 206-209 | `haz_trays_10a` | Trays | `trap`, opening `haz_dnd_10a` at 208 | |
| 215 | `room_balcabin_10a` | The ajar balcony cabin, the way in | `room` | |
| 224 | `haz_swing_10a` | A swinging door | | |
| 227.6-231.6 | `haz_goggles_10` | **Two brothers in swim goggles** (row 66, the Refinement session, 2026-12-12: 10P to 10S), the little one with orange armbands and the older one with a snorkel, between their family's two cabins (the corridor's own doors at 227.6 and 231.6 m, the aft one with stickers) | Taking turns, one out at a time: armbands A to B, snorkel B to A, armbands B to A, snorkel A to B; each door ajar as one comes out or goes in, his back to us at it a moment, the next out 0.5 s after; run into, the kids' tag (27); a hop clears either; her dash: he stops dead, arms up (1 px lower), then runs on; a tangerine lying on his way, or thrown and reaching him, scooped up on the run and taken in | `SHUTTLES`, `src/world/goggles.js` |
| 235 | `rdr_guest` + `room_guest_10` | The balcony guest's cabin (green): inside, his balcony door; E at it lets him in: `scn_guest` (thanks, `book_7`); his balcony door then an entry | `room` | The generic balcony cabin |
| 240 | `haz_cart_10_240` | A standing cart | Hop | |
| 241.05 | `towelcart_10` | **The linen cart** at the corridor's end (row S, the Refinement session, 2026-12-13: 10T to 10W), washed as the corridor's props; the corridor's own washed cart by the last door gone | E: her back to us, she folds a towel animal (what she does cannot be seen), turns round with it, carries it to the last cabin's door (239.6 m), a knock, a hand takes it in, a heart, and a tangerine tossed back to her out of the gap (counted as found, `save.given`); one animal until her next respawn (or a reload), the cart without its pulse meanwhile; elephant, bear, swan, turtle, dragon, anteater, alligator, and round again; **a secret since 2026-12-13** (`sec_towelart`, its chime with the first heart); nothing with a load or Bumbot in her arms | `TOWELCARTS`, `src/world/towelart.js` |

**Deck 10's balconies (outside).** `gust_balc`; `gull_10` at 85.6 (10AQ), 150, 190, 230; `haz_line_10` at 99.4 (10AR, a
family's beach laundry; both part 11's row 79, the Refinement session, 2026-12-13), 125, 224; ~~`bb_glimpse_balcony` at 160~~ (as planned; built on deck 9's rail, above) (Bumbot swiping at a gull on the rail: `batting`, the gull flaps
off; `glimpse(region 4, once)`, seen from deck 9's balcony cabin); the ajar door at 215;
`npc_balcony_guest` at 236 on his balcony (**made to read, the user, 2026-12-14, 10BD**: he pulls at his locked door, knocks on its window, waves, round and round,
a padlock in his cloud within 5 m; his own door, white with a window, shut until he is let in, then open; from his cabin he is seen through it, knocking; `src/world/lockedout.js`). **The first balcony of the row (62.9 m, its forward end; §7f P3):** `keep_sleepmask` at 64.42, his sleep
mask (14) on the slats of deck 12's long lounger (`sunlounger-long`), set there by hand (`BALCONY_SET`), its towel
moved to the next balcony, blue; `pickup` after the table scene (`flag:table`); E; its close-up (2026-11-21). No
balcony under it on decks 9 and 8: ↓ and jump does nothing there.

### Deck 11 (regions 6, 9, 10)

**The balcony forward of the spa 24-29.5 (region 10).** The hatch's top at 27; the glass windscreen
along the Spinnaker balcony's front above bars the jump down from deck 12 (§6.1.9); `scn_sunset`.

**The spa 29-74 (region 9).**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 32 | `tan_11_spa` + `amb_spa_reception` | The reception's fruit bowl, the receptionist | | |
| 47.9-52.9 | the sauna | Built; its two benches straight on since 2026-12-15 (11DT), the massage's guest sits on the first; `haz_steam` **up from its stove's coals (51.7 m) inside it** (the user, 2026-11-22; it rolled out of its aft door before): every 4.6 s after a 0.8 s tell (the coals glow, wisps, a hiss), 1.6 s of steam rising to the ceiling, dispersing to the sides as it rises and out under the ceiling, every puff kept inside the walls and under the ceiling; a timing obstacle as the sprinkler. Caught within 20 px of the stove: "Fogged", her gag 17 there (a burst wraps her, her hair a huge puff, she fans herself and swoons, `Steam.ride`), then her checkpoint | Her clips `gags` `steam-*` |
| 42.2, 45.45 | the two massage tables (generated, 2026-11-22), the round side table between them with its candle | Built | |
| 45.45 | `amb_masseur`, `amb_massage_guest` | **The massage (the user, 2026-11-22):** the masseur gives his guest, lying face down in a towel wrap on the second table, his round over and over (behind the table facing us, a stretch at her feet, in front his back to us, a stretch at her head). E at her table: he goes behind it at once (round its head), she gets up and sits on the sauna's bench (49.6 m) facing us; Bumbusik climbs on, gets the round, gets up and, the first time, his toss of Bumbot's massage gun (6); the guest comes back and lies down, and he goes on with her. E at the empty table: he comes over, the guest waits lying on hers | `src/world/spa.js`; his clips, hers, Bumbusik's `massage-lie` |
| 55-65 | the salon | **Made again 2026-12-15** (the user: "The props are disproportionate, and so is the lady sitting there"; `tools/build_salon.py`): a dressing table with the stylist and his client (57 m, below), another with an empty chair (59.9 m), the manicure table (62.3 m), the hood dryer by the door (64.1 m) | Built, washed 12%, its people too | `sneezer-raw/` |
| 57 | `amb_wrong_colour` | **The wrong colour** (2026-12-15, in `amb_stylist`'s place; `WRONG_COLOUR`, src/world/wrongcolour.js): the stylist and his client, facing forward | 25 s, round and round: he dyes her hair green, blue, pink, her own red; she scrolls on her phone, looks up once, shakes her head. Passed in front; neither the dash nor a tangerine does anything to them; washed 12% | `wrongcolour-raw/` |
| 64 | `haz_sneezer` | **The man under the hood dryer** (row 70, the user's own; `SNEEZER`, src/world/sneezer.js), cucumber on his eyes, his back to the aerobics door | Every 7.5 s "Ah... ah..." (1.1 s), "ACHOO!", both slices fly forward, landing 2.2 and 2.7 m from him: in her face 47; at her back off her hair; nothing in her dash, which he does not hear; a tangerine bounces off him. A fresh slice 2.4 s after | `sneezer-raw/` |
| 65-74 | the aerobics studio | **Made over 2026-12-17** (the user: "too white", 11EJ; `tools/build_aerobics.py`): four windows on the live sea over honey-coloured panelling, wall bars between them, the mats at 66.2, a low shelf with the small things at 71.0 | Built | |
| 66.9 | `amb_stepper_a` | The step class, one now | Up onto her board and down, a loop | |
| 70.1 | `haz_band_11` | **The man with the elastic band** (the user, 2026-12-17: 11EF; `BAND`, src/world/band.js), tied to the wall bars (67.9), across her way | Low 1.2 s (hop), high 1.5 s (crawl), 0.55 s between; run into, she is held at the waist and slung back (48); nothing at her dash; eats a tangerine, the band down; until the catch | |
| 74 | `blk_spa` | The spa's door, a "FULLY BOOKED" rope until region 9 | | Built door |

**The forward lobby 74-82.** `cp_gym` at 80; `rdr_fwd_11` none (the flight from 10 is open; the
lobby doors on 9 and 10 are the gold ones).

**Fitness 82-102.**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 86 | `amb_treadmill` | A runner on a treadmill | A loop | |
| 100.4 | `haz_barbell_11` | **The man with the barbell** (the user, 2026-12-17: 11EK; `BARBELL`, src/world/barbell.js), before the gym's mirrors, across her way | On the floor 1.3 s (two hops), over his head 1.8 s (run under); run into, she goes up with it and down (49); her cry: he snatches it up; eats a tangerine, the bar in one hand; until the catch | |
| 96 | `item_socks` | The grip socks on the rack by the yoga mats | `pickup`; the glyph | An icon |

**The pool deck 110-160.**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 112 | `sec_chess` | The giant chess set (one row of eight squares; white rook, knight, king on 1 to 3, black pawn, queen, rook on 5, 7, 8; 2026-12-05) | `quirk(E)`: once, she pushes the black pawn forward onto square 4; the white king falls flat behind the knight; the chime; so it stays | |
| 116.43 | `haz_towelwar_11` | **The towel war** (2026-12-13, part 11's deck 11, item 1; in the place of two sunbathers): two ladies tugging a ship's towel, a lounger behind them (`prop_towelwar_bed`) | Either bounces her (46); over the near one onto the towel, up and on over the far one; her dash: the towel flies up; a tangerine springs off it | `assets/source/people/towelwar-raw/` |
| 119-131, 134-140 | the pools | Built; the first drains in `scn_drain` | | |
| 123-128 | `gull_pool` | Two gulls circling over the gap where deck 12 is open above the pool, just over the beam of deck 12's glass wall (the user, 2026-12-14) | Dive at food within 4 m (the shadow 1 s before); a cone held up takes one away 20 s; gone once the kid has had his cone | Gulls |
| 128.5 | `door_hatch_pool` | The maintenance hatch on the tank's floor, seen a little from above (washed out under the water) | E in the dry tank: its lid up, down its ladder, out of deck 10's ceiling at 128.5 | Generated (`tools/build_pool.py`) |
| 129.8 | the drain's grate | In the tank's floor at its aft end: where the water goes | Decor | Generated |
| 131.7 | `haz_lever` | The drain's lever, a valve on a stand, knee-high, by the first pool's aft rim | Thrown by Bumbot: it goes over under him | Generated (`tools/build_pool.py`) |
| 130 | the pool ladder | Built; down to the tank's floor (every ladder of the two pools) | | |
| 131 | `bb_5` | Bumbot fishing at the first pool's aft rim | `scene` §9.7 | |
| ~~131-213~~ | ~~`sec_pawprints`~~ | ~~Wet paw prints along the deck aft to the ice cream machine, fading over 60 s after `bb_5`~~ **Dropped 2026-11-24** with every paw print of his (the user: "None of those looks like his prints. Let's drop the prints entirely") | | |
| 133 | `sec_hottub` | The hot tub (22 px aft of where it first stood); the kid in it until `bb_5`, his cap over its near rim | `quirk(E)`: its water bubbling all the while (2026-12-05); she climbs its steps, sits on the rim, lowers herself in and soaks, her head back, steam rising; on a key, out and down the steps facing forward | Her clips `in`, `soak`, `out` (built 2026-12-05) |
| 136-160 | `npc_kid` | The kid with the water pistol | `patrol(136, 160, 1.0, squirt)`: squirts when she is within 4 m in front, every 2.5 s, the jet 3 m: "Splashed" (the wet gag, 16's, since 2026-11-19, whatever she carries); a jump clears him; the dash: he runs to 160 and hides 10 s; with a cone in her hand he waits, bubble (a soft serve); a stub: he takes it, frowns, resumes in 3 s; perfect: he eats, walks to the low chair aft of the parasol (px 7384, mirrored) and sleeps there for good, washed 20%; from `home` on asleep there anyway (the user, 2026-12-18). The jet falls to the deck 3 m off, ends on her if it hits | Walk, squirt, run, eat; `kid_nap`: down, asleep |
| 142 | ~~`riv_loungers`~~ | ~~The rival on his knees looking under a lounger; the kid squirts him now and then~~ (taken out 2026-12-18, the user) | ~~`glimpse(region 6)`, a loop~~ | Gone |
| 155.4 | `src_cocktail` + `tan_11_topsiders` | Topsiders' bar: the old lady's mojito (from region 8 until the horn; one: off the bar while she has it, back if spilled or tossed down by E (not near her, 2026-12-19), none once given), the barman (`amb_barman_top`), a tangerine | | |
| 149 | `sign_wet_11` | The wet-floor sign, muted, by the showers | | Built style |
| 150-153 | `haz_wet` | The wet patch, under a pool shower that runs (2026-11-19: its tray brims over, a puddle on the floor's face, splashes off her feet) | On it she slides at her speed until the patch ends: into the pool at 140 if she came from aft (a splash, fine) or into the deck chair; with the grip socks found too (they held her until 2026-12-19, the user); a jump clears it | Drawn |
| 155 | `haz_deckchair` | The deck chair at the patch's aft edge, its front legs in the puddle | It stands still (2026-11-19; it slid at her before, with no cause the user could see): sliding into it from forward she goes over it face first and sleds on it (7a): "Bumped"; from aft she slides away from it | A chair |
| 110-146 | the walk above | Deck 12's side walk covers the pool deck except the gap over 123-128 | | Built |

**The Garden Café 160-194.** (Mirrored 2026-12-14, the user's 11BA: she comes in from the pool, and meets Washie first.)

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 150.3-158.8 (deck 6) | `haz_gallery` | The Photo Gallery's three browsers (§7f 11): the queue's passengers a day earlier, no plates, each from photo to photo of a stretch of their own (`browse`): 151.3-152.6, 154.0-156.0, 156.0-157.4 m (the third since 2026-12-06, off the cat photo's column; slower, 0.21 m/s, in step with the second; `apart`: never at the 156.0 photo together) | Bodies that hold her back; hop at a gap | `gallery_*` |
| 173.1-185.6 | `haz_queue` | **The buffet with its stalls** (made over 2026-12-14, §7f's 34; `src/world/buffet.js`): six passengers with trays, out from behind the forward lattice screen (173.1), aft at 0.7 m/s along the stalls (salad 176.2, pasta 178.1, bakery 180.0, desserts 181.9, juices 183.7), in behind the aft one (185.6) | At each stall six times in ten: their back to us for 2 to 4.5 s, reaching, out of her lane; walking they hold her back, no hit: hop them one by one. A load, her cry or her dash: they turn aside; a tangerine turns the one it reaches | `queue_a` to `_f` with their `reach` |
| 164.2, 166.8 | `amb_diner_boy`, `amb_diner_dieter` | Two eaters at the forward tables, back to back: a boy and his sundae, his legs swinging; a man in gym clothes and his one banana | Loops, in the background (2026-12-14) | `assets/ship/cafe/diners.png` |
| 191.7, 189.2 | `amb_diner_man`, `amb_diner_lady` | Two diners at the aft tables: a big man and his heap, a thin elderly lady and one lettuce leaf | Loops, in the background (2026-12-14) | `assets/ship/cafe/diners.png` |
| 166.8 | `tan_11_fruit` | The fruit bowl on the second table | | |
| 170.5 | `rdr_coldroom` + `room_coldroom` | The cold room (green): frost, shelves, `item_canister` (the ice cream mix, a heavy tray: no jumps at all; on the shelf from the start, 2026-12-17; E there puts it back, 2026-12-19) | `room`; E at the canister | Drawn by hand |
| 193.4 | `cp_garden` | The service door | Checkpoint | |
| 161.8 | `npc_washie` | **Washie** (§7g, 2026-12-14; `src/world/washie.js`), his sanitizer's stand beside him; the door forward of him (160) swings out onto the pool deck, the glass door at 194 into the lobby | Sings; the first meeting with free hands, 4.4 s; his song heard (a recording, `sfx.washie`), once each time she comes near; then never holds her: the duet by standing beside him or E; a tangerine washed and back; louder at her dash | `assets/ship/cafe/washie.png`, her `wash-hands`, `washie-wiggle` |

**The aft lobby 194-202.** The bearded fan on the flight up (`blk_fan_c11`); the queue for the Sports Bar at its door, 200.6 and 201.3 m (`blk_fan_a`, `blk_fan_b`), against the wall, the lift's doors clear.

**The Sports Bar 202-210.** Closed until region 8 (`sportsbar`, src/world/sportsbar.js), the fans waiting outside; open after, `amb_sportsbar_a` to `_c` at the big screen
(205.9, 206.75 with her back to us, 207.5 m). The waitress (row 67, `haz_barwaitress_11`, 203.81 to 207.83 m): closed, mugs from the crate to the counter, the bounce; open, behind the counter (src/world/barwaitress.js, 2026-12-15).

**The Great Outdoors 210-244, his place.**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 232.38 | `haz_crates_11`, `haz_crates_11_top` | Stacked crates between the Garden Café's two palms, aft of her husband's table (off every carrying route: the cones go from the machine to him and to the kid, the coffee forward to the stairs; moved from 217.9 m, 2026-11-23, the user; two of the galley's crate, 20 px forward of 232.8, since 2026-12-06), `tan_11_crates` behind | Breakable | Crates |
| 211 | `src_coffee` | The coffee machines | `source(coffee)`: a hot cup on a tray; a "keep it hot" meter, 50 s | A cup |
| 213 | `src_icecream` | The soft serve machine | `machine`: hold E; perfect, not filled (she looks into it and drops it, 2026-12-19) or toppled; empty from the start until `item_canister` is poured in (E), once, before the first cone (2026-12-17); its bubble the can; E with a cone and nothing to use it on tosses it down; a cone melts in 45 s; a cone is gull bait | The meter, three cones |
| 213 | | A cone for herself | E at the machine with no errand open (after the table and the catch): she eats it where she stands; no secret (2026-12-05) | A clip |
| 216 | `npc_husband` | Her husband at the first table, a cone in hand, looking at the wake | `static`; bubble (a cone) until his first one (2026-12-17); E with a perfect cone: `scn_table` (they eat together, `book_1` the first time; their photo hangs on La Cucina's wall from the start since 2026-12-02, `pic_cucina`), every time while he is at his table (2026-11-23); E with her hands empty: his wave before he is fed, **the kiss** after (he stands facing us, she steps up with her back to us, they embrace, hearts; he sits back down) | From the user's photo; sit, eat, wave, the moment. **2026-11-22:** his own character (`husband-raw/`), seated in the patio chair at 219.73 m, its near arm over him (`cover`), his far leg behind the table (`under`); `idle` built. **2026-11-23:** his `wave`, `laugh`, `give` (the book from his fist) and `eat` (a soft serve), all seated |
| 210-222 | the climb | The service station's roof (2 m), the first table's parasol top (2.6 m), a wall jump off deck 12's end wall at 220 onto the sun cover's low end at 222, up the cover to the aft terrace | The socks | Built cover |
| 225, 235 | `gull_go` | Perched gulls | Dive at food within 4 m; a cone as bait; a swoop otherwise when she lingers | **As built (2026-11-23):** one, on the Great Outdoors' rail at 210.9 m (its forward end, away from the machine), over 210.6 to 219.2 m: it hangs 600 ms over where she will be, no shadow, then dives; with her cone it flies off the screen, is away 5 s and flies back to its rail (each leg placed by the clock: `FLIGHT` in `src/world/hazards.js`) |
| 236.6 | `haz_reader_11` | **The reader** (row 71, 2026-12-15; src/world/reader11.js), an old lady with a tablet at the table at 237 m, under its taller umbrella, a candle on it | Reads 3.5 s, shuts the cover, up, stretches about 2 s in the way (10f; a hop from 42 px clears her), down again; the dash: a look after, or dropped into her chair; a tangerine in the air caught while she stretches; a load keeps her sitting | `go_reader/` |
| 241 | `amb_hat_pair` | **The couple and the sun hat** (2026-12-15; `HAT_PAIR`, src/world/hatpair.js) at the last table, in the terrace's chairs, under the taller umbrella, nothing on the table | He sleeps; she sets her hat on his head, laughs, freezes as his head comes up, takes it back: 22.4 s, round and round. Passed in front; neither the dash nor a tangerine does anything to them; washed 20% | `hatpair-raw/` |
| 243.5 | `look_outdoors` | Look-out 5 at the stern rail: still half a second, the camera zooms out aft to the stern's half of the ship and the sea past it (built 2026-11-23) | `LOOKOUTS` | |

### Deck 12 (regions 8, 9)

**The Spinnaker balcony 31-44 (region 9).** The windscreen (built); `gull_bow_b` six gulls on the
windscreen until the horn, drawn over her, one taking off aside from a jump at it and sitting down again once she has
landed (2026-11-23); a bench. `look_spinnaker` at 31.5 (the first metre from the windscreen): look-out 4, still half a
second, the camera zooms out forward over the bow (-63.4 to 60.6 m, every deck closed; built 2026-11-23, `LOOKOUTS`).

**The Spinnaker Lounge 44-57.5** (redecorated 2026-12-15, `tools/build_spinnaker.py`, `src/world/spinnaker.js`): a window lounge to 49.6 m, a bandstand under coloured glass to 55 m, the bar. `amb_lounge_her` in the cream armchair at 44.9 (reads, turns a page, looks up), `amb_lounge_him` on the navy sofa at 47.8 (sips his coffee): loops of their own, deaf to all she does. A guitar on its stand by a small amp, 51.75 to 52.4; **`keep_pick` at 51.83** (47.94 until 2026-12-15), his guitar pick (16) on the amp, `pickup` after the table scene (`flag:table`); E; its close-up. `sec_piano` (`quirk(E)`: she steps to the keys of the grand piano at 53.02 m and plays standing, one strike a note, the next of her four songs each time, `SPINNAKER_SONGS`; the stage's lamps alive with it; the piano and her clip made again 2026-12-05, `tools/build_piano_play.py`); 54 `tan_12_spinnaker`
at the bar, `amb_barman_sp`; `amb_lounge` two in armchairs.

**The kids' pool 57.5-67.** 60 `sec_slide` (E at its ladder: she climbs it, rides down its chute and off its foot into
the pool; her own clips since 2026-12-05, `tools/build_slide_ride.py`); `gull_bow_a` six gulls about the pool until the horn (**the two afloat fly up as she swims at them** or jumps in by them, and sit down on the water once she is past or at rest, **the rim's and the mushroom's two as she runs or jumps by**: `FLOCK_LIFT`; the user, 2026-12-14; the block planned here, "they flap in her face:
Swooped if she pushes through before the horn; the way through is then the pool itself", was never built; since
2026-11-27 one on the forward rim, two on the splash mushroom's cap, two afloat, in poses of
their own: `FLOCK_BIRDS`; the one on the slide's top gone 2026-12-05, the user);
`amb_kids_pool` two kids: `amb_poolkid_a` at the pool's forward rim (58.5 m; since 2026-12-19 his toes in the water, a shiver, a hop of joy, a rest between each), `amb_poolkid_b` **in the bubble bath** (66.1 m, since 2026-12-05,
the user: "inside the bubble bath", the water over him from his ring's middle down: `kidInBath`, `BATH` in
src/world/bow.js). The mushroom has no water hanging from its cap (2026-12-05, `assets/source/ship/mushroom-dry/`).

**The chapel lobby 67-74.** 68.6 the chapel (built): `scn_ceremony` after the cake (the bouquet, caught, a secret: thrown until she has it, 2026-12-17; its picture, `slot_chapel`, went to the Sushi Bar 2026-12-06)
inside; (72 `cp_chapel` went, §2.5); `blk_wedding`: the planner at 76, four guests at 70-80 across the lobbies.

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 83.25 | `npc_planner` | The wedding planner with a clipboard (no headset microphone since 2026-12-17) | Nobody passes her until the party goes in (42 px, to the ceiling, no bounce); bubble (the cake) within 4.5 m; E with the cake: `scn_wedding` | Idle, clipboard, walk, clap; her clips with the tray (`assets/ship/wedding.png`) |
| 70-80 | `amb_wedding_guests` | Four guests chatting across the lobby | A block until `scn_wedding` | Shared bodies |

**Champs Bar 82-102** (redecorated after the real bar, 2026-12-17: one picture, `tools/build_champs.py`). **The fan with the foam
finger before the screen (`haz_fan_12` 94.79; 12AF, the user, 2026-12-18, plan row 56)**: a round of 6.4 s: she watches, her back to us, passable, washed 20%; as the
ball nears the goal she crouches in full colour; the goal (flashes, "GOAL!", a roar): she leaps, spinning round to us, and cheers in the way 1.5 s (10f; a hop clears her);
turns back. Dashed through then, she points the foam finger after Bumbusik; a tangerine thrown at her then she bats back, else it flies by. Gone at the catch. Two guests at the counter's
two ends facing it, made again at full size, their stools in profile (the user, 2026-12-18): the man in green (`amb_champs_c` 93.48), his wings, his fist up at each goal; the blonde woman (`amb_champs_d`
89.08), a sip, her beer up at each goal. **The bartender** (`amb_barman_champs` 90.35), big, bald, a ginger beard: he rubs a mug, holds it up to the light, and takes no notice of the goals; a navy sofa under the aft windows (98.3, part of the
picture); **`keep_handheld` at 97.92**, his handheld (15) on its
left seat cushion, `pickup` after the table scene (`flag:table`); E; its close-up (the user, 2026-11-21); the midship lobby 102-110 with `blk_carpenter` on
the 11-12 flight (the carpenter, "WALL REPAIR").

**The sun deck 110-146 (the side walk over the pools).**

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 111.25 | `keep_tshirt` | His navy t-shirt (13), folded on the first of two loungers (`sunlounger-long`, 111.0 and 112.8, the user's: longer, no armrests) | `pickup` after the table scene (`flag:table`); E; its close-up | |
| 116.5, 119, 121.5 | `haz_taichi_12` | **The tai chi class** (12AB to 12AD, the user, 2026-12-17, plan row 55): an old teacher in a white suit, a big man in a Hawaiian shirt, a young woman in leggings | One round of 6.8 s for the three: 3 s at the rail, their backs to us, the arms sinking and rising, passable, washed 20%; 0.9 s stepping in (full colour at once, in her way 0.55 s later); 2 s in the pose (10f; a hop clears each); back. Her dash: the man alone wobbles on one leg, the class waiting for him. A tangerine bounces off whoever is in her way, flies by the rest. With the cake they carry on; "Excuse me!" lets her by. The deck's gusts as they are. Gone at the catch | Clips of their own |
| 119-140 | the walk | A floor like any other: ↓ dropped her into the pool below until 2026-12-17 (the user: "It serves no purpose") | | |
| 126.8-130.2 | `npc_oldlady` | **Made again, the user, 2026-12-14** (`src/world/oldlady.js`): the old lady lying on the ship's standard lounger with her book; her parasol past its foot, her bags at either end | An invisible wall round the lounger, to the sky, until `flag:horn`; glares within 4 m; bubble (a mojito) within 3.4 m; E with the mojito, from either side: she drinks it, `book_8` from her hand, asleep (`flag:lady`), the wall as before; a thrown tangerine bounces off her; in the horn's scene up and away forward, barefoot: `item_parasol` at 129.45, her bags stay, `book_8` lying on the lounger if not given | Her own sheet (`tools/build_oldlady.py`) |
| 132.8 | `riv_sundeck` | The rival on his hands and knees, searching: a look along the floor, to us, his head up to listen (`search`, 8.5 s; washed 12%; the user, 2026-12-18) | `glimpse(region 8)` until the horn's scene; as Bumbot shoots under him he is off his knees into the air, `item_card_off` out of his pocket to 132.05 (he stood at 134.75 until 2026-12-17: the user); then after him, over the sunbed | |
| 136.15 | `amb_sun_12a` | A sunbather on the ship's standard lounger, made again at full size (12Z, the user, 2026-12-17), washed 20% | None, in the background: she walks past him | |
| 140.35-144.65 | `haz_bird_12` | **An old birdwatcher** (12AA, the user, 2026-12-17, plan row 69): khaki hat and vest, binoculars up at the pool's real gull | Walks under it, 1.25 m/s, 3.4 s, in her way (10f; a hop clears him); 2.5 s at the rail at each end, his back to us, passable, washed 20%. She stands in his way: to the rail, and back. Her dash or "Excuse me!": he looks after her, passable. A tangerine: up on his palm, the gull takes it, two happy bounces. With the cake he carries on. Gone at the catch | Clips of his own |

**Sports 146-164.** 148-160 the court's cage; `haz_balls` at 150 and 158: `timed(4, 2, 2 m out)`
alternating, a basketball bounces out, twice, and rolls back: "Bonked" (**since 2026-11-19**, the user: each hoop
has its player, a man in red at 146.9 m's and a woman in blue at 154.4 m's, standing 1.6 m out where the ball comes
to rest, lightly washed: a jump shot through the ring every 5 s, half a round apart, the ball bouncing back to
their feet, picked up, a dribble; "Bonked" from the throw to its second landing; 14a and 14b); 155.6-160.5 the shuffleboard, its two
players `amb_shuffle_a` (156.05) and `amb_shuffle_b` (160.35, with a cue) pushing one disc to and fro, a round 6.05 s (54, 2026-12-17;
`src/world/shuffle.js`): it trips her running or standing (25a at her front, 1 at her back); the cue rack at 161.0, the golf bag at 163.65; `sec_court` (E at the ball lying by the court: she picks it up and shoots, her own clip
`court-shot`; it goes in through the ring and rolls back to her toes; the hoop's player keeps her ball meanwhile).

**Cagney's 164-174.** (Made again 2026-12-18 round its open kitchen, `tools/build_cagneys.py`: the chef behind its counter at 169.58, `src_cake` on it at 168.71, the couple's booth at the window, 172.73; the side table and the trolley gone.) 165 `cp_technical`: the "TECHNICAL, CREW ONLY" door at the restaurants'
forward end, the ladder behind it up to the roof (the plan's "by Teppanyaki" moved here: the funnel's
base is solid and the stairway climbs its forward face, so the ladder must come up forward of it);
`npc_engineer` stands at it (below); 166 `tan_12_cagneys`; 173 `src_cake`: Cagney's pass behind a crew
door, `npc_pastrychef` (`static`, sighs when a cake is dropped), `source(cake)`, on its table
from the start and hers at any time (the user, 2026-12-17; only once the planner had been met before); `amb_cagneys` diners.

| m | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| 165 | `npc_engineer` | The engineer at the technical door | `static`; bubble (a steaming cup) within 4 m; E with the hot coffee: he takes the cup off her saucer, drinks, puts it back empty, hands her `book_9`, points up, unhooks the ladder's chain and goes back to his door (`scn_engineer`); he stays there (`npc_engineer_break`; since 2026-11-27, the user: "Remove the engineer from there") | Idle, take, sip, back, give, point, walk (2026-12-19) |

**The Sushi Bar 174-182.** `amb_sushi_chef` behind the counter; two diners; at 180.04 m on the wall right of the counter one
of the pictures, `pic_sushi` (Bumbot and the crab sticks, 2026-12-06). (No sign secret: dropped.) His cloud shows a tangerine once she is near: Bumbot's tin of sardines (7) is his for one, by E or a throw that reaches him (then on his case, `keep_sardines`; 2026-11-20). (Made again 2026-12-18 as the ship's own bar, `tools/build_sushi.py`: the striped counter and its glass case, the window's table; its three new people: the old master behind the case (`sushi_master`), the tourist at 176.75 m and the woman in black at 179.25 m, on loops, nothing to her dash, a tangerine rolls by the two; the shoji screen, the lanterns, the nigiri, the sake set and the bonsai's table went.)

**Teppanyaki 182-194.** (Made again 2026-12-18, 12BO: at the left grill, 185.4, `amb_teppan_1` and `_2`, a girl who cheers and her dad who leans back at every flame; at the right, 190.4, `_3` misses and `_4` catches the chef's shrimp; a dash or a tangerine does nothing to them.) 186-190 `haz_flare`: the chef (`amb_teppan_chef`) flares the grill
`timed(6, 1, 186-190)`: "Singed"; the flourish is the tell. **The chef answers her coming**
(2026-11-18, the user: run past them, they went up behind her): she runs at a quiet grill and his
flourish starts so that the flame is up as she gets there; stopped, she passes in the lull after it
(2.5 s); with no one near, the clock. The flame reaches 0.8 m each way (it was 1.25 m: "too big"). `amb_teppan` four at the counter.

**The aft lobby 194-202.** `blk_fans` from below.

**Le Bistro 202-208.** (Made again 2026-12-18 after the real room, as Los Lobos: `tools/build_restaurants.py`; the old couple and the waiter gone.) 206.3 `amb_bistro_pair`: an elderly couple on their anniversary at the window, hand in hand, he kisses hers while the violinist is at the other table; nothing disturbs them. 204.4 `amb_bistro_lady`: an extravagant lady in a lilac beehive sips her wine. 204.5 to 206.4 `haz_violin_12`: a violinist from table to table, in her way only as she walks (`src/world/violinist.js`). **Los Lobos 208-214.** 211 `sec_pinata`: the piñata hung
from the ceiling; the dash breaks it: `tan_12_pinata`.

**The aft terrace 214-220.** `gust_terrace` (every 7 s); 220 the rail: hop onto the sun cover and
down to the Great Outdoors (built); `gull_terrace` at 218 perched.

### The roof, the funnel's stairway and its top (region 8)

| Where | Id | What | Behaviour | Needs |
|---|---|---|---|---|
| The roof, 166-169 | the ladder's top, a walk to the stairway's foot | Built ladder, moved to 166 | | |
| The stairway, 169 up to 177 | `gust_funnel` + `gull_funnel` | Gusts every 5 s: **while one blows she crouches and holds on to the rail and cannot move** (2026-11-18; it slid her back down the flight before). Two gulls circling; **every 2.5 to 5.5 s, between gusts, one dives straight at her from wherever it is in its flight** (2026-11-18; it hovered over her and marked her spot before): "Swooped" (with a tangerine: she ducks and it carries the tangerine off in its beak; with none: gag 21, "Ow-ow-ow!", she bumps down the flight on her bottom to the foot and sits dizzy, butterflies over her head; built 2026-11-18). Walked into at either end she steps onto it (2026-11-18). The stairway stands 12 px out from the lattice, the funnel's white base and navy frame carried out under it | | |
| The horn, 185 | `bb_glimpse_funnel` | Bumbot sitting on the horn's top bar as she comes up; at the blast he shoots straight up, lands on the platform forward of her and is gone down the stairway | `glimpse(region 8)` | |
| 184 | `horn_cord` | The horn's cord (its rope and handle pulse where E would pull) | E: `scn_horn` the first time (below), a toot after | A cord, a clip |
| 186 | `tan_funnel` | His lunch box | | |
| 188 | `sec_telescope` | The lookout telescope (its own picture, aimed aft and down, behind the railing) | E standing at its eyepiece: she bends to it, the view swings to the Great Outdoors' soft-serve machine, her husband overfills a bowl, eats a spoonful, smiles and walks off (the machine alone after the ending); she shrugs (2026-12-05) | A telescope |

### The stern tiers (outside, decks 7-11 at the stern)

The decks' aft terraces step back; with the socks, a wall jump up each step's plating climbs from
deck 7's stern strip to deck 8's terrace, 9's, 10's and deck 11's Great Outdoors: a secret route up
the stern and the way back from `slot_stern`. `gust_balc` applies.

## 4. The corridors: the rules that made them

- **The measure, since 2026-11-29** (`tools/check_corridors.py`, part 11's third round): each walk of the main way in
  the order she walks it, a thing in her way about every 12 to 15 m, by turns a rush (three or more within 20 m),
  a steady stretch and a breath of 14 to 26 m; no gap over 26 m. Only a real break is a fault (a ride into another
  thing, a thing on a near-catch's floor, a load that cannot pass): things close together, beside who they belong to
  or by a door are a choice, not a fault (the user: "good examples for the places where the gameplay feels engaging").
  The public rooms are held to it too; the rule below was the cabin corridors'.
- **A beat every 8-12 m, never two of the same kind in a row,** with 6 m of nothing between beats;
  one reward (a tangerine, a book, a peek) every 25-30 m; one enterable cabin per stretch; one gag
  or glimpse per stretch; a checkpoint at the stretch's end.
- **Every stretch has its own theme and one element found nowhere else:** deck 4 forward the
  arrivals' luggage, deck 4 midships the laundry and the dry store, deck 4 aft the crew's name plates
  and the stage manager's cabin, deck 5 forward the morning trays, deck 6 forward the delivery robot
  to ride, deck 8 forward the calm and the balloons, deck 8 midships the steward on his rounds, deck
  8 aft the breakfast rush of trays, deck 9 forward the captain's door, deck 9 midships the full
  gauntlet (the steward's round, the honeymooners, the mid-cleanup cabin, the adjoining cabins), deck 9
  aft the two sprinklers out of phase, deck 10 forward the officers, deck 10 midships the hatch's
  landing and the "Do Not Disturb" chain, deck 10 aft the balcony guest.
- **The hazards escalate by region:** region 1 one moving thing and one breakable per stretch;
  region 4 five beats with the first combinations (the vacuum and the towel stack at one door, the
  sprinkler before the balcony cabin); region 7's hallways are optional and dense; regions 5 and 9
  are calm on purpose.
- **Each deck looks its own without new corridor art:** the cabin numbers' plaques (built) take a
  coloured band per deck (8 blue, 9 green, 10 terracotta); the framed pictures differ per deck (deck
  4 safety posters and rosters, 5 paintings of the ship, 6 old port maps, 8 seascapes as built, 9
  botanical prints, 10 old liners' posters), one props sheet of pictures if PixelLab draws them (10
  generations) or cropped from the user's photos; the "Do Not Disturb" signs, trays, ice buckets and
  towel animals outside doors are the life.
- **Nothing hurts her while she carries a tray except a spill,** so a tray carried along a
  hallway is a route choice, not a trap.

## 5. The outside, summarised

The promenade (the jogger, the gate, the gulls), the boat walkway (the station locker, the lifeboat,
the drill), the balconies of decks 8-10 (partitions as walls, gusts, perched gulls, laundry lines,
the ajar doors, the sunbather, the balcony guest), the stern tiers, the terraces at the decks' ends
(built), deck 11's open decks (the pool gap's gulls, the Great Outdoors' gulls), deck 12's open decks
(the kids' pool's gulls until the horn, the sun deck, the court, the aft terrace's gusts), the roof
and the funnel (gusts, circling gulls), the balcony forward of the spa and the mooring deck (the
finale's gusts and two crossing gulls). Gulls are one creature with four states (perched, flap,
swoop, glide) and a per-instance rule from the tables.

## 6. Scenes

Input locked unless said; each sets its save flag.

1. **`bb_1` near-catch 1 (deck 5, 248.4; remade 2026-11-24, `docs/near-catch-1-remake-log.md`):** Bumbot eats at a
   plate on the pass's counter, his back to her; 110 px from him (a jump across that line ends there) she stops,
   the scream bubble "Кісюнічка!!!"; he looks back over his shoulder; 0.4 s later she dashes at him (the dash's own
   trail and sound); he turns and bolts forward along the counter behind her, into the fruit bowl, which falls off
   the counter's end (three tangerines roll to 244.1-245.3), leaps down and runs off the screen forward; she turns
   after him, turns to us, shrugs; play resumes after 2.4 s with one plate, "D to dash"; `src_lunch` is hers to take. Once, later, as she reaches
   the midships crew trunk with the card: `bb_glimpse_stairs`, a tail up the forward stairs right
   behind the officer on them (`amb_search_5`), who doesn't notice.
2. **`bb_lift` the glass elevator (deck 6's atrium walk; the forward one of the two since 2026-12-11):** the first time she stands within 10 m of
   the glass elevator, the car waits at deck 6 with Bumbot sitting in it, doors open; when she is
   within 4 m the doors close and the car rises to deck 9, seen through the glass, and comes back
   empty. Input stays free.
3. **`bb_2` near-catch 2 (the library, 191.04; remade 2026-11-24, `docs/near-catch-2-remake-log.md`):** he is
   asleep on top of the return trolley, 34 px up. 64 px from him, on her feet (a jump across that line comes straight
   down there), she is taken; the librarian's finger goes to her lips; she creeps to 39 px on tiptoe and reaches at
   his height; he wakes as she reaches, leaps to the floor 50 px aft as her hands arrive, and bolts through the rope
   stand at 193.1: its own fall into the door at 194, which opens (aft) and stays so (`door_library_aft` open), the
   stand lying in the doorway, its card flat; the librarian starts and looks at the door; she straightens, turns to
   us, shrugs: free 2.6 s after she was taken. `src/world/quiet.js`, `QUIET` in `src/config.js`.
4. **`bb_3` near-catch 3 (the stage; remade 2026-11-24, `docs/near-catch-3-remake-log.md`):** he washes at centre
   stage (247.29 m) in a spotlight, the fly rope's loop over him; the stage manager (248.5) is turned to his dancers
   (249.3, 250.25), his back to him. 154 px from him, in front of the forward curtain, on her feet (in the air
   across that line, in a jump or off the balcony's front, she comes straight down there), she is taken and starts on
   tiptoe; 0.15 s: the stage manager turns, starts back and thrusts his clipboard at the cat (`notice`), which stops
   her mid-step and brings Bumbot's head up; the dancers stop (`startle`); 0.75 s: the rival runs out from behind
   the proscenium's edge, ahead of her (`charge`), she starts back (her `start-back`), Bumbot leaps into the loop
   (`rope`); the rival's own clip (`tools/build_stage.py`): two steps, a leap under the hanging lamp (245.9), his
   net's hoop over it; he dangles 0.6 s; the lamp comes down 44 px in 0.5 s and the loop goes up 1.7 times that,
   Bumbot with it, behind the valance; he drops onto the hatch (246.56), it opens, he is gone, flour comes up; the
   lamp, let go, is dragged out aft and swings (`haz_lights` on for good, from then); she looks up (`look-up`), turns
   to us, shrugs: free 4.35 s after she was taken, in front of the curtain, where the lamp does not reach; the stage
   manager's first sneeze; his bubble turns to the pill bottle. `src/world/stage.js`, `STAGE` in `src/config.js`. Then `scn_card_ent` when she brings
   them: he takes them, sneezes once more, hands the card.
5. **`bb_4` near-catch 4 (the linen room; remade 2026-11-24, `docs/near-catch-4-remake-log.md`):** he sleeps on the
   bottle shelf. The laundry cart, the empty one, stands in her way between the door and him with a stack of four
   pillows in it, 76 px tall (her jump is 68), a wall to the ceiling while they are on it: she can only push it. As its
   front bumps his shelf (6 px past his nose) he leaps forward at the cover on the shaft's mouth, which begins its fall
   as his paws reach it, drops to the floor with a clang, and he goes in over it, 5 px over the shaft's floor for her.
   His spring scatters the pillows: two fly aft over her to the aft rack, two ride the cart 0.7 s more and slide off
   behind it (17 px at most under the chute's hatch, the door's whole span clear). She is not held; the push only goes
   on by itself until the last pillows are off. The hint "↓ to crawl" the first time she stands on the cart after it.
   (Until then: off as she or the cart all but touched him, 2 px, in 0.8 s; he slept in a towel heap before 2026-11-23.) **`scn_duct` (remade 2026-11-23, `docs/shaft-remake-log.md`):** the cart pushed to the
   mouth, ↓ on its rim and ←: she crawls in, the room still in view; behind the wall she slides down a slope into
   the slab between decks 9 and 8 and crawls forward at the shaft's true length, about 25 seconds, in the black, with
   six grilles, one to a place, each straight over a landmark of deck 8, shown in a cone of light only while she is
   over that grille (the midship lift hall's DECK 8 plaque, 108.7; the midship stairs' exit sign, 103.7; the atrium's
   glass lift and staircase, 92.7; the forward lift hall's plaque, 80.7; the forward stairs' exit sign, 75.7; the
   party's door, 71.6); a fan at its forward end whose gusts slide her back, four spiders on their threads (2026-12-07);
   nothing of Bumbot in it; the last grille (66) gives way under her and she drops into deck 8 where the shaft
   ends. **`scn_chute`:** E at the hatch
   with the green card: ~~a whoosh in the dark, and she lands in the laundry's cart of towels with a
   towel on her head (a gag frame), on deck 4.~~ **As built 2026-11-24 (the user's):** her back to us, she pushes the
   flap in and slides in head first; the hull and a 2 s drop down it, nothing of her shown; head first out of the
   laundry's ceiling outlet into the cart of towels and gone in it; up again with a towel on her head, out over the
   side; the towel off the moment she moves, falling like cloth to lie flat (`chute`, `chuteDrop`, `outOfTheChute`,
   `hatOff` in `src/world/story.js`; `CHUTE` in `src/config.js`; `tools/build_laundry_chute.py`). **A secret since
   2026-12-09** (the user's, `sec_chute`): the chime as she pops up in the towels, the first time only.
6. **`scn_card_hk`:** the steward's round done (172 m), his thanks, the card tossed over the trolley.
   **`scn_photo`:** E at the honeymooners: she steps to their left and takes their camera from the bride's hand; he hugs the
   bride from behind, the flash; he takes the camera back and gives her the book, the bride's hands together in thanks; she is
   free, and he carries his bride in at their door (made again 2026-12-13, `src/world/honeymoon.js`).
7. **`bb_5` near-catch 5 (the pool, 131; remade 2026-11-24, `docs/pool-remake-log.md`):** he fishes on the rim, a paw down at the water (his `fish` clip, 2026-11-24). From the water (since 2026-11-25, the user) the scene starts when he and the hot tub behind him are both in the picture, about 81 px short of the rim: she stops, comes upright with her head out of the water, calls with a hand by her mouth (`swim-peek`, `swim-cry`, `swim-tread`), and watches from there, never moved; he fishes on until he hears her, and, squirted, comes down in the water in front of her. (~~She glides to the rim under him, looks up and reaches for him~~: her `swim-reach` is now only after her dive.) From
   the deck beside him she dives at him, he hops over her, she is in the pool and comes up under him. The kid stands
   up in the hot tub at 133 and squirts him in the back; over her head he goes and into the water behind her,
   paddles back past her, hops out, shakes (the wet shake), leaps onto the drain lever's grip at 131.7, which goes
   over under him and throws him across the tub; he bolts aft along the second pool's far side (~~wet paw prints
   after him~~, dropped 2026-11-24); **`scn_drain`:** the lever thrown, the water sinks over 5 s down the grate at 129.8 with a gurgle, a
   funnel in its surface; the hatch at 128.5 on the tank's floor is clear of the water. **`scn_machine`:** the first cone at `src_icecream` empties it (a sad sputter); her
   husband's bubble shows the canister; `room_coldroom` has it; E at the machine with the canister: (Until 2026-12-17: now filled before the first cone.)
   she pours, it hums, it never empties again; his bubble shows a cone once the kid is fed.
   **`scn_table`:** E at her husband with a perfect cone: she sits down across from him in the patio
   chair with her cone, they eat looking at the wake for 4 s (her cone his cone's look; the clips:
   `assets/source/her/sit-cone/`); he hands her `book_1` (*Atomic Habits*) from his fist; she gets up.
   Their photo hangs on La Cucina's wall (`pic_cucina`, deck 5) from the start since 2026-12-02 (from this scene on
   till then; till 2026-11-23 a frame that came on the table at the same moment as the book).
8. **`scn_engineer`:** E at the technical door with the hot coffee (filled full at the Great Outdoors' station since
   2026-12-06, `src/world/coffee.js`: one not filled never leaves the station, 2026-12-19): he takes the cup off her saucer, drinks, puts it back, hands her `book_9`, points
   up, unhooks the ladder's chain and goes back to his door. **`scn_horn`** (remade 2026-11-27,
   `docs/horn-remake-log.md`; `src/world/horn.js`, `HORN` in the config): E at the cord, nobody else on the top: the
   pull, a blast of 1.5 s (the shake, the smoke, her hands over her ears), Bumbot off the horn's bar in a fright and
   away; the camera pans to the sun deck: Bumbot through, the rival off his knees into the air and his card out of his
   pocket, the old lady up and away as he leaps her sunbed, the rival after him over it; on to the bow: he runs by the
   kids' pool and its gulls go up one by one; back to her: she shrugs. Flags: the card lies there, the sunbed is no
   block (her things stay), the gulls are gone.
9. **`scn_wedding`** (made over 2026-12-17, `src/world/wedding.js`): E at the planner with the cake: she tucks her clipboard away and takes the tray, the couple cheer, the guests, the couple arm in arm and she with the cake
   walk into the Chapel one by one, the camera with them, the stand shoved aside; the lobbies clear, `blk_wedding` lifts; **`scn_ceremony`** (made over the same day, `src/world/ceremony.js`): the first time inside after it,
   she free all through: the kiss, then the bride's throw, the guests batting the bouquet on; caught by a jump, `sec_bouquet` and the flag `bouquet` (`prop_bouquet_vase` in cabin 8206 from the catch on); missed, tossed back and
   thrown again, for as long as it takes, after the ending too.
   **`scn_guest`:** E at the balcony guest's balcony door from inside: he comes in, thanks,
   `book_7`; his balcony door is an entry for good.
10. **`bb_6` near-catch 6 (the bridge; remade 2026-11-25, `docs/near-catch-6-remake-log.md`):** she enters at 40. He washes on the console's aft end, the alarm station beside him (one big red button, a beacon); behind him, in front of the console, the security officer, who ran up here at the horn, frozen mid-creep with his net raised; under the ceiling at the forward end the escape hatch, shut. At the sight of them she is taken: she goes down on her heels, holds out a hand and calls him softly ("Pss-pss-pss", never her cry); he gets up and hops onto the station, over its button, toward her hand; the officer hurries after him on tiptoe and swings; Bumbot springs, and **the hoop comes down on the alarm's button**: it goes down, the beacon lights, the alarm. The hatch's lid drops and its ladder comes down; Bumbot, back on the console behind the officer, runs, leaps onto the ladder and climbs it into the hatch. The officer tugs his net free and goes over backward, the net over his own head; he sits so until the end. She looks up after him and is hers after 6.3 s, facing the ladder. In a jump across the line she comes straight down there. Her way out: up the ladder into the hatch (the bridge kept open, her picture cut at the hatch's mouth) onto the balcony forward of the spa.
    *It was: he sat on the floor, she bent to him, the net came down beside him and the alarm went off behind her back; the officer sat on the floor.*
11. **`scn_sunset` and `scn_catch` (§6.1.9):** out of the hatch the sky turns; the camera slides to
    the tip of the bow and back; the glide with `gust_finale` (every 4 s) and two gulls crossing the
    path; a miss is the overboard scare and `cp_bridge`; at the tip, standing still 3 s: the
    arms-wide pose; he comes; she bends; he jumps into her arms. **`scn_home`:** a fade; she carries
    him through `door_mooring`, the kids' clubs, the forward core up to deck 8, into 8206, where her
    husband waits; Bumbot curls up on the bed between them; the win screen.
    *As built (step 10, `docs/progress-decisions.md`): a miss comes back onto the balcony, not to
    `cp_bridge`; the gulls fly level, to and fro; Bumbot backs off and darts past her until she
    stands still; the fort is put away and four of those she helped clap her in on deck 8; after
    the win screen the game goes on, the day after.* *(2026-12-03: the four who clapped her in taken
    out; the forward lobby closed on decks 7 and 8 from the catch until home, the tip's rail a wall while she
    holds him: GAME_DESIGN.md §6.1.9.)*
12. **`scn_nook`:** E at the odd book with all fourteen shelved: it tips, the bookcase shudders with dust and slides aside behind its neighbour; `room_nook` (its armchair: all fourteen to read).
    **`scn_shelve`:** each return: the librarian takes the book to its gap.

## 7. The ambient cast

Scenery people, drawn in full colour but behind the action, no collision, no bubble; one idle
each; most from two or three shared bodies recoloured (PixelLab's outfit transfer), the crew in
uniform. Decks 4-5: the lost passenger, the bathrobe guest, the steward with a breakfast tray, the
receptionist, the posers, the string trio (optional), the excursions agent, La Cucina's diners, the
host, the Seven Seas' diners, the galley chef, the laundry's folder. Deck 6: the stewardess making up
a cabin, the surfer, the couple at the rail, the DJ, the second photographer, the Windjammer's
barman and the guest with the model ship, the audience. Deck 7: the toddlers, the counsellor, the
couple at the plaques, Magnum's barman and pianist, the croupier and players, the shopper, the teen,
the balcony's seated pair. Decks 9-10: two officers. Deck 11: the spa's receptionist, masseuse,
stylist and client, the step class, the treadmill runner, the weights man, Topsiders' barman, two
sunbathers, the Sports Bar's three, two tables at the Great Outdoors. Deck 12: the Spinnaker's
barman and two guests, two kids at the kids' pool, Champs' three, two sunbathers, two shuffleboard
players, Cagney's diners, the sushi chef and two diners, the teppanyaki chef and four, Le Bistro's
diners, Los Lobos' waiter. About 60 figures from about 12 bodies.

## 8. The art this spec adds to §6.1.12

People: the librarian, the honeymooners, her husband, the jogger, the boat drill crew, the
teppanyaki chef, the carpet fitter, the steward on his rounds, the engineer's read, the kid's four
states, the old lady's five, the rival's eight; the ambient bodies. Things: the delivery robot, the
luggage stacks, the stuck sofa, the carpet roll, the rope stands and signs, the readers in four
colours, the trays on the floor, the ice bucket, the laundry lines, the pillow fort, the ball pit,
the swinging lifeboat, the gate and ladder, the station locker, the sprinkler's burst, the towel
stack's fall, the chip spill, the stage lights' swing, the trap door, the pit, the fly rope, the
steam puff, the flare, the basketball, the wet patch, the deck chair, the drain lever, the hatch in
the tank, the bridge's hatch and ladder, the alarm's lights, the horn's cord, the telescope, the
canister, the coffee cup, the three cones, the swirl meter, the books and the shelf, the trolley,
the rolling ladder, the odd book and the swinging bookcase, the camera, the pill bottle, the cake
box, the parasol, the socks, the glyphs, the pictograms, the per-deck pictures and plaque bands.
Rooms: the laundry, the dry store, the pantry passage, the cold room, the galley, the stage
manager's cabin, the dressing room, the lighting booth and catwalk, the nook, the duct, the
lifeboat's inside, the generic inside cabin (with a connecting door) and balcony cabin, the
mid-cleanup cabin, the funnel's top. Clips of hers: §6.1.12, plus the camera, the pour, the wade,
the knock at the captain's door.

## 9. Open points for the build

1. Exact metres: this spec's positions are first placements; the builder snaps them and the user
   corrects from screenshots.
2. The delivery robot and the string trio are the two least "Norwegian Sun" things here; drop either
   on sight if they jar.
3. Whether the ambient cast is built early (the ship feels empty, §8) or after the interactive
   people.
4. The number of tangerines (41 placed) and whether the galley's and the service station's
   breakables should hide them or the dash should stay for shortcuts only.

### Part 11's third round, step 3: deck 5 aft of the car and deck 4 on the lunch's ways (2026-11-29)

Built on the user's "all" and approved ("All approved"); the log is `docs/part-11-round-3-log.md`.

| m | id | What | Behaviour | With the lunch |
|---|---|---|---|---|
| 5: 122.0 | `poster-sail` | A fourth travel poster, right of the orchid | The fourth of those who browse the wall stops at it | |
| 5: 134.4 to 137.2 | `haz_pacer_5` | A husband paces with his phone at his ear | He bounces her (10f); a hop | He turns his back |
| 5: 138.75, 139.25 | `haz_talk_5` | His wife and the reservations clerk talk, face to face, forward of the desk | A standing line of two, 24 px apart: one hop over both (clear with her feet 30 px up); 10f | They turn their backs |
| 5: 160.6 to 163.4 | `haz_wheel_5` | A wheel of parmesan with a slice cut out rolls with the ship | 25a at her front, 25b at her back; 20 px across, 14 px high for her | A hop as it comes (five take-offs of thirteen standing still, as the car) |
| 5: 177.0 to 177.6 | `haz_puddle_5` | The ice swan drips: a puddle in front of it, never dry | Run onto: 1, the built slip; stood on or hopped, nothing | A hop |
| 5: 195.2 | `haz_linen_5` | Clean table linen on a dolly, in the aft lobby | A standing thing; she lands on it | She lands on it |
| 5: 205.3 | `haz_host_5` | The Seven Seas' host | In her way (above) | He turns his back |
| 4: 84.6 | `haz_water_4` | Crates of bottled water on a dolly | A standing thing | She lands on it |
| 4: 78.3 | `haz_bags_4` | Bags waiting for the porter by the forward lift | A standing thing | She lands on it |

**The lunch's ways** (all three flights between decks 4 and 5 are open): by the forward stairs (`loads`) and by the
midship stairs (`loads.midship`: the dog's lead, the cart, the water, the bags, the porter) it passes; **by the aft
stairs it ended at deck 4's laundry cart** (144.9 m, 44 px: no take-off cleared it with a load; left so on the user's
D1). **After their play (F8, 2026-11-29) two pillows stand in the cart's place** (`pillow-pair`, 145.0 m, 31 x 13 px:
the lunch hops onto them and off; from them a jump reached the shelf (the shelf out since 2026-12-09, a framed painting of a cruise ship in its place, `prop_pic_4`, the user's: the feather went to deck 7's air hockey table; the pillows stay, a low hop), which now holds her only from above:
it had been reached from the floor), `loads.pillows`. **And the lady in her bathrobe at 130 m turns her back to a load**
(`haz_robe_4`, a standing line of one; she had spilled it every time): **the aft way passes too**, `loads.aft` (the
trolley, the towel stack, the pillows, a wait for the vacuum to come at her and a hop, the lady's back, then as the
midship way). **The measure** (`tools/check_corridors.py --walks 4 5`): on her first walk along deck 5 the longest way
with nothing in it is 12.7 m (the host to the first plates; it was 26), a thing every 7 m from the forward stairs to
near-catch 1. Hits: `wheel` 25a/25b, `mop` for the puddle, `passenger` for everyone standing or pacing
(`region1.fill`).
