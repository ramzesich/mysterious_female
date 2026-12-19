# Start links

Every place the game can be started at on this computer, for testing. Run `python tools/serve.py`
first. Each link skips the welcome screen and the intro (`?play`). **A link carries only what its row needs** (the
user, 2026-11-19 and 2026-11-24): a place to look round from opens every lock and gives her every verb (`cards=all`),
since most places lie behind a lock; a link to one thing has `cards=all`, `did=` or `tangerines=infinite` only where
that thing needs it.

Useful additions to any link:

- `&tangerines=infinite`: a tangerine is never used up (the cry, the lunge, the throw; a gull still
  swoops at her, and takes one rather than playing its gag).
- `&real` keeps the save between loads. **For now nothing is saved**, so every link is a new game without it; with
  it, `&reset` clears the saved progress first.
- `&lang=ua` shows the game in Ukrainian for that session (`&lang=en` for English).
- `&sound=off` silences it.
- `&did=<flags>` starts with parts of the story already done (the list is in `README.md`).

The places are the map's `place` objects, made in `tools/build_ship_map.py` (`build_objects()`); a
new one added there should be added here too.

## The game's own start

| Place | Link |
|---|---|
| Where the game starts: deck 3, her crew cabin's door | <http://localhost:8000/?play> |
| The welcome screen, then the whole intro (a new game, as every load is for now) | <http://localhost:8000/> |
| The welcome screen with the save kept (a game under way gets the short way in) | <http://localhost:8000/?real> |
| The intro from the whole ship in view | <http://localhost:8000/?intro=ship> |
| The intro from the corridor, just before her door opens | <http://localhost:8000/?intro=corridor> |

## Deck 3

| Place | Link |
|---|---|
| `crew`: the crew corridor, at her cabin's door | <http://localhost:8000/?play&at=crew&cards=all> |
| `medical`: the crew corridor, at the Medical Center's door (E: the room) | <http://localhost:8000/?play&at=medical> |

## Deck 4

| Place | Link |
|---|---|
| `gangway`: the gangway lobby | <http://localhost:8000/?play&at=gangway&cards=all> |
| `deck4`: deck 4's corridor between the runaway suitcase and the porter's round | <http://localhost:8000/?play&at=deck4&cards=all> |
| `deck4-aft`: deck 4's corridor aft, just forward of the robot vacuum's round | <http://localhost:8000/?play&at=deck4-aft&cards=all> |
| `wake4`: deck 4's corridor near its aft end (look-out 2: stand still by the porthole at the end wall) | <http://localhost:8000/?play&at=wake4> |
| `store4`: deck 4, by the dry store's door (E in, the green card; Bumbot's cat sticks on the bottom shelf, 5) | <http://localhost:8000/?play&at=store4&cards=all> |
| `tourist4`: deck 4 forward, aft of the luggage: walk forward to the lost tourist (42; his first bump shows his map) | <http://localhost:8000/?play&at=tourist4> |
| `minibar4`: deck 4, the minibar stewardess and her door (49) just aft | <http://localhost:8000/?play&at=minibar4> |
| `rail4`: deck 4, just aft of the first vacuum's round: walk forward to the rail of uniforms (43) | <http://localhost:8000/?play&at=rail4> |
| `pillows4`: deck 4, the pillow fight (44) just aft | <http://localhost:8000/?play&at=pillows4> |
| `towels4`: deck 4, by the towel stack, the towel steward (45) just aft | <http://localhost:8000/?play&at=towels4> |
| `board4`: deck 4, the electrician at his power board (46) just aft | <http://localhost:8000/?play&at=board4> |
| `hurry4`: deck 4 aft, the housekeeper's two doors (47) and the skateboard (48) just aft | <http://localhost:8000/?play&at=hurry4> |

## Deck 5

| Place | Link |
|---|---|
| `deck5`: deck 5's corridor between its two paper rounds (the first forward of her, the second aft) | <http://localhost:8000/?play&at=deck5&cards=all> |
| `knit5`: deck 5's forward corridor, aft of the knitting lady and her basket (the wool, 2) | <http://localhost:8000/?play&at=knit5> |
| `cucina`: deck 5, at La Cucina's entrance (its portico); the photo of her with her husband on its wall | <http://localhost:8000/?play&at=cucina> |
| `seasons`: deck 5, in the Four Seasons, just inside its forward door; walk right through the room | <http://localhost:8000/?play&at=seasons> |
| `gangway` with the officer's lunch in her hands (walk forward to him, E: he takes it, eats, hands her his card) | <http://localhost:8000/?play&at=gangway&did=bb1&carry=lunch> |
| `seas5`: deck 5 aft, in the Seven Seas, just past its host; walk right through the room (three trays on the floor, the lit glass of the waves, near-catch 1 at its end) | <http://localhost:8000/?play&at=seas5> |
| `pass5`: deck 5 aft, 6 m short of the Seven Seas' pass (walk aft: Bumbot there, near-catch 1; the corridor from La Cucina is walled off at 167 m) | <http://localhost:8000/?play&at=pass5> |
| `search5`: deck 5's forward lift, the security officer on the stairs forward of it (with `&did=bb1`, Bumbot's run up behind him) | <http://localhost:8000/?play&at=search5> |
| `rehearsal5`: deck 5, 2 m aft of the aft stairs, the show's dancers rehearsing on them (2026-12-18) | <http://localhost:8000/?play&at=rehearsal5> |
| `vases7`: deck 7 by the forward lift, 1.9 m aft of the forward stairs, the florist's vases on their steps (2026-12-18); walk left to the foot | <http://localhost:8000/?play&at=vases7> |
| `hall5`: deck 5, at the forward end of the Excursion Hall; walk right through it (the four browsers at the posters, the trunk's lamp at 125 m, the toy car, the pacer, the couple at Restaurant Reservations); or left 3.6 m to the midship stairs, the cleaner mopping their fourth step and her puddle under the mop | <http://localhost:8000/?play&at=hall5> |
| `shore5`: deck 5, forward of Restaurant Reservations' desk (her flag among the little flags at its far end, 9; walk aft: the husband pacing with his phone, his wife and the clerk talking, the desk) | <http://localhost:8000/?play&at=shore5> |
| `atrium-floor`: the atrium's floor, by the café (82.7 m since 2026-11-29, forward of the cabin bag) | <http://localhost:8000/?play&at=atrium-floor&cards=all> |
| `atrium-stairs`: at the foot of the atrium's double staircase, between its two newels (92.3 m; 2026-12-11). ↑ up the aft arm (she faces aft), or ← first for the forward one; on deck 6 the two glass lifts stand between the arms' tops (E at either) | <http://localhost:8000/?play&at=atrium-stairs&cards=all> |
| `atrium-floor`, deck 5 as she first walks it (part 11's third round: walk aft the whole deck: the bag, the flash, the two strolling, the wet floor, the four at the posters, the trunk's lamp, the boy's car, the wine, the flamed pasta) | <http://localhost:8000/?play&at=atrium-floor> |
| `guest5`: deck 5, by the palm at Guest Services' counter (walk aft a few steps, E: the receptionist's letter; E again, the next one) | <http://localhost:8000/?play&at=guest5> |
| `atrium-floor` once the lunch is delivered: deck 5's red suitcase rolling by Guest Services (walk aft, right, to the lift; part 11) | <http://localhost:8000/?play&at=atrium-floor&did=lunch> |

## Deck 6

| Place | Link |
|---|---|
| `bar`: Bliss Ultra Lounge | <http://localhost:8000/?play&at=bar&cards=all> |
| `library`: inside the Library | <http://localhost:8000/?play&at=library&cards=all> |
| `quiet`: the Library, 6 m short of its return trolley (walk aft: Bumbot asleep on it, near-catch 2) | <http://localhost:8000/?play&at=quiet> |
| `stage`: the Stardust Lounge, by the stage door, 1.5 m short of the stage (walk aft: near-catch 3) | <http://localhost:8000/?play&at=stage> |
| `manager6`: on the Stardust's stage, by the stage manager (E gives him the Medical Center's tablets, in her pocket from the start) | <http://localhost:8000/?play&at=manager6&did=bb3&items=strip> |
| `library` carrying three books (reading: any armchair, E) | <http://localhost:8000/?play&at=library&books=3,8,11> |
| `nook`: inside the reading nook, open (its armchair: all fourteen books; its frame: her armchair at home) | <http://localhost:8000/?play&at=nook&did=books_all,nook> |
| `theatre`: the Stardust Lounge | <http://localhost:8000/?play&at=theatre&cards=all> |
| `promenade`: outside, on the promenade | <http://localhost:8000/?play&at=promenade&cards=all> |
| `popcorn6`: deck 6, in the theatre's stalls, 4.5 m forward of the woman with the popcorn tub (walk aft: her spill, 1; the man is on the balcony since 2026-12-05) | <http://localhost:8000/?play&at=popcorn6> |
| `popcorn7`: deck 7, the aft lobby, 4 m forward of the Stardust balcony's first seat and the man with the popcorn tub in it (walk aft: his spill, 1; the popsicle seller, 211.5 to 217.1 m, 10f; the dropped popsicle, 219.9 m, 1; the rolling cup, 234.5 to 238 m, 25a/25b) | <http://localhost:8000/?play&at=popcorn7> |
| `tarp7`: outside, the boat walkway, 3.7 m forward of the tarp's flap (walk aft: its loose corner flaps out at her and wraps her head, a nuisance; jump over it, or hop onto its stack) | <http://localhost:8000/?play&at=tarp7> |
| `hammock7`: outside, the boat walkway's forward end, by the crew's hammock (E along it: she gets in and reads; Esc gets her out; give books with `&books=`) | <http://localhost:8000/?play&at=hammock7&books=3,7> |
| `carton7`: deck 7, Tradewinds' aft end, 4 m aft of the duty-free carton on its cart (walk forward: hop onto it, it rolls 2.5 m with her held on it; again and again to the shop's glass door, which E opens from its top) | <http://localhost:8000/?play&at=carton7> |
| `lamp7`: deck 7, the Stardust balcony, 3 m forward of the stage tech on his ladder at the lamp (227.0 m; walk aft: its sparks, then its discharge, 29) | <http://localhost:8000/?play&at=lamp7> |
| `light6`: deck 6, by the stage door, forward of the stage's swinging light (walk aft under it as it swings: 12a from in front of it, 12b at her back; it swings once near-catch 3 is done, `did=bb3`) | <http://localhost:8000/?play&at=light6&did=bb3> |
| `maid6`: deck 6, by the maid's cabin's open door (E in; her plant on the windowsill, 12) | <http://localhost:8000/?play&at=maid6> |
| `guitar6`: deck 6, the Windjammer, 5 m forward of the blues guitarist (walk aft: his solo's blast every 6 s, 31; his cable aft of him, 30; his audience) | <http://localhost:8000/?play&at=guitar6> |
| `fill6`: deck 6 at the midships trunk's door and its lamp (L3); walk aft: the shop's towel basket, the photographer, the Windjammer, the model ship's guest, the gallery's three, the Library's cleaner and her dust (32), the step stool, the returned books and the assistant (part 11's third round, step 5) | <http://localhost:8000/?play&at=fill6> |
| `aisle6`: deck 6, the theatre's foyer by its door; walk aft down the aisle: the usher, the rolling cup, the two popcorn guests | <http://localhost:8000/?play&at=aisle6> |
| `viking6`: deck 6's atrium walk, forward of the PHOTO SESSION sign; walk aft: the Photo Studio's Viking marching to and fro, his battle cry at each end (81; a tangerine thrown at him he catches on his axe, one rolled at his feet he chops) | <http://localhost:8000/?play&at=viking6> |
| `couple6`: deck 6's atrium walk, aft of the couple at the rail; walk forward: the two talk face to face in her way (one hop over the two; a bump is 10f), then turn out to us a while, washed, and she passes behind them (82; with `did=lunch`: they come after it) | <http://localhost:8000/?play&at=couple6&did=lunch> |
| `cafe6`: the Internet Cafe's aft end by its crew door (forward out of its glass door: the sleepwalker, 85 and 86, his cabin the ajar door with the pillows, its alarm clock by E); walk forward: the technician types at his desk, swivels, pushes off and glides back first to the printer's desk, which has jammed (red light, a little smoke), thumps it (green) and back (83, 84; rolling he bumps her as the housekeeper: head on 9a, at her back 9e, she into him 9d; a hop clears him; at his desks she passes him) | <http://localhost:8000/?play&at=cafe6> |
| `kid6`: deck 6, 2.3 m aft of where the sticker door's jet comes down; walk forward: every 4.5 s the door comes ajar and the kid with his water gun steps into the gap and squirts aft to the floor (87; in its way, soaked, 11a; it cannot be hopped: between the squirts, or on the delivery robot's top; the robot sets off toward her from the bow end as she comes in, run into it bounces her, 10f) | <http://localhost:8000/?play&at=kid6> |
| `auction7`: deck 7's midship lobby by the lift, the art auction's boxes on the steps of the flight up just forward of her, which they block until region 4 (walk left to its foot, ↑: a shrug), its easel (a whale's tail) under the flight (on foot she comes through Magnum's) | <http://localhost:8000/?play&at=auction7> |
| `scenery7`: deck 7, 1.9 m aft of the aft stairs; walk left to their foot: the theatre's two paintings (a palm, a sunset) on the steps of the flight up, SCENERY MOVE on its rope (↑: a shrug, the sign lights), until region 4 | <http://localhost:8000/?play&at=scenery7> |
| `wedding11`: deck 11, 1.9 m aft of the forward stairs; walk left to their foot: the flight up dressed for the wedding (white flowers on two steps, bows and a ribbon on the rail), PRIVATE EVENT on its rope, until the party is in the Chapel; ↓ there for her way down in front of it all | <http://localhost:8000/?play&at=wedding11> |
| `cork7`: deck 7 in the casino just aft of Magnum's (its region open); walk forward: as she comes the barman takes a bottle from under the bar, shakes it, and the cork pops toward her over the stools (88; on her, "Ouch!" and the dizzy sit, 33); the pianist plays aft of the bar, his music heard within 12 m; from the atrium going aft he turns and pops it forward; **walk aft** for the cocktail waiter between the two tables with the sitters (row 32) | <http://localhost:8000/?play&at=cork7> |
| `prom6` with the Deck card: walk aft 24 m to the lifeboat station's ladder (125 m), folded up until the card is used: ↑ at its foot or E at its reader, then it stays down (the user's D6; without `&cards=deck` the padlock) | <http://localhost:8000/?play&at=prom6&cards=deck> |
| `prom6`: the promenade's forward end by the binoculars on the sill (1 m forward; E: the Gdańsk winter swimmers, the arrows or a stick look round; the first look gives the club's badge); walk aft: the deckhand's water, the reader's sheet, the power walkers | <http://localhost:8000/?play&at=prom6> |

## Deck 7

| Place | Link |
|---|---|
| `bow`: the mooring deck | <http://localhost:8000/?play&at=bow&cards=all> |
| `kids`: Splash Academy | <http://localhost:8000/?play&at=kids&cards=all> |
| `atrium`: the atrium's walk (deck 7: walk forward to the first plaque wall, 83 to 86 m: E at the small gold-framed picture, the lower one of its second column, opens the user's watercolour (row 90); aft, the second wall, 97 to 100 m: the woman and the man walking a half each, stopping at a plaque, back to us; run into them, the bounce, 89 and 90) | <http://localhost:8000/?play&at=atrium&cards=all> |
| `walkway`: outside, the boat walkway over the promenade, by its middle (the station's checkpoint went, plan-the-rest §7e) | <http://localhost:8000/?play&at=walkway&cards=all> |
| `entourage7`: deck 7, Entourage by its glass door (deck 7's play-test, 3): walk forward, ↓ to crawl under the racing drone (38), hop the vending machine's cans (1) at 61 m; Bumbot's feather toy on the air hockey table at 57.7 m | <http://localhost:8000/?play&at=entourage7&cards=all> |
| `lobby7`: deck 7, the forward lobby by its forward door (deck 7's play-test, 3): the florist and her bouquet (39, 39b); run past her while she is at an urn | <http://localhost:8000/?play&at=lobby7> |
| `carpet7`: deck 7's atrium walk, by the forward plaque wall (deck 7's play-test, 4): walk aft, the carpet fitter chasing the bulge under his carpet (40, 40b) | <http://localhost:8000/?play&at=carpet7> |
| `deck7`: deck 7's forward end, Splash Academy's forward wall: walk the whole deck aft (E at each glass door, ↓ through the pillow castle, to the Stardust balcony's rail). `&stay`: after a hit back where she was hit, not at her lamp (the deck's only one is at 189 m) | <http://localhost:8000/?play&stay&at=deck7&cards=all> |
| `chips7`: deck 7, at the casino's door, forward of the slot machines (5 m aft, the jackpot pair under the MONEY JACKPOT sign: E at it as it pulses; 10 m aft, past the roulette, the angry poker player at his card table (row 50: stop as he shakes; 36, 37a, 37b); 18 m aft, the chip machine, the casino lady on its stool pulling its lever: when it wins, run onto its chips, 1) | <http://localhost:8000/?play&at=chips7> |
| `drill7`: outside, on the boat walkway 1.7 m forward of the drill's boat, just aft of the walkway's gull (once the boat is hoisted again, run aft at it: 15; walk forward for the gull) | <http://localhost:8000/?play&at=drill7&cards=all> |
| `walkway_aft`: outside, on the boat walkway past the drill, a step forward of its last column (219.23 m, under deck 8's partition; with the grip socks ↑ and Space there climbs to deck 8 aft's balconies); book 11 on its box 12 m aft | <http://localhost:8000/?play&at=walkway_aft&cards=all> |
| `promaft`: outside, on the promenade 3 m forward of the ladder up to the walkway past the drill (208.7 m: folded up until she has come down it from above; from `walkway_aft`, 10 m forward and ↓); the rope across the promenade 6 m aft (211.7 m) | <http://localhost:8000/?play&at=promaft> |
| `gallery8`: deck 8's atrium gallery, just aft of the staircase's foot: the older gent filming the atrium over the railing 1.6 to 4.4 m aft (KO: a hop clears him, run into he bounces her, 10f; a tangerine near him he films; her dash through him, he films her going) | <http://localhost:8000/?play&at=gallery8&tangerines=infinite> |
| `swing8`: deck 8 midships, 4.6 m forward of the cabin door that bursts open (135.6 m): walk aft at it: it bursts open as she comes, the man in the Hawaiian shirt looking out, and slams shut (from forward it never hits her; from aft, past its hinge, 13a) | <http://localhost:8000/?play&at=swing8> |
| `polish8`: deck 8 midships, 2.4 m aft of the door that bursts open (135.6 m: already past it, it never hits her): ahead, aft, the steward polishing the handrail on his knees, on the rail between two doors, 140.45 to 142.75 m (KL: a hop clears him, run into he bounces her, 10f; a tangerine he eats; her dash through him, a start) | <http://localhost:8000/?play&at=polish8&tangerines=infinite> |
| `flamingo8`: deck 8 midships, 2.8 m forward of the flamingo dad's stretch (153.2 to 157.3 m, past the towel cart; his door 155.6 m): ahead, aft, the pool dad with the pink flamingo ring round his waist walks to and fro, at his door his back to us, fumbling for his card as the ring slips (row 62: no hop over him; run or jumped into, his ring throws her about 1 m back, 10g; her dash through him: the ring squeaks, he hugs it, glances back if she passes behind him; a tangerine rolls by; `cards=all` for her dash) | <http://localhost:8000/?play&at=flamingo8&cards=all&tangerines=infinite> |
| `service9`: deck 9's corridor, 2.4 m forward of the room-service round (row 51, 2026-12-11): deck 5's stewardess and trolley, door to door, 123.6 and 127.6 m (hop the trolley; run into it, 10c to 10e; into her, 10f, with a tray 10a, 10b; her dash through both; `&stay`: back where she was hit, not at her lamp) | <http://localhost:8000/?play&stay&at=service9&cards=all&tangerines=infinite> |
| `capekid9`: deck 9 aft, 3 m forward of the kid in a towel cape on his patrol (row 63, 2026-12-11), 233.5 to 241.5 m: his ear to the doors at 235.6 and 239.6 m; run into he only holds her; a hop over him; D: her dash through him, his spin into a hero pose; F: a tangerine he eats; the pillows (the laundry cart at 205 m): he turns to his door | <http://localhost:8000/?play&at=capekid9&cards=all&tangerines=infinite> |
| `sheet10`: deck 10 midships, 4.4 m forward of the bedmaker shaking out a sheet in her doorway (163.6 m; 10F, 2026-12-12): wait for it to lie flat and cross, or be caught under it as it falls (a ghost); D: she bundles it and startles; F into the sheet: she bundles it and tosses it in | <http://localhost:8000/?play&at=sheet10&cards=all&tangerines=infinite> |
| `guest10`: deck 10 midships, 3 m aft of the guest of 10230 pacing in his dressing gown (row 65, 2026-12-12), 173.5 to 180.5 m, his watch at each end: run into he bounces her; D past his front: he looks back after her; F: a tangerine he eats. With the tea (`src_tea`, 113.2 m) he waits at his open door (187.6 m) and takes it from her: E there | <http://localhost:8000/?play&at=guest10&cards=all&tangerines=infinite> |
| `fan10`: deck 10's aft lobby, at the foot of the stairs the fan with his empty mug sits on (10BH, 2026-12-14; no rope since 2026-12-15); ↑ a step to the right: she shrugs | <http://localhost:8000/?play&at=fan10&did=bb1> |
| `sofa10`: deck 10's midship stairs' lobby, 105.5 m: the sofa stuck on the stairs and its two men, 2 m forward (2026-12-13); ↑ at the stairs' foot, she shrugs | <http://localhost:8000/?play&at=sofa10&did=bb1> |
| `carpenter11`: deck 11's midship lobby, 109.0 m, just aft of the lift: the carpenter on the stairs and his wall panel (11AI, 2026-12-14), behind WALL REPAIR; ↑ at the stairs' foot (107 m): shut. With `&did=horn` he is gone and the stairs go up | <http://localhost:8000/?play&at=carpenter11> |
| `cafe11`: the Garden Café past Washie and its first two tables, 168.8 m: the cold room's door, the buffet's stalls ahead, then the two diners (2026-12-14); walk right | <http://localhost:8000/?play&at=cafe11> |
| `bar11`: deck 11's aft lobby, 196.4 m: the fan on the stairs, the queue at the Sports Bar's door, the bar closed beyond it (E at its glass doors; 2026-12-15); with `&regions=1,2,3,4,5,6,7,8` the bar is open and the three are in | <http://localhost:8000/?play&at=bar11&did=bb5> |
| `reader11`: the Great Outdoors, 233.4 m, past the crates: the old lady with her tablet at the table 3 m aft (2026-12-15): she gets up to stretch every few seconds; D past her, F while she stretches | <http://localhost:8000/?play&at=reader11&tangerines=infinite&did=bb1,bb5> |
| `salon11`: the spa's aerobics studio, 67.6 m: run left, E at the glass door (65 m), the man under the hood dryer just inside; the slices fly forward of him; past him, at the forward mirror, the stylist's wrong colour, 25 s a round (2026-12-15) | <http://localhost:8000/?play&at=salon11&did=bb1&tangerines=infinite> |
| `hatpair11`: the Great Outdoors, 238.6 m, between the reader and the last table: the couple and the sun hat, 2.4 m aft (2026-12-15): stand still, the hat comes off after about 5 s, the round is 22 | <http://localhost:8000/?play&at=hatpair11&did=bb1,bb5> |
| `washie11`: the pool deck by the mojito bar, 156.8 m, 5 m forward of Washie just inside the door (E opens it): he has met her already; F a tangerine to be washed, D the dash past him, standing beside him or E the duet; without `,washie` the first meeting | <http://localhost:8000/?play&at=washie11&tangerines=infinite&did=bb1,washie> |
| `towels10`: deck 10's aft end, 238.75 m, by the last cabin's door: the linen cart 2.3 m aft (row S, 2026-12-13): E at it: a towel animal, a heart and a tangerine (a secret), one until her next respawn | <http://localhost:8000/?play&at=towels10&did=bb1> |
| `goggles10`: deck 10 aft, 225.0 m, past the door that flies open at 223.6 m: the two brothers in swim goggles (row 66, 2026-12-12) taking turns between their doors at 227.6 and 231.6 m (a step aft shows both). Run into, the kids' tag (27); a hop clears them; D through one: he stops dead, arms up; F a tangerine onto his way: he scoops it up on the run and takes it in | <http://localhost:8000/?play&at=goggles10&did=bb1&tangerines=infinite> |
| `scooter9`: deck 9's forward stairs' lobby, 3 m forward of the holiday granny on her scooter in the atrium's gallery (row 73, 2026-12-12), 83 to 89.5 m: run into she bounces her; a hop over her; D: her dash through her, she brakes and holds her hat; F: a tangerine she eats | <http://localhost:8000/?play&at=scooter9&cards=all&tangerines=infinite> |
| `golfer9`: deck 9's midship stairs' lobby, just aft of the stairs (107.0 m), the golfer 3.6 m forward putting into his paper cup (item 6, 2026-12-12), 103.4 to 105.8 m: run into he bounces her; a hop over him or his rolling ball; onto the ball as it rolls she slips; D: her dash through him, he juggles his putter; F: a tangerine at his feet he putts, it rolls short and lies for her | <http://localhost:8000/?play&at=golfer9&cards=all&tangerines=infinite> |
| `officer9`: deck 9's officers' corridor at 53.2 m (out of the cadets' planes' lane), just forward of the officer on her round (54 to 70 m, item 7, 2026-12-12): she measures at two doors each way, her tape hooked on a door's frame and let out 3 m as she backs away bent over it; its end flies back to her case: a hop clears it, caught by it the spin (head-on) or the shove (at her back); run into her, she bounces her; D: with the tape out she lets go, walking she turns to look; F: a tangerine lying on her way she measures and leaves | <http://localhost:8000/?play&at=officer9&cards=all&tangerines=infinite> |
| `honeymoon9`: deck 9 midships, 132.5 m, the honeymooners at their door 2.5 m aft (their picture made again, 2026-12-13): walk up to them, E: she photographs them, he gives her their book, and carries his bride in | <http://localhost:8000/?play&at=honeymoon9> |
| `cadets9`: deck 9's officers' corridor at 48.0 m, between the two cadets' doors (about 44 and 52 m, item 8, 2026-12-12): they throw a paper plane to each other in turns; at her head it tangles in her hair, lower she sits down; crawl under a high one or hop a low one; D: a plane met head on goes back to its thrower, one met from behind flies on | <http://localhost:8000/?play&at=cadets9&cards=all&tangerines=infinite> |
| `waltz9`: deck 9's officers' corridor at 29.8 m, by the captain's door, forward of the waltzing couple (31 to 40 m, item 8, 2026-12-12), walk aft at them: they glide and turn; too tall to hop, passed in their kneeling dip at each end; run or jump into them, she goes round them with their turn and sits dizzy (45); D: they miss a step; F: a tangerine reaching them waist high and up (over their heads too) they share, under the waist it bounces off them, one on the floor stays | <http://localhost:8000/?play&at=waltz9&cards=all&tangerines=infinite> |
| `rounds8`: deck 8 midships, 3.4 m forward of the steward on his rounds (made again 2026-12-11): he wheels his housekeeping cart door to door, 167.6, 171.6 and 175.6 m, and hands a towel stack in at each (his cart is hopped; run into it, a trip, 10c to 10e; run into him, the towels drop, 10f; her cry stops him a while; with a load he stands aside, he and his cart passable, and at her "Excuse me!"; her dash spins him round; a tangerine thrown to him goes in with the next stack) | <http://localhost:8000/?play&at=rounds8&cards=all&tangerines=infinite> |
| `party8`: deck 8 forward, 2.5 m forward of the party's balloons drifted across the corridor (the conga line dances 3 m forward, 56.8 to 64.5 m: walk forward into its tail; 70 to 73 m; walk aft: she wades at half speed, they roll aside; a jump onto them pops one; gone after the catch) | <http://localhost:8000/?play&at=party8> |
| `choir8`: deck 8 forward, 2.5 m forward of the choir door (the plain cabin door at 35.3 m, the first aft of the sunset picture: notes out of it; E there and she listens, the choir sings until any key) | <http://localhost:8000/?play&at=choir8> |
| `arcade7`: deck 7, the Arcade by its checkpoint's door: the girl boxing in a VR headset just aft (41, 41b), the claw machine forward (E plays it: its toy car the prize) | <http://localhost:8000/?play&at=arcade7> |
| `gallery7`: deck 7, the Art Gallery's doorway: two handlers carry a large painting to and fro aft of it (134 to 146 m; run into it while they carry it: 28; a well-timed hop clears it; D sets it down; at each end they lean it on the wall); the cat's portrait 9 m aft (a second still, or ↑: she scratches her head at it and shrugs) | <http://localhost:8000/?play&at=gallery7> |
| `balcony7`: deck 7, the Stardust balcony near its far end (her diary on the last seat by the railing, 11) | <http://localhost:8000/?play&at=balcony7> |

## Deck 8

| Place | Link |
|---|---|
| `cabin`: inside cabin 8206 | <http://localhost:8000/?play&at=cabin&cards=all> |
| `fwd8`: deck 8's forward end, on the forward terrace by its table, for playing the deck through aft (every lock open, tangerines without end) | <http://localhost:8000/?play&at=fwd8&cards=all&tangerines=infinite> |
| `aft8`: deck 8's aft end, in the aft hallway by the tray with a tangerine, for playing the deck through forward (the swinging door at 238 m is just ahead: from aft it slams her, 13a) | <http://localhost:8000/?play&at=aft8&cards=all&tangerines=infinite> |
| `hall8`: deck 8's midships hallway near its aft lobby door (delivery 1: the vase on its table by that door) | <http://localhost:8000/?play&at=hall8> |
| `hall10`: deck 10's midships hallway near its forward lobby door (delivery 2: the pot of tea on its table there) | <http://localhost:8000/?play&at=hall10> |
| `hall9a`: deck 9's aft hallway near its forward lobby door (delivery 3: the pillows on the laundry cart there) | <http://localhost:8000/?play&at=hall9a> |
| `home`: the corridor, a few doors from cabin 8206 | <http://localhost:8000/?play&at=home&cards=all> |
| `occupied8`: outside, on the balcony aft of the sunbather's (hold ← and press Space at the partition: she sees him from the rail and goes back, 24, no tangerine on her; `cards=all` for the grip socks) | <http://localhost:8000/?play&at=occupied8&cards=all> |
| `gull9fwd`: outside, deck 9's balcony row, two balconies forward of the gull on the rail at 88.1 m (part 11's row 79; walk → at it: it dives, 20; `cards=all` for the grip socks) | <http://localhost:8000/?play&at=gull9fwd&cards=all> |
| `cards9`: outside, deck 9, on the balcony forward of the card players (107.1 to 109.7 m, part 11's row 79; hold → and press Space at the partition: she sees them from the rail and goes back, 24; `cards=all` for the grip socks) | <http://localhost:8000/?play&at=cards9&cards=all> |
| `line10`: outside, deck 10's balcony row, just aft of the washing line at 99.4 m (hold ←: she wades through it; on ← with Space at each partition to the gull at 85.6 m; part 11's row 79; `cards=all` for the grip socks) | <http://localhost:8000/?play&at=line10&cards=all> |
| `lockout10`: outside, deck 10 aft, on the balcony of the guest locked out, 1.4 m forward of him (10BD, 2026-12-14): his round; D past him; F: it bounces off him; E at his door: locked, also with every lock open. His cabin: `towels10` with `&did=bb1&cards=hk`, the door at 235.6 m | <http://localhost:8000/?play&at=lockout10&cards=all&tangerines=infinite> |
| `balc10`: outside, deck 10's balcony row midships, on the balcony before the couple at breakfast (178.8 m, to the right; their lady made again, 10BK, 2026-12-14); six balconies to the left, Space at each partition, a tangerine on its table | <http://localhost:8000/?play&at=balc10&cards=all> |
| `gull10`: outside, deck 10's balcony row, two balconies aft of the gull on the rail at 85.6 m (← with Space at each partition; stop by it: it dives, 20) | <http://localhost:8000/?play&at=gull10&cards=all> |
| `easel8`: outside, on deck 8's first balcony, the forward end of its row: the painting on its easel just forward of her (E opens it, the sturgeon; `cards=all` for the grip socks, to climb at the aft partition) | <http://localhost:8000/?play&at=easel8&cards=all> |
| `catwalk`: inside the lighting booth (its door at the Stardust balcony's aft end, 241.65 m, since 2026-12-05), just inside its door (on the catwalk itself till 2026-12-14): aft, the bar of lamps across the catwalk; E at the console raises it; past it the words scratched into the handrail's end (E there). `&did=lampbar`: raised already | <http://localhost:8000/?play&at=catwalk> |
| `mask10`: outside, deck 10's first balcony, aft of its long lounger (his sleep mask on it after the table scene, 14) | <http://localhost:8000/?play&at=mask10&did=table> |

## Deck 9

| Place | Link |
|---|---|
| `captain`: the captain's door | <http://localhost:8000/?play&at=captain&cards=all> |
| `linen`: inside the linen room | <http://localhost:8000/?play&at=linen&cards=all> |
| `laundry`: inside the laundry, deck 4 (by its washers, the chute's cart ahead) | <http://localhost:8000/?play&at=laundry> |
| `linen`, Bumbot gone and the cart at the shaft's mouth: jump on the cart, ↓, ← (`&stay`: back in the shaft after a spider) | <http://localhost:8000/?play&at=linen&did=bb4,cart_linen&stay> |
| `housekeeping`: the corridor where the red trunk comes up | <http://localhost:8000/?play&at=housekeeping&cards=all> |
| `deck9-aft`: deck 9's corridor, a few steps short of the darting vacuum | <http://localhost:8000/?play&at=deck9-aft&cards=all> |
| `deck9-end`: deck 9 aft at 240 m, the last cabins (walk aft: cabin 9245, its tray on a stand with a tangerine, §7f P4) | <http://localhost:8000/?play&at=deck9-end&cards=all> |
| `steward`: deck 9's corridor, 3.8 m forward of the steward and his trolley heaped with pillows (2026-12-13), with what she has by then: back to the door at 175.6 m, ↓ through the children's fort, out at the far door, E at the trolley and push forward | <http://localhost:8000/?play&at=steward&did=bb1,lunch,bb2,bb3,pills,stage_clear,hint_throw> |
| `door9`: deck 9, aft of its swinging door (walk forward at it: 13a) | <http://localhost:8000/?play&at=door9> |
| `gull9`: deck 9's balconies, by a perched gull (stand by it: 20) | <http://localhost:8000/?play&at=gull9> |
| `sprinkler9`: deck 9's corridor, 4 m forward of its sprinkler (run aft into its rain: 16; tangerines make no difference) | <http://localhost:8000/?play&at=sprinkler9> |
| `dnd9`: deck 9's corridor, 2 m forward of its "Do Not Disturb" door (walk aft to it and press E: 23, no tangerine on her) | <http://localhost:8000/?play&at=dnd9> |
| `towels9`: deck 9's corridor, 3 m aft of the towel stack (run forward past it: 18) | <http://localhost:8000/?play&at=towels9> |
| `balcony`: outside, on the balcony of the balcony cabin | <http://localhost:8000/?play&at=balcony&cards=all> |
| `stern`: the aft terrace | <http://localhost:8000/?play&at=stern&cards=all> |

## Deck 10

| Place | Link |
|---|---|
| `bridge`: the bridge (near-catch 6: walk forward; with `cards=all` its hatch stands open from the start, so for the scene as she meets it: <http://localhost:8000/?play&at=bridge&did=horn>) | <http://localhost:8000/?play&at=bridge&cards=all> |
| `officers10`: deck 10's officers' corridor, its aft end by the stairs (walk forward: the officer who tosses his cap, 54 to 70 m, every second throw dropped, 10AT; `&stay` to come back on the spot; the trolley, the night watch's tray and his "Do Not Disturb" door at 45.6 m, §7f) | <http://localhost:8000/?play&at=officers10&cards=all> |
| `dome10`: deck 10's atrium gallery, between the two glass lifts (92.2 m); ahead, forward (left), the man photographing the dome, 84.5 to 89.5 m, shuffling backwards with his camera up (2026-12-13): run into he bounces her; a hop over him; stood behind him he stops short and takes his picture; D: her dash through him, he nearly topples; F from up to 1.6 m in front of him or 2.3 m behind: he catches the tangerine and eats it (`&stay`: back where she was hit) | <http://localhost:8000/?play&stay&at=dome10&cards=all&tangerines=infinite> |
| `hide10`: deck 10's atrium gallery, just aft of the two glass lifts (94.6 m); ahead, aft (right), the girl at hide-and-seek behind the column at 97.1 m (2026-12-13): run past her, she tiptoes after you; stop, turn round (a finger to her lips, the shush), go on to the last column (101.4 m), or back; D: a start, and she scurries to the nearer column; F toward her column: she looks after the tangerine | <http://localhost:8000/?play&stay&at=hide10&cards=all&tangerines=infinite> |
| `trays10`: deck 10, forward of the room-service tray (run aft onto it: 3) | <http://localhost:8000/?play&at=trays10> |

## Deck 11

| Place | Link |
|---|---|
| **Decks 11 and 12 played through as in the game** (2026-12-19): her first step on deck 11, at the forward stairs, with the Deck, Entertainment and Housekeeping cards, the dash, the crawl, the swimmers' badge and twelve tangerines | <http://localhost:8000/?start=deck11> |
| `sunset`: the balcony forward of the spa, where the last glide starts | <http://localhost:8000/?play&at=sunset&cards=all> |
| `spa`: the spa's reception | <http://localhost:8000/?play&at=spa&cards=all> |
| `gym`: the fitness centre | <http://localhost:8000/?play&at=gym&cards=all> |
| `towelwar11`: deck 11, by the chess set, the two ladies at their towel 4 m aft (run into either: the bounce, 46; jump over the near one onto the towel; D through them; ↑ + F a tangerine onto the towel and on into the pool) | <http://localhost:8000/?play&at=towelwar11&cards=all&tangerines=infinite> |
| `pool`: the first pool's forward rim, aft of the towel war | <http://localhost:8000/?play&at=pool&cards=all> |
| `pool` without the Gdańsk winter swimmers' badge (no swimming: walk aft to the first pool's rim, half a metre, her toe to the water and "Brrrr!"; jump in, a splash and straight back out; `&did=morsow` and she swims) | <http://localhost:8000/?play&at=pool> |
| `buffet`: the Garden Café | <http://localhost:8000/?play&at=buffet&cards=all> |
| `diner`: the Great Outdoors | <http://localhost:8000/?play&at=diner&cards=all> |
| `wet`: deck 11, aft of the wet patch and its deck chair (walk forward past the chair onto the tiles: she slides away from it) | <http://localhost:8000/?play&at=wet> |
| `wet7a`: deck 11, 2.5 m forward of the wet patch (walk aft onto it: she slides into the chair, 7a) | <http://localhost:8000/?play&at=wet7a> |
| `icecream`: deck 11's Great Outdoors, by the soft serve machine, the café's lamp counted as passed: empty until the mix from the cold room (170.5 m, 45 m forward) is poured in, or `did=refilled`; then E and hold, let go in the green: a cone, for him (219.7 m) or the kid (136 to 160 m, `did=bb5`); E with nothing near tosses it down | <http://localhost:8000/?play&at=icecream&did=bb5&cards=all> |
| `aerobics11`: the spa's aerobics studio, 73.2 m, aft of its lamp (72.2 m, lit as she runs past it): run left to the man with the elastic band (67.2 to 69.8 m, 48: low a hop, high the crawl; 2026-12-17) | <http://localhost:8000/?play&at=aerobics11&cards=all> |
| `aerobics11`, the whole deck: left past the lamp and through the spa to its forward end, then back and aft to the Great Outdoors (from `spa` a hit before the first lamp sends her to deck 3; `&regions=1,2,3,4,5,6,7,8`: the Sports Bar open) | <http://localhost:8000/?play&at=aerobics11&cards=all&did=bb1> |
| `barbell11`: the gym, 98.9 m, its lamp (82.6 m) counted as passed: the man with the barbell 1.5 m aft (49: under it while it is up, two hops while it rests; D, he snatches it up; F, he eats; 2026-12-17) | <http://localhost:8000/?play&at=barbell11&did=bb1&tangerines=infinite> |
| `steam11`: deck 11's spa, inside the sauna forward of its stove (walk aft past the stove as its steam rises from the coals, or stand in it: 17) | <http://localhost:8000/?play&at=steam11> |
| `jet11`: deck 11, at the pool attendant's hut on the aft pool's rim (walk aft at the kid: his jet in her face, 11a; past him, in her back, 11b; he is there once near-catch 5 is done, `did=bb5`). With a cone in her hands `&did=bb5,refilled&carry=cone`: E at him, he eats it and goes to sleep in the low chair; asleep there after the ending, `&did=bb5,catch,home` | <http://localhost:8000/?play&at=jet11&did=bb5> |

## Deck 12

| Place | Link |
|---|---|
| `wedding12`: deck 12, Champs, 92.5 m, Cagney's lamp counted as passed: the whole cake sequence (aft to Cagney's, 167.75 m, E at the cake, on its table from the start; balanced back through the court and the sun deck, a step the way it leans; E at the planner; the party's walk; on left to the Chapel, 68.6 m, E: the kiss, the bouquet) | <http://localhost:8000/?play&at=wedding12&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8> |
| `spinnaker`: the Spinnaker Lounge, half a metre forward of its piano (walk right till it pulses, E: the next of her four songs) | <http://localhost:8000/?play&at=spinnaker&cards=all> |
| `chapel`: inside the Chapel (the ceremony as she comes in: the kiss, the bouquet) | <http://localhost:8000/?play&at=chapel&did=bb1,bb5,engineer,horn,lady,wedding&regions=1,2,3,4,5,6,7,8> |
| `cabin`, the end with the bouquet caught: the homecoming, the vase on the desk | <http://localhost:8000/?play&at=cabin&did=catch,bouquet> |
| `champs`: Champs Bar | <http://localhost:8000/?play&at=champs&cards=all> |
| `deck12`: the sun deck, over the pools | <http://localhost:8000/?play&at=deck12&cards=all> |
| `sundeck`: the sun deck, between the sunbather and the sports court, 9.7 m aft of the old lady on her lounger (no `&cards=all`: every flag set, she is gone); with her mojito in hand `&carry=cocktail`: walk left, E | <http://localhost:8000/?play&at=sundeck&carry=cocktail> |
| `taichi12`: the sun deck, 3.8 m aft of the tai chi class, after the horn: walk left; D and F to try the dash and a tangerine | <http://localhost:8000/?play&at=taichi12&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8&tangerines=infinite> |
| `fan12`: Champs, 3.2 m aft of the fan with the foam finger: walk left; D and F to try the dash and a tangerine while she cheers a goal | <http://localhost:8000/?play&at=fan12&did=bb1,bb5&regions=1,2,3,4,5,6,7,8&tangerines=infinite> |
| `court`: the sports court | <http://localhost:8000/?play&at=court&cards=all> |
| `technical`: the technical ladder's foot, at Cagney's | <http://localhost:8000/?play&at=technical&cards=all> |
| `shuffle12`: the shuffleboard, just aft of it (go left onto the lane) | <http://localhost:8000/?play&at=shuffle12&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8> |
| `cagneys`: Cagney's, by the wedding cake | <http://localhost:8000/?play&at=cagneys&cards=all> |
| `sushi`: the Sushi Bar | <http://localhost:8000/?play&at=sushi&cards=all> |
| `teppanyaki`: Teppanyaki | <http://localhost:8000/?play&at=teppanyaki&cards=all> |
| `bistro`: Le Bistro | <http://localhost:8000/?play&at=bistro&cards=all> |
| `terrace`: the aft terrace | <http://localhost:8000/?play&at=terrace&cards=all> |

## Above deck 12

| Place | Link |
|---|---|
| `funnel`: the funnel's top | <http://localhost:8000/?play&at=funnel&cards=all> |
| `stairway`: the foot of the funnel's stairway | <http://localhost:8000/?play&at=stairway&cards=all> |
