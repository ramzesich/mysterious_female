# Plan: the rest of the game

Written 2026-11-18 by the design session on the user's word: "Read all of the docs of the
project, and make a general implementation plan, combined from everything what's left to do."

**What this is:** everything the project's documents still call open, checked against the code
at `main` `0c99e7d` (2026-11-18), in one list and in the order to build it. It adds no design:
each item points to where its design is written, and that text holds. Where this plan and an
older document disagree on what is built, this plan was checked against the code and is the
newer.

**Read from:** `GAME_DESIGN.md`, `CLAUDE.md`, `README.md`, and in `docs/`: `build-plan.md`,
`population.md`, `plan-three-uses.md`, `plan-visual-fixes.md`, `plan-fast-tests.md`,
`audit-2026-11-15.md`, `progress-decisions.md`, `start-links.md`, `intro.md`. Four readers went
through them whole and checked each open item by search in `src/`, `tools/` and `maps/`; the
findings that decide something were checked again by hand (the list in §11).

## Start here (for the session that builds it)

1. `CLAUDE.md`, "Working with the user" and "Art": every picture approved before it is placed,
   each change shown and then a stop for the user's review, the whole suite never started
   unasked, after each approved step commit and record and say "safe to compact".
2. Build the parts of §2 in their order. Each part names where its design is; read that before
   its first change.
3. What a step records, as always: its entry in `docs/progress-decisions.md`, `GAME_DESIGN.md`,
   `docs/population.md`, `docs/start-links.md` for a new start place, `CLAUDE.md`'s table and
   lessons; and here, the item marked built.
4. **Built outside this plan by the Refinement session (2026-11-20, the user's): every popup's look**
   (`src/popup.js`, `CLAUDE.md`'s table and its rule): speech bubbles, thought clouds, her cry's burst, the
   hints' plate, each tail from the speaker's head. A new word or wish over a head goes through it
   (`world.say`, a person's `bubble`), and a sheet of hers or the people's rebuilt is followed by
   `python tools/build_heads.py`. Not touched: the full-screen panels (the close-ups, the Library's,
   the covers' moment of §2.3) and the HUD (§2.4).

## 1. Where the game stands

- **Built:** the whole of `docs/build-plan.md` (steps 0 to 12: the ship, ten regions, the
  finale, the hull, the sound, the intro, two languages, the controller);
  `docs/plan-three-uses.md` steps 1 to 4 with their revisions and step 4a's gags 3, 7b, 13a, 16
  to 20; `docs/plan-visual-fixes.md` (F1 to F5); `docs/plan-fast-tests.md` (all of it).
- **Left, in four kinds:**
  1. what can be built now (§3 to §8);
  2. what waits for something of the user's (§9): a photo, a text, a decision;
  3. what is done once, at the end (§10): the other documents brought up to date, saving
     switched on, the release;
  4. what was looked at and is closed (§12), listed so that nobody opens it again by mistake.

## 2. The order

| Part | What | From | Size | Art, by the plans' own estimates |
|---|---|---|---|---|
| 1 (§3) | The mishaps' gags to their end, their playtest, two leftovers; **and (1.2a, added 2026-11-19) a hit is its gag whatever she carries, only a gull takes a tangerine** | `docs/plan-three-uses.md` step 4a, §1.3 and §1.6 | Large | About 80 generations |
| 2 (§4) | The rest of the twenty things to find; fourteen books with their covers; cabin 8206's desk | Step 5 and its revisions | Large | About 45, and the nook's photo |
| 3 (§5) | The look-outs; the deliveries | Step 6 | Large | About 15 |
| 4 (§6) | Each deck its own look | Step 7 | Medium | About 20 |
| 5 (§7) | Small faults and leftovers | The log, the audit | Small each | None |
| 6 (§7a) | Bumbot made again: his look, then every clip of his, richer and tuned (added 2026-11-19). **Built 2026-11-24** by the design session (114 generations): what is left of it is at the head of §7a | The user's word; `GAME_DESIGN.md` §4 | Large | About 90 (the design session's guess) |
| 7 (§7b) | The intro's scene tuned: a more real sun and reflections, clouds more varied and with volume (added 2026-11-19). **Built 2026-11-20 by the Refinement session** (branch `refinement`, `4eb23d8`, `504be54`), the sunset's sky with it: not to be built again | The user's word; `docs/intro.md` | Medium | About 30 (the design session's guess); 160 spent |
| 8 (§7c) | What she can use: does it stand out? A comparison across the game, then the user's rule (added 2026-11-19). **Built 2026-11-23 by the Refinement session** (branch `refinement`, `e621d5b`, `cefcf4c`): the pulse where E would act, and doors washed like their neighbours: not to be built again | The user's word | Small to medium | None |
| 9 (§7d) | **Built 2026-11-25** (90 generations; the robot made again with it). The tangerines' seats: twelve placements that make no sense mended, three props for them; the total stays 56 (added 2026-11-19) | The user's word; the design session's audit | Medium | About 20 to 25 (the design session's guess) |
| 10 (§7e) | **Built 2026-11-26** (20 generations; the four door tries all used, the user's). The checkpoints: 19 places from 26 (23 from 32 as the game counts them), six doors that stand wrong mended, two door props, never back behind a shut door (added 2026-11-19) | The user's word; the design session's audit | Medium | About 20 (the design session's guess) |
| 11 (§7f) | The empty stretches: sixteen obstacles on the walks where nothing can catch her, twelve of them things already built, placed anew; six ends given a purpose, so that every long run has both; the rule "nothing is used twice" dropped (added 2026-11-21, two rounds). **Both rounds built 2026-11-28. A third round planned 2026-11-28: decks 5 and 4 filled and approved by 2026-11-30; the fill for the whole ship approved 2026-11-30 (§7f's last subsection: some forty things more, seven lamps, about 820 generations; and, the measure's new walks looked at the same day, eight things more, five placements on the balcony rows, a hammock and a tangerine moved, about 220 generations; and on 2026-12-02, deck 6 forward of the trunk and the other floors the walks had missed, fourteen things more, a checkpoint, two mends and a placeholder, about 250 to 300 generations), not built** (the user's play from the start to near-catch 3: "everything feel very much empty"): the main way of regions 1 to 3 filled by turns dense and quiet, twenty things (deck 11's buffet with its stalls among them), a checkpoint and two checks, about 225 generations more | The user's word; the design session's audits | Large | About 80 (the design session's guess) |
| 12 (§7g) | **BUILT 2026-12-14, approved in play** (with §7f's 34). "Washie, washie, happy, happy!": the crewman with the sanitizer at the Garden Café's door by the aft lifts (deck 11), the user's and his wife's own joke: a first meeting that cannot be missed, their duet, foamy paw prints past him, a tangerine washed and tossed back, the song stuck in her head (added 2026-11-21) | The user's word | Medium | About 25 to 30 (the design session's guess) |
| 13 (§7h) | **Built 2026-11-25, in the balconies' remake (`docs/balconies-remake-log.md`).** The balconies' doors: the five ajar balcony doors (decks 8 to 10, region 7) do not look like doors at all; made to read as doors (added 2026-11-23) | The user's word | Small to medium | A few (a picture of a balcony door) |
| 14 (§7i) | What is still drawn in code, generated: first the last three rooms (the lifeboat's inside generated without its portholes, they pasted back; **built 2026-11-25**), then the small placeholder props, the bubbles' pictograms, the venues' furniture and fittings, the decks' walls and carpets, and last the architecture (added 2026-11-25) | The user's word; the building session's survey of the code | Large | About 3,100 with fixes (the building session's estimate from its history), the architecture's 450 of it last and the least certain |
| 15 (§7j) | **Built 2026-12-07 by the Refinement session** (about 190 generations): not to be built again. The Medical Center on deck 3, a room she can enter: three plain moments by E (a desk bell, an eye chart, a scale), and a strip of tablets on its counter, a pocket thing, there from the start: a second answer to the stage manager's wish beside his shelf's bottle; his bubble shows loose pills, not a bottle (added 2026-12-07) | The user's word; the Design session's options | Medium | About 50 to 80, a guess |
| 16 (§7k) | The visual overhaul, the third round: the funnel; Le Bistro and Los Lobos; the sun deck; the Internet Café; the Art Gallery; Tradewinds; and, optional, the bow and the cabin corridors (added 2026-12-17). **Not begun: it starts once deck 12 is closed** | The user's order, from the Refinement session's look over the whole ship | Large | Not estimated; the promenade's round took 90 |
| 17 (§7l) | **Done 2026-12-18: the stairs' blockers, all eight, one by one** (the security officer, the cleaner, the rehearsal, the photo session left as it was, the florist's vases, the auction's boxes, the scenery's paintings, the wedding's flowers and bows), and her layer on the stairs (added 2026-12-17) | The user's, with the Refinement session | Medium | None: every one from art the game had |
| (§8) | Optional things | The log, the spec | Small each | A few each |

The order is the three-uses plan's own, and the one the building session had named ("21 ...
Then 22 ... and 23 ..., then step 5"). Part 3's deliveries pay books 12 and 13, so they need
part 2's fourteen-book shelf and covers first. Part 5's items can be taken whenever the work is
in their files anyway.

## 3. Part 1: the mishaps' gags to their end

Design: `docs/plan-three-uses.md` §1.6 (the mishaps' table) and step 4a;
`docs/progress-decisions.md` from "Step 4a: the first batch of gags" on.

### 1.1 The gulls and the doors: gags 21 to 24 (medium; about 25 generations)

| # | What hits her | The gag with no tangerine on her | Its code |
|---|---|---|---|
| 21 | A funnel gull on the stairway | "She bumps down the flight on her bottom, step by step, to its foot" | `FunnelWind`, `src/world/topdeck.js` |
| 22 | A gull across her glide | "The parasol turns inside out, and she falls (the fall as built)" | `Crossers`, `src/world/finale.js` (`scareAir`) |
| 23 | A "Do Not Disturb" door (seven) | "Oh, sorry!": both hands over her eyes, blushing, she tiptoes off fast, out of the screen | `DndDoor`, `src/world/movers.js` |
| 24 | The occupied balcony | As 23 | `Occupied`, `src/world/outside.js` |

- 21, 22 and 23 were the building session's proposals for its next batch ("21: she bumps down
  the funnel stairs on her bottom when a funnel gull swoops her. Then 22 (the parasol turns
  inside out) and 23 (the "Do Not Disturb" doors' "Oh, sorry!")"): each is shown to the user as
  a proposal first. 22 needs her with the parasol (a state of her character).
- With a tangerine on her these four are built already (the duck and the gull that takes it; the
  apology and the hand-over).
- **Under way (2026-11-18):** proposed and answered (21 facing down the flight, feet first, at a constant
  pace; 22 a new clip of her looking up at the inside-out parasol; 23 and 24 as written, to the next wall or
  partition; one at a time). **Gag 21 built (2026-11-18)**: `stairsGag` in the ship scene, "Ow-ow-ow!", a dizzy end with
  butterflies (the user's additions); `?at=stairway`. **Gag 22 built (2026-11-18)**: `parasolGag`, "Whoa-whoa-whoa!",
  the crossing gull's dart at her first (the user's addition), the bow's plating kept closed and its railings behind it
  (`docs/progress-decisions.md`). Then the parasol's control (the user, 2026-11-19): it opens only on a press
  of jump made in the air and held, not on the jump from the floor held on. **Gag 23 built (2026-11-19)**: `sorryGag`,
  "Oh, sorry!", her hands over her eyes, blushing, a quick tiptoe off to the next wall or door; and on the user's word
  the doors' sign redrawn (a hanger with a half-round top and a crossed red circle, on the lever's mount, swung with
  the door; the same on cabin 8206's door and the occupied balconies' partitions); `?at=dnd9`. **Gag 24 built (2026-11-19)**:
  the same gag on an occupied balcony, she tiptoes away from its guests to the partition ahead (`partitionShort` in the
  ship scene, which the gull's 20 uses too); `?at=occupied8`. **1.1 is done.** Then 1.2's 7a, then 1.1b (2026-11-19, built:
  the gulls' flight; the kid's cone, his eating clip, the queue on the way); **next: 1.2 from 9a.** On the way, the funnel's
  stairway gone over (`docs/progress-decisions.md`): moved 12 px out, boarded by walking into it, a hold on
  the rail in a gust, gulls that dive straight from their flight, a tangerine carried in the beak.

### 1.1b The pool's gulls and the opening in deck 12 over the pool (small; no art; added 2026-11-19; built)

The user, 2026-11-19, of the two gulls circling over deck 11's pool: "Why are the gulls flying here?" They have a
purpose (`gull_pool`, `FoodGulls` in `src/world/hazards.js`: one dives at food she carries there, a cone held up is
bait, a thrown tangerine is taken; once fed the kid squirts them away for her), and `docs/population.md` puts them
"circling over the gap where deck 12 is open above the pool"; but that gap was never drawn, so they fly under deck 12's
closed side. Removing them was asked and taken back (it would take the kid's reward with it). **To build, as the next
step:** the opening in deck 12 over the pool, as the design and the real ship have it.

**Found when it was started (2026-11-19): the opening is built** (`POOL_OPENING`, 115 to 145 m in
`tools/build_ship_map.py`: deck 12's floor open over the pools, crossed by a walk; she can drop through it into a pool).
From deck 11 the near side of deck 12 shows as a white band (its walk over the gap and its slab), and the gulls circled
just under it. **Built instead:** the pool's gulls wheel in the open sky over deck 12, above its railing, behind the
ship's side (from deck 11 out of view); a dive at her food comes down past the band, in front of her once under it,
and longer (0.42 s); and, the user's word, **no shadow** for them (the perched gull on the Great Outdoors' rail keeps
its own). The items below were the first plan, not needed:

- Where: over `gull_pool`'s stretch and the pool under it (deck 11, about 140.9 to 145.6 m in the code's metres; check
  the pools' own extent in `tools/ship_layout.py` and `docs/population.md`).
- What: deck 12's floor gone over it, the sky and the far background seen through, railings at deck 12's edges round
  it, deck 11's ceiling band gone there; the ship's side (shell tiles, livery, the cut-away) following it; the gulls
  circling in it, under the sky.
- First: list what stands on deck 12 there (the court's two hoops are at 146.9 and 154.4 m, the sun deck, the kids'
  pool) and what reaches over it; propose the opening's size and look to the user (a mock-up over a real screenshot)
  before building it.
- Tests: `region6` (the gulls, the kid), `region8` (deck 12 above), `throw`; `tools/check_overlaps.py`; the whole ship's
  render (`tools/render_ship.py`) for the side.

### 1.2 The third batch: nine gags and two clips of others (large; about 55 generations)

| # | What hits her | The gag with no tangerine on her | Its code | Before any art |
|---|---|---|---|---|
| 7a | The deck chair, head on | "Face first onto it; it folds flat and she sledges on it across the tiles" | `WetPatch`, `hazards.js` | **Built 2026-11-19** (it could still happen: from forward, every time; then the chair made to stand still, the patch redrawn). Was: **Walk at it with real keys: can it still happen?** Since 7b the chair hardly rocks as she slides in past it. If it cannot, say so to the user and drop it |
| 9a | The jogger, head on, both running | "Twirled like a top, spirals over her head, she sits" | `haz_jogger`, `world.touched()` | **Built 2026-11-19** (`jogGag`; her own dazed sit, the butterflies, for the spirals) |
| 9b | He runs into her, she standing | "Bowled back onto her bottom; he jogs on the spot, sorry" | The same | **His sorry on the spot** is a clip of his (where the two meet they are generated together). **Built 2026-11-19** (f246cf0; his sorry, on the user's word: he scratches the back of his head, the hand hidden). **Approved 2026-11-19, the proposal as recommended:** his own clip, made with her sitting before him and then taken out, played wherever he stops (9b and 9c); in 9a he runs on without a look; the order 9b, 9c, 9a, 9d; her clips from the frames the game shows (9a one per quarter of her stride); the meetings: `assets/source/her-mishaps/batch-4a/starts/jog9/` |
| 9c | He runs into her back | "Shoved into three flailing steps and a belly-flop" | The same | **Built 2026-11-19** (he scratches his head behind her) |
| 9d | She runs into his back | "She bounces off and sits (8d's clip); he never notices" | The same | **Built 2026-11-19** (no art) |
| 11a | The kid's jet in her face | "Sat back, spluttering, wringing her hair; he points and laughs" (**done 2026-11-19: the wet gag, 16's, plays for 11a and 11b; asked, the user: "Covers"; neither his laugh nor 11b's own is made**) | `src/world/lido.js` | **The kid's laugh** is a clip of his (his pistol is drawn into both hands in every pose) |
| 11b | The jet in her back | "As 10b: she arches, dances, squelches off" | The same | **A question for the user:** 10b's squirm was dropped ("looked weird, and the case is rare"), so 11b points at a clip that is gone. Propose: her arch as built and the run-off, no new clip |
| 12a | The stage's light, from the front | "Her head back, two spins on the spot, stars circling, she sits" | `SwingLight`, `movers.js` | **Built 2026-11-19** (the user: reuse 9a's spin, a new one from her standing frame; butterflies, not stars) |
| 12b | The same, from behind | "Three stumbling steps, down on her hands and knees, stars" | The same | **Built 2026-11-19** (9c's stumble and belly-flop, dazed). The light and the stage manager swapped places, the trap door drawn (the user) |
| 14a | A basketball in her face | "She tips over backward, stiff as a skittle" | `Balls`, `topdeck.js` | **Built 2026-11-19** (from her stand or a quarter of her run, onto her back, lying so with the butterflies; her lying redrawn, the user: her stand turned flat "appears to be at an angle"). With it, on the user's word: **the court's two players** (a man and a woman, lightly washed) shoot the balls through their rings, the ball comes back to their feet and they pick it up (`tools/build_court.py`); it hits her from the throw to its second landing |
| 14b | A basketball on the back of her head | "She topples forward, stiff as a plank" | The same | **Built 2026-11-19** (face down, redrawn lying flat: the user chose it) |
| 15 | The drill's boat, from above | ~~"Pressed down to half her height, a waddle, she springs back up and sits"~~ **14a's: stiff onto her back, the boat down over her** (the user, 2026-11-19: "no squash and no crouch") | `DrillBoat`, `outside.js` | **Built 2026-11-19**, no art; the drill answers her coming, the falls made fast to the posts, the winch 0.3 m forward |

- Shown to the user in batches, enlarged and numbered, each checked frame by frame first; one
  that will not read after two tries is shown with what could take its place.
- Without a gag by design, not to be made: 1 (the chips), 2 (the dog's lead), 10e (her own
  trip). 13b is not made (no swing door hits her from that side); `src/world/mishaps.js` still
  names it for a door hit from behind: check whether that can still be reached, and take the
  line out of `MISHAP_SCENES` only if it cannot.
- ~~**Proposed, the user's word first:** her "bats the towels off" (18 with a tangerine on her;
  the reel stands in).~~ **Dropped (2026-11-19, 1.2a):** with a tangerine on her the towels bury
  her all the same. 16's two small flaws were noted and left (her blouse greys one frame in
  two run-stops; her hair streams back at the sneeze's peak).
- **The order from here (2026-11-19):** 14a and 14b, then **1.2a** (below), then 15, made under
  1.2a's rule from the start (the boat's gag whatever she carries). **All built (2026-11-19); 1.2 is done.**

### 1.2a A hit is its gag, tangerines or not; only a gull takes one (medium; no art; added 2026-11-19)

**Built 2026-11-19.** As below, with the user's three answers: a rail gull that comes down on her while she
carries something that is not food takes a tangerine and she keeps it ("Let the gull steal a tangerine"); the
flag `?pocket=off` is gone ("it always confused me"); the rule on links is dropped (links as the context needs;
`docs/start-links.md` without `&tangerines=infinite`). The `pocket` playtest is rewritten; the gull checks of
`region7`, `region8` and `finale` empty her pocket first and give it back.

The user, 2026-11-19, after playing: "losing a tangerine on hit almost never fits visually and in
terms of gameplay. I want to play the respawn gags in most of the cases, tangerines or no." The
design session went through every hit in the game and in the plans (the 27 obstacles of
`MISHAPS`, the 45 scenarios of `MISHAP_SCENES`, the tray spills, part 3's deliveries) with one
test: **losing a tangerine fits only where someone takes it.** The user's answers: "Yes, all as
recommended"; and for what is built, "add a step for their update after 14a/14b". The design:
`docs/plan-three-uses.md` §1.3 and §1.6, revised the same day.

**The rule:**

| Hit | With tangerines on her |
|---|---|
| A gull that comes down on her: the balcony rails' (20), the funnel's on the stairway (21), one across her glide (22) | **As built: she ducks, the gull flies off with one, she keeps her place** (under the parasol she glides on). With none, the gull's gag |
| A "Do Not Disturb" door (23), the occupied balcony (24) | **Gag 23 always** ("Oh, sorry!", the tiptoe); no tangerine held out, none lost |
| Every other hit (1 to 19) | **Its gag and her checkpoint, always; none lost.** What 2 (the dog's lead) and 16 (the sprinklers) already do |
| A bump with a tray, a cone or a delivery in her hands | **Always a spill**, as before the pocket; no tangerine saves it, none is lost |

Not changed: a lunge still takes her through a hit; falls, the sea and a load that goes over by
her own feet; everything a tangerine is spent on by her own choice (the cry, the lunge, a
throw and whoever takes it). **Found while writing this:** the gulls that dive at food (the
pool's, the Great Outdoors', the rail gulls with food in her hands) take the food whatever is in
her pocket, in the code as built; `docs/plan-three-uses.md` §2's "her cone saved" was never
built for them. They stay as built: a tangerine thrown to them is what saves a cone.

**To build, after 14a and 14b:**

1. **`MISHAP_SCENES` (`src/config.js`):** the pocket is the exception now, not the rule: it
   holds for 20, 21 and 22 only (say `pocket: true` on those three and nothing on the rest;
   `pocket: false` on 2 and 16 goes). The scenarios built with a stand-in and no gag of their
   own (1, 10e, 13b if it can still be reached, 15 until it is made) give their stand-in.
2. **`pocket()` (the ship scene):** only the gull's take is left (`toss: 'gull'`, `snatch`),
   with its duck and the blink. Gone from it: the tangerine knocked out to roll off behind her
   (`loose.knock`), the push, the hand-over at a door. **Keep `handOver()` and her `apology`
   clip:** part 2's sardines (the Sushi Bar's chef takes a tangerine from her hands) uses them.
3. **`Carry.spill` (`src/world/carry.js`):** no pocket; `reactionTo()` in the ship scene goes
   with it. A gull's hit while she carries something that is not food: the spill, as any bump.
4. **`world.touched()`:** "the pocket took it: whoever walked into her stands aside" goes with
   the pocket (her gag holds them now, as built per gag).
5. **Left in the sheets, no longer played by a hit:** her short reactions (`reel`, `slipback`,
   `stumble`, `rubnose`, `splutter`, `arch`, `yelp`, `shiver`) and their sounds
   (`REACT_SOUND`). Search each before touching it (her own trip, the wet patch's slip and
   others play some of them); nothing is deleted from the art.
6. **Each gag looked at with tangerines on her**, since none has been played that way: the
   count on the HUD unchanged, nothing left lying, her checkpoint after. In the air a hit's gag
   still starts when she lands.
7. **`tools/playtest.py`:** `pocket` rewritten (a hit with tangerines on her: the gag, her
   checkpoint, the count as it was; a gull takes one and she keeps her place; a tray is spilled
   with tangerines on her; a fall as before); every `Browser.open()` adds `&pocket=off` today,
   so the regions' checks already see the gags: look for the few that ask for `pocket=on`. Run
   `pocket`, `vacuum`, `region1` to `region9`, `finale`, `boot` (each a few seconds, stepped).
8. **The documents:** `GAME_DESIGN.md` §3.2 and §5.6 (the design session has put the decision
   there; the "built" lines are this step's); `README.md`'s two flags; `docs/population.md`'s
   hazards; `CLAUDE.md`: `src/config.js`'s and `tangerine.js`'s rows, and the rule on links
   (a gag no longer needs a link without `&tangerines=infinite`; **the gulls' three do**,
   20 to 22: propose the new wording to the user, it is their rule).
9. **For the user in play, after it:** every hit now costs the way back. If a stretch proves
   harsh with it (1.4's checkpoint past deck 9's sprinkler is such a question; the tray errands,
   where a bump is now always a spill), it is answered with a checkpoint or a hazard's timing,
   one at a time, on the user's word.

### 1.3 The `mishaps` playtest, the sounds, the start places (medium; no art)

**Built 2026-11-19** (the user's answers: region 1's untested ones in too; 7b and 13b kept, marked
unreachable; the ten sounds; the five places): `mishaps` in nine cases, sixty hits through each thing's own
code, none on her and two; ten gag sounds on their clips' frames; `chips7`, `jet11`, `light6`, `towels9`,
`drill7`; `pocket`'s three stand-in checks and three leftover pocket-emptying lines gone; the table of hits
in `docs/population.md` §2.9. The old run-off checks listed below were already gone (each rewritten as its
gag landed). `docs/progress-decisions.md`, "1.3".

- `mishaps`: a new scenario, a case for each scenario of §1.6 outside region 1 (the gag it asks
  for, her checkpoint after, the thing back in its place; ~~with a tangerine the reaction and
  where the tangerine goes~~ **with tangerines on her the same gag and the count unchanged, and
  for 20 to 22 the gull's take (1.2a, 2026-11-19)**; the side told right). The gags built so far are checked inside
  `region4`, `region6`, `region7`, `region8`, `region9`: those stay, new ones go here.
- The checks that still expect the old run-off, as each gag lands: `region2` (the jogger),
  `region3` (the stage's light), `region6` (the jet, 7a), `region7` (the boat, the doors, the
  balcony), `region8` (the balls, the funnel's gulls), `finale` (the crossers).
- Sounds: each gag its own few in `src/sfx.js`; `tools/check_sound.py` must end "all within
  bounds" (not recorded as run for 16, 17 and 19: run it once for those too).
- A start place for each new gag (`?at=`), with its line in `docs/start-links.md`.
- The step's documents, not done for the gags built so far either: `docs/population.md`'s
  hazards, each with its scenarios; `GAME_DESIGN.md` §5.6 and §5.8.

### 1.4 Two leftovers of step 4a (small each; each the user's word first)

- ~~**The four end walls with a one-way doorway** (decks 8, 9 and 10 aft, deck 11 forward): not
  looked at yet. Look, and propose to the user whether and how they show their free side
  (`end_walls()` in `tools/build_ship_map.py`, `buildBulkhead`, `assets/source/ship/pushbar/`).~~
  **Looked at and left as built (the user, 2026-11-19):** only one face of each is ever on screen,
  the other always behind the ship's plating (the stern terraces, the balcony forward of the spa);
  on decks 8 to 10 that face is the free one, she passes through as through any end wall; on
  deck 11 it is the spa's, and she gets the padlock there. "This looks exactly the way we already
  decided and built." **Part 1 is done.**
- ~~**A crew-door checkpoint just past deck 9's sprinkler:** proposed, "only if the stretch from
  `cp_9_arrive` to the steward with no tangerine proves harsh". The user judges it in play; if
  yes, one line of data.~~ **Closed (the user, 2026-11-19, §7e):** none. One stood there in
  effect all along (the balcony cabin's lamp at 151.6 m lit as she walked past its locked door);
  it goes with part 10, and the corridor keeps its two ends.

## 4. Part 2: the rest of the twenty, and the books

Design: `docs/plan-three-uses.md` §4.1, §4.2 and step 5 with its revisions; `GAME_DESIGN.md`
§6.1.2 (the fourteen titles and where the books lie); `docs/progress-decisions.md`, "The books'
titles, and where they show".

### 2.1 The other fourteen placements (large; about 12 small pictures)

Four of the twenty are placed (the ball, the wool, the feather, the flag). To place, each a line
of data and a generated picture shown first, each set against what is built at its spot:

| # | Whose | Thing | Where | How |
|---|---|---|---|---|
| 4 | Bumbot's | Collar bell (**his owl toy since 2026-12-02**: `keep_owl`, `OwlGull`, the flag `owl_dropped`; renamed 2026-12-06) | The promenade, a gull on a lamp | A lob: it drops the bell for the fruit. **A new mover** (her cry: it flaps and keeps the bell). **Placed 2026-11-20:** `BellGull` on the round wall light at 140.6 m (ten lights along the promenade, the user's), any throw that reaches it (a lob from the deck, or **her throw in the air**, new, the user's word), the bell's collar drawn in its beak, its close-up the collar |
| 5 | Bumbot's | Liquid snack in a tube | Deck 4, the dry store, on a shelf | E (green card). **Placed 2026-11-19** (the bottom shelf, by its tangerines) |
| 6 | Bumbot's | Massage gun | Deck 11, ~~the gym, the bench by the weights~~ ~~the rowing machine's seat~~ **the spa's masseur gives it, after her massage** (the user, 2026-11-22) | ~~E. Placed 2026-11-19, moved 2026-11-20~~ **Built 2026-11-22:** E at either massage table: the masseur's round of massage (behind the table, a stretch at her feet, in front his back to us, a stretch at her head), then his toss of the gun, the first time only; at his guest's table the guest goes to the sauna's bench meanwhile and comes back (`src/world/spa.js`, `MASSAGE` in the config). Region 9 (the spa opens then), no longer region 6 |
| 7 | Bumbot's | Tin of sardines | The Sushi Bar | The chef's bubble shows a tangerine; he takes one for it (the apology's hand-over). **Placed 2026-11-20:** his cloud once she is near; E with one: her bow, he takes it over his case and hands the tin across; a throw that reaches him (a lob close, a throw in a jump from further) is caught and the tin set on his case for E; the tin try 4 in its own colours, drawn by hand at game size; the nigiri moved behind him |
| 8 | Bumbot's | Remote-controlled car (beige, two big rubbery cyan wheels: the user) | Deck 7, Entourage, past the ball pit | E. **Placed 2026-11-19, moved 2026-11-20** (on the air hockey table, left of its post: the user) |
| 10 | Hers | Bookmark with a cat on top | ~~Deck 6, the maid's cabin, in the book by the bed~~ **Deck 9, the cabin being cleaned, in its book on the stripped bed** (her Casio clock since 2026-12-02, on the chest of drawers left of the door since 2026-12-13) (swapped with 12, the user: that cabin has no window) | E. **Placed 2026-11-19; approved 2026-11-20**, the bed freed (its stewardess moved to a new cabin on deck 10, `makeup10`, her shake at half pace) |
| 11 | Hers | Diary notepad (brown leather, a strap with a brass buckle: the user) | Deck 7, the Stardust balcony's far end, on a seat | E (look-out 1 will be at the same end). **Placed 2026-11-19, approved 2026-11-20** (the last seat, by the railing: 9 px aft, 4 px down, the seat's near arm over its foot) |
| 12 | Hers | Small plant in a pot | ~~Deck 9, the cabin being cleaned, its windowsill~~ **Deck 6, the maid's cabin, its windowsill** (swapped with 10) | E from the maid's bed, not the floor (`from`). **Placed 2026-11-19, approved 2026-11-20** |
| 13 | His | ~~Ice cream spoon~~ **His navy t-shirt** (the user, 2026-11-21) | ~~Deck 11, the Great Outdoors, the last table at the stern rail~~ **Deck 12, the sun deck over the pools, folded on the first lounger (111.25 m)** | E, after the table scene. **Placed 2026-11-21:** its close-up the top half of the shirt with the logo from his photo ("bluevine cares", the user's own pixel edit); folded in the world, no logo; the sun deck's two loungers replaced by a new longer one, no armrests (the user's) |
| 14 | His | Sleep mask (pink-beige, one strap: the user) | Deck 10, ~~the far balcony~~ **the first balcony of the row, its forward end (62.9 m)** (§7f, P3), on a sunbed | E, after the table scene. **Placed 2026-11-21:** on deck 12's long lounger set on that balcony by hand (`BALCONY_SET`), its towel moved to the next one, blue; the close-up try 1 of four, smoothed by rule (the user's choice: the 2 px band, the strap's tabs the same size); in the world it shrunk, outlined, 16 x 8; with it the balconies mended (no drop where no floor is one deck under her; her picture cut at partitions and rows' ends) |
| 15 | His | Handheld (his ROG Xbox Ally X, black, RGB rings round its sticks, no logo) | Deck 12, Champs, on a sofa | E, after the table scene. **Placed 2026-11-21:** Champs had no sofa: a new one (try 3, its own brown lightened 1.9) in the aft high table's place, the fans moved to the bar's ends; the bar bigger, after the real Champs Bar's teak; the close-up a pro redraw of the user's photo of the model; the world picture 24 x 11, built feature by feature and then the user's own Paint edit (`handheld-by-hand.png`) |
| 16 | His | Guitar pick (his own: red, a Jazz shape, a dot grid; from the user's photo) | Deck 12, the Spinnaker, the bandstand by the piano | E, after the table scene. **Placed 2026-11-21:** the lounge had no bandstand: a guitar on its stand by a small amp, generated together, between the cream armchair and the sofa; the pick on the amp, point up (resting on its wide edge); the piano 8 px forward, the two seated guests 2 px down (the user's placing); the close-up from his photo, its edges cleaned |
| 17 | Book 11 | נערה במעיל כחול | The boat walkway's end, beyond the boat drill | E. **Placed 2026-11-21:** on the lid of a generated life-jacket box against the railing at the walkway's aft end (the user's placing); the walkway mended on the way (`docs/progress-decisions.md`) |
| 20 | Book 14 | Pachinko | Deck 9 forward, the officers' corridor's end | E (look-out 4 will be at the same end). **Placed 2026-11-21:** on a generated half-moon console table between the corridor's end wall and the captain's door (the user's choice of four, 1 px down) |

- **Built so far (2026-11-19): 5, 6, 8, 10, 11 and 12 placed; and the user's "A and C" for every thing
  to find and every key card:** (A) in the world a little bigger than life, each the shrink of (C) its
  **close-up**, a detailed generated picture (about 100 px) shown in the middle of the screen at 2x over a
  dim with a warm light behind it when she gets it, any key closes it (`world.closeup()`;
  `assets/source/closeups/`, `tools/build_closeups.py`). The four already placed got theirs too (the tennis
  ball, the feather and the flag a new world sprite from it; the wool a small picture of its own, its strand
  over the basket's rim); the dog's owner's toss holds the new ball over her far hand. 26 generations.
  **Waiting for the user: the locations of all ten, judged in play** (the links: `docs/start-links.md`, five
  new places `store4`, `maid6`, `knit5`, `shore5`, `balcony7`); noted for that: the flag now stands 16 px
  among four of 13, the brown diary on a red seat. Next after it: 4 (the bell gull, **placed 2026-11-20**) and 7 (the sardines),
  his four (13 to 16) after the table scene (**13 to 16, his t-shirt, sleep mask, handheld and guitar pick, all placed 2026-11-21**), then 2.2 before the two books (**2.2 built 2026-11-21**). **2026-11-20: all ten approved where
  they lie** (the user's review, in play). The close-ups also as the HUD's
  icons (2.4): superseded, the HUD's kinds are faces (built 2026-11-20).
- His four are not there before the table scene ("not lying there before it, not merely
  locked"). Nothing of the twenty flies to its count. Books 12 and 13 (rows 18 and 19) are paid
  by part 3's deliveries.
- `tools/check_overlaps.py` must list nothing; `tools/check_corridors.py`'s numbers given at
  the end (the audit's C9: a reward every 25 to 30 m is measured only now).

**Also part of 2.1: the other pickups' pictures and close-ups** (small; about 3 to 6 generations; added 2026-11-20, the user: "As part of 2.1").

The user, 2026-11-20, of the pink sock on the gym's yoga-mat rack: "What is this?", then "Are their
refinement and their close-ups not in the plan?" They were not: "A and C" (2.1) covered the things to
find and the key cards, and the books' covers come in 2.3; the pickups that give her a way to move or a
pocket item were left out. "Yes, add those to the plan."

- **The grip socks** (`item_socks`, deck 11, 95.75 m, on the yoga-mat rack's top) and **her pills**
  (`item_pills`, the stage manager's cabin, deck 4): both still the early placeholders drawn in code at
  the game's start (`icon-socks`, `icon-pills` in `src/world/world.js`), never generated or approved; the
  sock floats over the rack's top rail. Each gets a detailed generated picture (assets/source/closeups/,
  `tools/build_closeups.py`), its world sprite made from it a little bigger than life (`FROM_CLOSEUP` in
  `tools/build_things.py`), standing on what holds it (the rack's top rail; the cabin's shelf or table).
- **The parasol** (`item_parasol`, deck 12, at the old lady's sunbed after the horn): its world picture
  is generated and approved (`parasol-closed`); only its close-up, made to match it.
- **The close-up on getting each**, as for the things to find (`world.closeup()`): from `take()` for a
  `verb:` and an `item:` pickup too (frames named for what she gets: `socks`, `pills`, `parasol`).
- Each picture shown to the user enlarged and in place before it goes in; then `region1` (the pills),
  `region6` (the socks), `region8` (the parasol), `boot`.
- **Built 2026-11-20:** the pills are her only quest item kept in her pocket (the user: "the same treatment
  to all the quest items that we put in our pocket, except those that we carry"; every hand-over and pickup
  of the story looked at: the rest she carries, or are cards and books). The socks: a pink pair, the world's
  in a stronger pink with a lighter pink outline, **moved to the free treadmill's belt by its rear end, 8 px
  up, sunk into it a little** (the user); the close-up in the same pink. The pills: a yellow bottle, 12 px with
  an orange outline, the cap's white ridges on top, an even foot with rounded corners, a dark title and two
  lines of print on its label (the close-up's label likewise, drawn by hand); the stage manager's hand-over
  carries it too. The parasol: a close-up only, generated furled (the second of two tries), set to the world
  parasol's red and white, the red band on its handle painted as the pole. The code-drawn `icon-socks` and
  `icon-pills` are gone. 6 generations.

### 2.2 Fourteen books where ten is written (medium; no art by itself)

`src/world/library.js` (the shelf's gaps, the colours, `books_all` at ten),
`src/world/world.js` (the second list of colours, the textures `book-1` to `book-10`, the HUD's
`/10`), `tools/draw_pages.py`, `tools/playtest.py` (`n <= 10`), the nook in `src/world/bow.js`.
The books' count on the HUD: found of 14, **hidden** until the first (today dimmed).

**Built 2026-11-21** (with the user, step by step; `docs/progress-decisions.md`, "2.2"):
- **Fourteen everywhere:** one total, `BOOKS = 14` in `src/config.js` (the shelf's gaps, `books_all`, the HUD, the
  trolley's last return, the nook's test); one list of colours (`BOOK_COLOURS`, four new stand-ins until 2.3).
- **The shelf:** over the two bookcases by the librarian's desk, from the first's left side to the second's right,
  2 px higher, no brackets; the books back on it washed 12% toward the wall ("now they look like pickable objects").
- **The odd book** (the nook's): standing in the top shelf of its bookcase's third glass door, among the lit books, no
  longer hanging on the glass.
- **The pages are text, all fourteen** (the user: "Text only for all the books"; the ten drawn hint pages are gone):
  each book's real opening in its own language and script, readable, whole sentences, covering the page (Pixelzone,
  CC0; `tools/draw_pages.py`, `assets/source/pages/`, its README says where each text came from). **Books 1, 2, 4, 6
  and 14 typed by the user from her copies (2026-11-22)**; book 4's page may end a sentence at its colon (`COLON`).
- **Reading, anywhere she can sit** (the user's design, mock-ups approved round by round): E at any of the Library's
  seven armchairs (the red one and the six at the reading tables, now in full colours: **2.3b is built with it**) or on
  her bed in cabin 8206; she sits (two generated clips: facing us in the armchair, side-on against the pillows on the
  bed, `tools/build_reading.py`), the books she carries in a row over a soft rounded backdrop (1 to 14 fit), ← and →
  (d-pad or stick) choose, E reads, Esc/B/Space get up; any book, as often as she likes; a hint once. Book 5 is a
  regular book (no more reading it only on her bed). `?books=3,8,11` starts her carrying books.

### 2.3 The titles: covers, their moment, ~~the shelf seen close~~, the nook's photo (large; about 30 generations)

`docs/plan-three-uses.md`, step 5's revision of 2026-11-18. **1 to 3 built 2026-11-22** (16 generations): the
covers are her own copies' (the user's photos, `reference/books/`), `tools/build_covers.py`; 4 dropped 2026-11-22 (the user: "no need for that"; nothing else rides on it); **5 built 2026-11-22. 2.3 is done.**

1. **BUILT 2026-11-22: `tools/pixelzone.py`** (the pages' Pixelzone drawn exactly, Й/й mended). **The lettering tool first** (new): each title and author set on its cover and spine from a
   font with every script needed (lower case, Polish letters, Russian and Ukrainian Cyrillic,
   Hebrew from right to left), at whole pixels. The books' own texts do not go through
   `src/lang.js`. Each spelling checked against her copy (the photos: `reference/photos/Books`).
2. **BUILT 2026-11-22, the user's: her own copies' covers** (photographed, words painted out, `image_to_pixelart`,
   title and author set back in). **Fourteen covers, generated, each its own:** shown enlarged, numbered, title and author
   drawn in, before any is placed. The small book in the world and its spine take their colours
   from its cover.
3. **BUILT 2026-11-22** (`world.cover()`, a 35% dim with the close-ups' warm light, the user's B; `region2` checks
   it). **The cover's moment:** in `world.take` and `world.giveBook`, after the sparkle or the
   hand-over: the Library's `panel()` with a lighter dim, the cover in the centre, any key
   closes it. Each of the fourteen, once.
4. ~~**The shelf seen close:** `sec_shelf` answers E: a generated picture of the shelf over the
   screen, the returned books' spines with their titles laid in from the save, gaps for the rest.~~ **dropped 2026-11-22 (the user: "no need for that"; nothing else rides on it).**
   The shelf itself stays as built: the returned books' spines in their covers' colours, the odd book and the nook.
5. **BUILT 2026-11-22:** her armchair (the user's photo cut out, PixelLab's try 2 of three recoloured to her greys
   with the throw's weave: `tools/recolour_nook_photo.py`), small and faded in a gold frame over the nook's table
   (`tools/frame_nook_thumb.py`), framed when seen close. **The reading nook's photo** (given): pixel art from a cutout
   on a flat ground, candidates shown first; in `pic_nook`'s frame.
   **With it, the user's (2026-11-22):** the row of books shows every book found, the given-back greyed with a green
   check stamp and RETURNED by the title (E does nothing on them); the trolley's row to choose which goes back; the
   nook's armchair reads all fourteen; the bookcase slides aside behind its neighbour with puffs of dust, the screen
   still, the entrance a casing round the nook's washed view; the stack of books left of the nook's door, its cat
   picture generated; the return trolley and the shelf's board generated; the row's small covers PixelLab's redraws of
   the covers' pictures without their lettering; the win screen counts 14; `?at=nook`.
6. ~~**The user's to answer before they are built:** whether books 11 to 14 get hint pages~~ (answered 2026-11-21:
   every page is its book's opening, no hints, 2.2) ~~(plain
   until then); whether the Library's small shelf and return trolley, drawn in code, are
   generated too (proposed).~~ (answered 2026-11-22: generated, built.)

### 2.3b The Library's reading chairs, every one to sit in (small; no art; added 2026-11-20, the user) **BUILT 2026-11-21 with 2.2**

All seven armchairs are seats she reads in, in full colours; they turned out to be the same front-facing armchair, so
she sits in each facing us (her new clip), not side-on as below.

Asked in the Refinement session's audit of the background props' wash (the user: "Make all three chairs
interactable ... she can sit in either of them"). Today one red reading chair is hers (`chair`, `sec_chair` until 2026-12-05,
`src/world/library.js`: the game's own `reading-chair` and `floor-lamp`, in full colours) and the four
beside the two reading tables are the map's background (`around(6, m, "reading-table-bg",
"reading-chair-bg")` in `tools/build_ship_map.py`), washed, so one chair of three read differently.

1. **All five in full colours:** the four by the tables become `reading-chair` (not `-bg`); the floor lamp
   stays as it is. The reading tables stay background (the Refinement session's wash, below).
2. **Each one a seat:** E at any of them is `read()` from that chair: she sits in it (facing the way it
   faces: the two round a table face each other, so `flipX` from the chair, not always false), the next
   book she has not read, its page. The chairs' places come from the map's data, as `data.chair` does now.
3. **Checked:** her seated clip (`her-read`) in each chair, enlarged, both ways she faces (the art rule's
   overlaps and floor line); `region2`'s reading check still passes; nothing else in the Library answers E
   from where a chair now does (the trolley, the shelf).

The background props' wash is the Refinement session's (the user's levels per deck, 2026-11-20; the Library
at 12%): not part of this item.

### 2.4 Cabin 8206's desk, the day after, the counts (medium; little art)

- ~~**The desk:** his four and her four, each a prop shown from its own find on. **First the
  picture of the desk with all eight, shown to the user**; if it is crowded, some of hers go by
  the bed (`tools/draw_cabin.py` for where the desk's top is).~~ **BUILT 2026-11-22, otherwise (the user's):** the room
  has no space for the eight at the game's size (two layouts in the room shown, "the things can't be arranged there
  properly"), so **the desk seen close**: E at the desk, any time she is in the cabin (Bumbot in her arms too), shows a
  generated picture of it (the TV's lower edge over it) over the whole screen, each of the eight from its find, bare
  desk where one is not yet found, and with none (`tools/build_desk.py`, `assets/source/closeups/desk/`, `world.seenClose('desk')`,
  `?keeps=`). The room's desk keeps its two tangerines, moved onto its top (they stay till picked up).
- ~~**The day after:** Bumbot's eight laid out with him (`src/world/finale.js`).~~ **BUILT 2026-11-22, otherwise (the
  user's):** the room has no space for them either (the bed's reading spot kept free), so **his bed seen close**: on the
  day after, E by him from the floor, he purrs and a generated picture shows him lying on the bed (from the user's photo,
  eyes open) with his eight round him, each from its find, bare bed where one is not found (`tools/build_desk.py`,
  `assets/source/closeups/bed/`, `world.seenClose('bed')`, `?keeps=bed`). On the bed E is her reading (it had been his purr
  within 26 px of him, and her seat is 18 px from him). No hearts on E (the picture covers him).
- **The HUD:** **BUILT 2026-11-20** (the user's design; `docs/progress-decisions.md`, "The HUD redone"):
  each count appears with its first find, the kinds as faces (Bumbot's, hers, her husband's) and the book, in
  the order found; the cards under them, faint until held; the first tangerine and each card fly to their
  places (`src/hud.js`, `tools/build_hud.py`). The books' total there is 10 until 2.2 (`BOOKS` in `src/hud.js`).
- **Her husband in the game (new, 2026-11-20):** his character from his photo is made and approved
  (`assets/source/hud/husband/`, PixelLab `a1ebd48e-3b9f-40fd-b2d8-e737d4981bba`: his pyjamas with the bear, at
  the table and in the cabin); still to do: his clips (seated at the table: `idle`, `wave`, `laugh`, `eat`;
  waiting in cabin 8206), shown to the user first, then he replaces the stand-in (`husband` in `tools/cast.py`).
  **Begun 2026-11-22:** one row of his forehead out (as his icon), his character imported so; **seated at his table
  (`idle`), in the stand-in's place**, in the Great Outdoors' new patio chair (its near arm in front of him, his far leg
  behind the table); the Great Outdoors' and the Garden Café's tables and chairs remade side-on and beige (what stands on
  them 3 px into the top). **In cabin 8206** (the user's): on the sofa under the window, behind the bed, facing us, in his
  own front view ("my lower body isn't visible anyway"), the bed drawn again over him. **Done 2026-11-23:** his `wave`,
  `laugh`, `give` (his book from his fist) and `eat` (a soft serve), seated; Bumbusik sits down across from him in the
  patio chair with her cone, eats it (his cone's look, her own face held) and gets up after the book; he gives
  *Atomic Habits* (book 1; book 6 to the Atrium Café's table, then the shore excursions' brochure stand); their photo from La Cucina (the user's) on La Cucina's
  wall (`pic_cucina`), no longer on his table; the crates moved off the cone's way (232.8 m).

### 2.5 The `keeps` playtest (medium; no art) — **done 2026-11-23**

New: each of his places empty before the table scene and holding its thing after; each thing on
the cabin's desk once found; each count appearing with its first find. With it `region2` (the
cover on the first pick-up, closed by a key; the shelf's close view with one book back and
thirteen gaps), and each region's scenario where something is placed or a book is taken (the
cover closed before it goes on).

**Built 2026-11-23:** `python tools/playtest.py keeps`, one game with the close-ups shown: nothing counted at the start;
the wool, her flag, book 6 and his t-shirt each shown close, its count off while it shows and on once a key closes it,
in the order found; a second find (the feather) and a book given (9) up by one only once closed; his four places empty
before the table scene and each holding its thing after (by the story: the sleep mask's balcony draws its things only
while she is out there); the desk seen close with two found and all eight, Bumbot's bed with two and all eight, each
found thing's box differing from the bare picture and the rest bare. The other scenarios keep skipping the close-ups
(`region2` shows book 2's cover); the shelf's close view went with 2.3.4. Found on the way: **a book's count went up
under its cover**; it now waits for the cover to close (`world.take`, `giveBook`, `cover(n, then)`). **Book 6 moved**
(the user: its pulse hardly showed at the Atrium Café's table, her body in front of it) into the shore excursions'
brochure stand at 134 m, the bottom row's middle pocket, its foot behind the pocket's lip (`cover`).

## 5. Part 3: the look-outs and the deliveries

Design: `docs/plan-three-uses.md` §4.3, §4.4 and step 6 with its revision.

### 3.1 The look-outs (medium; about 5 generations)

Standing still two seconds eases the camera out from her to the view; it holds while she is
still and comes back when she moves. Nothing is counted.

| # | Where | The view |
|---|---|---|
| 1 | Deck 7, the Stardust balcony's far end, the rail | The whole theatre from above |
| 2 | Deck 4, the stern end, a porthole (250 m) | ~~The wake from just above the waterline~~ **By E (the user, 2026-11-23): she turns her back to us at the porthole, and the outside view (O) shows; a movement key brings her back** |
| ~~3~~ | ~~Deck 5, the forward end, a porthole (20 m)~~ | ~~The bow wave~~ **Dropped (the user, 2026-11-23)** |
| 4 | ~~Deck 9, the officers' corridor's forward end, the front windows~~ **Deck 12, the Spinnaker's balcony** (§7f, P2: she drawn in front of its glass) | Forward over the bow, from the top of the ship |
| 5 | Deck 11, the Great Outdoors, the stern rail | ~~Down and aft over the wake; at sunset the sun's path~~ **Aft, not down, zoomed out to the stern's half of the ship and the sea past it (197.6 to 321.6 m), every deck closed as from outside (the user, 2026-11-23)** |

- **The Stardust's first, shown to the user running** (motion is judged by eye), then the other
  four. A porthole piece and a window piece, generated.
- **Built 2026-11-23: 1, the Stardust's** (approved in play): the wait is **0.5 s** (the user), the view eases out in
  1.8 s and back in 0.7 s; both decks open, crossfaded from the hull dimmed, never undimmed; its drop off the rail keeps
  both open as she falls (`LOOKOUTS`' `drop`). **2 built 2026-11-23**, by E, after the user turned down both wait-and-ease
  views out of the ship (2 the wake, 3 the bow wave: "I don't like either of those"): the corridor's brass porthole
  from the atlas, its glass the live sea (`PORTHOLES`, `world.lookOutOf`); **3 dropped**. **5 built 2026-11-23:** half a
  second still zooms out aft (the user's "Ease aft, not down", then "zoom out", then the frame moved aft "until only
  half of the ship shown here remains"): `frame` in `LOOKOUTS`, the far background held at its size on the screen
  (`keep` in `src/background.js`), its horizon down onto the waterline. At sunset the sun, fixed near the screen's
  left, is behind the ship; its glow and lit clouds show aft. **4 built 2026-11-23**, on the Spinnaker's balcony: its
  first metre from the windscreen (she stands against it), half a second still zooms out forward over the bow, 5's
  mirror (the user's choice of two: 63 m of sea ahead of the bow to 61 m aft); the windscreen left in front of her (the
  user: "Leave as it is"). With it: the gulls on its rail drawn over her, and one her head comes up at in a jump takes
  off a little, aside, and sits down again once she has landed; the far clouds 12 px higher on the screen (clear of the
  gulls' white heads); the bow's dark band's bulge evened (`even_band` in `tools/build_livery.py`). **3.1 done.**
- `Lookout` in `src/world/movers.js`, `LOOKOUTS` in the data, the camera in the ship scene (the
  intro's camera work is the model); a case each in the regions' scenarios.
- Spot 1 is where the diary lies (2.1): look at it with both in place. (Spot 5 had his spoon until the t-shirt took
  thing 13 to deck 12, 2026-11-21.)
  (Spot 4 was book 14's end too until it moved to the Spinnaker's balcony, §7f.)

### 3.2 The deliveries (large; about 10 generations)

A delivery waits at a hallway's pantry end once its fire door has been opened; a tray with a
cabin's number on its tag, carried under tray rules; a hand takes it at the door, with a `♥`.

| # | Hallway | Load | Its rule | Pays |
|---|---|---|---|---|
| 1 | Deck 8 midships | Flowers in a tall vase | It stands in front of her face: she sees the hallway through the stems. **Built 2026-11-23:** the vase on a narrow tray, on a low table by the aft lobby door (from the start: shown only once a lobby door was opened, it "magically appears"), its tag 8215; a flower frame round the whole screen while she carries it (the user's design, never in a zoomed-out view); to cabin 8215 (115.6 m), its number on the wall beside the door; E: a knock, a hand, a heart, book 12. The floor trays (and the ice bucket's tray, a trap since) spill it and play their ride | Book 12 (Poczwarka) |
| 2 | Deck 10 midships | A pot of tea | It cools (the HUD's meter, as the coffee). **Built 2026-11-23:** a teapot and its cup (generated, its pixels set by hand: `draw_teapot.py`) on a 22 px tray, 3 px thin (the user), on the vase's low table by the forward lobby door (113.2 m), its tag 10230; 45 s to cool (the coffee's 50), the meter orange to blue, steam from the spout; cold, it is lost and a fresh pot is on the table; to cabin 10230 (187.6 m), past the cart, the floor trays, the swinging door, the sprinkler and the "Do Not Disturb" door. With it (the user's, for every load): a delivery's tray and load gone from the table while in her hands; everything she carries at her depth (one step nearer, in the lifts too, behind a deck's floor on the stairs), turned the way she faces, and turned to us or away at her middle in front of her or behind her, her hands raised to it (`carry-front`, `carry-back`, `assets/source/her/carry-turn/`) | Book 13 (Daughters of Warsaw) |
| 3 | Deck 9 aft, **to the last cabin, about 246 m** (§7f, P4) | A stack of pillows | ~~Light: a full jump allowed~~ **the low hop as every load (the user: "why does she jump too high?")**, but the top one slides off if she stops short. **Built 2026-11-23:** three generated pillows, each a piece, on the laundry cart emptied of its sheets ("an appropriate laundry trolley", the user) by the forward lobby door (205.2 m), its tag 9245; on her forearms in her tray pose; stopped after 0.3 s of running, the top one slides on ahead and lands; E at it: she crouches (her `carry-crouch`, generated) and it goes back on top; the door will not take the stack short of one; a spill scatters all three, flat; to cabin 9245 (243.6 m), the last of the row | "Thank you!" from the door's crack as the hand takes them, no heart; **since 2026-12-13 a tangerine too**, tossed out of the crack to her (the user) |

- **3.2 done (2026-11-23).** With it, for every delivery: she holds the load out, her hands up, until the hand at the door
  has it (they had dropped at once).
- `LOADS` in `src/world/carry.js`; a source at each pantry end `when` its door is opened; the
  door that takes it. With a delivery in her hands a hit is a spill, as with any tray,
  **tangerines on her or not** (1.2a, 2026-11-19: no tangerine saves a tray).
- The loads are generated; where a load hides her or changes how she stands (the vase before
  her face, the pillows in both arms), her with it is one generated clip.
- The plan's own warning: three deliveries are one kind of errand with three loads and three
  rules, "the closest the plan comes to the line" of nothing twice. Each must feel its own.
  (The rule itself was dropped by the user on 2026-11-21, §7f; that each load feels its own still holds.)
- New scenario `deliveries`; `region3`, `region5`, `region7`, `region4`, `region9`;
  `tools/check_corridors.py`'s numbers again.

## 6. Part 4: each deck its own look (medium; about 20 generations) **BUILT 2026-11-24**

**Built:** the framed pictures, six sets generated (38 generations with the re-rolls; deck 4 five, the rest four;
`assets/source/ship/deck-pictures/`, `DECK_PICTURES` in `tools/build_ship_art.py` and `src/scenes/ShipScene.js`), at the
cabin corridors' 35%. **Dropped by the user:** the plaques' band ("Leave the doors as they are now, drop the plate
idea"; the number is a 4 x 2 px plate in the door's own art) and so its colours; no tint was asked for. Deck 4's first
safety sign (green, a running man) was "an exit sign, does not make any sense": the first aid and lifeboat posters
in its place, chosen of nine. Deck 6's short corridor hangs three of its four.


Design: `docs/plan-three-uses.md` §4.5 and step 7.

- A coloured band on each deck's cabin number plaques (deck 4 grey-blue, 5 warm yellow, 8 blue,
  9 green, 10 terracotta), in code. **First find where the cabin numbers are drawn:** the reader
  found no number plaque in `drawCabinDoors`; if it is part of the door's art, the band is put
  there, and the user sees one deck before the rest.
- Framed pictures by deck, generated, six sets of three or four, each set shown first: deck 4
  safety posters and rosters, 5 paintings of the ship, 6 (the forward cabins) old port maps, 8
  seascapes as built, 9 botanical prints, 10 old liners' posters. Today every corridor hangs the
  same three (`pictures` in `drawCabinDoors`).
- A tint only if a deck still looks like its neighbour: one deck tried and shown beside itself.
- The whole ship rendered and looked at; `boot`, `stairs`, `lift`, `tools/check_overlaps.py`.

## 7. Part 5: small faults and leftovers (small each) **DONE 2026-11-24**

- ~~**Never tried in the game:** a thrown tangerine at the funnel's gulls, and at Bumbot at the
  tip. Try both; a case each in `throw` or `finale`.~~ **Done 2026-11-24:** both had a fault, mended (the stairway's
  treads for a tangerine, a gull only to one lying still; Bumbot only from one coming at him); `throw.funnel`, `throw.tip`.
- ~~**Two `deck4` checks failed now and then before the stepped clock:** the breakfast round
  moving on (once in three runs), and the lob onto the climb's shelf not knocking the feather
  down (once in four, cause not found). See whether they still do (`--seed`), and find the cause.~~ **Closed
  2026-11-24:** 20 stepped runs (seeds 1 to 20) and 3 real ones pass; not reproduced.
- ~~**"Standing still with a book she reads where she stands"** (`GAME_DESIGN.md` §6.1.2) has no
  code: she reads only in the chair and on her bed. Her reading clips exist.~~ **Dropped 2026-11-22** (the user).
- ~~**V8** (her word's white box has no outline) and **V10** (the party cabin's music notes drawn
  at the wall's depth): left out "unless the user asks". Ask once; a few lines each.~~ **Done 2026-11-24:** V8 settled by
  the popups' remake; V10 on the user's yes, the notes above the world.
- ~~**Sound, the engine's leftovers** (the user hears, the builder cannot): a held sound that can
  be stopped (the soft serve's motor is short pieces end to end); eating and drinking are mostly
  silent; the intro has a checkpoint's chime and a door and no more.~~ **Done 2026-11-24** (approved on listening):
  `sfx.hold`, the motor held; sips, licks, Bumbot's nibbles on their clips' frames; the intro's gulls, its rush into
  the ship, her badge's rustle, the menu's tick.

**Part 5 is done (2026-11-24).**

## 7a. Part 6: Bumbot made again (large; about 90 generations, a guess)

**Built 2026-11-24 by the design session, in the default folder (the building session idle), on the user's choices;
114 generations.** All of it: `assets/source/bumbot/remake/README.md`; the log's entry of that day.
- **His look:** the user chose the realistic one of seven, its coat as it came; 26 px tall; his own colours.
- **His clips:** 23, all approved ("All Bumbot animations are approved"): the old ones again and smoother, and idle,
  walk, look back, turn, stretch, loaf, lie down and wake, the crawl, the rope, fishing.
- **In the game:** every scene that shows him plays the new clips (steps 5 and 7 below as far as the tests and a
  recording of each near-catch go).
- **Left:**
  1. ~~His coat in her arms~~ **Settled 2026-11-24:** the sheet's drawing is as it was (the user likes it), her
     skin's shade mended, and he is in his new coat there, a tone darker than its main one (the user, of two seen in
     the game at the bow: "B it is"; a remap in `HER_CAT`). The trial flag `?coat=` and its sheets are gone.
  2. The clips made and not placed: the standing idle, walk, stretch, the loaf (his look back is in near-catch 1 since its remake). The user chooses where.
  3. **The near-catch scenes are the user's** (2026-11-24: "there are a lot of issues with the near-catch scenes in
     general, I will fix them separately, when doing general QA"): nothing in them is changed until that list comes.
     ~~One known to them already: at near-catch 2 (deck 6) he sleeps over the reading table's lamp.~~
     **Near-catch 1 is remade** (2026-11-24, on the user's word, by `docs/sequence-remake-plan.md`:
     `docs/near-catch-1-remake-log.md`), **and near-catch 2** (the same day: `docs/near-catch-2-remake-log.md`; he
     sleeps on the Library's return trolley now), **and near-catch 3** (the same day:
     `docs/near-catch-3-remake-log.md`; the stage one generated picture, the rival on the hanging lamp), **and
     near-catch 4** (the same day, on the user's own structure: `docs/near-catch-4-remake-log.md`; a stack of pillows
     in the emptied cart, his leap scatters them, the vent's order mended, crawling explained on the cart), **and
     near-catch 6** (2026-11-25: `docs/near-catch-6-remake-log.md`; on the bridge she calls him softly and he starts
     to come, the officer's net on the alarm's button, the escape hatch and its ladder). 5 has the pool's scene, remade
     2026-11-24, and since 2026-11-25, on the user's two asks, is watched from the water where he and the hot tub first
     show, with her swimming enriched (`docs/pool-remake-log.md` §8). **All six have scenes of their own:** the ship
     scene's plain `nearCatch` is played by none of the plan's beats now.
  4. The run's pace (24 frames a second) and the rounds' pauses are by rule, not by eye: the user's to say in play.

The steps as planned:

Added 2026-11-19 on the user's word: "regenerate all Bumbot's sprites. Now it doesn't look like
him, and also his animations must be enriched and fine-tuned." It is numbered 7a so that no
other section's number changes; it is built after part 5 and before §10.

Design: `GAME_DESIGN.md` §4 (who he is, his size, his clips as first decided); `CLAUDE.md`'s
lessons of 2026-10-31 (his character, shrinking a bigger design), 2026-11-17 (a quadruped's
clips) and 2026-11-14 (a photo to pixel art, step 10's her with him in her arms).

**What there is today** (`BUMBOT` in `tools/build_sprites.py`, `assets/source/bumbot/`): one
standing picture, our own two-thirds shrink of a 48 px PixelLab design, about 28 px tall; clips
`run`, `wash`, `jump`, `sit`, `eat`, `bat`, `shake`, and `asleep` as one still that breathes in
code. PixelLab character "Bumbot (final)", `81f4c718-6c1b-43aa-b3e0-da0cfdd7c855`.

1. **Ask first, by numbered questions:** what in him is not the real Bumbot (the head's shape,
   the ears, the eyes, the body's build, the tail, the coat's shine, his size next to her), and
   which moves the user misses or finds wrong. Nothing is generated before the answers.
2. **His look.** From the user's photos of him (`reference/photos/Bumbot/`, four; never
   committed; only a cutout on a flat pale ground is sent). Several candidates, each shown in
   the chat enlarged, at the game's size beside her, and beside the photo. He stays about 28 px
   standing unless the user says otherwise (everything he does is placed to that size). A black
   cat comes back charcoal or navy with orange eyes: recolour by rule. The user approves the
   still before any clip is made.
3. **Every clip again from the approved still,** each compared with the still on one floor line
   and shown in the chat on a real screenshot of a spot where it plays: `stand`, `run`, `wash`,
   `jump`, `sit`, `eat`, `bat`, `shake`, `asleep`. Template clips redraw a quadruped as another
   animal: PixMiniMax from his own picture holds him.
4. **Richer.** The list is the user's to settle in step 1; proposed: an idle that lives (a tail
   flick, an ear turn, a blink), a look back over his shoulder before he bolts, a stretch, a
   loaf, a turn round instead of a flip, lying down into `asleep` and getting up out of it, a
   landing after `jump`, and his own clips for the fly rope and the vent's squeeze (they were in
   §8; the scenes play with his other clips today).
5. **Tuned.** `run` paced by his planted paws against his 300 px a second; every clip set on the
   floor frame by frame; each hand-over between clips and with the scenes that move him (the six
   near-catches, his glimpses, the finale at the tip) looked at in time, not only in pictures.
6. **Everything else that shows him follows:** her sheet with him in her arms
   (`assets/sprites/her-cat.png`, PixelLab state `6905f308-15b1-4a44-ad97-a38a7ad17dff`; every
   pose the game asks of it), the catch, cabin 8206's scene and the day after, any gag or page
   that draws him. The picture over her crew cabin's bed is from a photo and stays.
7. Each near-catch and glimpse looked at enlarged in its place (he sits on our side of railings);
   the scenarios that have him (`finale`, the regions' near-catches, `deck3`), `boot`,
   `tools/check_overlaps.py`. The old sources are kept beside the new for comparison.

## 7b. Part 7: the intro's scene tuned (medium; about 30 generations, a guess)

**Built 2026-11-20 by the Refinement session, on branch `refinement` (`4eb23d8` the intro's sky,
`504be54` the sunset's); the building session skips this part** (the user's word, 2026-11-20). What
the user chose, and how, is in `docs/refinement-log.md`: mock-up B3 of the intro's sky (generated soft
clouds, a soft sun with god rays worked out from the clouds, nothing under the sun, the path of light
flickering glint by glint), and its reach to the game's far clouds and the sunset (S2: the sky blended,
clouds lit by the low sun, their edges smoothed). The art: `tools/build_sky.py`. The steps below are as
they were planned.

Added 2026-11-19 on the user's word: "fine-tune the intro scene. I want more
realistically-looking sun and reflections, more varied and volumetric clouds." Built after
part 6 and before §10; numbered 7b so that no other section's number changes.

Design: `docs/intro.md` (the user's own document: read it, never edit it); `src/intro.js`'s
head comment; `CLAUDE.md`'s lessons of 2026-11-14 (the intro; the intro shown to the user) and
2026-11-07 (art far bigger than a generation).

**What there is today**, all drawn in code: the sun (`intro-sun` in `src/intro.js`: a disc, a
glow, two sets of rays that take turns); its glitter on the water (`intro-glitter-0` and `-1`:
short bright dashes in two frames, swapped 3.2 times a second); eight clouds round it (`CLOUDS`,
each from `cloudTexture()` in `src/background.js`: heaps of round puffs with a shaded lower rim,
the same recipe as the game's cloud strip, see-through).

1. **Ask first, by numbered questions,** with the three wide views as they are (`?intro=focus`,
   `sky`, `sea`) shown in the chat: what "more real" means for the sun (a soft disc with a
   bloom and no rays? a low warm sun? haze round it?); what reflects (a path of light on the
   water under the sun only, or also the clouds and the sky's colour in the sea, the ship's
   side in the water); how far from pixel art it may go; and **how far it reaches**: the intro's
   own sky only, or also the game's far background (the same clouds drift past in play) and the
   sunset's sun and path (`bg-sunpath`). This item is the intro's until the user says more.
2. **The look chosen from mock-ups of the whole screen,** two or three, composed offline over a
   real screenshot of the wide view with the menu on it, in both languages (the lesson of the
   menu's plates): the sun, its light on the water, the clouds together, not loose pieces.
3. **Then the art, generated** (the rule: art is generated, not drawn in code): clouds of
   several kinds and sizes with lit tops and shaded bellies, each its own picture, none
   repeated in a view; the sun and its bloom; the water's light. A cloud wider than a
   generation is made in tiles. The colours on the palette by rule, checked at the game's zoom
   and at 1:1.
4. **The motion, in code:** the path of light broken by the waves' own rows (`src/sea.js`), a
   shimmer that does not read as two frames swapping; nothing far off drifts in these views
   (the user's ruling, 2026-11-14: the camera stands still). It is judged in motion: the
   plainest version that runs is shown to the user before the rest is polished.
5. The welcome screen dims and blurs the sky: every new piece looked at there too, and through
   each part of the camera's way to the ship (`intro.seek`), where the sun, the clouds and the
   glitter fade as it goes in.
6. `intro`, `boot`, `lang`, `deck3`; if the user widens it to the game's background, `finale`
   and the whole ship rendered as well.

## 7c. Part 8: what she can use, does it stand out? (small to medium; added 2026-11-19) **BUILT 2026-11-23 by the Refinement session**

**Built** (`src/highlight.js`; `docs/refinement-log.md` on `refinement` has the steps): the user looked at every thing
she can use (213, on sheets) and chose a mechanic over a colour rule: while she stands where E would act, the thing
pulses between its own colours and the other state, full-colour things down to the props' wash, muted pieces up to
their full twin (the soft serve machine, the jackpot pair, the hot tub and the rest of the nine below, the massage
tables, the piano, the odd book's bookcase); people never. The casino's slot machines are washed 12%. Then **doors as
secrets**: every door she can use washed at rest like the background doors beside it, the pulse revealing it; the
lifts, the glass doors across the deck and the balconies' doors left as they are (the balconies' doors are the user's
next point: "they don't look like doors at all"). `CLAUDE.md`'s table and rules have it. Not done: the nook's armchair
and the funnel's horn, drawn inside larger pictures, do not pulse. (Since 2026-11-27 the horn's cord does: its rope and handle are pictures of their own, the horn's scene remade.)

What follows is the plan as written before it was built.


The user, 2026-11-19, of the soft serve machine on deck 11: "Since the ice cream machine is interactable, it should have
a bit more contrast to it"; and, shown nine such things muted and in full colours: "In order to answer the contrast
question, I need to understand how that compared to other interactable things that already stand out in the game. Add
this to the end of the plan."

- **Found:** the map builder places most pieces as their muted background twins (`-bg`; `at11`, `at12` and others in
  `tools/build_ship_map.py`), and nine things she uses are among them: the soft serve machine, the coffee station (the
  engineer's coffee), the pool bar (the mojito), the lunch service station by the galley, the captain's door; and four
  secrets, the ice swan, the jackpot slot pair, the hot tub, the kids' slide. Each has a full-colour twin in the atlas.
  (Found by matching every world thing with an `interact` against the `-bg` pictures under it, in the running game.)
- **First, for the user:** one sheet of every thing she can use in the game as it is drawn now, side by side with what
  already stands out (the doors in full colours, the people, the pickups, the drawn rooms' things, the movers), each
  enlarged at its spot; so that the user can set the rule.
- **Then the user's rule** for what she uses and for the secrets (in full colour the jackpot pair stands out from the
  muted slots round it, which gives the secret away), and the rule applied everywhere it falls, by rule in the builder
  (a list of the pieces she uses, not by hand); `tools/check_overlaps.py` and a close look at each.

## 7d. Part 9: the tangerines' seats (medium; about 20 to 25 generations, a guess; added 2026-11-19)

**Built 2026-11-25** (`docs/progress-decisions.md`, the user's choices; 90 generations): A a room-service tray on a slim chrome stand, two loads, in the side table's place at its five spots (`tan_8_fwd` too, until part 11); B a green fruit bowl (spa, Topsiders, the Garden Café's pair on the patio table at 187.2 m: the plan's 183 m is the ice cream counter and the cold room's door); C a plate on the dessert cart and on deck 9's room-service cart (Cagney's needed none). The bars' along their counters, the laundress moved to her table. From the user's review of all 56: the Atrium Café's onto its table, the pantry's 1 px up, deck 9 aft's onto the towel trolley's towels. Where each lies: `SEATS` and `SEAT_SPOTS` in `tools/population.py`. `placeTangerine`'s side table is now used by none of them.

The user, 2026-11-19: "I've seen a few places myself where tangerines are weirdly placed or misplaced"; asked for an
audit of every placement, of whether new props would give them sense and one look, and of the total. The design
session looked at all 56 in the running game, each enlarged with her beside it (43 spots). The user's answer to the
findings and the four questions: "Yes, do all as recommended. Add this as a new action point at the end of the plan."

**The rule from now on: a tangerine lies on food service or in a fruit bowl** (a tray, a trolley's plate, a bar, a
bowl, a crate in a store, a balcony table), or where the story put it (the hose cabinet, the canopy, the shaft, the
fort, the ball pit, what an event pours out). **Never on bare furniture, never balanced on a thing, never in the air,
never behind someone.**

**The number stays 56** (41 lying, 15 from events; the win screen counts "found of 56"). Counted against what a run
spends since 1.2a: the five breakables, the bell and the sardines 7 (they pay back 9); the gulls' takes 3 to 6; a cry
or a throw to get a load through 4 to 8; lunges through hazards 0 to 20; typically 25 to 30. Someone who finds three
quarters has about 42, so D still costs and she rarely runs dry. Under about 48 she would run dry in the middle of the
game; over 60 the count means nothing. No tangerine is added or dropped; one pair moves about 6 m (4, below).

**The twelve** (`TANGERINES` in `tools/population.py`):

| # | Id | What is wrong | The fix |
|---|---|---|---|
| 1 | `tan_11_spa` | Floats about 15 px over the reception desk's end (`on` 40; the desk's top is lower) | The fruit bowl (prop B) on the desk, the tangerine in it |
| 2 | `tan_11_topsiders` | In the air beside the bar canopy's post, off the counter | Onto the counter, in prop B |
| 3 | `tan_4_laundry` | On its shelf, wholly behind the laundress's head (`amb_folder` at 258, the tangerine at 250) | One of the two moved clear; look at it with her in place |
| 4 | `tan_11_fruit` (two) | On a bare side table inside the buffet queue's line (`haz_queue`, 162.5 to 181.5 m; the pair at 176.8): the queue covers it, and standing there she is pushed onto it | A fruit stand (prop B on a counter piece) just aft of the queue's end, about 183 m, set against what is built there |
| 5 | `tan_5_dessert` | Balanced on the tips of the dessert cart's two glass domes | A plate on the cart with room for it (prop C) |
| 6 | `tan_9_cart` | Balanced on the dome's knob of the room-service trolley | A side plate by the dome (prop C) |
| 7 | ~~`tan_12_cagneys`~~ | The same, on Cagney's steel trolley | **Moved (2026-11-24, the user):** to the restrooms' counter by the Chapel, `tan_12_restroom`; Cagney's trolley needs no plate |
| 8 | `tan_10_mid` | `prop_tray_10` (`@tray`) is drawn through the bare table's legs | One piece: the tray on its stand (prop A) |
| 9 | `tan_4_30` | The bare table stands against a fire extinguisher | Prop A, clear of it |
| 10 | `tan_8_aft` | The same | Prop A, clear of it |
| 11 | `tan_8_fwd` | A bare table alone in a cabin corridor, one tangerine on it | ~~Prop A~~ **It moves to a table on deck 8's forward terrace** (§7f, P5). (Also moved by §7f: `tan_9_aft` to about 246 m on prop A, P4; `tan_7_splash` with its snack table behind the pillow fort, P6) |
| 12 | `tan_9_luggage` | The same, behind the luggage stack | Prop A |

Small shifts, no art: `tan_6_windjammer` and `tan_12_spinnaker` lie on the barkeeper's hands and chest (along the
counter, clear of them); `tan_8_8206`'s two lie loose on the desk, one over a dark object (the plan's "welcome basket":
prop B there). (**2026-11-22, the user:** moved onto the desk's top, right of the phone; they stay on the day after if
not picked up; the bowl may still come with prop B.) Everything else was looked at and is right as it is.

**The cause of 4 and 8 to 12:** the `sidetable` picture (`src/textures.js`) is an early placeholder drawn in code, a top
and two thin legs. `placeTangerine` in `src/world/world.js` stands it under every `"table"` tangerine inside, the `item`
case under a pickup with no `on`, and the ship scene under the map's own `tangerine` objects: find what else stands
on it before it goes.

**The three props, each shown to the user enlarged beside her before anything is placed** (`CLAUDE.md`, "Art"):

- **A: a room-service tray on a folding stand**, two variants so that five corridors do not show the same one; in the
  `sidetable`'s place. Not a tray on the floor: those trip her (`trays`), and the two must not look alike.
- **B: a small fruit bowl** for a desk or a counter, the tangerine on top as in her crew cabin's bowl; and the piece it
  stands on at the Garden Café.
- **C: a side plate on each of the three trolleys** (the dessert cart, the cloth-covered one on deck 9, Cagney's steel
  one), each an inpaint of the game's own piece so that the rest of it stays to the pixel.

**Then:** the data (`on`, the metres, the holders), each of the twelve and the three shifts looked at enlarged with
the people of the spot in place and at the game's size; `tools/check_overlaps.py` lists nothing;
`tools/check_corridors.py`'s numbers given (the Garden Café's pair moves); the scenarios that pick these up by id,
and `boot`. `docs/population.md` §2.3's rows, `GAME_DESIGN.md` §6.3.

The audit's pictures were made by a script outside the repo (her teleported beside each `tangerine` of
`maps/world.json`, `Browser.close_up` on it); they are not kept. Make them again the same way before and after.

## 7e. Part 10: the checkpoints, nineteen places (medium; about 20 generations, a guess; added 2026-11-19)

**Built 2026-11-26, approved in play** (`docs/progress-decisions.md`, "Part 10"). Where the build differs from what
follows: the user's four tries of the two props all used, B1 burgundy at the foyer, B2 navy at the Arcade, C1 walnut at
the Library, C2 mahogany at Cagney's (`tools/build_checkpoint_doors.py`; the theatre doors' windows ovals on the ajar
leaf); the Library's door at 160.9 m (the panelling's middle, measured); Cagney's wine cabinet gone, no room aft; the
Arcade's claw machine, pinball and last cabinet 0.9 m aft; the café's last window run ends at 191.0 m, its table at
189.8 m.

The user, 2026-11-19: "I've seen a few places myself where doors are stuck at weird places or misplaced"; asked for an
audit of every checkpoint: placements that make no sense, new props for more variety of doors, the best total for the
progression, the routes and the map, "Don't make the game too easy", "Remove redundant/unnecessary checkpoints". The
design session looked at all 32 in the running game, each enlarged with her beside it, unlit and lit, and worked out
from the hazards' places and the game's own rule (`closestCheckpoint`) where every scare sends her back. On a first
proposal of 28: "I feel like that is too many checkpoints in the game". On the leaner one: "Yes, let's try those 19";
on a new one for deck 10's midships hallway: "No, don't add".

**The test for each: a checkpoint stays only if a scare sends her back to it, and taking it away would cost her hazards
to do again, not only an empty walk.** None stands inside a run of hazards; none on a calm stretch.

**Today 32 as the game counts them, at 26 places** (a balcony cabin has two, one at its corridor door and one at its
balcony door, the hallway and the balconies being two routes). **From now 23, at 19 places:**

| Where | Id | What it is | Changes |
|---|---|---|---|
| Deck 3, 90 m | `cp_crew` | Her crew cabin's door, lit from the start | None |
| Deck 4, 72 m | `cp_gangway` | The gangway lobby's crew door | None |
| Deck 4, 111.6 m | `cp_laundry` | The lamp over the laundry's door (the foot of the vacuum's corridor) | None |
| Deck 6, 160.9 m | `cp_library` | The Library, beside its promenade door: the promenade's scares come back here, two steps from the way out | Its place and its door, below |
| Deck 6, 204.4 m | `cp_foyer` | The theatre's foyer | Its place and its door |
| Deck 7, 189.2 m | `cp_7_aft` | The Arcade | Its neighbours and its door |
| Deck 8, 43.3 m | `cp_8206` | The lamp over cabin 8206's door | None |
| Deck 9, 118.2 m | `cp_9_arrive` | **The crew trunk's own door, the one she comes out of** | The twin door 1.4 m aft goes |
| Deck 9, 191.6 m | `cp_9_mid` | The crew door at the corridor's aft end | None |
| Deck 10, 41.6 m | `cp_bridge` | The crew door by the bridge | None |
| Deck 11, 82.7 m | `cp_gym` | The crew door between the lobby and the gym's windows | None |
| Deck 11, 140.6 m | `cp_pool` | The pool attendant's hut | None |
| Deck 11, 192 m | `cp_garden` | The Garden Café's service door | Out of the window, below |
| Deck 12, 165 m | `cp_technical` | The technical door at Cagney's forward end | Its neighbours and its door |
| Deck 9, 150 m | `cp_balc_9` | The balcony cabin, **its balcony side only** | The corridor side goes |
| Decks 8, 9, 10 | `cp_hall_8m`/`cp_balc_8m`, `cp_hall_8a`/`cp_balc_8a`, `cp_hall_9a`/`cp_balc_9a`, `cp_hall_10a`/`cp_balc_10a` | The four hallways' cabins with an ajar balcony door, both sides: each is its hallway's only way in | None |

Fourteen on the main way, five balcony cabins in the optional outside region.

**The nine that go, and what each costs her:**

| Id | Why | What changes in play |
|---|---|---|
| `cp_6_fwd` (deck 6, 40.9 m) | Nothing scares on deck 6 forward; it took deck 5's scares and put her a deck up, 38 m from the stairs | Deck 5 forward's scares (the papers, the breakfast round) come back at the gangway lobby, a flight below |
| `cp_4_aft` (deck 4, 211.6 m) | No scare returns to it | Nothing |
| `cp_officer` (deck 10, 61.6 m) | 20 m from `cp_bridge` in a calm corridor; its door was drawn over the officer who stands there (`amb_officer_10`, 60 m) | Nothing; he stands at a cabin door again |
| `cp_hall_guest`, `cp_balc_guest` (deck 10, 235.6 m) | 20 m from the other cabin of deck 10's aft hallway | A gull at 231 m on the balconies costs 16 m, not 5. The guest, his cabin, his balcony door as a way in and his book stay |
| `cp_chapel` (deck 12, 70.7 m) | No scare returns to it | Nothing |
| `cp_funnel` (the funnel's top) | A gull's hit bumped her down to the stairway's foot and she then came back at the top; a door on an exhaust pipe | Any hit on the stairway, and a fall from the top, come back at the technical door: the climb again |
| `cp_station` (the boat walkway, 128 m) | A crew door in the walkway's glass wall, drawn over the railing | The drill's boat costs about 100 m, not 58: back at the Library (or the Arcade), out to the promenade, up the ladder. Deck 8's balconies reached from the walkway, with no balcony cabin lit yet, come back inside the ship |
| `cp_balcabin` (deck 9's corridor, 151.6 m) | It lit as she walked past the cabin's locked door, in the middle of the corridor's hazards | On the way out every hit in deck 9's corridor comes back at the trunk (up to 48 m, the vacuum and the sprinkler again); on the way back, at one of the two ends |

**Not added (the user):** deck 10's midships hallway, under the pool's hatch, keeps none. She comes back at the pool
attendant's hut above the hatch for three of its four scares, and at deck 9's aft end for the "Do Not Disturb" door at
171.6 m.

**One rule in `closestCheckpoint` (the ship scene): she never comes back behind a door that is shut to her.** Among the
lit checkpoints on her deck and route, leave out any with a wall across the deck between it and where she was, whose
door would not open to her coming from the checkpoint's side (a one-way door not opened yet, a card or a flag she lacks:
`passes()` in `src/progression.js`); with none left on her deck, the nearest deck as now. Found in the running game: hit
by deck 9's aft swinging door (`haz_swing_9a`, 207.6 m) on her first way forward from the cabin, she comes back at
`cp_9_mid` (16.0 m against 16.0), outside the hallway, behind `part-door-9-202` (shut from the lobby's side), and the
only way in again is the balconies. Deck 10's midships scares, once `cp_hall_10a` or `cp_bridge` is lit, are the same
case. A check for it in `region7`.

**The six doors that stay and stand wrong** (nine did; `cp_officer`, `cp_station` and `cp_funnel` go):

| Id | What is wrong | The fix |
|---|---|---|
| `cp_foyer` | The door stands on the Stardust Lounge marquee's gold post (`stardust-entrance`, its post ends about 204.3 m) | About 1 m aft (about 205.3), clear of the post and of the first seat (206.6); prop B |
| `cp_7_aft` | Squeezed between an arcade cabinet (188.3, where `amb_teen` plays) and the claw machine (190.0), a third of a metre each side | One cabinet out or the row spread: a clear metre each side; prop B |
| `cp_library` | White on the dark panelling, a quarter of a metre from the wall's pillar and 0.85 m from the promenade door (`door-deck`, 162.2) | Centred in the gap (about 161.1); prop C. It stays beside the promenade door on purpose |
| `cp_technical` | Wedged between the wall across the deck (164.2) and the wine cabinet (`wine-cabinet-bg`, 165.9), its lit leaf over the cabinet | The cabinet moves aft of the kitchen or goes; half a metre clear each side; prop C |
| `cp_garden` | In the café's window (the run ends about 193.3 m), a wicker table and chairs at its edge (190.3 to 191.3) | The window run ends a pane short, as at `cp_gym`; the table a metre forward; the white crew door stays |
| `cp_9_arrive` | A second white door 1.4 m from the trunk's, the two alike | The trunk's own door carries the lamp (`addCheckpoint(..., { door: null })`), above its arrows' plate as her crew cabin's sign is above its lamp, whichever order reads; it lights as she steps out of the trunk |

`cp_gangway`, `cp_9_mid`, `cp_gym`, `cp_bridge` and the pool's hut were looked at and are right; so are the lamps over
doors drawn already.

**Two props, each with its lit twin, each shown to the user on a screenshot of its two places, shut and lit, before
anything is placed** (`CLAUDE.md`, "Art"). The green lamp over the door is what says checkpoint everywhere; the door is
its place's own:

- **B: a padded theatre door** (dark leather, brass studs, a small round window), for the foyer and the Arcade's night
  blue walls.
- **C: a dark wood service door** (a brass kick plate), for the Library's and Cagney's panelling.

Each on `door-crew`'s frame (29 x 74) so that its placing holds, in full colours as every door of hers; the ajar twin
built from the shut one's frame, the warm light in the gap as `door-crew-ajar` has it (`CLAUDE.md`, "Two states of one
thing share one frame"). `addCheckpoint` takes the door's name already; `lightCheckpoint` sets `door-crew-ajar` for all:
the door's own twin. `tools/check_overlaps.py` knows a door by its picture's name: the new names go in. The white crew
door stays in the corridors and lobbies. (The design session made four tries of a steel locker for the walkway and the
funnel, 4 generations, before those two were dropped: PixelLab map objects `3bfbdd69`, `24fa40fb`, `bfe5b772`,
`16aeb45b`, not used.)

**In the data and the code:** `CHECKPOINTS` in `tools/population.py` loses `cp_6_fwd`, `cp_4_aft`, `cp_station`,
`cp_officer`, `cp_chapel` and `cp_9_arrive`'s own door; `ROOMS` loses `checkpoint=` on `balcabin9` and `guest10`;
`BALCONY_CPS` loses `cp_balc_guest`; `cp_funnel` goes from `src/world/world.js`. The three that took a cabin door's
place (`slot`) give it back by the corridor's rule: look at each. A save that names a checkpoint that is gone starts her
at the start (`initialSpawn`): fine while nothing is saved (`DEV_FRESH`), one line to keep in mind for the release.

**Then:** each of the nineteen looked at enlarged, unlit and lit, with the people of the spot in place;
`tools/check_overlaps.py` lists nothing. The playtests that name what goes or moves: `region4` (`cp_balcabin` as the
card opens the cabin; `cp_9_arrive` by its id still), `region7` (`cp_balc_guest`; the new check), `region8`
(`cp_funnel`, and whatever expects her back at the top), `region9` (`cp_chapel`, `cp_officer`); run those,
`region1` to `region3`, `region6`, `mishaps`, `finale`, `boot`. The documents: `docs/population.md` §2.5 and each
deck's rows, `GAME_DESIGN.md` §5.5 and §6.1.3's "Checkpoints" lines.

**"Let's try" is the user's word: the number is judged in play.** If it is still too many, the next to go, each with
its cost: `cp_gym` (the sauna's steam then costs an 88 m empty walk from the pool's hut), `cp_laundry` (the first vacuum
sends her back to the gangway, past the dog again), `cp_7_aft` (the casino's chips wake her a deck down, in the
Library). Under about eleven on the main way, scares wake her on the wrong deck as a rule.

The audit's pictures and its model of the returns were made by scripts outside the repo (her teleported beside each of
`window.__ship.checkpoints`, `Browser.close_up`; `closestCheckpoint` asked with a given set lit); they are not kept.

## 7f. Part 11: the empty stretches: sixteen obstacles, and a purpose for every end (large; about 80 generations, a guess; added 2026-11-21)

The user, 2026-11-21: "Let's focus on the long corridors that are still underpopulated with obstacles. I want a
proposal of how we would fill the empty stretches with playable obstacles by reusing the current ones (in a smart way,
so that they aren't repeated one after the other), and maybe adding a few new ones." On the proposal of ten: "All of
them". On deck 4's aft checkpoint, which §7e removes and which two of the ten would give a use: "As decided" (it goes).
On the old rule "No person, hazard, errand or reward is used twice" (2026-11-10): **"Drop the rule, it is no longer
relevant, we are doing refinements manually now."**

**What was measured** (from `maps/world.json`, the map and the running game; only what can catch her or must be got
past was counted, not people to look at, checkpoints or things to find):

- **Regions 1 to 3 are the thin part of the main way.** Deck 4 from the climb (145 m) to the stern: 109 m with three
  standing carts. Deck 5 from the forward stairs to the stern: 182 m with the waiter alone, who matters only with a
  tray. Deck 6 inside from the forward cabins to the stage: 184 m with nothing that can catch her.
- **The best gags sit off the main way:** the suitcase, both paper rounds and the breakfast trolley in the forward
  cabins of decks 4 and 5, which the lunch errand never crosses; her tray ride and the "Do Not Disturb" gag in the
  optional hallways; the steam in the optional spa.
- **From region 4 on the game is dense enough**, but for the gym (49 m with the pool's start), the sun deck once the
  old lady has gone, the officers' corridors and the boat walkway (131 m with the drill alone).

**How the ten were chosen** (the design session's own three rules for bringing a thing back; they stand in place of
the dropped rule for this part, and later refinements are the user's, by hand):

1. Never the same thing as the last one she met, counted along her way, across the stairs too.
2. Neighbours never ask for the same move. The moves: hop a thing that stands, hop a thing that moves, time a pulse,
   stop for a tell, get past someone walking.
3. A thing comes back changed in one way: a new partner, a new state of hers (a tray, the cake), or a place that
   gives it a reason.

Every hazard is a class built from a line of data (`tools/population.py`, `src/world/*.js`), so a thing placed anew is
a line, a look and a test, unless said otherwise below. Metres are "about": **each is set against what is built there
first** (the lesson of 2026-11-14), looked at enlarged beside her, and shown to the user before it is tested.

| # | Where | What | From | What is changed, and what the build needs |
|---|---|---|---|---|
| 1 | Deck 4, about 169.6 m, midway between two cabin doors | **The towel stack** (`STACKS`, gag 18) | Deck 9 | Alone here, as the lesson (stop short, it falls in front of her); deck 9 keeps it with the darting vacuum. It stays fallen, as there. Look at the wall behind it (a picture was hidden on deck 9) and at the extinguisher at 173.5 m |
| 2 | Deck 4, 225.5 to 239 m | **A second vacuum** (the map's `vacuum`, gag 5) | Deck 4 midships | It patrols the pocket with the stage manager's door (232.5 m): "the vacuum on deck 4 is the test" for the pills (`GAME_DESIGN.md` §6.1.3, region 3), which the first one, at 118 to 143 m, never was. It turns short of the trunk's door (240.6 m), so that stepping out of the trunk is never a hit. The cart at 220 m and the prop cart at 224 m bound its forward end: see that it stops short of them |
| 3 | Deck 5, Shore excursions, 126.5 to 136.5 m | **A second runaway suitcase** (`ROLLERS`, gags 6a to 6c) | Deck 4 forward | Between the trunk's door (124.9 m) and the reservations desk (137.5 m, her flag at 140.7 m), clear of both. The first time it is met with the lunch in her hands. **Measure first whether a tray's low hop clears it:** if not, the lunch by deck 5 has no way past and the lane is cut so that it leaves her a gap, or the user is told |
| 4 | Deck 5, the Seven Seas, three lots between 214 and 240 m | **Plates and trays Bumbot knocked down** (`TRAYS`, gag 3: she rides one off) | Decks 8 and 10 | ~~There only from near-catch 1 (`flag:bb1`: his way forward out of the restaurant)~~ **There from the start** (the second round, below: her first walk in had nothing; his mess on his way in to the lunch) until the lunch is delivered. **The user was asked whether a trail of his mess reads as a hint to the cat** and let it stand ("Write it"); if in play it does read so, back to `flag:bb1`. No door behind them (`Trays.door()` may be nothing already). Each lot under two metres, between the tables, clear of the three tangerines that roll from the bowl. With the lunch in her hands a hop clears them; landed on, a spill and the pass again. Needs: `until` on a `TRAYS` entry |
| 5 | Deck 6, Bliss, about 113.2 to 114.8 m | (**TAKEN OUT 2026-12-15**, the user: the old couple at the twist in its place, the decisions log.) **The DJ's fog machine: a puff every few seconds** (`Steam`, gag 17) | The sauna | Region 2's first timed obstacle, the DJ at his booth (`amb_dj`) its cause. Clear by a metre and a half of the promenade door (111 m), the dance floor's spot (117.2 m, where she stands still three seconds) and the trunk's door (118 m). Needs: a second steam in the data (`bow.steam` is one today); **a small fog machine on the floor, generated (1 or 2), as what it comes out of**, the sauna's hiss and wisps as its tell; drawn only while she is on deck 6 (the lesson of 2026-11-20 on effects seen through the hull) |
| 6 | The boat walkway, about 160 and 181 m | **Two gulls on its rail, and the balconies' gusts reaching down to it** (`PERCH`, gag 20; `GUSTS`) | The balconies | The second sits five metres from the boat drill (186 m): waiting out the boat is what a gull punishes. Needs: a perch at the walkway's rail (the data takes balcony decks today); the gusts' band down to the walkway's floor; **a tell that can be seen there** (the balconies' is their towels: the boats' covers or the drill's rope flapping, a line drawn in code) |
| 7 | Deck 12, the sun deck, 112 to 144 m | **Gusts** (`Gusts`, as `TERRACE`) | The aft terrace | The jump over the old lady's sunbed (128.5 m) must be timed; after the horn a gust rocks the cake unless she stands still. Two towels on the sunbeds and the palm (114 m) as the tell. Needs: `SWAY` in `src/world/carry.js` given a `gust` (moving in one adds to the wobble; standing still adds nothing), to be tuned in play; only while she is on deck 12 |
| 8 | Deck 11, the gym, 91 to 96 m | **A gym ball rolling with the ship** (`ROLLERS` with a picture of its own) | The suitcase's code | New picture: a gym ball about 30 px, generated (about 5 with tries), turned as it rolls. Between the socks' rack (89.2 m) and the bench (97.1 m). Its hit is a scenario of its own (`MISHAPS.gymball`): "Bumped", the built sit-down, no ride, until a gag is wanted |
| 9 | Deck 10, the officers' corridor, about 52 to 56 m, a cabin door's slot | **The night watch asleep: a "Do Not Disturb" door with his tray outside** (`DND`, `TRAYS`, gags 23 and 3) | Decks 8 to 10 | Both gags on the way to the bridge. Needs one person, an officer in pyjamas, a sleep mask pushed up (a pro character in the cast's style, the drill's officer; about 15 with what the other `dnd_*` people have). Clear of the officer's walk (`amb_officer_10`, about 60 m) and of the cabin door `cp_officer` gives back (§7e) |
| 10 | Deck 7, the Art Gallery, 132 to 148 m | **BUILT 2026-11-28, approved:** two generated art handlers carry a lighthouse painting 134.2 to 145.5 m, set it down and rest at each end; her cry sets it down; bumped into or landed on, they drop it and she sits dizzy (28: the user's simplification of the framing gag, turned down in play); a well-timed hop clears it; `region3.painting`. **New: two handlers carrying a large framed painting to and fro** | None | Region 3's one walker. They carry it along her lane and set it against the wall at each end for a few seconds, wiping their brows: then the way is free. Her cry sets it down at once. Run into while they walk: **she goes through the canvas**, head and arms out of the picture, the frame round her; she staggers and sits; they look at each other. Then her checkpoint; they fetch another. About 50 generations, a guess (the two with the painting made together, their walk, setting down and picking up, their look; her gag). **Built last, a plain version first:** a rough of the shot over a real screenshot and the walk with stand-in art are shown to the user before any art is made (the intro's lesson) |

**Built 2026-11-26 (1 to 4, approved in play; `docs/progress-decisions.md`):** 1 as planned, the cabin doors beside a
towel stack 8 px nearer to it and its heap over them (the user: it read as "obscured by the door"); 2 as planned; **3 in
deck 5's atrium (93.4 to 97 m, by Guest Services), only once the lunch is delivered, and red** (a tray's low hop does not
clear it, the lunch's way is the whole deck; the user: a suitcase belongs in a cabin corridor or the atrium; "Make two
suitcases different colors"); 4 as planned, at 219.4, 226.8 and 236.4 m.
**5 built 2026-11-26:** at the DJ booth's front (120.05 m; the plan's spot is the lounge's table), the user's choice of
place and of the machine (a generated side view), every 3.8 s, a puff of 0.8 m short of the trunk's door; and Bliss's
props in their own colours (the user), its doors still pulsing (`src/highlight.js`).
**6 built 2026-11-26:** the two gulls at 165.4 and 181 m (in the gaps between the boats), going up the moment she is within
reach and diving within 1.6 m of their rail (the user); **no gusts on the walkway** (the user: "No gusts there"). With it,
the lifeboat she enters moved to the second red boat (155.6 m; the user).
**7 built 2026-11-26:** the sun deck's gusts as planned, the towels muted and under the stair core's door (the user); no
palm sway; on foot a gust does nothing, the user's "Keep as is" (the hop drifts, the cake wobbles while she moves).
**8 built 2026-11-26:** two balls, not one (the user: purple in front of the bikes, 90.6 to 94.2 m; blue aft of the yoga
rack, 96.3 to 99.3 m), 24 px, generated, their lines turning by rule with the light still; at her front she trips
forward onto her belly (25a), at her back she sits (25b) (the user). With it her sit-down 2 px lower everywhere and the
gym's runner in front of her treadmill (the user).
**9 built 2026-11-26:** his door at 45.6 m, the last before the bridge, his tray just aft of it (the user; the plan's
53.6 m is in the officer's trolley walk); the night watch in his uniform shirt over pyjama trousers (the user's choice
of two; the first read as deck 10's sleeper). With it the bridge's sign 2 px up and the corridors' carts under the
walkers (the user).
**The second round's first batch built 2026-11-27 (approved):** 11, the gallery's three browsers (the queue's passengers
with their plates edited out, each walking to and fro, out of step); 13, the balcony's lamp at 224.8 m; 15, deck 9's
robot 30.5 to 50 m, the officer moved aft; **16 dropped** (no room by the kids' pool, the user); P4 by cabin 9245, P5 on the
forward terrace, P6 on the kids' table behind the fort; Splash Academy's fort made again as a pillow castle with a
crawl tube through each tower, its openings layered as the shaft's mouth (the user's four rounds). Next: 12, P1, 14, 10.
**Splash Academy's kids made again 2026-11-27 (approved):** the toddlers and the counsellor out; the pillow siege over
the castle (the knight and the king; gag 26 with the pillow on her head) and tag aft of it (27, no butterflies).
**The fifteenth book** on Splash Academy's bookshelf (`BOOKS` 15): its title, author, text and cover the user's, to come.
On the way home (the user's): the castle taken down with the king and the knight asleep on it, book 15 hers with Bumbot
in her arms; the room's tables, teddy and toy box (seen from the side) mended.

**The moves in the order she meets them, where two or more stand on one walk:** deck 4 going aft: the lead (hop), the
first vacuum (moving), the towels (stop), the cart (hop), the stairs, the second vacuum (moving). Deck 5 going aft:
the suitcase (moving), the waiter (walker), the plates (hop).

**Where a hit sends her back, with §7e's nineteen** (the user: "As decided"; no checkpoint is added or kept for these):

- 1 and 2: the gangway's door (72 m), about 100 and 155 m back, past the dog and the first vacuum; from region 4 the
  laundry's door (112 m). In region 3 a hit by the second vacuum is the long walk aft again with the pills (since 2026-11-26 a load in her hands: the hit spills the bottle and a fresh one waits on his shelf). This is
  the cost the user took.
- 3: the gangway's door, a deck down and up the forward stairs, about 65 m; once it is lit, the Library's.
- 4: with the lunch in her hands, a spill and the pass, at most 35 m; without, the gangway.
- 5: the Library's door (45 m) once she has been there; before, the gangway, two decks down.
- 6: as the drill's hit today; with a tangerine on her the gull takes one and she keeps her place.
- 7: no hit; a cake gone over is fetched again at Cagney's.
- 8: the gym's door, ten metres.
- 9: the gym's door a deck up by the forward stairs; once lit, the bridge's.
- 10: the Arcade's door (189 m), which she has passed on her way from the balcony.

### The second round: every long run its obstacles, every end its purpose (the user, 2026-11-21)

Asked next to check the ends of all the long corridors ("whether reaching every end benefits the player. Whether it is
part of a route that must be taken, or whether the end holds something else valuable"), the design session found
eleven ends that held nothing and proposed leaving most. The user: **"First of all, your plan has to account for
already planned things that are not built yet. Plan with them in mind, like they are in the game. Second of all, I do
not agree leaving empty ends. Every long corridor run has to have obstacles (you already planned it) and a purpose."**
On the adjusted plan: "Write it".

**Counted as in the game:** the ten above, the five look-outs (§5 3.1), his four things and books 11 to 14 (§4 2.1),
the three deliveries (§5 3.2), the tangerines' seats (§7d), the nineteen checkpoints (§7e). A run is a walk of thirty
metres or more between stairs or to an end.

**Six runs still had no obstacle:**

| # | Where | What | From | What the build needs |
|---|---|---|---|---|
| 11 | Deck 6, the Photo Gallery, 150 to 159 m | **A crowd shuffling along the photo wall**, looking for their pictures: bodies to hop at the gaps (`QUEUES`) | The buffet queue | Three or four of the queue's own people (the same passengers, a day earlier; no art). No trays in their hands if their clips allow it: look. They hold her back and never hit; a hop at a gap |
| 12 | Deck 6, the theatre's aisle, about 224 to 229 m | **Moved 2026-12-05 to the Stardust balcony's first seat, deck 7, 204.2 m (the user's); his first tip 1 s after she is near, the next 6 to 9 s after each spill is gone, the woman's the same; the same cup rolls on the balcony too, 234.5 to 238 m (`haz_cup_7`).** **BUILT 2026-11-27, approved:** his clip `tip`, the `Popcorn` mover, `mishaps.popcorn`; the slip's fall now slides first, here and on the chips (`slide` on scenario 1). **Popcorn spilled now and then by the man with the tub** (`amb_audience_3`, 226.5 m): a slip (`Spill`, scenario 1) | The casino's chips | `Spill` with the chips' colours changed and its tell from him, not a machine's lights (a rustle and his tub tipping: a clip of his, about 3 generations, shown first). Standing still or hopped, nothing, as the chips |
| 13 | Deck 7, the Stardust balcony, about 225 m | **TAKEN OUT 2026-12-05** (the user: "That particular lamp doesn't make any sense there. Let's remove it completely"). **A second lamp of the stage's rig, swinging over the aisle** after near-catch 3 (`LIGHTS`, gags 12a and 12b) | The stage's light | A line of data with `flag:bb3`; out of step with the stage's. Clear of the seats' people and of the diary's seat (242.2 m); what it hangs from looked at |
| 14 | Deck 8 forward, 70 to 73 m, by the party cabin's door (72 m) | **BUILT 2026-11-28, approved:** eleven generated balloons on the floor (`Balloons`, `BALLOON_DRIFT`), wading only by one still lying, a hop pops one, gone after the catch; every balloon of the party in the same art, the bunch tied to the door handle's lever; `region5.balloons`. **New, small: the birthday party's balloons drifted across the corridor.** She wades through them, slowed, they bob aside and one may pop; no fright | None | A few balloons, generated (about 3); a small class (they are pushed by her, bob back, slow her while she is among them, as the ball pit does). **Gone by the evening of the catch** (`until flag:catch`): the walk home with Bumbot is not slowed. Deck 8 forward was agreed calm ("no hazards, no people"): it has no fright still |
| 15 | Deck 9 forward, 30 to 70 m | **A second delivery robot, bringing the officers' coffee**: it stops and beeps in her way, she rides on its top (`ROBOTS`) | Deck 6 forward | A line of data. It turns short of the gold door (74 m) and of the corridor's end, where book 14 and the captain's door are; clear of the officer's walk (`amb_officer_9`) |
| 16 | Deck 12, the kids' pool, about 60 m | **A stack of pool towels** (`STACKS`, gag 18) | Decks 4 and 9 | A line of data; on the open deck, clear of the slide (62.3 m) and the pool's rims; it stays fallen. Drawn only while she is on deck 12 |

**Six ends still had no purpose:**

| # | The end | Its purpose now | What the build needs |
|---|---|---|---|
| P1 | The promenade aft of its last door (186 m): 45 m with the jogger's turn and a gull | **BUILT 2026-11-28, approved:** the ladder at 208.7 m, folded up until let down from the walkway (`ladder_aft`); the rope ("MAINTENANCE": she is crew, the user) at 211.67 m, short of the enclosed end's wall (212.2 m), the jogger turning at 210.6; the walkway's last column under deck 8's partition (219.23 m); `region2.aftladder`. **A ladder at about 210 m up to the boat walkway beyond the drill, its gate unlatched only from above:** once she has passed the drill, it is the way round it (the user's own test for a ladder, 2026-11-15: "a smart shortcut ... opened once that path is complete at least once"; `docs/plan-three-uses.md` §4.6 had found no place for one). **The last 19 m (212 to 231 m), where she is hidden behind the ship's side (the audit's V5), are chained off** | The gate's ladder again (`ladders`, a lock that opens from the top); a chain or rope across at 212 m, the jogger's turn and the lane's sign (213.6 m) kept clear. The forward enclosed end stays (11 m past its door) |
| P2 | Deck 12, the Spinnaker's balcony (31 to 44 m) | **Look-out 4 moves here from deck 9's corridor end:** forward over the bow from the top of the ship. Deck 9's end keeps book 14 and the captain's door | §5 3.1's row 4. **She must be seen there** (the audit's V4: she is a pale figure cut off at the thighs behind the windscreen's glass): she and the balcony's things drawn in front of the glass. **Built 2026-11-23 (look-out 4); the glass left in front of her: the user, shown her drawn in front of it, "Leave as it is"** |
| P3 | Deck 10's balcony row, its forward end (62.9 m) | **His sleep mask** (§4 2.1, 14: "the far balcony") on the first balcony's sunbed. Deck 9's forward balconies are then the climb between deck 8's photo slot (74.9 m) and it | The place of a thing not yet placed. **Built 2026-11-21** (§4 2.1, 14) |
| P4 | Deck 9 aft, the last 19 m | **Its tangerine (`tan_9_aft`) moves from 230 m to the last cabin door, about 246 m**, on §7d's tray on a stand; **the pillow delivery (§5 3.2, 3) ends at that cabin** | Two lines of data; the cart at 230 m stays as an obstacle |
| P5 | Deck 8 forward, past her cabin (21 to 41 m, and the forward terrace) | **Its tangerine (`tan_8_fwd`, §7d's 11) moves from 49.3 m to a table on the forward terrace** | A table for it out there (a balcony table is a seat §7d allows); looked at with the terrace's stairs and U11 in mind |
| P6 | Deck 7, behind the pillow fort (21.4 to 31 m): a crawl to a shut door | **Splash Academy's snack table and its tangerine (`tan_7_splash`) move there from 41.2 m**, to about 27 m, by the counsellor | The table and the tangerine moved, clear of the counsellor (30.1 m) and of the mooring deck's door; the way home after the catch not blocked |

**Three tangerines move; the number stays 56** (§12 had "leave their number and their location unchanged": the user
saw the three moves and wrote "Write it").

**Ends that needed no change:** the walkway's forward end (its end wall, 100.2 m, is the climb straight up to deck 8's
balcony with the tangerine) and its aft end (book 11, and the climb to deck 8 aft's ajar door); deck 10 aft (the
guest's door is 11 m from the end); deck 4 aft, the Great Outdoors' stern, the Stardust balcony and deck 5 forward
(a look-out each, three with a thing to find); deck 8 aft (its tangerine 5 m from the end); Magnum's and the two
restaurants behind the flares (inside runs that have obstacles and lead on; the piñata is there).

**What this overrides:** the list "left empty by choice" (`docs/plan-three-uses.md` §4.6: the aft ends of decks 9 and
10, Magnum's, the Spinnaker's balcony, behind the flares) is gone, and §8's line on it with it; deck 8 forward is no
longer bare; U10 (V4 and V5, "Leave as they are for now") is answered for the Spinnaker's balcony (she is drawn in
front of the glass) and for the promenade's aft end (closed off); the first round's "left alone" below.

~~**Left alone:** by the user's earlier word Magnum's, the aft ends of decks 9 and 10, the Spinnaker's balcony, behind
the flares, and deck 8 forward (home); by the design session's judgment the Library, the theatre's aisle before the
stage's scene, deck 9's officers' corridor and deck 6's forward cabins, where the robot's ride is the play.~~ (The
first round's; the second round fills them, but for the Library, which lies inside deck 6's run with the fog and the
crowd, and deck 6's forward cabins, where the robot is the obstacle. **Filled since 2026-12-02: this part's last subsection, "Deck 6 forward of the trunk".**) No more sprinklers, swinging doors or standing
carts: there are five, six and nine.

**The order:** 1 to 7, then 8, then 9; then 11 to 13, 15, 16 and P3 to P6 (lines of data); then P2, P1, 14; 10 last.
If the date presses, what is unbuilt is said to the user; the design session would drop the balloons (14) and the
ladder (P1) first.

**Tests:** a case in `mishaps` for each new thing that can hit her (the stack, the second vacuum, the second
suitcase, the plates, the fog, a walkway gull, the gym ball, the night watch's door and tray, the painting), each with
none on her and with two; `deck4`, `vacuum`, `region1` (the lunch carried by deck 4 and by deck 5 must still be
possible), `region2` (Bliss), `region3` (the pills, the gallery), `region6` (the gym), `region7` (the walkway),
`region8` and `region9` (the sun deck: the old lady's jump, the cake), `pocket`, `boot`; a start place for each new
spot (`docs/start-links.md`). `tools/check_overlaps.py` lists nothing; `tools/check_corridors.py`'s numbers given
(today, the longest walk with nothing to do: deck 4 29.6 m, 5 55.2, 6 68.3, 7 82.1, 8 40.1, 9 64.6, 10 56.4, 11
47.4, 12 44.0). **For the second round:** `mishaps` cases for the popcorn, the balcony's lamp and the pool's towel
stack; `region2` (the gallery's crowd; the ladder's gate from below and from above), `region3` (the aisle, the
balcony), `region5` (the balloons; the terrace's tangerine), `region7` (the mask; deck 9 aft's tangerine and the
pillows' cabin), `region9` (the robot, the towels, the look-out on the Spinnaker's balcony, the snack table behind the
fort), `finale` (the walk home: no balloons, the fort's place), the scenarios that pick the three tangerines up by id.

**The documents:** `GAME_DESIGN.md` §5.8, §6.1.2 (the rule is marked dropped there, 2026-11-21), §6.1.3's "Hazards"
lines and §6.1.7's table as each is built; `docs/population.md` §2.9, each deck's rows and §4's rules;
`CLAUDE.md`'s table for a new class or option.

**The date:** the design session's guess is about three working days for the first ten (1 to 7 about one, 8 a few
hours, 9 half a day, 10 one) and about two for the second round: five in all. Parts 9 and 10 had taken two of the
roughly five spare days before the 23rd of December; this takes the rest and about two more: the likely end near the
25th, the slow end at New Year's Eve. The user was told before each choice.

The audit's map and panoramas were made by scripts outside the repo (the obstacles' places from `maps/world.json` and
the map; each stretch shot tile by tile through `playtest.Browser`, a deck cut open by `viewOverride`); not kept.

### The third round: the main way of regions 1 to 3 filled, by turns dense and quiet (the user, 2026-11-28; being built from 2026-11-29: `docs/part-11-round-3-log.md`; **deck 5 built and approved 2026-11-29; who is in her way, deck 5 aft and deck 4 built and approved the same day; deck 4 filled 2026-11-30; the fill for the whole ship approved 2026-11-30, this round's last subsection, not built**)

**The user, 2026-11-28, after playing `main` (`e97f678a`) "properly, as a player would, from the start of the game" to
near-catch 3:** "Up to this point (and perhaps, further on, but I stopped playing here), everything feel very much empty.
Given everything that we have implemented according to the plan so far." Asked for "a very thorough and careful analysis
of the current state of the game in terms of engagement, obstacles, things to do, and fun", and the decks filled: "we
have a lot of pieces that are done well, so we can reuse them, or make similar new ones that work along the proven
interactions/ideas." "Later in the plan, I do want to review how we interact with all the filler NPC's that currently
don't do anything. I do want to turn them into obstacles. So take that into consideration." And three conditions:
"1. The current delivery paths are not broken by unpassable obstacles (she cannot jump high when loaded, for example).
2. The interactions and obstacles make sense given the environment they're in. 3. New obstacles, interactions and gag
are welcome, but let's not overdo, because I still have to finish the game and beta-test it until the end of December."

On the proposal (nine things, 17 to 25, and a first few people): **"all"**. On its measure (a thing at least every
15 m): **"I cannot say without playing, but I feel like it can be even denser. With various density of obstacles, also.
And with the obstacles not breaking each other's sequence."** A checkpoint at deck
5's trunk door: "Yes". The laundry cart that stops the lunch on deck 4: "c", left as it is. Writing it here: "ok".

**Later the same day**, of the plan's "crew at work bounce her, passengers only hold her back": **"I would like all of
the passengers bounce her, except for the queue on deck 11."** Of a load among them: "They are already turning away
when she carries something. Check it." (checked, below). The gallery's three too: "Yes". And of deck 11's queue: **"What
if we redecorate the buffet? Put various food stalls there, by the walls, and they would turn with their backs to the
screen in order to inspect the stalls, pick up food dishes for their trays. This is to be implemented randomly, out of
sync between them."** Its flow: "One way, from the stalls to some place where they are dispersed to the sitting tables.
That doesn't necessarily have to be implemented fully, but it should hint somehow and look acceptable." Their trays:
"start with the stop and reach alone". The room: "You decide how to redecorate, based on the general idea." The same
in the gallery: "Yes, they would turn their backs to us while admiring a picture or something like that."

**What was measured** (from `maps/world.json`, the map and the running game, stepped; her run is 136 px a second, her
jump 65 px high and 103 px long at a run, a load's hop 24 px high and 61 px long, all measured in the game):

| The main way | Floor | Can hit her | In her way, no hit | A thing every | Answers E | Pickups | People who do nothing |
|---|---|---|---|---|---|---|---|
| Region 1 by deck 5 (decks 3 to 5) | 230 m | 6 | 1 | 33 m | 12 | 7 | 14 |
| Region 2, deck 6 from the trunk to the Library | 70 m | 0 | 2 | 35 m | 10 | 1 | 3 |
| Region 3 (the theatre, deck 4 aft, deck 7) | 196 m | 7 | 1 | 24 m | 10 | 3 | 14 |
| Region 4, deck 9's corridor | 84 m | 4 | 3 | 12 m | 8 | 2 | 1 |
| Region 6, deck 11 | 146 m | 6 | 2 | 18 m | 10 | 7 | 11 |
| Region 8, deck 12 aft of Champs | 102 m | 4 | 4 | 13 m | 4 | 9 | 18 |
| Region 9, the bow's decks | 245 m | 4 | 5 | 27 m | 6 | 10 | 12 |
| Region 7's hallways (optional) | 309 m | 21 | 4 | 12 m | 18 | 5 | 0 |

- **The first walk:** from the cart on deck 4 (90 m) to the waiter (170 m on deck 5) she runs 125 m, about
  44 s, with nothing in her way. From her door to the stage by the shortest way (the lunch by deck 5) it is about 570 m,
  3 min 20 s at a run, and 15 meetings with an obstacle, eight of them the waiter and the three lots of plates met twice.
- **The parts that feel right have a thing every 12 or 13 m** (deck 9's corridor, the hallways, deck 12 aft); regions 1
  to 3 have one every 24 to 35 m. `docs/population.md` §4 asked "a beat every 8-12 m" of the cabin corridors; the public
  rooms (the atrium, the desks, the restaurants, the shops, the Library, the theatre) were never held to it: their
  tables, desks and seats are all background, and nothing stands in her lane.
- **Of this part's 22 things, three lie on the first walk to the stage** (the plates, the gallery's browsers, the
  popcorn): the red suitcase comes only once the lunch is delivered, the fog is 5 m forward of where she comes up, the
  towel stack and the second vacuum are on deck 4 aft.
- **People:** 137 are placed; 98 neither move, nor want anything, nor can be bumped into (46 of them still pictures).
  Six walk; three of those can be bumped (the porter, the waiter, the jogger).
- **Doors:** every wall across a deck has a door she opens with E (`useBulkheadDoor`): nine on the first walk before
  near-catch 1 (deck 4's at 82 and 74 m; deck 5's at 82, 102, 110, 150, 168, 194 and 202 m). Each is a place she stands
  still: nothing of this round is within 1.5 m of one.
- **A delivery's way cut, found by the way:** with the lunch in her hands the feather's laundry cart on deck 4
  (144.9 m, 41 px tall) cannot be passed, 20 tries of 20, both ways; hands free she clears it. No playtest walks the
  lunch along deck 4. **The user: "c"**, left as it is: the lunch goes by deck 5, or down the forward or the midship
  stairs. (`GAME_DESIGN.md` §6.1.3 still says "the length of deck 5 or deck 4": to be put right with this round.)
- **PixelLab:** 7,861.6 generations left on 2026-11-28 (`get_balance`), the cycle refilled on 2026-12-24.

**What this round is:** eight of the nine things the user took (24 went, below), seven more small ones, three of the
people given a way of being in hers, the gallery's three made over (33), deck 11's buffet with its stalls (34), one
checkpoint and two checks. All on the way she must walk in regions 1 to 3, but 25 on deck 10 and 34 on deck 11. From region 4 on nothing more is planned until the user has played that far and the people
are reviewed: what is thin there is rooms of people again (the Garden Cafe, Champs, the Spinnaker, Entourage, the spa).

**The measure, three rules.**

1. **By turns** (the user: "various density"). A walk is made of three kinds of stretch, never two of a kind running:
   **a rush**, three things or more within 20 m, 3 to 8 m apart; **a steady stretch**, one thing every 10 to 14 m; **a
   breath**, 14 to 26 m with nothing in her way and something to take, read or open, after every rush and before every
   scene. Over a whole deck about a thing every 12 m, as deck 9's corridor has. The first round's three rules stand:
   never the same thing as the last one she met, neighbours never the same move, a thing comes back changed in one way.

   **Replaced 2026-11-30 (the user: "Ok"):** a thing every 8 to 10 m, in clusters; nothing free for more than 13 m, or
   16 m at a stairs' lobby, a hall with a checkpoint, or before a near-catch. A thing every 14 m with breaths up to 26 m,
   built so on deck 5, read as "still long empty stretches" (this round's last subsection).
2. **No thing breaks another's sequence** (the user). Each thing has **a span**: the floor its body or its lane takes,
   the floor where its tell reaches her, and the floor its gag runs over while she is on the screen (the table below,
   from the code's own numbers). **Two spans never lie over the same floor at the same time**, a pair made together and
   named excepted (deck 9's vacuum and towel stack). Nothing that moves leaves its span; a walker's round holds no other
   obstacle. **1.5 m clear of every door across the deck and of every place she stands still** (an E, a close-up, a
   stairs' head, a lift); **2 m of a door she steps out of** (a checkpoint, a trunk). A near-catch's floor, from its line
   to his way out, is the scene's alone.

   **Loosened 2026-11-29 (the user).** The measure, run on the ship as built, found 62 spots that this rule would not
   pass (a vacuum at a trunk's door, a sprinkler by a door that flies open, the gulls with the kid's water pistol, a
   hazard beside who it belongs to). The user: "All these examples that you found are actually good examples for the places where the gameplay feels engaging and not empty". Asked how the round should
   treat closeness: **"Loosen it"**. So **only a real break is a fault:** a gag that carries her into another thing (a
   ride on a tray or a vacuum, 5.5 m), a thing on a near-catch's floor, a load that cannot pass (rule 3). **Two spans
   over the same floor, and a span by a door or by a place she presses E, are a choice,** no longer something to keep
   clear of: the metres in the table below stand as they are, and each walk's preview may propose a thing nearer a door
   or two things as a pair, each shown for the user's word. The 62 are left as they are.
3. **A load passes** (the user's first condition). Every thing on a way walked with a load is one a load gets by: a
   standing thing no taller than 25 px with a flat top (she lands on it, as on the carts); a low thing a load's hop
   clears (16 px tall and 23 px long at the most, or 12 px and 28 px); a thing that pulses, with a gap she can wait out;
   people who let a tray by, or stand aside at "Excuse me!!!"; or a thing that is not there while that load is carried.
   And two things on a load's way are never so near that waiting for one leaves her standing in the other's span.

| A kind of thing | Its span | From |
|---|---|---|
| A standing thing to hop (`SOLIDS`) | 1.1 m each side of its middle: where her jump leaves the floor and comes down | Her jump, measured |
| A lot of plates or trays (`TRAYS`) | Its 1.4 m; and 5.5 m each way free of people and of anything taller than itself: her ride on a tray leaves the screen | `GAGS.tray` |
| A vacuum, on its round or darting | Its lane, its reach (2 m) and its dart (2 m); 5.5 m beyond, as the trays | `GAGS.vacuum`, `DARTERS` |
| A thing that rolls (a suitcase, a ball, the car, the stool) | Its lane and 0.5 m each end: her ride or her fall ends inside it | `ROLLERS` |
| A slip (the chips, the popcorn, the wet floor) | Its patch and 0.5 m each side: she slides 0.3 s | `MISHAP_SCENES` 1 |
| A puff (the steam, the fog, the perfume) | Its reach and 1 m each side: the gag stands where it caught her | `GAGS.steam` |
| A flare | Its reach (1.6 m) and 1 m each side: she jumps back 44 px. And 3 m each side with no other obstacle: her coming is read there (0.9 s and 0.13 s at her run) | `GAGS.flare`, `FLARE` |
| A sprinkler | Its rain (2 m) and 2 m the way she came: she squelches back 60 px | `GAGS.sprinkler` |
| A towel stack | 2.1 m each side: its wobble's reach, its heap | `TOWELS` |
| A swinging door | 3 m on the side it opens: its reach | `SWINGDOORS` |
| A flash | Its zone: she poses where she stands | `story.flash` |
| People who hold her back (a line, browsers) | Their stretch | `QUEUES` |
| Someone walking who bounces her (the waiter's 10f) | The round and 0.5 m each end | `PEOPLE` `walk`, `touch` |

**(2026-11-30: deck 5's rows below are as first planned; what stands there is the table "Deck 5 as built" in this round's last subsection. Rows N2, N3, 25, 29, 33 and 34 are changed or added to there. The popcorn's metres are put right in rows 30 and N3.)**

**The twenty.** Metres are measured against what is built there today (the doors across the decks, the stairs, the
lifts, the trunks, every E and every pickup) and the whole layout is clear by the rules above; the builder still sets
each against the pieces drawn at its spot, looks at it enlarged beside her, and shows it before it is tested. The spans
are the fourth column. "No hit" is a thing that only stops or slows her; the rest are her gag and her checkpoint.

| # | Where | What | From | Its span, and what stands by it | With a load | What the build needs |
|---|---|---|---|---|---|---|
| 17 | Deck 5, the atrium floor, 88.4 to 90.2 m | **The photographer's flash catches her.** His session at the stairs' foot is a sign and a rope today. Every 6 s his flash goes: between him (87.9 m) and the couple (90.4 m) she stops and strikes her pose for a second, the screen whites. No hit. Until region 3, as he is | The Photo Studio's flash (deck 6) | Its zone. The atrium's stairs' foot (89.5 m) is used only from region 3, when he has gone | Nothing: the studio's flash leaves a load alone (`story.flash`) | `FLASH` a table of two; its tell his camera raised (look at his `idle2`; else a small glow at his flash, 0.7 s). The white only while she is on deck 5 inside (the atrium is open above: the lesson of 2026-11-20). No art |
| 18 | Deck 5, the midship lobby, 103.7 to 105.3 m | **The cleaner's floor is wet.** She mops by the stairs' foot (106.1 m). The strip forward of her shines wet for about 3.5 s, dries for about 3 s, by turns; run onto wet, "Slipped!", the slide, the sit. Standing on it or hopped, nothing. Until region 3, as she is | The casino's chips (scenario 1) on a clock | The strip. The door at 102 m is 1.7 m forward, the midship stairs' head (107 m) 1.7 m aft | She waits for it to dry | A small class on `Spill`'s rule; the shine drawn by rule as the pool deck's puddle (on the floor's face, a darker rim, glints: flat by nature); her mop's stroke its tell; `MISHAPS.mop`; `MOP` in the config, tuned in play. No art |
| 19 | Deck 5, Shore excursions' desk: three, at 116.2, 119.1 and 122.0 m | **A line at the desk.** Three passengers wait for the agent (115.3 m), each with a thing of the day out (a folded brochure, a sun hat, a camera on its strap). **Passengers: they bounce her** (the user): run into, her gag by her side and theirs (below) and her checkpoint. A hop each, 2.9 m apart as the gallery's; her cry turns them aside | The gallery's three (`QUEUES`) | 115.7 to 122.5 m. The trunk's door, a checkpoint now, is 3.2 m aft | They turn their backs and let a load by, as every `QUEUES` person does (checked in the game) | Three new passengers (pro characters in the cast's style, 10 each; a breathing idle each, 3; `check_people.py --heads` before the clips: about 40); a standing line in `Queue` (no shuffle); the bounce (below) |
| 20 | Deck 5, 127.6 to 132.0 m, between the trunk's door and the brochure stand | **A boy's remote-control car.** He stands by the wall map with the controller; the car runs to and fro across her lane at about 2 m a second, a pause at each end. Run into: she trips (25a, 25b: the built falls). Her cry: he starts, the car stands 3 s | The gym balls (the suitcase's code with a picture of its own) | 127.2 to 132.5 m. 2.4 m aft of the trunk's door (stepping out of it is never a hit), 1.5 m short of the brochure stand (book 6, 134 m) | A load's hop clears it: **swept with the lunch before it is placed** (take-offs against the car coming and going, as the porter's hop was; too few, it is slower or lower) | The car at its size, about 16 x 9 px, not Bumbot's toy car (5 to 10); the boy, a pro character, and his thumbs' idle (13); `ROLLERS` with `thing: "car"`: driven, not the ship's roll (a steady pace, a pause, a quick turn); `MISHAPS.car`. A gag of its own only if the user asks |
| 21 | Deck 5, La Cucina, the flame at about 157.6 m by the lady's window table | **Pasta flamed at the table.** A waiter at a small trolley flames pasta in a wheel of cheese; the flare goes up as she comes, with his flourish before it. In it: sooty, blinking, a cough (19, as built) | Teppanyaki's flares, which stay the harder meeting (two, out of step) | The flame 156.8 to 158.4 m, its span 155.8 to 159.4; her coming read from 153.8 and 161.4, nothing else between. The barrel drawn at 157 m moves or goes. La Cucina's photo (154.25 m, late) is 2.5 m from the flame | She waits out the flourish and the flame (a lull of 2.5 s after) | The waiter with his trolley, one picture of the two (pro, 10), his flourish (3 to 5); a line of `FLARES` |
| 22 | Deck 6, the Library, 170.1 to 172.8 m, in front of the bookcase between the first two groups of chairs | **The Library's step stool rolls with the ship**, slowly, a creak at each end. Run into: 25a, 25b | The suitcase's code | 169.9 to 173.0 m: clear by 1.5 m of every chair she can sit in (168.4 and 174.5 m) | No load comes by | The stool at its size, about 16 x 14 px (5); `ROLLERS` with `thing: "stool"`; `MISHAPS.stool` |
| 23 | **BUILT, APPROVED 2026-12-06** (the log's "23: the perfume tester": she at 173.8 m, the counter 173.0 and the perfume display 174.6 swapped round her; one spray, the bottle at arm's length, back at herself, a cloud over her, 28 px each way; caught: the Library dust's cough, 32; as the carton rolls by she holds it and faces us tapping her foot (EK), stopped in front of her it blocks her; `src/world/perfume.js`). Deck 7, Tradewinds, the puff 177.8 to 179.4 m (**2026-12-06: the shopper and her counter moved to the shop's forward end for row 31's carton, she at 173.8 m, the jewellery counter 173.0, the perfume display 174.6 (swapped round her, the user, 2026-12-06: she faces it): the puff's span to be set again; how the carton's ride meets her is settled with this row**, the user: "we'll handle with the lady together") | **The perfume tester.** The shopper at the counter (`amb_shopper`, 177.4 m) tries a scent at arm's length: a puff across her lane about every 4.5 s, her arm going up its tell. In it: her hair a puff, she fans herself and swoons (17, as built) | Bliss's fog machine | 176.8 to 180.4 m. The tangerine at 182.2 m and the carton (31) are clear of it | No load comes by | Her spray clip, the bottle in her fist in every frame (an edit of her stand, then the clip: about 7); `FOG` a table; the puff by rule, pale pink, at her hand's height; a new effect in `src/sfx.js` (a spritz) |
| ~~24~~ | ~~Deck 12, the kids' pool: a kid's cannonball soaks her~~ | **Dropped before it was written here:** she swims through that pool (her mode is `swim` at 60.5 m), so a soaking there says nothing. The proposal had it wrong | | | | |
| 25 | Deck 10 midships, 163.6 m, the door of the cabin being made up | **REPLACED 2026-12-12 by 10F** (the Refinement session's deck 10; the user, of the vacuum and the rack: "Don't we have the falling towels and the vacuum somewhere?", then of three new ideas "10F"): **the bedmaker in her open doorway shaking out a fresh sheet along the corridor**, the cabin being made up taken out ("The cabin serves no purpose anyway. Let's remove it"); caught under it as it starts to fall, she is a ghost under the sheet (43), then her checkpoint; with the tea or in her dash the sheet is folded in her hands ("the blanket should be folded in her hands"), she washed 20% while passable; a tangerine into the sheet tossed into the cabin. BUILT and APPROVED in play on `refine`; `src/world/bedsheet.js`, `tools/build_bedsheet.py`, `?at=sheet10`, `region4.sheet`; 51 generations; the log's section "Deck 10 (the Refinement session)". **A second darting vacuum**, the bedmaker's (`makeup10`): alone here; deck 9's keeps its towel stack | Deck 9's (`DARTERS`) | Its reach and dart, 159.6 to 167.6 m. The sprinkler's rain ends at 157 m, the next "Do Not Disturb" door is at 171.6 m | The tea: **swept with the tea before it is kept** (a hop as it rattles); else it stays in while a load is carried | A line of data; look at how deck 9's sits in its doorway and that this room's door reads the same |
| 26 | Deck 5, the atrium's cafe, about 85.8 m | **A guest's cabin bag lying by the cafe's table.** A hop; no hit | The standing carts | 84.7 to 86.9 m. The cafe's tangerine (83.6 m) before it, the flash's zone 2.3 m after | She lands on it, as on a cart | One picture: a small case lying flat, 14 px tall, a flat top (5); `SOLIDS` |
| 27 | Deck 5, by La Cucina's door, about 146.6 m | **A wine delivery on a hand truck**, two crates. A hop; no hit | The standing carts | 145.5 to 147.7 m. The desk's flags (140.5 m) and the door at 150 m are clear | She lands on it | One picture, no taller than 25 px, a flat top (5); `SOLIDS` |
| 28 | Deck 6, the gift shop, about 129.6 m | **A display basket of rolled beach towels** out in the aisle. A hop; no hit | The standing carts | 128.5 to 130.7 m. 3.3 m aft of the trunk's door she comes out of; the studio's flash 1.2 m after | No load comes by | One picture, 16 px tall (5); `SOLIDS` |
| 29 | Deck 6, the Library, about 178.0 m | **A pile of returned books** waiting to be shelved. A hop, or a step up; no hit | The standing carts | 176.9 to 179.1 m: all the floor the chairs at 175.3 and 180.6 m leave free | No load comes by | One picture, a neat stack with a flat top, 16 px (5); `SOLIDS` |
| 30 | Deck 6, the theatre's aisle, about 233.5 m | **The band's flight case** left in the aisle for the rehearsal. A hop; no hit | The standing carts | 232.4 to 234.6 m. The popcorn's patch is 226.85 to 228.15 m (measured 2026-11-29; this row first had it end at 227.4 m); the trunk's door (240.2 m) and near-catch 3's line (244.1 m) are clear | The pills: she lands on it | One picture, no taller than 25 px (5); `SOLIDS` |
| 31 | Deck 7, Tradewinds, about 183.1 m (**MADE OVER, BUILT and APPROVED 2026-12-06**, on `fill-ship`: the user's try E made wider and higher, 44 x 23 px, on a wheeled cart at **180.5 m**, the shop laid out again round it (the shopper's group to its forward end, she at 173.8 m); **a ride**: every hop onto it rolls it 2.5 m the way of the hop, slowing to a stop, she held standing where she lands until it has almost stopped; its only limits the shop's glass doors at 172 and 186 m, where from its top E opens the door; drawn over the basket's tangerine, which she takes riding over it. `src/world/dolly.js` `Dolly`, `DOLLIES`, `?at=carton7`; `docs/part-11-round-3-log.md`, "31: the duty-free carton") | **A carton of duty-free on a dolly.** A hop; no hit | The standing carts | 182.0 to 184.2 m. 1.8 m short of the door at 186 m, 1.6 m from the puff's span | No load comes by | One picture, 20 px tall (5); `SOLIDS` |
| 32 | **MADE OVER, BUILT, APPROVED 2026-12-07** (`src/world/cocktails.js`, `?at=cork7`, `region3.cocktails`; the user: no footstool; three sitters facing us in the club chairs, one at the forward table 121.2 m, a couple at the aft 125.6 m, and a cocktail waiter walking between the tables who bounces her, his tray onto her head and the glasses shattering, passable while he serves with his back to us, the tangerine rolling past him; the chairs and tables made again bigger, the lamps on them, the paintings 8 px higher: `docs/part-11-round-3-log.md`, "32 made over"). Deck 7, Magnum's, about 123.5 m | ~~**A leather footstool** of the club chairs, out in her way. A hop; no hit~~ | The standing carts | 122.4 to 124.6 m. 4.4 m aft of the trunk's door | No load comes by | One picture, 14 px tall (5); `SOLIDS` |
| N1 | Deck 5, the atrium floor, 93 to 97.5 m | **Two passengers strolling**, each over a stretch of their own (93 to 95.1 and 95.4 to 97.5 m), out of step. **Passengers: they bounce her** (the user); a hop, or a wait for the gap. **Until the lunch is delivered**; then the red suitcase has that floor (93.4 to 97 m), as built | The gallery's browsers (`QUEUES` with `roam`) | 92.5 to 98.0 m. The glass lift (92.2 m) is not used in region 1 | They turn their backs and let a load by | Who: deck 6's couple at the atrium's rail (`amb_couple_6_her`, `amb_couple_6_him`), down on deck 5 until the lunch and at their rail from region 2 on; a walk each (the walking template in skeleton-v3, 3 each; heads checked). `until` on a `QUEUES` entry |
| N2 | Deck 6, the Windjammer, 140 to 147 m | **The barmaid brings cocktails round**, from her bar to the sofa's table and back, a pause at each end. Bumped into: she bounces off her and sits (10f), the tray steadied, as the waiter's | Deck 5's waiter (`walk`, `touch`, `steady`) | 139.5 to 147.5 m. The promenade's door (138 m) and the model ship (149 m) are clear; the bar's tangerine (143 m) is taken in passing | No load comes by | `amb_barman_wj` given the walk: one clip of her with the tray on her raised hand (an edit of her stand, then the clip: about 10; her hand measured in every frame) |
| N3 | Deck 6, the theatre's aisle, 208 to 220 m | **An usher walks the aisle.** Bumped into: 10f, as off the breakfast stewardess with her hands empty | The same | 207.5 to 220.5 m. The foyer's door, a checkpoint, is 2.2 m forward; the popcorn's patch 6.3 m aft (226.85 m on, measured 2026-11-29; this row first had 4.3 m), room to wait in | The pills: "Excuse me!!!" stands her aside for 3 s, or she waits at the foyer for her to turn | Who: the cast's `stewardess` (a figure with `idle` and `walk`, placed nowhere today): look at her first, she must read as an usher; a line of `PEOPLE`. No art if she does |
| 33 | Deck 6, the Photo Gallery, 150.3 to 158.8 m (built) | **The three browsers made over** (the user: "they would turn their backs to us while admiring a picture"). Each walks along the photo wall, stops at a photo with their back to us for 2 to 4.5 s, and walks on, out of step as now. **At a photo they are out of her lane** and she passes in front; **walking, they bounce her** (they held her until now) | Themselves (`haz_gallery`) | Their stretch, as built. The Library's door, a checkpoint, is 2.1 m aft: a hit costs a few steps once it is lit | They turn their backs and let a load by: **checked 2026-11-28**, the pills, the lunch and the tea carried through both ways in 3.1 s, never stopped. No delivery's own way comes here; only the pills can, by a detour | A back view for each (`gallery_a`, `gallery_b`, `gallery_e` have none: an edit of each one's stand, 5 each); the stop at a photo in `Queue`'s `roam`; the bounce (below); `region2`'s checks of them written again |
| 34 | Deck 11, the Garden Cafe, 160 to 183 m (the queue, built) | **BUILT 2026-12-14, approved in play** (the log's "2 and 3, the buffet": the stalls 90 px apart along a tiled wall; a lattice screen at each end in place of the planter; the two diners). **The buffet with its stalls** (the user's idea; the room the plan's to decide). **Five stalls along the wall**, at 169.0, 171.6, 174.2, 176.8 and 179.4 m, under the windows as the three counters stand today, which become three of them (hot dishes, salads, juices); bread and pastry, and fruit and dessert, are new. **One way, aft to forward** (it runs the other way today): the six come out from behind the Ice Cream Bar (181.5 m), a stack of trays on its forward end, walk the stalls, and end at **the seating**: the three tables forward of the stalls (161 to 167.5 m), behind a waist-high planter with its opening at 167.8 m. Through it they go behind the planter and are gone among the tables, where two diners sit with their trays: the hint; nobody is shown sitting down. **At each stall each of them, about six times in ten, stops and turns their back to us for 2 to 4.5 s, reaching at the stall, then walks on: every draw their own, no two in step.** At a stall they are out of her lane and she passes in front; walking, they hold her back: **the one line that only holds** (the user) | Itself (`haz_queue`) | 167.8 to 181.5 m: today's stretch but for 0.6 m. The cold room's door (183.5 m) stays 2 m clear; the cafe's door (160 m) is beyond the seating. **Nobody walks through anybody:** a walker passes in front of whoever stands at a stall and never stops at one that is taken; someone leaves a stall only when no walker is within a metre | The cone and the canister: they turn their backs and let her by, as now | A third way of moving in `Queue` (`stalls`: the stops, the draws from the seeded random, the two rules beside); the five stalls in one style, side-on, after a look at photos of the real Garden Cafe (about 40); the planter, the trays' stack, two seated diners on the room's own chairs (about 20); a reach at the stall from each one's back view (6), or a bob by rule. **A mock-up of the whole screen first**, over a real shot, approved before any of it is built. Their trays do not fill: "start with the stop and reach alone" |

**The walks as they will be, the moves in the order she meets them** (the built things in italics):

- **Deck 5, aft from the forward stairs** (171 m; four things today, twelve then, one every 14 m; nine can hit):
  **a rush, the atrium:** *the cafe's tangerine*, 26 the bag (a hop), 17 the flash (a tell), N1 the two strolling
  (people); 18 the wet floor (a pulse); **steady:** 19 the line (people), the trunk's lamp, 20 the car (a thing that
  moves); **a breath:** *book 6, the desk's flags*, then 27 the wine (a hop); **a set piece:** 21 the flamed pasta (a
  tell); *the waiter's room* (someone walking; the ice swan, the dessert's tangerine); **a breath** of 26 m, the aft
  stairs and the Seven Seas' door; **a rush:** *the three lots of plates*; near-catch 1. Back with the lunch: the
  plates, the waiter, 21 (a wait), 27 (onto it), 20 (a hop), 19 (they let her by), 18 (a wait), N1 (they let her by),
  26 (onto it); 17 asks nothing of a load.
- **Deck 6, aft from the trunk** (125 m; three things today, nine then, one every 14 m; five can hit): 28 the basket (a
  hop), *the studio's flash* (a tell), N2 the barmaid (someone walking), *the browsers* (people); the Library's door;
  **quiet, the Library:** 22 the stool (a thing that moves), 29 the books (a hop), *the reading chairs*; near-catch 2;
  **a breath**, the aft stairs and the foyer; **a rush, the aisle:** N3 the usher (someone walking), *the popcorn* (a
  pulse), 30 the flight case (a hop); near-catch 3, *and the lamp after it*. The barmaid and the browsers (33) are both
  people who bounce her, one after the other: one walks a round with her tray, the three stop at their photos; if in
  play they read as the same move, the barmaid's round is what goes.
- **Deck 7, forward from the aft stairs** (81 m; four things today, seven then, one every 12 m; five can hit): **a
  breath**, the Arcade and its checkpoint; 31 the carton (a hop), 23 the perfume (a pulse); *the casino's chips* (a
  pulse, three) *and its jackpot*; *the painting* (people walking); 32 the footstool (a hop); the trunk.

**The people** (the user's review of the fillers comes later; this is what is settled for it, and what this round
builds of it). **Every passenger bounces her; deck 11's queue alone only holds her back** (the user, 2026-11-28).

- **The bounce:** her gag by her side and by who was moving, the jogger's pictures of her alone: spun like a top (9a),
  shoved onto her belly (9c), bounced off a back (9d, the waiter's 10f); then her checkpoint. Bowled back (9b) plays the
  jogger's own apology: until a passenger has a clip for it, 10f stands in. `MISHAPS.passenger`.
- **With a load they turn their backs and let her by.** Built for every `QUEUES` person (within 62 px of her, any load;
  at her cry too, for 3 s) and checked in the game on 2026-11-28 (33's row). So **a passenger who bounces is a `QUEUES`
  person with the hold swapped for the bounce**, never a `PEOPLE` walker: the porter, the waiter and the jogger spill a
  load. Crew at work stay `PEOPLE` (N2, N3).
- **Her answers**, all built: a hop (swept for each figure, as the porter's was), a wait for the pause or the turn, her
  cry (they stand aside), the dash (she is through, they spin), a tangerine at their feet.
- **Three guards (the user, 2026-11-28, with 33 and 34 as written: "All approved."):** no bump for a second after she steps out of a door, a checkpoint
  or a close-up; a passenger facing her while she stands still stops and turns, so that an E inside a round is no trap;
  no bouncer placed before its hop is swept.
- **The ways a passenger gets in her way, offered for the review:** the stroll (N1); the stop at the wall with the back
  turned, out of her lane meanwhile (33, 34: the user's); a standing line (19); the step back from a wall into her lane,
  with a tell; the turn-about (deck 4's lost tourist); out of a door; a pair to clear in one jump; someone laden (deck
  8's bags lady); a chair pushed back by someone seated. And a person whose doing crosses her lane while they stay put
  (the photographer's flash, the cleaner's mop, the flamed pasta, the perfume; as the DJ's fog, the popcorn,
  Teppanyaki's chefs).

(The proposal's N4, Magnum's barman on a round, went: his way from the bar to the chairs crosses the trunk's door,
which she steps out of; 32 has Magnum's instead.) **Floor kept free for the review** (**gone 2026-11-30:** it was the floor the user found empty, and the review happened inside the fill; no floor is left empty now, this round's last subsection), clear of every span above: deck 5,
111.5 to 115.5 m (the agent at his desk), 159.5 to 164.5 m (La Cucina's aft half) and 203.5 to 218 m (the Seven Seas'
door: the maitre d', a busboy); deck 6, the aisle at 220.5 to 224.8 and 228.3 to 232.4 m; deck 7, Magnum's at 124.3 to
128.5 m and the casino's floor at 155.2 to 165.9 m. Between the Seven Seas' lots of plates nothing tall and nobody: her
ride on a tray runs there. The seated (the diners, the audience, the casino's players) can only answer her, or push a
chair back.

**A checkpoint: the lamp over the midships trunk's door on deck 5** (125.2 m; the user: "Yes"), as deck 9's trunk has
(`"cp_5_trunk": (5, 125.2, "inside", False, "trunk:midships")`): twenty-one places then, 25 as the game counts them.
With 18, 20 and 21 a hit on deck 5 would send her to the gangway on deck 4, up to 85 m and a flight of stairs away,
until the galley's door is lit; and it is the nearest lit door for deck 6's first stretch too, by the same trunk. She
steps out of a door whose card she may not have yet: look at how that reads.

**If it still runs thin after the user's play** ("I cannot say without playing"): the floor kept free above is where
more goes, people first; and a second thing of a kind a deck has only once (a second wet strip out of step with the
first, as deck 9 aft's two sprinklers; a fourth in the line). Nothing more is planned before that play.

**How it is built: `docs/fill-method.md`** (the user, 2026-11-28: "come up with a method to implement this proposal,
step by step. By rechecking yourself and thus minimizing our cycles of back and forth"; and "After each step I will
still have to verify and we will still have to commit and compact the context"): a walk built as one batch, one
preview and one play for each, every measurable thing measured first, a correction mended where it was made and only
offered elsewhere; eleven steps, each ending at the user with a commit, each begun from the log alone. Read it before the first
thing is placed.

**After deck 5's play (the user, 2026-11-29):** "After it, moving aft, there are still long empty stretches. Deck 4,
when I come back with the lunch, is also very empty. If that's not addressed further in our plan, it should be." It
was not: deck 4 is not in this round, and two of deck 5's stretches aft of the car had been kept free for the people's
review. **So a step is added right after deck 5's** ("Plan and build them as a next step after this one, thus pushing
all the following steps in the plan further"): deck 5 aft of the car (15 m from the car to the wine, 11 m from the
flame to the waiter's room, his 23 m room with him alone, 26 m from it to the plates) and deck 4 on the lunch's walk
("at least two ways should still be manageable": the forward stairs' and the midship stairs'). Its things are planned
and previewed as the nine were. And of the people who bounce her beside those who do nothing: "No distinction
between the NPC's that are passable and the NPC's that are not": a way of telling them apart is chosen from mock-ups
after deck 5's step is closed (`docs/part-11-round-3-log.md`, step 2b).

**Those who stand in her way (the user, 2026-11-29).** Of deck 5's people who stood in her lane and did nothing: "I
wanted to turn them into an obstacle ... the cleaning lady, the greeting person at the restaurant, and basically all
who were standing there. Just let's check that this change still doesn't break the routes with loads, or at all."
Checked in the running game before anything was built (`docs/part-11-round-3/standing_proto.py`; the numbers in the
log), then built: the photographer and the lady he photographs (the gentleman who posed with her is gone: "one of the
people, whom he photographs, should go"), the cleaner, the Seven Seas' host. Each is a standing line of one: over their
head she is clear, run into she bounces off (10f), a load near and they turn their back, her cry turns them. Left as
they were: the boy with the remote (his car passes in front of him) and La Cucina's waiter (his pan is beside him).
**On decks 6, 7 and 10 the same holds** (asked: "Yes, but that will need the same checks. Write those to the plan,
we'll do the checks in accordance with their relevant steps"). **So each of those walks' steps begins with these
checks, in the running game, for every person standing in her lane there, and the user is told what they give before
any of them is made an obstacle:**

1. A hop over them hands free, a sweep of take-offs both ways (one person: 40 to 76 px short clears).
2. Two of them near each other, or one by another thing: the pair walked with real keys both ways, every pair of
   take-offs, and with whatever goes off between them (a flash, a puff).
3. One beside a timed floor or a mover: where she lands, in each of its states.
4. Every load whose way they are on, walked past them (they turn their backs within 62 px).
5. What is within a metre and a half of them that she steps out of or stops at: a stairs' head, a lift, a door, a
   checkpoint; and the things on the way from the last checkpoint.
6. Whether their picture can turn its back (a back view), and what they hold or do that a hop over them would go
   through (a flame, a tray).

**Deck 6's step also takes, from the user's play of decks 4 and 5 (2026-11-29, the nine findings in
`docs/part-11-round-3-log.md`):**

- **The promenade's rival holds his net** (`riv_prom`, peering under a boat after region 2): he plays the old `idle`,
  a thinner redraw of him with the net standing by itself in front of his hand. Deck 5's rival at his rope has the new
  one, `idle2` (F2: "The rival here should hold his net, now it just stands in front of him"; of the promenade's:
  "Update the step of the deck 6 in the plan, accordingly"): `idle="idle2"` for `riv_prom`, seen at his spot, then the
  old `idle` clip out of his folder if nobody plays it.
- **The spin is for one who runs into her** (F6: "We agreed that the spin will be played when only someone runs into
  her, or something approximately her size or bigger, moves relatively fast into her. And the lamp in the theater.
  (This rule also applies to the runner on the promenade of deck 6, so the appropriate step in our plan should mention
  that)"). Deck 5's walkers are mended (a passenger run into is the bounce, 10f, however she meets him). **On deck 6:
  the jogger's 9a is for him running at her**; as built, `jogger` in src/world/mishaps.js gives 9a whenever she runs at
  him and he faces her, standing too (`mishaps.jogger`'s own 9a case holds him still): into him standing or slowed she
  bounces off (9d's clip). And every new walker of that walk (the barmaid N2, the usher, the Photo Gallery's three,
  33) is the bounce, never the spin; the Stardust's lamp keeps it (12a).
- **Whoever is in a gag with her keeps their colours through it** (F1, the porter: "Remove the wash from him"; of the
  jogger and the like: "we will have to fix that in all such cases, but they have to be left for their respective
  steps in the plan"): the wash at rest takes a person's `busy` for "out of her way", and a gag sets it. On deck 6 the
  jogger in 9b and 9c (`jogGag`'s `his`); look for any other person a gag or a scene marks `busy` on the deck being
  filled, each step.

**Deck 4 filled (the user, 2026-11-29; the round's step 3b: after the nine findings, before the analysis of decks 4
and 5 and before deck 6; "The plan is approved, update the document").** After playing deck 4 again: "Deck 4 still
feels very much empty, both directions. At the left/forward end there's a washed guy, who serves no purpose. Walking
right, there are long empty stretches, the corridors feel really empty. The next step is to propose a well-thought plan
to fill the deck 4 with variety of engaging obstacles, making it fun to play. Right now it is very boring. We still
need not break any carry paths or progression in any manner. PixelLab generations are welcome. Variety is welcome. For
example, let's make the left/forward end guy an obstacle. Make our first bump into him triggering him showing us some
hint on his map, or suggest other interesting options." **Measured** (the data, the measure, the deck shot end to end
from the running game): the corridor runs 23.3 to 251.3 m; fourteen things in her way, six of them a standing thing to
hop; nothing in her way from 183.1 to 218.9 m (36 m), 146.1 to 167.5 (21 m), 171.7 to 180.9 and 239.2 m to the end; the
first vacuum's round is 25 m and the screen shows 10; a hit anywhere on the deck comes back at the gangway's door
(72 m) until region 4. Loads: the lunch 66.2 to 195.3 m (three ways down), the pills 231.6 to 195.3 m.

**The user's words on the proposal.** To its six questions: "1. T1 2. M2, one secret, but not as obvious as the
feather which we meet on our way in any case. It can be something that's hidden, and not necessarily on the same deck.
3. Good idea, in 4. Both 5. Add one live thing 6. No, all good". Then, of the secret, of 48 (which could not be as
first described) and of the live thing: "I like the Library bookcase idea, but don't show the nook. Circle the book
that opens the nook. Let's take 48b. Yes, let's do the steward restocking minibars as you offered. The plan is
approved, update the document."

| # | Where | What | Its kind (the code reused) | With a load | A hit |
|---|---|---|---|---|---|
| 42 | Deck 4, the forward end, 24.1 to 27.6 m | **The lost tourist looks for his cabin** (`amb_lost`, who stood there washed, walked through). He paces with his map and stops at the cabin door (24.9 m) with his back to us, out of her way; walking, he bounces her; over his head she is clear. **His bump (the user's idea):** she bounces off and sits; he lifts the map and holds it out to her (his clip `show`); its close-up, as a thing found has; then her checkpoint as after any bump (every time since 2026-11-30, the user: "Let him show you the map every time we bump into him. And that will send us to the checkpoint, as in a normal case. Not respawn near him"). **What the map shows (the user): the Library's bookcase with the one book that opens the nook circled; the nook itself is not shown** | `QUEUES` `browse`, `bounce`; `world.closeup`; `down.holds` | None comes here | The bounce (10f); the first time none |
| 43 | Deck 4, 137.5 m, inside the first vacuum's round | **A rail of pressed uniforms** from the laundry, parked in the corridor: she wades through the clothes at half her speed, they swing, drawn in front of her; the vacuum passes under it. Not solid ("Good idea, in") | The balloons' `wading` | Wades, nothing spilt | None of its own; caught wading by the vacuum, its ride |
| 44 | Deck 4, the cabin doors at 151.5 and 155.5 m | **A pillow fight at bedtime:** two kids in pyjamas, each in a cabin's doorway, lob a pillow to each other across her lane. Her cry: both duck | `PillowSiege` without the castle (its own peak and flight), `People.doorway` | She waits for it to land | 26 as built (the pillow on her head, the thrower cheers) |
| 45 | Deck 4, 172.4 to 180.4 m | **A steward behind a pile of towels**, between the trolley (182 m, built) and the cabins: clean ones in, used ones out, so the pile is in his arms both ways. He stops at the doors at 179.5 and 175.5 m with his back to us; walking, he bounces her; no hop over him (his pile) | `QUEUES` `browse` with two stops, `bounce`, no `over` | He turns his back, as every such walker | The bounce (10f) |
| 46 | Deck 4, 189.0 to 189.5 m | **An electrician at a power board** (made over 2026-11-30, the user: "drop this idea. Instead, let's do an electrician working on some power board on the wall in the corridor, same location"; the plumber dropped): the board on the wall above the handrail, its door open; he in front of it with his back to us, his arm working; both washed 20%. Every 3.5 s: the tell 0.8 s (he jerks his hand back, small arcs at the board), the discharge 1.2 s (bolts from the board to the floor and the handrail across 188.3 to 190.2 m), quiet 1.5 s. He never bounces her | `SPRINKLERS` with a person as its tell, the discharge drawn by rule | She waits it out | **The shock, a new gag** ("we're struck with electricity (new gag)"): stiff and trembling, her picture flickering electric blue, down to sit with her hair frizzed and smoking, dizzy |
| 47 | Deck 4, 207.6 to 211.6 m | **A housekeeper in a hurry** (made over 2026-11-30, the user; the half-dressed officer dropped): she runs between the sticker door at 207.6 m and the plain one at 211.6 m with a heap of dirty laundry in her arms both ways; each door opens a little as she reaches it, she turns her back and is in; 2 s later she comes back the same way. A well-timed hop clears her ("The heap ... should not prevent us from hopping over her") | A runner of her own, the corridor's ajar doors | Hop her, or wait for her to go in | The jogger's ("gag should be appropriate (running NPC's)"): head-on 9a, at her back 9c, into hers 9d; she runs on |
| 48 | Deck 4, 212.8 m | **A skateboard left outside a crew cabin's door** ("Let's take 48b"; first proposed as a sailor dozing with his legs across her lane, which cannot be: in the side view all of him is in her lane and no load hops a seated man). Stepped on at a run she rides it off: the trays' ride with another board under her feet. 5.5 m clear each way: the door at 207.7 m is on the wall, the cart's edge is at 218.9 m (since 47 was made over, 2026-11-30, the housekeeper's run ends at the door at 211.6 m, 1.2 m short of it) | `TRAYS` with a base of its own | The load's hop clears it | 3 as built |
| 49 | Deck 4, 85.4 to 87.7 m | **A steward restocks the minibars** ("Add one live thing"; "the steward restocking minibars as you offered"): a crate of water bottles carried between the water on its dolly (84.6 m, built) and the cabin door at 87.7 m, full ones in, empties out; at the door a back to us; walking, the steward bounces her; over the head she is clear | `QUEUES` `browse`, `bounce` | The steward turns away | The bounce (10f) |
| L1, L2 | Deck 4, 125.2 and 240.2 m | **Two checkpoints** ("Both"): the lamp over the midships trunk's door and over the theatre trunk's door, as deck 5's trunk has. Twenty-three places then | `CHECKPOINTS`, `trunk:<name>` | | |

**After it:** twenty-two things over 228 m, one about every 10 m. Going aft from the crew ladder's door: the lead (a
hop), the stairs, the vacuum (a thing that moves) with the lady (people) and the rail (a wade), the pillows (a hop), the
pillow fight (a pulse), the dry store's door, the towel stack (a stop), the steward (someone walking), the trolley (a
hop), the pipe (a pulse), the stairs, the door (a surprise), the skateboard (a ride), the cart (a hop), the second
vacuum, the trunk, the porthole. The lunch's forward and midship ways gain only 49; the aft way gains 46, 45, 44 and
43, each one a load gets by; the pills meet 48 (a hop) and 47 from its safe side. Before she has her cry every one of
them is a hop or a wait. The measure with all of it as if built: no fault (`docs/part-11-round-3/deck4-plan.json`).

**Begun 2026-11-30 by the Implementation session** (worktree `../mysterious_female-deck4`, branch `deck4`; its state in
`docs/part-11-round-3-log.md`, "Deck 4's fill: the build begun"): the preview approved but for 46 and 47 (the plumber's push
and the officer's door, made, their GIFs shown, the user: "we'll do them next"); the choices 47 half dressed, 48 the red
board, 46 the steel pipe; 42's map with deck 6 drawn true; the doors a hand takes things through open a little now (the
papers, the breakfasts, the deliveries). **Built and approved in the game, 2026-11-30 ("All approved")**: 42 to 49 as the table has them (46 and 47 made over), L1 and L2; after the user's play: two racks of uniforms side by side at 137.0 and 138.2 m, deck 4's two vacuums at 100 px/s (from 58, so that one catches her wading), both rolling suitcases at 1.85 m/s, the luggage at 30 m without its beach bag (she stands on the cases' top row), the "SEARCH IN PROGRESS" poster at 56 m taken out, the popups' Й and й built as the books' lettering has them. The measure: deck 4 end to end, 14 things that hit her and 8 in her way, one every 10 m, the longest gap 15.9 m (it was 36). **The checkpoints rethought, built and approved in play 2026-11-30** (below): the step is done.

**The build, by `docs/fill-method.md`:** the look at each spot, the art, one preview stop (each thing in its place at
the game's size, the clips as GIFs, the map's close-up), the build, the checks (each new thing from each side; every
load down each of its ways: `loads`, `loads.midship`, `loads.aft`, `loads.pills`; the measure; the overlaps), the play
with its link. `tools/check_corridors.py` gains deck 4's walk end to end. Art: about 150 generations.

**The step's last part: the checkpoints rethought (the user, 2026-11-29: "Add this to the end of the deck 4 step").**
"I suggest to rethink the checkpoint mechanics. When she runs through a checkpoint, it lights on, turning off the
previous one, thus always switching the checkpoint to the latest lamp she passes. Only one checkpoint can be active
this way. When she carries a load, she does not switch checkpoints. This way, the latest checkpoint she activated
before picking up her load, stays on. When she is free of the load, the basic mechanic instantly becomes active: she
switches to a checkpoint she passes." **Today** every lamp she has passed stays lit and a hit comes back at the nearest
lit one, her deck first (`closestCheckpoint` in the ship scene; §7e's "she never comes back behind a door shut to
her"). **What the change touches, to be looked at in the running game and told to the user before it is built**
(nothing here is decided): the rooms' own checkpoints and the galley's, lit as near-catch 1 ends and not by passing
(`reachCheckpoint`); the regions' own ways back (`respawnFor`); a lamp passed while she rides, falls or is carried
past it; what the save keeps (the lit ones today); the doors shut to her (with one lamp lit, `shutBetween` has nothing
to choose from); a load given away or spilt beside a lamp; and the playtests that count lit lamps or expect a place to
come back to. **Built and approved in play, 2026-11-30**, after the look (the user: "I have a feeling that you
overcomplicate this ... it's supposed to be quite simple"): one checkpoint, the lamp she passed last; every lamp she
passes is hers, the one before put out; with a load in her hands a lamp does nothing; the story's lamps hers the same
way; the bow's way back kept; "the closest" and "never behind a shut door" gone (GAME_DESIGN.md §5.5). Tests: the new
`checkpoints`; `region1` (the lunch handed over forward of the gangway's lamp, passed with it: a hit there brings her
back to the galley, the user's rule), `region4` and `region7` set her lamp as she would have passed it in play;
`region7.shut` gone.

**The user's observations on decks 4 and 5, built and approved in play (2026-11-30;** the round's log, corrections 35 to
44): the lamp over deck 4's midships trunk moved over deck 5's pantry door at 191.5 m; deck 5's walkers, its cleaner, the
Seven Seas' maitre d', Shore excursions' agent and deck 4's tourist take a tangerine thrown to them and eat it (their own
clips, made as the porter's), out of her way meanwhile, the tourist then holding his map out to her (no checkpoint); deck
4's minibar stewardess and towel steward turn their backs to one; every eater washed a little less, the tangerine with
them; 2 s of blinking after a respawn, when nothing touches her. **Next, on the user's word, before anything else: the
layering check** (the user, 2026-11-30: "We need to have some rule how we properly check the layering in all surrounding
cases when we add/change something"; "build the check, but not now. When we finish with my observations, as the next step
in the plan"): `tools/check_layers.py` from the running game, she stood on every deck every few metres, inside, outside,
in the rooms, listing every visible thing drawn over the hull that lies on a deck she is not on or out in the hull, an
allowed list with reasons; it must list nothing, run at the end of every step that adds or moves anything (with
`check_overlaps.py`; `CLAUDE.md`'s rules and the fill method's checks say so); its first run over the whole ship, every
older case shown to the user before it is mended.

**Its first run (2026-11-30), and the step it makes next (the user: "Let's add those to the plan as the next step, pushing
further what comes after").** `tools/check_layers.py` built (uncommitted at first, then with this step): she stood on
every deck every 6 m, on the promenade and the walkway, in every room; 46 things listed, shown to the user with a picture
each, nothing changed (the user: "This check was supposed to serve us further in the plan, not to change anything
built"). **Two are real, and are the next step** ("they have to be fixed properly, but also not breaking how they actually
work and look when we're there"): (1) deck 4's two racks of uniforms (137.0 and 138.2 m, drawn over her layer) seen through
the closed side from deck 5; (2) the party's balloons on deck 8 (about 70 m) seen through it from deck 7. Each kept to its
own deck's cut-away, looked at after from its deck, from the deck above and below, and in its gag. **The rest are the
check's to learn:** the theatre's rival on the lamp (near-catch 3's set, shown 2 s of the scene) appeared only because the
check set the scene off on deck 6 and moved her to deck 7 mid-scene, which play cannot do (she is held there to its end):
the check must not start scenes; from the walkway the open promenade below is outside seen from outside (and the other way
round); deck 11's pool hatch and drain (its own deck's tank), deck 11's open terrace's gull, the funnel's windsock; to
confirm: a dark rectangle at deck 10's forward end (34 m) and a railing's foot at deck 7's stern (254 m). **The check
taught, the same day (the user: "maybe we should update the check taking into consideration the false positives that it
found?"):** by how things are made, not by names: a picture counts if its owner is of an inside place (a corridor's thing,
a person, a mover, a pickup's glint as its pickup's; the outside's never) and the ship's side tile under it is drawn,
closed, at that moment; a spot that sets off a scene is noted and the page loaded again; a shape with nothing drawn is
skipped (the bridge's alarm wash at rest; it lights only at deck 10's own height); allowed only the livery and deck 11's
pool tanks' ladders, hatch and drain (seen while deck 11 is open, never from deck 10). Its list now: the two real cases
alone. Then, once they are mended, it runs empty and goes into the rules (`CLAUDE.md`, the fill method's checks). **Nothing
already approved is changed because the check listed it** (the user, 2026-11-30: "I want an explicit strict rule that forbids automatic fixes based on the check. I have to see it and approve it first"; then: "the fixes that change something that we already approved. It's ok to use the check while building something new, and fix when it finds faults in that whatever we're building. Because in any case, the new thing will be first approved by me, before committed"): such a fault is shown to
the user, with its picture and what a fix would change, and is mended only on the user's word for that fix; its `ALLOWED`
and its rules likewise. A fault in the new thing of the step under way is mended as part of building it. The two mends
above are of approved things: each is shown so before it is made. **Done, 2026-11-30:** the racks and the balloons fade
with their deck's cut-away (`behindShell`), unchanged on their own deck; approved in play ("Approved"); the whole ship's
run lists nothing; the check is in `CLAUDE.md` ("Looking closely", 10) and the fill method's checks. Then taught,
on the user's word ("Yes, teach the check about the popups"): a popup is its speaker's (the figure whose picture holds the
head it hangs from; a "!" set by hand over a head, by the figure under it), so the walkway rival's "!" is the walkway's;
proved both ways (that one not listed; a "!" and a thought cloud over deck 5's host, seen from deck 4, listed). **After it**, as before: the user's word on decks 4 and 5 and their analysis (the
Design session is on it), then step 4.

**The order, and its stops.** (Replaced 2026-11-30 by the order in this round's last subsection.) First the two checks below, so that each thing is checked as it lands. Then deck 5 in the
order she walks it (the lamp, 26, 17, N1, 18, 19, 20, 27, 21), and a stop: the user plays from the start to near-catch
1 and back with the lunch. Then deck 6 (28, N2, 22, 29, N3, 30, and 33), and a stop. Then deck 7 (31, 23, 32) and
deck 10 (25), and a stop. Then deck 11's buffet (34): its mock-up, the user's word, the build, and a stop. Every new picture is shown enlarged and approved before it is placed, as always.

**Tests.** ((1) and (2) are built, 2026-11-29: the method's step 1, with `tools/walk.py`, the strip, the sweep and the recorded walk. By rule 2 as loosened, (1) fails only on a ride into another thing or a thing on a near-catch's floor; overlaps and closeness it lists as notes.) (1) **`tools/check_corridors.py` made the measure:** for each stretch of the main way in the order she
walks it, the things in her way, the gaps, and every pair of spans over the same floor (the table of spans above, by
kind); it must list none. (2) **A playtest that carries a load down its way** (`loads`): she walks, waits and hops as a
player with that load can, and it fails where she is stopped: first the three ways this round touches (the lunch by
deck 5 and by the forward and the midship stairs; the pills; the tea), then the other seven as time allows. (3) A case
in `mishaps` for each new thing that can hit (the wet floor, the car, La Cucina's flare, the stool, the perfume, the
barmaid, the usher, deck 10's vacuum, a passenger's bounce from each side), with none on her and with two; `region1`
(the flash, the line with a tray and without, the two strolling gone after the lunch, the lamp), `region2` (deck 6's), `region3` (deck 7's; the pills past
the usher and over the flight case), `region6` or `region7`, whichever walks deck 10's hallway (its vacuum), `region6` (the buffet: held by one walking, past one at a stall, the cone and the canister let by, nobody through
anybody over a minute of it), `boot`; `tools/check_overlaps.py` lists nothing; a start place for each new spot (`docs/start-links.md`).

**The documents, as each is built:** `GAME_DESIGN.md` §5.5 (the twenty-first checkpoint), §5.8, §6.1.3 (regions 1 to
3's lines; the lunch's way by deck 5), §6.1.7; `docs/population.md` §2.5, §2.9, each deck's rows, and §4's rule with
its measure; `CLAUDE.md`'s table for each new class or option; `docs/progress-decisions.md`.

**The art and the time.** (As guessed on 2026-11-28; decks 5 and 4 alone took about 515 generations and two days: the guess for what is left is in this round's last subsection.) About 225 generations: the buffet about 70, the gallery's three back views 15, the line's three passengers 40, the boy and his car about 20, La
Cucina's waiter about 15, the barmaid's walk 10, the shopper's spray 7, the two strolling 6, seven small pictures and
the stool 5 each. Part 11's first two rounds were built at 25 to 50 minutes a thing, the user's play included: on that
pace the twenty are about two days (the buffet half a day of them), the two checks half a day.

**The date** (the user: "the current ETA is off, I think, the actual progress was faster"). The second round's "likely
end near the 25th" gave part 11 five working days; it took two (26 to 28 November), with the horn's remake, the hull's
top review, the key cards and book 15 beside it. On that pace, a guess: this round two and a half days, part 12 one, the rest of
the people two or three, part 14's small props and pictograms (groups 2 and 3) two, §10's steps two: about ten
working days, content-complete near the 8th to the 10th of December if the days go as the last eleven went, and about
three weeks for the beta. Part 14's venues, walls and architecture (groups 4 to 6) are seven to nine days more: beside
the beta, or cut to what looks wrong.

The audit's scripts (the table of stretches, the layout's check, the marked-up strips of decks 5 to 7) were made
outside the repo; (1) above is what replaces them (built 2026-11-29: `tools/check_corridors.py`, `tools/walk.py`).

### The fill for the whole ship, after decks 4 and 5 (the user, 2026-11-30; approved, nothing of it built)

**The user, 2026-11-30:** "Now, I want you to take the latest main branch and do the analysis that we planned. The decks
4 and 5 are populated. Inspect very thoroughly the work that has been done by the Implementation session in terms of
filling the decks 4 and 5. Cross-reference with your initial design of the fill plan. See, what was
updated/changes/added/removed, where, how and why. Try to apply your findings to the rest of the decks in the fill plan.
Be careful not to break any delivery paths, any near catches, or other sequences that we already approved. Take into
consideration what is planned, including the washie-washie guy. Show me your conclusions and updates to the plan for my
verification, before we update the actual plan." The analysis is in `docs/part-11-round-3-log.md` ("The analysis of
decks 4 and 5, and the fill for the whole ship"), with every answer of the user's in their words. What follows is what
they approved of it ("Approved"). **It replaces this round's rule 1, its floor kept free, its order, its cost and its
date above; the rows it changes are named here.** Nothing of it is built: "We are working on the plan. Any change is
part of the plan, you don't implement anything now".

**What the two decks showed.**

| Walk | Before the round | As this round planned it | Now |
|---|---|---|---|
| Deck 5, her first walk (198 m) | 5 things, one every 40 m, 104 m with nothing | 13, every 15 m, 26 m: "still long empty stretches" | 25, every 8 m, 12.7 m: "All approved" |
| Deck 4 end to end (228 m) | 12 | Not in the round; 14 after step 3, every 16 m, 36 m: "very much empty ... very boring" | 22, every 10 m, 15.9 m: "All approved" |

Eight obstacles and a lamp were planned for the two decks; 27 new obstacles and three lamps stand. About 515
generations (7,861.6 on 28 November, 7,348 on 30 November), against about 90 guessed for deck 5's nine; two days, where
two and a half were guessed for the whole round. What follows from it: (1) the measure was half of what the user
approves; (2) the floor kept free for the people's review was the floor found empty, and the review happened inside the
fill; (3) a person in her lane has one set of answers now; (4) plain things to hop did not answer "boring" (step 3 added
three and deck 4 was "very boring" straight after): live things did; (5) ideas approved in words were replaced once seen
moving (the plumber, the half-dressed officer), their art made; (6) no obstacle broke a load's way or a scene: the
measure, the sweeps and `loads` held; (7) about a third of the user's notes could have been measured first.

**Deck 5 as built** (its rows above are as first planned; deck 4's table above is as built already):

| Planned | Stands | Why |
|---|---|---|
| The lamp over the trunk's door | As planned, and a second over the pantry's aft door (191.5 m) | The user: no lamp from 125 to 250 m |
| 26, the bag, 85.8 m | 84.6 m, the navy one | A cafe table stands at 85.8 m |
| 17, the flash | As planned, its tell a light at his own flash. The photographer and the lady he photographs are obstacles, the gentleman gone | "all who were standing there" |
| N1, two strolling | As planned; their walk at their feet's pace; each eats a tangerine | Corrections 9, 37 |
| 18, the wet floor | As planned; the cleaner an obstacle too, and she eats | The same |
| 19, three in a line at the desk | Four walk the wall of posters and stop at one with their backs to us; the agent who stood there among them; a fourth poster | "I thought they were supposed to walk around and admire the pictures" |
| 20, the car | As planned; turned the way it goes; drawn in front of the boy | "The toy car moves backwards" |
| 27, the wine, 146.6 m | 148.2 m, two crates on a dolly | A palm; the hand truck's 39 px is over a load's hop |
| 21, the flamed pasta | As planned; a pan's flame, every 4 s | It hid the waiter; "Decrease the delay" |
| Nothing | 35: the husband pacing with his phone (134.4 to 137.2 m), his wife and the clerk talking (one hop over the two) | "still long empty stretches" |
| Nothing | 36 the wheel of parmesan (160.6 to 163.4 m), 37 the ice swan's puddle (177 m), 38 the linen dolly (195.2 m); the Seven Seas' host an obstacle (205.3 m) | The same |
| Not in the round | Both paper rounds' stewards are obstacles; the knitter's door a little open; the search poster gone | The play's findings |

**The rules** (the user's words in quotes).

1. **The measure** ("Ok"): over a walk a thing every 8 to 10 m, standing in clusters that almost touch; nothing free
   for more than 13 m, or 16 m at a stairs' lobby, a hall with a checkpoint, or before a near-catch. A delivery's door,
   a checkpoint's door and a place she presses E count as places when a free stretch is measured.
2. **Variety:** at most one plain hop in three; at least two live things on each walk (someone at work with a tell,
   someone walking, a runner, a pair made together).
3. **No floor is left empty** ("This is the point of the plan: for you to design the right fill, and for me to make
   adjustments when I play. Not for you to leave empty spaces to me."): bare floor stays only for the hard reasons listed
   below.
4. **Every corridor end holds something of interest** ("Also, every end of the corridor has to hold something of
   interest. That's why we worked on the tourist with the map. Otherwise, there was no point of running there."): the
   table of ends below.
5. **People, as a basic rule** ("As a basic rule: yes, but I think they have to be checked visually and in the game
   first, while we're progressing with the plan. I expect some exceptions and changes."): they bounce her (10f); they
   turn their backs to a load within 62 px and to her cry; they eat a thrown tangerine (their own clip, made as the
   approved eaters are: a holding pose, then a clip pinned to it), or turn away with full hands; walkers stand 1 px
   lower than their sheet; every stop has its reason in the picture (a door that opens a little, a shelf, a table, a
   rail); in full colour while in her way, washed like the place's props when not. **A kid who is not running only holds
   her** ("If not running, then only hold her. But has to be seen in the game, while we're progressing."). The spin is
   for someone who runs or twirls into her, and the Stardust's lamp.
6. **Whoever already stands in her lane** goes through the six checks above ("Those who stand in her way") first, in the
   running game, and the user is told what they give before anyone is made an obstacle.
7. **New walkers let a load by:** built as the minibar stewardess and the towel steward are (`QUEUES`, `browse`,
   `bounce`), not as the waiter is (`PEOPLE` with a touch, who spills a load). Rows N2 and N3 change so.
8. **A lamp where she arrives.** With one checkpoint, each walk's preview says where each new hit sends her.

**The things, by step.** Each step ends with the user's play in the game. Metres are set against what is drawn there at
the step's look, as always. "As its row" is this round's table above.

| # | Where | What | Its kind (the code reused) | With a load | A hit |
|---|---|---|---|---|---|
| **Deck 6** (**DONE 2026-12-05**, the user: "Deck 6 is done"; then its last leftovers, the Stardust Lounge's portal generated (`tools/build_marquee.py`), the promenade rival's glimpse taken out, the rolling cup 14 px with the user's Paint touches: "deck 6 is done for good"; its forward part built on `fill-ship` and merged) (**BUILT 2026-12-02** from the approved preview, merged; the user's twelve issues D1 to D12 one at a time, D1 to D5 approved and merged, D6 to D8 approved and merged, D9 approved and merged, D10 to the Design session (**planned and approved 2026-12-02: "Deck 6 forward of the trunk" below; M1, M2, 80 to 87, L10 and the robot join this step, which is not closed until they are built**), D11 approved (on `fill-ship`), D12 answered (the detour kept); all twelve approved and merged; **deck 6 not approved: the empty stretch from the fog machine (120.1 m) forward to 20 m is filled first** (planned and approved 2026-12-02: "Deck 6 forward of the trunk" below), then deck 7: `docs/part-11-round-3-log.md`, "Step 5: the user's issues from their play of deck 6") | | | | | |
| L3 | Deck 6, 125.2 m | **A lamp over the midships trunk's door** ("Ok"): she arrives by it, and a bounce on her way to the Library sends her back down to deck 4 or 5 | `CHECKPOINTS`, `trunk:midships` | | |
| 28 | Deck 6, 129.6 m | As its row | | | |
| G (added, built) | Deck 6, the Windjammer, 142.0 to 145.3 m | **The blues guitarist** (the user, 2026-12-01: "In the Windjammer bar, let's add a guitar player"; electric, "Middle-aged bald man, playing hard blues solos"; "Between bar and sofa"): every 6 s his lean back into a solo, then its blast along the floor forward of him: she is blown back (31, her new gag); his cable's floor run tripped her (30; **taken out 2026-12-19**, the user: "It's unclear why I fall there"); she passes in front of him. His audience in the armchairs and on the sofa; the bar and its stools 0.5 m forward. **Built, played and approved 2026-12-01**; placed by the user in the editor | `QUEUES` `haz_guitar_6`, `BLASTS` (`Blaster`) | None comes here | 31 |
| N2 (dropped) | Deck 6, the Windjammer | **The barmaid stays behind her bar** (the user, 2026-12-01: "Drop her round": it crossed the guitarist). Was: | | | |
| N2 (changed) | Deck 6, the Windjammer, 140 to 147 m | **The barmaid** walks between the armchairs' table and the sofa's table, sets a glass down at each with her back to us and takes it on her next visit (the waiter's serve and clear); walking, she bounces her | `QUEUES` `browse`, not `PEOPLE`; her tray: she turns her back to a tangerine | None comes here | The bounce (10f) |
| 33 (added to) | Deck 6, the Photo Gallery | As its row; each of the three eats a tangerine; their walk at their feet's pace (`slide`) | | | |
| 60 | Deck 6, the Library, about 164 m (the bookcases at 163.5 to 166 m) | **The cleaner dusts the shelves:** each time she shakes her feather duster out, a cloud of dust drifts across her lane; her raised arm is its tell; a "Shh!" from down the room | `Sparker`'s kind: a person as the tell, the cloud by rule (pale dust on the Library's dark wall) | None comes here | **The sneeze, a new gag:** a fit of violent coughing standing in the dust, then her checkpoint (the user, 2026-12-02: "Maybe she shouldn't sit after coughing. More sense would make her just violently coughing and then respawning") |
| 22 | Deck 6, the Library, 170.1 to 172.8 m | As its row | | | |
| 59, 29 | Deck 6, the Library, 176 to 181.5 m | **The library assistant shelves the returned books:** 29's pile is hers; she walks between it and the bookcase beside it, her back to us at the shelf; walking, she bounces her. **Her beat ends short of 182 m:** near-catch 2's picture begins at 184.3 m | `QUEUES` `browse`; the pile `SOLIDS` | None comes here | The bounce |
| N3 (changed) | Deck 6, the theatre's aisle, 208 to 220 m | **The usher** stops at the rows where someone sits (212 to 213 m, about 218 m), her torch on the row, her back to us | `QUEUES` `browse` | The pills: she turns her back | The bounce |
| 61 | Deck 6, the aisle, 221 to 224.5 m | **The band's cymbal rolls in the aisle** (the theatre had been left at three: "Ok, leave it. We'll play there and see"; then "Accept all of them") | `ROLLERS`, the wheel's kind: its rings need no turning, a mark is moved round, never redrawn | The pills hop it as it comes (the wheel's `hop`) | 25a, 25b |
| 30 | Deck 6, the aisle, 233.5 m | As its row | | | |
| | Deck 6, the promenade | As written above (the rival's `idle2`, the jogger's 9a only while he runs, his colours in his gags). **Its forward end is looked at here** (the strips shoot only inside) **and given something of interest, or roped off as the aft end is** | | | |
| **Deck 7** | | | | | |
| 31, 23, 32 | Deck 7 | As their rows. The shopper stays out of her way (over her head is into her puff); the puff needs a darker tone on Tradewinds' pale wall | | | |
| 50 | Deck 7, the casino, 157.0 to 164.2 m | **MADE OVER, BUILT, APPROVED 2026-12-07** (`src/world/cards.js`, `?at=chips7`, `region3.cards`; no pit boss, a third walker in a row who bounces her: **the angry poker player**, the cowboy at the card table, 162.4 m: as she comes he shakes, slams the table and his cards fly both ways, then he throws up to three at her, low ones hopped, high ones over her head; every card in the air hits, sticks where it hit and drops off; 36, 37a, 37b; docs/part-11-round-3-log.md, "50 made over"). As planned: **The pit boss** ("Yes") walks between the roulette and the blackjack tables and watches each game with his back to us; walking, he bounces her | `QUEUES` `browse` | No load comes by | The bounce |
| **Deck 9's corridor and deck 8** | | | | | |
| 51 | Deck 9, 121.9 to 128.6 m, the doors at 123.6 and 127.6 m (**BUILT and APPROVED 2026-12-11** on `fill-ship`: `haz_breakfast_9`, as deck 5's, no new art; `?at=service9`, `region4.service`) | **A room-service round:** deck 5's stewardess and trolley (`haz_breakfast_5`) placed again; a hand takes a tray in at each door, which opens a little. **Two doors, not three:** at 131.6 m she would be within the darting vacuum's ride (the measure's `ride`) | `BREAKFASTS` | No load comes here | 10a to 10f as built |
| 52 | Deck 8 forward, 56.8 to 64.5 m (**MADE OVER, BUILT and APPROVED 2026-12-09** on `fill-ship`: the user's JQ, she is swept into the line, a nuisance, no checkpoint; JM three new guests, JR their look, one height; JV the snake at each end; head-on the line turns short of her and walks away her way, she takes the tail; her step her lean over her character's own walk; `src/world/conga.js`, `CONGA`, `CONGAS`, `region5.conga`; about 95 generations; the log's section "52: the conga line") | **The party's conga line:** three kids in paper hats snaking to and fro; they only hold her, no fright ("Ok, let's see when we get there"); gone by the evening of the catch, as the balloons. The drop from the shaft is at 66.2 m, an ordinary shut cabin door at 55.3 m (the sea-view cabin moved to deck 10, 2026-12-03) | `QUEUES` (the hold), `until flag:catch` | None | None |
| **Deck 11** | | | | | |
| 34 | Deck 11, the Garden Cafe, 160 to 196 m | **Built 2026-12-14.** As its row, **in one step with Washie (§7g), one mock-up of the whole room** ("Ok"): its flow begins where he stands (mirrored the same day, forward to aft) | | | |
| 67 | Deck 11, the Sports Bar, 203.5 to 208.5 m (**BUILT 2026-12-15:** the bar made again, closed and open, and its waitress, with the dash and the kick of the user's) | **A waitress collects glasses** between the bar and the shelf under the screen, her back to us at each; walking, she bounces her | `QUEUES` `browse`; full hands: she turns her back to a tangerine | The cone, the canister (which cannot jump), the coffee, the cocktail: she turns away | The bounce |
| 71 | Deck 11, the Great Outdoors, 236.5 m (**BUILT and APPROVED 2026-12-15** on `fill-ship`: `haz_reader_11`, an old lady with a tablet, `src/world/reader11.js`, `?at=reader11`, `region6.reader`; the log's "(5)") | **A reader pushes his chair back** and stands to stretch in her lane, then sits again; his closing book is its tell. A new way of getting in her way; the chair is the game's own, moved by the game | `amb_go_reader`, a clip from his seated picture | None comes there | The bounce |
| **The hallways** (the cabin corridors of decks 8 to 10, midships and aft: "Let's fill them") | | | | | |
| 62 | **BUILT 2026-12-10** (`haz_flamingo_8`, src/world/flamingo.js; the user approved it in play). Deck 8 midships, **153.2** to 157.3 m (past the corridor's towel cart at 152 m, MN), the door at 155.6 m | **A man with a giant inflatable flamingo** fumbles for his key at his door, his back to us; walking, he bounces her; no hop over him. Settled 2026-12-10: a pool dad (MC: trunks, tank top, flip-flops, sunglasses up, a towel over a shoulder) with a classic glossy pink pool flamingo about his height (LZ); at the door he pats his trunks for the card, the flamingo clamped under an arm slips and he hugs it back up, then walks on (MF); her dash: the flamingo bobs and squeaks, he hugs it tighter and glances after her (MI); a tangerine rolls by, nothing (the user: "It just rolls by, no effect"); the bounce about 1 m back, off her feet in a short low arc onto her bottom (LW) | `QUEUES` `browse`, no `over`, as the towel steward | The vase: he turns his back | **A bounce further back than the usual one, the flamingo its cause** (the user, 2026-12-10: "He bounces her further back than a normal bounce (the inflated flamingo is the cause)"); a clip of its own |
| 63 | Deck 9 aft, 233.5 to 241.5 m, the doors at 235.6 and 239.6 m (**BUILT and APPROVED 2026-12-11** on `fill-ship`: `haz_capekid_9`, a new kid, the user's look (the ship's white towel as his cape, goggles up, about 7, the Splash king's size), his dash a spin into a hero pose, a tangerine eaten; `src/world/capekid.js`, `?at=capekid9`, `region4.capekid`; 53 generations, `assets/source/people/capekid-raw/`) | **A kid in a cape "on patrol"**, his ear to each door, his back to us; he only holds her | `QUEUES` `browse`, the hold | The pillows: he turns to the door, and she is not stopped | None |
| 25, 64 | Deck 10 midships, 163.6 m and 164.5 to 166.5 m | **REPLACED 2026-12-12 by 10F** (the Refinement session's deck 10; the user, of the vacuum and the rack: "Don't we have the falling towels and the vacuum somewhere?", then of three new ideas "10F"): **the bedmaker in her open doorway shaking out a fresh sheet along the corridor**, the cabin being made up taken out ("The cabin serves no purpose anyway. Let's remove it"); caught under it as it starts to fall, she is a ghost under the sheet (43), then her checkpoint; with the tea or in her dash the sheet is folded in her hands ("the blanket should be folded in her hands"), she washed 20% while passable; a tangerine into the sheet tossed into the cabin. BUILT and APPROVED in play on `refine`; `src/world/bedsheet.js`, `tools/build_bedsheet.py`, `?at=sheet10`, `region4.sheet`; 51 generations; the log's section "Deck 10 (the Refinement session)". 25 as its row, and **a rack of fresh linen** by the cabin being made up, in the vacuum's reach: she wades, and the vacuum catches her in it (deck 4's pair, the vacuum darting). Deck 10 had been left: "Ok, leave it until I play"; then "Let's fill them" | `GarmentRail` | The tea wades through; 25 as its row says | 25's |
| 65 | Deck 10 midships, 173.5 to 180.5 m (**BUILT and APPROVED 2026-12-12** on `refine`, the Refinement session's deck 10: `haz_guest_10`, `src/world/guest.js`, `?at=guest10`, `region4.guest`; 54 generations, `assets/source/people/guest10230-raw/`, `assets/source/things/tray-tea/`; the log's section "Deck 10 (the Refinement session)") | **The guest of 10230 paces** in his dressing gown, looking at his watch; he bounces her. As built (10L to 10O and the user's corrections): his watch at each end; her dash past his front, his look back (from behind only out of her way); a tangerine he eats; **the tea is his** ("Waiting, and he takes it", "At his door", "Already waiting"): once it is hers he waits at his open door (187.6 m) turned to her, and E there (40 px either side) he takes it from her hands on the side she stands, book 13 hers (its cover), the door shut on him, gone; gone cold, he paces again. **The tea's tray generated** (A of two, replacing the drawn bar) | `QUEUES` `browse` with his own mover, as the flamingo dad | The tea: his (above) | The bounce |
| 66 | Deck 10 aft, 227.6 to 231.6 m, the doors at 227.6 and 231.6 m (**BUILT and APPROVED 2026-12-12** on `refine`, the Refinement session's deck 10: `haz_goggles_10`, `src/world/goggles.js`, `?at=goggles10`, `region4.goggles`; 86 generations, `assets/source/people/goggles-raw/`; the log's section "Deck 10 (the Refinement session)") | **A kid in swim goggles runs between his family's two cabins**, each door opening a little, two seconds inside; a hop clears him. As built (10P to 10S and the user's corrections): **two brothers**, the little one with orange armbands (about 5) and the older one with a snorkel (about 10), taking turns, one out at a time (the user's round: armbands A to B, snorkel B to A, armbands B to A, snorkel A to B), each door ajar as one comes out or goes in, the next out 0.5 s after the last is in ("The wait is 0.5 seconds"); run into, the kids' tag (27); a hop clears either; her dash: he stops dead, arms up, then runs on (10Q); a tangerine lying on his way or thrown and reaching him he scoops up on the run and takes in (10R) | `Shuttle` (its own, on `Hurry`'s model) | None comes there | The kids' tag (27) |
| S | Deck 10 aft, 241.05 m, past the cart at 237.7 m (**BUILT and APPROVED 2026-12-13** on `refine`, the Refinement session's deck 10: `towelcart_10`, `src/world/towelart.js`, `?at=towels10`, `region4.towelart`; the log's section "Deck 10 (the Refinement session)". As built: **a linen cart** (there was no table), seven animals in turn; **a secret after all** (`sec_towelart`, the user, later the same day), a tangerine with each heart, one animal until her next respawn. With it the midship stairs' towel animals and their rope go: **a stuck sofa in their place, `blk_sofa`, `src/world/sofa.js`, `?at=sofa10`, `region4.sofa`, BUILT and APPROVED 2026-12-13**) | **The end's secret: she folds a towel animal** ("A small secret of its own, but not the same kind as with the tourist's map"; of two: "A"). A stack of fresh towels on the table; E: she folds one into an animal, a different one each time (the ship's own towel animals); the last cabin's door (239.6 m) opens a little, a hand takes it in, a heart | A quirk; `world.handTakes` | | |
| **Deck 12** | | | | | |
| L4 | Deck 12, the terrace's door, 213.8 m (**BUILT and APPROVED 2026-12-18**, with the two restaurants made again: `cp_12_terrace`, on the wall's outer face) | **A lamp where she arrives from the climb** ("Ok"): today a flare's hit sends her back down to deck 11 and up the whole climb again | `CHECKPOINTS`; a lamp at a door across the deck is new: a mock-up first | | |
| 53 | Deck 12, Le Bistro, 203.5 to 206.5 m | **BUILT and APPROVED 2026-12-18** (`src/world/violinist.js`: a young woman, between the two tables, with a real recording; an extravagant lady at the other table). As planned: **A violinist plays for the couple at their table**, paces beside it, stops at it with his back to us; walking, he bounces her. Its sound is the user's to judge on the soundboard, or none | `QUEUES` `browse`; full hands | None comes here | The bounce |
| ~~68~~ | Deck 12, Cagney's, 169.5 to 172.5 m | **DROPPED 2026-12-18 (the user: "Drop the lobster"); never to be offered again.** As it was planned: **A lobster on the loose** from the kitchen crawls to and fro; no taller than 12 px and no longer than 28, so that a load's hop clears it | `ROLLERS` with a crawl | The coffee and the cocktail hop it; the cake starts forward of it (167.8 m) | 25a, 25b |
| 54 | Deck 12, the shuffleboard, 156.6 to 159.7 m | **BUILT 2026-12-17, approved in play** (`src/world/shuffle.js`; they carry on when she has a load; it trips her standing too; a tangerine is knocked off the lane). As planned: **The disc:** the man's push sends it sliding along the court, the lady sends it back (a clip of hers); run onto while it slides, "Slipped!"; standing or hopped, nothing | `SPILLS`' rule on a thing that slides | With a load near, the two hold their cues and wait | 1 |
| 69 | Deck 12, the sun deck, 139.5 to 145.5 m | **BUILT 2026-12-17, approved in play** (`src/world/birdwatcher.js`, 140.35 to 144.65 m: he follows the pool's real gull). As planned: **A birdwatcher** follows the gulls along the rail and stops at it with his back to us; walking, he bounces her. He stands outside the horn's picture (126.6 to 136.6 m) | `QUEUES` `browse` | The cake, the cocktail: he turns to the rail | The bounce |
| 55 | Deck 12, the sun deck, 116.5, 119 and 121.5 m | **BUILT 2026-12-17, approved in play** (`src/world/taichi.js`: a teacher and two pupils who step into her lane together and back to the rail; no windsock; they carry on when she has the cake). As planned: **Three passengers at tai chi**, a windsock beside them (about 119 m): a hop each, timed between gusts (nobody jumps the old lady since 2026-12-14: on foot these gusts matter nowhere else) | `QUEUES` `stand`, their moves as idles; `windsock()` | The cake: they turn their backs | The bounce |
| 56 | Deck 12, Champs, 94.8 m | **BUILT 2026-12-18, approved in play** (`src/world/fan.js`: at a goal she leaps, spinning round to us, and cheers in the way for 1.5 s; she points the foam finger after a dash and bats a tangerine back; she carries on when Bumbusik has the cake). As planned: **The fan with the foam finger** (`amb_champs_b`, who stands with his back to us; **corrected 2026-11-30:** the row named `amb_champs_c` at 93.6 m, who sits on a stool beside him and has the `cheer` clip) watches the screen; at a goal (the screen flashes, a roar) he leaps back into her lane for a second and a half. A new way of getting in her way | A clip of his own, from his back view; `QUEUES` | The cake: he stays at the screen | The bounce |
| C | Deck 12, Cagney's side table, 167.75 m (`src_cake`) | **The cake's delivery, made over in deck 12's step** (the user, 2026-12-02: "Good enough for now. The cake delivery will be fixed when we're on that deck"). **BUILT 2026-12-17, approved in play.** **Since 2026-12-17 it is on its table from the start, hers at any time (the user), balanced in her hands; the part-11 log, "Deck 12".** As it stood from 2026-12-02 (the Refinement session, `refine`): the cake is on its table only once it is hers to take, the planner having asked (`region:8&flag:cake_asked`; till then it stood there from region 8 on and E did nothing), and it pulses at deck 12's own 20%, Cagney's props being in their own colours (`deckLevel` in `src/highlight.js`). The same day the ice cream canister went onto the cold room's shelf only once the kid is fed; the officer's lunch stays on the pass from the start (the user's choice, of 2026-11-24 and again) | The planner's ask (`src/world/bow.js`), `SOURCES` | Its own | |
| T | The funnel's top, the telescope at its aft rail, 192.3 m (`sec_telescope`) | **Built 2026-12-05 by the Refinement session** (`docs/plan-secrets.md` row 9: her bend, the view to the machine, his bowl overfilled, eaten from, carried off; (a) his clips made on the game's picture of the machine; (b) the view meets him only before the catch, the machine alone after; (c) the balcony's picture keeps its place, nothing points at it now). **The telescope looks aft and down, at the Great Outdoors on deck 11: through it she sees her husband using the ice cream machine** (the user, 2026-12-02: "change the scope mechanic to look aft and down, at the Great Outdoors (she sees in the telescope how the husband uses the ice cream machine)"). Today (`telescope()` in `src/world/topdeck.js`): E, she looks, a round eyepiece over a fade, the camera jumps to deck 8's first balcony (`FUNNEL_TOP["look"] = "pic_balcony"`, 74.9 m), a glint on that photo slot's frame, a swing of 1.3 s onto it, 1.9 s held, back; saved as seen. To settle at the step: **(a)** he sits at his table (219.73 m) and is not drawn at the machine (about 217 m) today: a clip of him at it is new art; **(b)** what of the machine's states the view meets (empty after the first cone until the canister is poured, `src_icecream`; the canister's errand, his bubbles); **(c)** the balcony's photo slot loses the only thing that pointed at it (it stays where it is; whether anything points at it then is the user's to say); **(d)** the view is from above: the eyepiece shows deck 11 as the game draws it from the side, so "down" is in the swing, not in the picture | `telescope()`, `FUNNEL_TOP`; his clip with the machine (generated, him and it together) | Its own | |
| **The bow's decks** | | | | | |
| L5 to L9 | **ALL DONE 2026-12-19: L5 (deck 7, `cp_7_entourage`, 12BR) and L6 (deck 9, `cp_9_officers`, 12BS) BUILT and APPROVED; L9 (deck 12) left out, the user's yes: with the dancing couple dropped nothing forward of that lobby sends her back; L7 and L8 before.** Decks 7, 9, 10, 11 and 12 forward: the doors into the bow's side stretches (the four the Officer's card opens, and deck 12's, which the wedding opens) | **Lamps** ("Ok"; the fifth, deck 10's: "Ok to the point to confirm"): by the one-checkpoint rule a hit there (the sauna's steam, the kids' tag, and now the skater, the dancers, the officers) sends her to the last lamp she passed, most likely Cagney's or the bridge's. **Deck 10's, L7, BUILT and APPROVED 2026-12-14** (the Refinement session's 10BB): the door confirmed, the glass one at 74 m; not a lamp on it but the white crew door at 72 m, the bridge door's twin at the corridor's other end (`cp_10_officers`, `region9.lamp`) | As L4 | | |
| 57 | Deck 7, Entourage, 60 to 70 m (**its floor taken 2026-12-07** by the play-test's racing drone and vending machine, `docs/part-11-round-3-log.md`; the skater not picked there: ask at the bow's step) | **A teen on roller skates**, to and fro; a hop clears; her cry sits him down; **gone by the catch** (the walk home). Bumbot's toy car lies at 57.9 m | `Hurry`'s kind without doors, `until flag:catch` | None | The jogger's (9a, 9e, 9d) |
| ~~58~~ | Deck 12, the Spinnaker, 46 to 52 m | **DROPPED 2026-12-18 (the user: "We will drop the dancing couple"); not to be offered again.** As it was planned: **A couple at their dance lesson**, twirling across the floor, a pause at each end, when the way is free; twirled into, she is spun like a top. To check at its step: that they do not show in the horn's pan to the bow | The painting's handlers' kind: two figures, each its own clip | None | 9a |
| 70 | Deck 11, the spa's salon, 56.5 to 63.5 m (**MADE OVER by the user, BUILT and APPROVED 2026-12-15** on `fill-ship`: a man asleep under the hood dryer who sneezes his cucumber slices at her, `haz_sneezer`, `src/world/sneezer.js`, the whole salon made again; `?at=salon11`, `region9.sneezer`; the log's "(6)"). As planned: | **A guest with cucumber slices on her eyes** feels her way along, a stop at the hood dryer; she bounces her; her cry makes her lift a slice | `QUEUES` `browse` | None | The bounce |
| 94 | Deck 12, the Chapel (`scn_ceremony`) | **DONE 2026-12-17, approved in play** (the bouquet caught, thrown until it is, the 25th secret; `src/world/ceremony.js`). As it stood: **Rethink the wedding ceremony: its mechanics and its picture** (the user, 2026-12-02: "rethink the wedding ceremony mechanics + the picture (happens in the chapel)"). As built (`ceremony()` in `src/world/bow.js`): the first time she steps into the chapel after the party has gone in (`wedding`, the cake delivered), a cut: confetti, the bride and groom's kiss, hearts, bells and a cheer; then a frame appears on the wall that was not there (`slot_chapel`, its photo one of U2's). Its new design is the user's, settled one question at a time at the bow's step, before any rough or art. **The ceremony is a secret** (`sec_ceremony`, one of those in `SECRETS`, src/config.js: its chime the first time, counted on the win screen; the user, 2026-12-06). **Its picture is no longer here:** the secrets' refinement 26 takes `slot_chapel` out of the Chapel to a place of its own, now on the Sushi Bar's wall, `pic_sushi`, done the same day (2026-12-06: "I'm taking the photo out of here. The wedding ceremony stays, and the plan will still have to verify the ceremony"; docs/plan-secrets.md) | To settle at its step | The cake comes before it (the planner) | |

**Through the six checks at their steps.** Expected to become obstacles: the model ship's guest (deck 6, 148.3 m; he
loses his heart at the cry, as the lady in the robe did), the lady with the bags (deck 8's atrium, 84.2 to 90.4 m), the
two sunbathers by the first pool (**made over 2026-12-13: the towel war, BUILT and APPROVED on `fill-ship`**; were: deck 11, about 116 and 118 m: a jump over each, as the old lady's sunbed; **2026-12-02: they lie on the cocktail's way by the midship stairs, and a loaded hop does not clear a sunbed: "Deck 6 forward of the trunk" below**), the two
officers on their rounds (decks 9 and 10, 54 to 70 m, each stopping at a door with his clipboard; deck 10's round is
cut from 50 m, so that her ride on the night watch's tray does not end in him; **BUILT and APPROVED 2026-12-13 on `refine`, not with a clipboard: 10AT, he tosses his cap and drops it every second time, `haz_capofficer_10`, `?at=officers10`, `region9.cap`, 81 generations**; **deck 9's made a new mechanic
2026-12-12, the user's: she measures the corridor with a tape measure, its end reeling back the hit, `haz_officer_9`,
built and approved on `fill-ship`, part 11's deck 9, item 7**), **and since 2026-11-30 the man with
the deck plan (deck 9's atrium, 104.7 m; **replaced 2026-12-12 by the golfer, `haz_golfer_9`, the user's: built and approved on `fill-ship`, part 11's deck 9, item 6**) and the man photographing the dome (deck 10's atrium, 86.6 m; expected to
step back into her lane as he frames it; **BUILT and APPROVED 2026-12-13 on `refine`, the Refinement session's deck 10: `haz_domeman_10`, 84.5 to 89.5 m, shuffling backwards with his camera up, `src/world/domeman.js`, `?at=dome10`, `region4.dome`, 63 generations**)**. Expected to stay as they are: the
studio's photographer (a door across the deck is 0.5 m behind him), the gym's lifter, the fans at the rope, the
shuffleboard's two, Los Lobos' waiter, the stylist, and the two at step class (on their boards they stand taller than
her hop clears), **and the drill's officer on the boat walkway (192.6 m: her crawl out from under the boat ends at
his feet)**.

**Washie (§7g) gains three things:** he counts as someone she has business with (an `npc_` id), or step 2b's wash by
place washes him like the cafe's props; his first meeting does not start in the two seconds of blinking after a
respawn (the checkpoint's door is 1.2 m from him); the floor from 185 to 194 m stays his, nothing of the fill within
his song's reach.

**Floor that stays bare, each for a hard reason:** the last 8 m before each near-catch; the sun deck from 129 to 137 m
(the horn's scene plays there); deck 8 forward of the sea-view cabin (the approach to cabin 8206); the kids' pool (she
swims and slides there) and the chapel's lobby (two doors she uses, no floor between); round her husband's table and
the machine; Washie's 185 to 194 m; the Spinnaker's balcony (she is seen through the windscreen's glass); within 5.5 m
of every lot of trays (her ride), and deck 8 midships' 21 m that the steward fills with his cart; **and since
2026-11-30 the boat walkway's floor behind its boats (about 54 of its 131 m: they hang in front of her and nothing
there would be seen) and the promenade's two walled ends (100 to 116 m, and aft of the rope at 211.7 m).** **Since 2026-12-02 also deck 6's 8 m at the glass lift (88.2 to 96.2 m: Bumbot's glimpse there), and the stretches listed as left in "Deck 6 forward of the trunk" below, each open to change at its step.**

**Every corridor end, and what it holds.**

| End | Holds |
|---|---|
| Deck 4 forward, aft | The tourist's map; the porthole over the wake |
| Deck 5 forward, aft | The knitting lady's wool; the galley and near-catch 1 |
| Deck 6 forward, aft | A tangerine on the fire-hose cabinet (26.9 m; meant up high, from the robot's top, but a plain jump takes it: her body's top rises 121 px, the corridor's ceiling is 128; left as it is, the user, 2026-12-05); the stage and near-catch 3 |
| Deck 7 forward, aft | Book 15; her massage pad and a look-out |
| Deck 8 forward, aft | The terrace's tangerine; a tangerine |
| Deck 9 forward, aft | Book 14 and the captain's door; cabin 9245 and a tangerine |
| Deck 10 forward | The bridge and near-catch 6 |
| **Deck 10 aft** | **Nothing until now** (the guest's door is 6 m short of the end, the last cart guarded an empty corner): **the linen cart and its towel animals (S, built 2026-12-13; a secret)** |
| Deck 11 forward, aft | The spa's tangerine; the look-out over the stern |
| Deck 12 forward, aft | The look-out over the bow; where she arrives, and later glides off |
| **The boat walkway forward** | **Nothing until 2026-11-30** (the climb to deck 8 is at every column, so it is not this end's): **the crew's hammock, H** |
| The boat walkway aft | Book 11 |
| The balcony rows' ends | A photo slot (deck 8 forward), tangerines (decks 8 and 9 aft), his sleep mask (deck 10 forward), the locked-out guest (deck 10 aft) |
| **Deck 9's balcony row forward** | **Nothing until 2026-11-30: one of the piñata's three tangerines, T** |
| The promenade aft | The ladder; the rest roped off |
| **The promenade forward** | The binoculars on the sill and the Gdański Klub Morsów's badge (deck 6's step, built 2026-12-02) |
| **Deck 7's atrium walk** (a dead end in region 2) | **Nothing until 2026-12-02: one plaque she reads close, 90, its words the user's** |

**The order.** (1) **The tools and the mend:** the layering check (`tools/check_layers.py`: **built the same day by the Implementation session on its branch `deck4`, `2d498eb7` to `22f4732e`: the whole ship lists nothing, approved in play; merged to `main` together with this plan on 2026-11-30**); **the
housekeeper built once** (found 2026-11-30: `tools/build_world.py` loops over `HURRIES` twice, lines 350 and 356,
`HURRIES` is defined twice in `tools/population.py` and `case 'hurry'` stands twice in `src/world/world.js`, so
`maps/world.json` has two `haz_hurry_4` and the running game builds two `Hurry` movers, one over the other; it came
with `f997fa84`, from the old patch file that ran a second time; her "splits in two" when hit by a tangerine was very
likely this; the user: "Mend; no tangerine reaction"); the map's build refuses an id that appears twice;
`tools/check_corridors.py` gains the outside routes (the promenade, the boat walkway, the balconies), Champs (deck 12,
82 to 110 m) and the atriums of decks 8 to 10, and their numbers are brought to the user. **Step (1) done 2026-11-30** (the housekeeper once, "all good" in the game; the build refuses a doubled id; the measure's numbers: Champs 28 m, nothing, 28 m bare (with the planned fan 15.4 m); the atriums of decks 8 to 10, 108 m, nothing (the lady with the bags is in the plan's text, not in its measured file); the promenade 131 m, the jogger alone (116 to 211 m); the boat walkway 131 m, two gulls and the drill, 62.8 m bare from 100 m and 38.8 m after; the balcony rows 546 m, 12 hits and 5 in her way, six gaps over 26 m, the longest 93.2 m on deck 10 (the gusts blow along the whole rows, not counted); one new note outside (the jogger past the bell gull's pickup); with the plan's things NEW 0; with the Design session). (2) Deck 6. (3) Deck 7.
(4) Deck 9's corridor and deck 8. (5) Deck 11. (6) The hallways. (7) Deck 12. (8) The bow's decks. (9) The close. **The Implementation session builds** (the user, 2026-11-30: "Implementation session is the one to build"). **From deck 9 on, two sessions build the fill, the decks in turn** (the user, 2026-12-12: "I want you to help the implementation session, and to work on the fill plan as well. The implementation session is working on the deck 9 right now. Let's start working on deck 10"; then "document my decision to alternate the decks between the two sessions"): the Implementation session (worktree `../mysterious_female-fill-ship`, branch `fill-ship`) deck 9, the Refinement session (worktree `../mysterious_female-refine`, branch `refine`) deck 10, then deck 11 the Implementation session's and deck 12 the Refinement session's. A deck's step takes everything the plan places on that deck: its corridors and hallways, its atrium, its balcony row, and the bow's items standing on it (its officer, its lamp). Each session builds by `docs/fill-method.md` and `docs/people-rules.md` in its own worktree, writes its deck's section of the round's log, merges to `main` only on the user's word and takes `main` in before it begins its next deck. **Choices are labelled so that the two never share one:** the Implementation session's two-letter series goes on (OU next); the Refinement session's are its deck's number and a letter (10A, 10B, ... 10Z, then 10AA), begun again with each deck. **Since the measure's new walks were looked at (below): deck 6's step takes the promenade's three (75 to 77); deck 7's, the boat walkway's box and the hammock (78, H); the hallways', the three atriums (72 to 74 and their three people through the six checks), the balcony rows' five (79) and the tangerine (T).** **Since 2026-12-02 ("Deck 6 forward of the trunk" below): deck 6's step is not closed until its forward part is built: the tag kids' mend (M1) and the pills' test (M2) first, then 80 to 87, L10 and the robot; deck 7's step takes 88 to 93; the bow's step takes deck 9's robot and the placeholder.**

**Measured as if built** (`python tools/check_corridors.py --plan docs/part-11-round-3/whole-ship-plan.json`): no
fault. A thing every 8 m on deck 6 from the trunk to the Library; every 10 m on deck 7, on deck 9's corridor, on deck
12 and in the hallways; every 12 m on deck 11; every 19 m on the bow's decks and 26 m on deck 8 forward, for the bare
floors above. **With the things of 2026-11-30's update in the file:** no fault; Champs 11.8 m and 14.2 m free either
side of the fan; in each atrium nothing free for more than 12.5 m; on the promenade nothing for more than 13 m between
its doors, its ladder and its things; on the boat walkway 7.9 m in view either side of the box; on the balcony rows
nothing for more than 24.1 m (ten balconies are 26) between its things and its places. **With the rows of 2026-12-02 in the file: no fault; they lie on floor the measure does not walk, and the user's play is its measure.**

**The method gains** (`docs/fill-method.md`): a rough moving on the game's own screen before any art for a new person
or gag; a pair played as a pair; at each preview the lamps along the walk and where each new hit sends her; every new
mover met with each of her tools in each of its states; a lamp at a door across the deck shown as a mock-up first.

**The cost, a guess:** about 820 generations of the 7,348 left on 2026-11-30, and ten to eleven working days. That
leaves the beta ten days to two weeks, where three weeks had been counted on; the user: "Ah, understand, regarding the
beta. Acceptable". **A lean to know:** about half of everything new is a person who walks and stops with their back to
us: that is what lets loads by. **With the update of 2026-11-30 (below): about 220 generations more, about 1,040 in
all, and a day and a half more, taken from the beta** (the three atriums' new people and the roll about 95, the
promenade's three about 90, the occupied balcony's picture about 10, the hammock's clip of her about 20; the
walkway's box and the rows' gulls and lines none). **With the part of 2026-12-02 (below): about 250 to 300 generations and about three days more.**

**The measure's new walks, looked at (the user, 2026-11-30; approved, nothing of it built).** "The implementation session
took the measurements. They are on the latest main. Inspect them and see if our latest plan needs any updating." The
Design session ran the measure again on `main` `b716daae` and looked at each of the five places in the game (the
pictures: `docs/part-11-round-3/measure-*.png`; the record: `docs/part-11-round-3-log.md`, "The measure's new walks
looked at"). The user: "1-4: all ok"; of the two empty ends, "a: 12 b: A"; then "Approved. Write it in, update all
relevant documents, commit, merge into main, push."

| Place | The measure | What is there | What the plan gains |
|---|---|---|---|
| Champs (deck 12, 82 to 110 m) | 28 m, nothing | The bar, three fans, the sofa, then the stairs' lobby from 101.5 m | Nothing new: with the fan 11.8 m free forward of him and 14.2 m aft, the last 8.5 of them a stairs' lobby. **Row 56 corrected** (above) |
| The atriums of decks 8 to 10 (74 to 110 m) | 3 x 36 m, nothing | Each is a stairs' lobby (74 to 82 m), a gallery along the railing (82 to 102 m, the lift at 92.2 m), a stairs' lobby (102 to 110 m); one idle person on each; no load comes there | **72, 73, 74, and three people through the six checks** |
| The promenade (deck 6, outside) | 131 m, the jogger alone | Open from 116 to the rope at 211.7 m, its two ends walled; doors at 111, 138, 162 and 186 m, the ladder at 125 m, the owl gull at 140.6 m. The jogger's lap (116 to 211 m) covers the whole of it, so the measure's "longest gap" hides three free stretches of 21, 24 and 23 m between the doors | **75, 76, 77** |
| The boat walkway (deck 7, outside) | 62.8 m and 38.8 m bare | The boats hang in front of her: about 54 of its 131 m are behind one, where she is not seen (the two rescue boats hang high and hide nothing). The longest floor in view is 18 m, aft of the ladder (125 to 143 m) | **78; the hammock H at its forward end** |
| The balcony rows (decks 8 to 10, outside) | 546 m, six gaps over 26 m, the longest 93.2 m | A press of Space at a partition every 2.6 m: with real keys she covers 1.95 m a second there, 2.83 inside. **The 93.2 m is two gaps added across decks** (deck 9's last 31.8 m and deck 10's first 61.4): the real longest are the rows' forward thirds, 43.5 m on deck 8 (its row begins at 73.3 m, not 63), 61.7 m on deck 9, 61.5 m on deck 10: 22 to 32 seconds of the one move with nothing else | **79 (five placements); the tangerine T at deck 9's forward end** |

**The measure outside.** On the promenade the lighter measure ("all ok"): nothing free for more than 13 m between
its doors, its ladder and its things, the jogger counted apart: three things and him over 96 m, where inside it would
be about eight. On the balcony rows a measure of their own: a thing or a place (a checkpoint's door, a photo slot, a
thing to find) at most every ten balconies (26 m, 13 seconds), since the move itself is play.

| # | Where | What | Its kind (the code reused) | With a load | A hit |
|---|---|---|---|---|---|
| **The atriums** (the hallways' step) | | | | | |
| 72 | Deck 8's atrium, 96 to 101 m (**REPLACED 2026-12-10**, the user: "I don't want two carpet fitters in the game. Let's put something else there": KO, the older gent filming the atrium from the railing, `haz_filmer_8`, built and approved on `fill-ship`; with him KL, the steward polishing the handrail at 140.45 to 142.75 m, `haz_polisher_8`; the log's section "Two more for deck 8") | **The carpet fitter's roll:** he kicks a roll of stair carpet out along the gallery and rolls it back up; a hop clears it. The "CARPET WORKS" sign already stands at the staircase's foot (94.8 m) | `ROLLERS`, the wheel's kind, the fitter its cause | None comes here | 25a, 25b |
| 73 | Deck 9's atrium, 83 to 91 m (**BUILT and APPROVED 2026-12-12** on `fill-ship`: `haz_scooter_9`, OH the holiday granny (OS: straw hat, floral blouse, a wicker basket on a red scooter), her lap 83 to 89.5 m, clear of the glass lifts built since the plan; OK her dash a brake with her hat held down; OP a tangerine eaten; the turning clip dropped, the user: "Make her turn without that animation"; `src/world/scooter.js`, `?at=scooter9`, `region4.scooter`) | **A lady on a mobility scooter** laps the gallery forward of the lift and turns at each end; she bounces her | `QUEUES` `roam`; she eats a tangerine | None | The bounce |
| 74 | Deck 10's atrium, 97 to 101.5 m (**REPLACED 2026-12-13 by 10AL, BUILT and APPROVED on `refine`**, the Refinement session's deck 10: a little girl with pigtails who hides behind a column and then tiptoes along behind Bumbusik to the other one; never in her way, no hit: `amb_hidegirl_10`, `src/world/hidegirl.js`, `?at=hide10`, `region4.hide`, 53 generations) | **A kid at hide-and-seek** darts from one of the gallery's columns to the next as she comes; a hop clears him | `DARTERS`' kind; he runs, so his hit is the running kids' | None | The kids' tag (27) |
| **The promenade** (deck 6's step; each a thing the jogger can run past) | | | | | |
| 75 | The promenade, 149 to 152 m | **A deckhand hosing the planks:** a wet stretch; run onto, she slips; walked, nothing. He stands at the rail, out of her way | `Mop`/`SPILLS`, as deck 5's cleaner | None comes here | 1 |
| 76 | The promenade, 171 to 177 m | **A reader's newspaper in the wind:** he sits in a deck chair by the wall; a gust takes a sheet along the deck | `Skimmer`, the paper rounds' kind | None | The paper's slip, as built |
| 77 | The promenade, 194 to 204 m | **Two power walkers** in step, to and fro, who bounce her ("WALKERS: KEEP TO THE WALL" is on the wall). The rival stands at 190 m until his scene | `QUEUES` `roam` | None | The bounce |
| **The boat walkway** (deck 7's step) | | | | | |
| 78 | The boat walkway, 134 m (**MADE OVER, BUILT and APPROVED 2026-12-06**, on `fill-ship`: the user, "What is the mechanic here, just a box?", then of five ideas BW: **the tarp**, deck chairs stacked under an olive-khaki canvas tarp (CE, CJ) in the empty bay 131.5-142.2 m, its forward end at 138.6 m, the loose corner lying on the deck at rest ("make the loose end lay on the ground"), a gust flapping it out 2 m forward at her head's height; run into aft while out, it wraps her head (CB, four clips by her stride, the pull-off, her hair smoothed): a nuisance, not a hit ("Drop the respawn"; no word); it answers her coming ("really hard to get trapped"); the stack solid and walked on; from aft the stack alone (CL; CK, the flap from aft, not built). `TARPS`, `src/world/tarp.js`, `tools/build_tarp.py`, `?at=tarp7`, `mishaps.tarp`; 80 generations; the log's section "78: the tarp". The box below was not built) | **A lifejacket box to hop**, the game's own picture (book 11 lies on its twin at 230 m). The drill's officer (192.6 m) stays as he is: her crawl out from under the boat (15) ends at his feet | `SOLIDS` | None | None |
| H | The boat walkway's forward end, 109 to 112 m (**2026-12-06: the forward end made free for it,** the user: the first two boats and the column between them 3 m aft, "3 m aft" of three shown (CQ): 100 to 103.8 m open; and the walkway's climb to deck 8 left at its aft column only ("CS": from the others she went up over nothing). BY, a wind gap, skipped: "she cannot crawl there"; **BUILT and APPROVED 2026-12-06** on `fill-ship`: CY striped canvas, CW its forward end tied inside behind the hull's outer wall, its aft end on a ceiling strap, 100 to 103 m; she lies DC, DE, the user's DG touched by hand; getting in and out, no reading sway ("We don't need the reading animation"); E anywhere along it; `HAMMOCKS`, `src/world/hammock.js`, `tools/build_hammock.py`, `?at=hammock7`, `region7.hammock`; 18 generations; the log's section "H") | **The crew's hammock** (of four ideas: "A"; "a look-out is a no"), slung between the forward lifeboat's davit and the column at 112.2 m, where a deckhand would hide on his break. E: she lies in it and sways, and reads her books there, as at the armchairs. It stands in the open floor: forward of 109 m she is behind the lifeboat | A quirk; the Library's reading (`choose()`), an eighth place; a clip of her in it | | |
| **The balcony rows** (the hallways' step; the rows' built kinds, one new picture) | | | | | |
| 79 | Deck 8, 95 m (**deck 8's line BUILT and APPROVED 2026-12-10** on `fill-ship`: at the partition at 94.2 m, laundry of its own; with it every line made a wade, as deck 4's garment rail, "It cannot let me pass, and I can walk on top of it", each line its own laundry, and the partition left out of the ship's side where a line stands; the log's section "79: the washing line"); deck 9, 86 and 107 m (**deck 9's BUILT and APPROVED 2026-12-12** on `fill-ship`: the gull `gull_9_4` on the balcony 86.3-88.9 m at 88.1 m; on the balcony 107.1-109.7 m a new couple playing cards ("Playing cards", "Holiday casual", B of three, an edit of the breakfast couple's picture) with a loop of their game ("loop 2"), `haz_cards`, `loop:balc-cards`, `tools/build_balc_cards.py`, `OCCUPIED_LOOP`; no dash or tangerine reaction, she never reaches them; `?at=cards9`, `?at=gull9fwd`, `region7.cards`; 21 generations; the log's (4)); deck 10, 84 and 101 m (**deck 10's BUILT and APPROVED 2026-12-13** on `refine`: the gull `gull_10_4` at 85.6 m, the line `haz_line_10c` at 99.4 m with a beach day's laundry; and every balcony gull 1 px lower, quick to go up, its gag 3 s long; `?at=line10`, `?at=gull10`, `region7.beach`; 12 generations) | **A washing line** (deck 8); **a gull on the rail and an occupied balcony** (deck 9; the occupied one needs its picture, as the sunbather's and the breakfast's); **a gull and a washing line** (deck 10). Where each stands is set against the partitions and the balconies over and under it at the step | `PerchGull`, `Laundry`, `occupied` | None | 20, none, 24 as built |
| T | Deck 9's first balcony, 65.5 to 68.1 m (**BUILT and APPROVED 2026-12-12** on `fill-ship`: not a tray, the user's way: the round balcony table the aft balcony's tangerine lies on, that one moved 4 px aft and 3 px down into the table's top ("move it 3 px to the right and 2 px down", then "1px to the right and 1px down") and this one the same, `tan_9_balc_fwd` with `TANGERINE_NUDGE`; the balcony's plant kept, `BALCONY_SET` ("Yes"); the piñata gives two; the log's (3)) | **One of the piñata's three tangerines moves here** ("Ok, let's move a tangerine there from a place that holds two"; of twelve places shown: "12"), on a breakfast tray on a small table (the balcony has only a plant today). The total stays 56. **Los Lobos' piñata then gives two:** `tan_12_pinata` in `tools/population.py`, the two playtests that count three (`tools/playtest.py`, the lob's and the dash's), and the three lines of `GAME_DESIGN.md` and the one of `docs/population.md` that say three change with it | `SEATS` | | |

**(Since 2026-12-06 only the aft column is climbed, the user's CS; what follows is how it was.)** **With the grip socks she climbed to deck 8 at every column of the walkway**, not only the aft one (tried with real
keys at nine of the ten; without the socks at none): the user, "isn't the climb only at the aft part?". So the climb
is not what the walkway's forward end holds, as this section's table of ends had it; the hammock is.

**A note for the measure** (`tools/check_corridors.py`; the Implementation session's, when it next touches it): a walk
whose legs are not walked one after another (the balcony rows, the atriums) adds the gap at one leg's end to the gap at
the next one's start; a mover's lap counts as floor in her way for its whole length (the jogger); deck 8's balcony row
is walked from 63 m, where it begins at 73.3 m; the promenade is walked to 231 m, where the rope stands at 211.7 m.

**Deck 6 forward of the trunk, and the floors the walks missed (the user, 2026-12-02; approved, nothing of it built).**
After playing deck 6 as built: "Starting with the DJ's machine, and to the left/forward until the very end, the deck is
completely empty! Doesn't the plan cover it at all?" (their D10, "very significant"); and to the Design session: "What I
cannot understand, is how we still have a huge empty stretch on deck 6 after all of the rounds that we did on the fill
plan. Even based on already looking good and approved decks 4 and 5." The analysis, the proposal, the user's answers and
the checks are in `docs/part-11-round-3-log.md` ("Deck 6 forward of the trunk"); its pictures and scripts in
`docs/part-11-round-3/deck6-forward/`. To the analysis: "1. Good 2. Good 3. No need for any tool, plan the empty spaces filling, based on
what works well, how it was approved and what and why was not approved. I will be the tool walking and playing the
decks. Any other empty stretches, not covered by our fill plan: let's also plan those now." While it was planned: "I
have to approve the plan updates, before they go in". To the proposal's seven questions: "1. Ok 2. Move apart and become
obstacles. 3. Ok, and he also bounces her. So does the other robot (I think we have two) 4. B 5. No, plan a placeholder
there, I will fill it when we're implementing that part 6. Ok, but those could change when we're implementing 7. No.
Please check that all the deliveries are still doable with this plan, and no other necessary route is broken". To the
check: "Add the two faults to the plan as well. Approved."

**How it was missed.** Each round defined its own ground, and deck 6 forward of the midships trunk (20 to 125 m) lay
outside all four:

| Round | Its ground | Deck 6 forward of the trunk |
|---|---|---|
| The first (2026-11-21) | Long runs with nothing that can catch her | Seen ("184 m with nothing that can catch her"). It got one thing, the fog machine; the cabins were left to the robot by the design session's judgment |
| The second (2026-11-21) | Runs of thirty metres or more between stairs | Cut at the stairs: forward of them the robot counted as the obstacle; the atrium walk between them is 20 m, so no run; aft of them the fog machine counted |
| The third (2026-11-28) | "The way she must walk" in regions 1 to 3 | That way begins at the trunk's door (125.2 m) and goes aft; the measure's walks were written to it and have begun deck 6 there since |
| The whole ship (2026-11-30) | Every walk of the measure | The plan went through the measure's walks, not through the decks. It said "no floor is left empty"; deck 6's forward 105 m is among neither its things nor its bare floors. What the measure had not walked was named from memory (Champs, the atriums of decks 8 to 10, the outside), and deck 6 was shot only from 122 m aft |

Subtracted from the decks (2026-12-02; `walks_against_floor.py`, `floor-ledger-before.png`), the measure's walks leave
about 380 m of 2,040 m of inside floor in no walk: deck 6's 105 m; deck 7's 44 m (74 to 118 m) and 55 m (aft of 199 m);
deck 5's 59 m forward, furnished since the first build; the stairs' lobbies of decks 8 to 12; the mooring deck, the
bridge. Decks 4 and 5 are whole because the user's play found deck 4 empty "both directions" and deck 5's forward cabins
carry the game's first gags, not because the plan covered them.

**What replaces it. No tool** ("I will be the tool walking and playing the decks"). **A deck is planned and looked at
from its first metre to its last:** every metre a thing, a bare floor with its reason written here, or a gap to fill. A
mover's lane is not filled floor (the robot waited at the bow end of its 35 m; the user met nothing). A free stretch is
measured as she walks it, through the stairs' lobbies and across the measure's walks (`docs/fill-method.md`, part 2 and
rows 45 to 48).

**What it is built on** (the record of decks 4 to 6, as the user asked). Approved without a fight: people at work whose
doing crosses her lane with a tell (the electrician, the dust, the pasta flame, the hose); walkers with a reason at each
stop (the stewards at their doors, the people at pictures, the usher); a runner between two stops (the housekeeper);
things with their cause beside them (the boy's car, the guitarist's cable); the user's own additions. Turned down: plain
boxes as the answer to "boring"; people who only stand in a line; ideas that died once seen moving (the plumber, the
officer's door); what a side view cannot show; a round that crosses another act (the barmaid); a look-out as an end's
reward. So each empty room gets one act that belongs to it, from a mechanism already approved; at most one plain hop in
three; each new person first shown moving as a rough.

**The things** (each at its place on the game's own strips: `docs/part-11-round-3/deck6-forward/proposal-deck6-forward.png`,
`proposal-deck7-atrium.png`, `proposal-deck7-balcony.png`, `proposal-deck9-officers.png`; metres set against what is
drawn there at the step's look, as always). No load comes to any of these floors (the check below).

| # | Where | What | Its kind (the code reused) | A hit |
|---|---|---|---|---|
| **Deck 6 forward of the trunk** (deck 6's step: the deck is not closed until this is built) | | | | |
| M1 | Deck 6, 41 to 45 m, under deck 7's Splash Academy | (**BUILT and APPROVED 2026-12-02**, merged; of its kind deck 5's paper rounds through deck 4's ceiling found, mended on the user's word and approved: `docs/part-11-round-3-log.md`'s last sections) **First, a mend: deck 7's tag kids meet her only on their own deck** ("Add the two faults to the plan as well"). A jump on deck 6 under their game (deck 7, 41.3 to 44.6 m) plays their tag gag (27): `Tag` asks only that she is not over their heads (`her.y > d.y - TAG.clear`), and a jump from the deck below is within the 100 px that count as their deck (`inPlay`). In the game as built; found 2026-12-02 by a sweep over the robot: 6 hits in 373 jumps along deck 6 forward of the fog, none on this part's other floors (`jump_probe.py`). The painting's fault of 2026-12-01, mended then for the painting only. Row 87 and the robot's lane lie exactly there. **With it the rest of its kind is looked for:** the hit tests that ask one side only (candidates, from the code: `src/world/hazards.js` 115 and 349, `src/world/movers.js` 2000, 2106 and 3405), each tried with a jump on the deck below; what is found in an approved thing is shown to the user before it is mended | `Tag` in `src/world/splash.js`, as `GalleryPainting` was mended | |
| M2 | Deck 6, the theatre's aisle, 221 to 224.5 m | (**DONE 2026-12-02**, on `fill-ship`: the wait from the cup's aft half, the hop at 56 px, and the popcorn guests passed with their next tip 2 s off; 12 of 12 places of its round, twice: `docs/part-11-round-3-log.md`'s last section) **The pills' test waits for the cup** (the second fault). `loads.pills` hops the rolling cup (61) the moment it is within 40 px ahead of her, whichever way it rolls; rolling away from her it catches her as she lands, and the test fails about one run in four (2026-12-02, six at a time: hit 25b at 221.7 m). The delivery itself holds: the cup set at twelve places of its roll, 9 of 12 get by the test's way and 12 of 12 when she waits short of its lane until it rolls at her (`pills_cup.py`). The test waits for the cup to come at her, as `loads.aft` waits for the vacuum; nothing in the game changes | `scenario_loads__pills` in `tools/playtest.py` | |
| 80 | Deck 6, Bliss, 115.7 m, between the cocktail table's stool and the speaker's stand | (**TAKEN OUT 2026-12-02 by the user** in the editor, Bliss laid out by them: the log's "80 and Bliss rearranged") **The DJ's flight case**: the case made for the aisle (30) and kept ("Keep it for some other location"), `assets/source/things/tries/deck6/case.png`, 28 x 16 px. A hop, or a step onto it. The dance floor's spot (117.2 m) is 0.5 m clear of it, the trunk's door (118.2 m) 2.2 m | `SOLIDS` | None |
| 81 | Deck 6, the atrium walk, 97.2 to 101.2 m, aft of the staircase's foot | (**BUILT and APPROVED 2026-12-02**, on `fill-ship`: 95.6 to 100.9 m, his battle cry at both ends, his shield up at a bump into his front, a tangerine caught on his axe in the air or chopped on the floor, his own clips each way he faces: `docs/part-11-round-3-log.md`'s last section, `src/world/viking.js`) **The Photo Studio's Viking** ("Ok"): a crewman in costume for the passengers' photos. He marches a few steps with his shield and foam axe, then strikes a pose facing us at his photo sign, out of her way; marching, he bounces her; he eats a tangerine | `QUEUES` `browse`, `bounce` | The bounce (10f) |
| 82 | Deck 6, the atrium walk, 84.3 m | (**BUILT and APPROVED 2026-12-03**, on `fill-ship`: 20 px apart, talking face to face in her way 6 s, then turned out to us 4 s, washed, she passing behind them; the pair made again; deck 5's standing people 1 px down, level with her: `docs/part-11-round-3-log.md`'s last section) **The couple at the rail are in her way** ("Move apart and become obstacles", read, said so to the user and approved so, as the proposal's first way): 24 px apart, one hop over the two, as Restaurant Reservations' pair on deck 5. Where they stand, 44 px apart, they are a wall (1 of 20 take-offs: why the user kept them as they were on 2026-12-01). Tried 2026-12-02: 12 of 17 take-offs clear the two each way, 40 to 84 px short (`couple_tryout.py`; 3 m apart as two hops, 19 of 25 pairs, was tried too). Each eats a tangerine (their clips of deck 5). From the lunch on, as they stand there today | `QUEUES` `stand`, `over` 30, `reach` 4, as `haz_talk_5` | The bounce |
| L10 | Deck 6, the Internet Cafe's aft wall, about 73 m (the fern moves) | (**BUILT and APPROVED 2026-12-03**, on `fill-ship`: `cp_6_cafe`, the white crew door at 72.86 m, 7 px clear of the lobby's glass door open; the fern at 72.2 m: `docs/part-11-round-3-log.md`'s last section) **A checkpoint**: a hit in the cabins comes back here, not at the trunk 50 to 100 m aft. Its door set against the wall at the step's look; a mock-up first if it is of a new kind | `CHECKPOINTS` | |
| 83 | Deck 6, the Internet Cafe, 65.6 to 70.9 m (**BUILT and APPROVED 2026-12-03**, on `fill-ship`: Crew IT seated in his rolling chair, typing, swivelling, gliding back first at 3 m/s to the printer's desk, a moment there, back; no tangerine; `docs/part-11-round-3-log.md`'s last section) (**since 2026-12-03 the cafe's four stations 84 px apart and centred, his round from the forward desk's chair, x 3618, to the printer desk's, 3870; he always rolls back first, pushing with his legs, fast, turning round at each end where he must**, the user on the roughs: the log's "83's roughs") | **The computer technician on a wheeled office chair.** He pushes off and rolls between a computer (the forward desk, whose empty chair he replaces) and the printer; at each he works with his back to us, out of her way; rolling, he is fast. A hop clears him. He eats a tangerine while he works | A runner between two stops (`Hurry`'s kind), seated on the cafe's own chair as the surfer is | The running kind's: head-on the spin (9a), at her back the shove (9c), into his back the bounce (9d) |
| 84 | Deck 6, the cafe's printer, 70.6 to 72.6 m (**BUILT and APPROVED 2026-12-03**, on `fill-ship`, as the user laid it out: the printer jams, its light blinking red, thin smoke out of its top; he rolls over and thumps it; its light green, the smoke stops; he rolls back. The smoke does nothing to her; `docs/part-11-round-3-log.md`'s last section) (**the printer since 2026-12-03 smaller, on a desk of its own at 71.27 m**, the user's word: the log's section "The Internet Cafe's printer on a desk"; the technician sits at it side-on) | **Toner.** Each time he thumps the jammed printer (his raised fist, its shake and red light: the tell) it coughs a black cloud across her lane for a second. A pair with 83: the cloud while he is at the printer, the lane free while he types | `FOG`'s kind with a person as its tell, the cloud by rule in the soot's greys | Sooty, blinking, a cough (19, built) |
| 85 | Deck 6, the cabins, 59.7 m; the cabin door at 60.9 m ajar (**BUILT and APPROVED 2026-12-05** with 86, on `fill-ship`: two pillows /_ by his door, background; the log's section "85 and 86 built") (**RE-PLANNED 2026-12-03 by the user with 86**: the ajar door is the sleepwalker's cabin, which she enters; `docs/part-11-round-3-log.md`'s section "85 and 86: the sleepwalker, the user's plan", four questions open) | **A pillow on the floor** outside a cabin door left ajar: the sleepwalker's. A hop; the game's own pillows and ajar door | `SOLIDS`; `door-cabin-ajar-bg` | None |
| 86 | Deck 6, the cabins, 51.5 to 58 m (**BUILT and APPROVED 2026-12-05**, on `fill-ship`: his round 55.4 to 62.65 m, unhoppable, his cabin and its alarm; the log's section "85 and 86 built") (**RE-PLANNED 2026-12-03 by the user**: wrapped in the ship's white duvet, heaped over his head, its end dragging behind him, blue striped pyjamas, bare feet; **she cannot hop him**; her cry as below; **a tangerine rolls past him**; else his cabin (85): E at the alarm clock on the shelf by his bed, it rings (seen and heard), he comes home yawning and washed, lies down and sleeps while she is in the cabin, and 5 s after she leaves sleepwalks out to his round again. The log's section "85 and 86: the sleepwalker, the user's plan"; its art made and chosen (him, his clips, his cabin, the clock), NOT BUILT; stopped with six points of the user's at that section's end. What follows in this row is the first plan) | **The sleepwalker**: pyjamas, a nightcap, arms out, shuffling to and fro. He bounces her; her cry wakes him: he starts, yawns and stands aside; a tangerine he eats in his sleep. The maid's open door (48.9 m) is 2.6 m forward of his round | `QUEUES` `roam`, `bounce`, as deck 5's husband | The bounce |
| 87 | Deck 6, the sticker door, 40.9 to 44.2 m (**BUILT and APPROVED 2026-12-05**, on `fill-ship`: `src/world/doorjet.js` `DoorJet`, `DOORJET` in the config, `DOORJETS` in `tools/population.py`; every 4.5 s the door ajar, the new kid steps out of its left side (0.22 s, the user: "faster"), 1 px low, squirts, his smirk held while the jet runs 1.2 s down to the floor at 44.2 m, steps back in; in its way soaked, 11a; it stops at the robot's side; `?at=kid6`. **The kid made again for it and replaced everywhere** (the hot tub, the pool deck, deck 9's swinging door), approved: `assets/source/people/kid2-raw/README.md`; the round's log) (**ROUGH APPROVED 2026-12-05**: the jet an arc from the gun down to the floor, 3.3 m long (the user: "make it longer", "make it reach the floor"), not hoppable while on, passed on the robot's top. **The jet AFT** (the user, after a forward try: the kid looks out from the door's left side, the door's own ajar picture as it is, he in the doorway facing aft, his back behind the wall, the rest in front of the leaf swung into the cabin: "now it makes sense visually"), landing 44.2 m, 16 px short of the next door. **A NEW KID** (the user: "I don't like the kid's look"; try B, `assets/source/people/kid2-raw/`), his water gun held level in both hands after the user's picture, a smirk as he shoots ("I don't want this to look like someone's peeing"); **he replaces the pool kid everywhere** (deck 11's hot tub and pool deck, deck 9's swinging door). The log's section "87") | **A water pistol.** The door opens a little, the kid looks out, then a jet along the corridor (aft) for 1.2 s, about every 4.5 s. She waits for the lull, or rides over it on the robot: the jet is set lower than the robot's top (49 px) | A sprinkler's kind from a door, the jet by rule as the kid's on deck 11 | Soaked (16, built) |
| The robots | Deck 6, 24.6 to 46 m (`haz_robot`); deck 9, 30.5 to 50 m (`haz_robot_9`; **to be removed**, the user, 2026-12-12: "one robot is enough", P below) | (**BUILT and APPROVED 2026-12-05**, on `fill-ship`: run into, `robot` is 10f and her checkpoint, by her speed before the physics stops her (`preupdate`); deck 6's `seek` turns toward her as she comes into its corridor, 23.4 to 63.8 m wall to wall; `region2` checks the bounce; the round's log) **Both delivery robots bounce her** ("Ok, and he also bounces her. So does the other robot"): run into, the bounce and her checkpoint; she still hops onto its top and rides. **Deck 6's** runs to 46 m (it ran to 60 m: the sleepwalker and the maid's door have that floor now) and sets off toward her as soon as she is in its corridor: built, it waits at the bow end until she is within 900 px, which is why the user never met it. Tried as built: her hop gets by it from 8 of 9 take-offs going aft and 7 of 9 going forward. The end keeps its tangerine on the hose cabinet (26.9 m) | `Robot` in `src/world/movers.js` | The bounce |
| **Deck 7** (deck 7's step) | | | | |
| 88 | Deck 7, Magnum's, 110.9 to 112.4 m, forward of the bar's stools (**BUILT and APPROVED 2026-12-05**, on `fill-ship`: `src/world/cork.js` `Cork`, `CORK` in the config, `CORKS` in `tools/population.py`; the barman's four clips made with the bottle (`assets/source/people/barman-raw/cork/README.md`; his own face kept, no smile, his pale patches cleaned, the user), the cork the bottle's own gold head; he faces the way she comes and pops it at her, landing forward at 111.2 m or aft at 115.0 m, 0.35 and 0.22 s in the air (the user: "faster"; "from the other direction as well"); her word "Ouch!" / «Дідько! Боляче!» (the user: not "Bonk!"), gag 33 the built dizzy sit; `?at=cork7`; the log's section "88". **Then Magnum's made over** (the user, 2026-12-05): the decanter gone, a new pianist at his piano (one generated picture, `tools/build_pianist.py`) with piano music, the props washed 8% and he 20%; the log's section "Magnum's made over before 89") | **The champagne cork.** As she comes, the barman behind his bar shakes a bottle (the tell); the cork flies over the stools and lands forward of the bar, foam at the bottle. It answers her coming, as the flares do, with a lull after | The flares' timing, the pillow fight's lob | "Bonk!", the built dizzy sit |
| 89 | Deck 7, the atrium's two plaque walls, 83 to 86.5 m and 97 to 100.5 m (**BUILT and APPROVED 2026-12-05**, on `fill-ship`: `haz_plaques_7f`, `haz_plaques_7a` in `QUEUES`, one a wall; each one's walk and eating clips made (`assets/source/people/plaquewoman-raw/README.md`, 26 generations), 1 px lower (the user); the log's section "89") | **The two who stand at the plaques** (`amb_couple_7_her`, `amb_couple_7_him`, backs to us today) each walk a wall and stop at a plaque with their back to us, out of her way; walking, they bounce her; each eats a tangerine. The carpet fitter (87.9 m, until region 4) stays as he is, through the six checks at the step | `QUEUES` `browse`, `bounce`, as the gallery's three | The bounce |
| 90 | Deck 7, the forward plaque wall (**BUILT and APPROVED 2026-12-05**, on `fill-ship`: the plaque woman moved onto the aft wall, the user's "P"; plaque 4, the certificate, a picture frame, `pic_plaque`; **its picture in 2026-12-06**, the user's watercolour of a reader ("It is not a certificate, as I planned"), small in a gold frame in the certificate's place, U2; the log's sections "90" and "The plaque wall's picture") | **One plaque she reads close** (the atrium is a dead end in region 2 with nothing to find; of three ways, "B"): E at it, its close-up. **Its words and its picture are the user's, given at the step** | A quirk; `world.closeup` | |
| 91 | Deck 7, the Stardust balcony, 211.45 to 217.14 m (**BUILT and APPROVED 2026-12-05**, on `fill-ship`: a popsicle seller, the user's look "X" with popsicles, try "B"; `haz_seller_7` in `QUEUES`, his stops 0.6 m on the stage side of two held guests, 210.85 and 216.54 m, the popsicle held out; `assets/source/people/seller-raw/README.md`, 26 generations; the log's section "91: the popsicle seller". **the balcony rearranged first, 2026-12-05, the user's**: the lighting booth's door from 206.1 m to the aft end, 241.65 m, its catwalk over the stage; the seats closed up toward the entrance, one out; the log's section "91". The round and its two stops are placed against the new rows at the step; **the seller, the scoop and the lighting man all between the popcorn man's spill (to 205.8 m) and the rolling cup (from 234.5 m)**, the user, 2026-12-05) | **An ice-cream seller** with a tray on a strap walks the aisle and stops at two rows where someone sits, his back to us, handing a cone; walking, he bounces her; his hands are full: at a tangerine he turns his back. The lighting booth's door (206.1 m) is 2.4 m forward of his round | `QUEUES` `browse`, as the usher, the seats at his stops never dealt empty | The bounce |
| 92 | Deck 7, the balcony, 219.6 m, in front of the little girl (**BUILT and APPROVED 2026-12-05**, on `fill-ship`: a dropped popsicle, the user's Z, at 219.875 m between her seat and the next (the user's move), lime "so it won't look like blood", its melt the paler lime (AF): `haz_popsicle_7` in `MOPS`, the seller's own popsicle on its side, `popsicle-lying`; the log's section "92") | **A dropped scoop** from his tray. Stepped on, she slips; a hop clears it | `SPILLS`, as the ice swan's puddle | The slip (1) |
| 93 | Deck 7, the balcony, 228.3 m (**BUILT and APPROVED 2026-12-06**, on `fill-ship`, made over by the user: the two sitters either side of the empty seat at 227.0 m out of their seats (three empty seats, AK), and "an electrician on a ladder, fixing a lamp above? Sparks flying down, and an electricity discharge from above shocks us ... narrower ... clear of the sitting neighbors": the theatre's stage tech (try B) on a step ladder seen a little from the side (the ladder the user's own Paint edit, `ladder-by-hand.png`) in front of the three seats, centred on the middle one, his hands at a lamp flush on the ceiling; sparks (the tell, his flinch), two thin orange bolts to the floor (AT made over), her shock 29 (BA); washed 10% (BG); `haz_lamp_7` in `LAMPS`, `LampSparker`, `tools/build_stagetech.py`; `assets/source/people/stagetech-raw/README.md`, about 81 generations; the log's section "93: the stage tech on his ladder") | **The lighting man** stands in the aisle looking up at his rig, a clipboard in his hand. He bounces her; a hop clears him; he eats a tangerine. After near-catch 3 the lamp he was checking swings 2 m forward of him (223.1 to 226.4 m, built): the two are then met together, and are tried so (the six checks' second) (**the lamp taken out 2026-12-05**: his row is left until its step, the user) | `QUEUES` `stand`, as the host and the photographer | The bounce |
| **Deck 9** (the bow's step) | | | | |
| P | Deck 9, the officers' corridor, 30 to 54 m (**FILLED BY THE USER 2026-12-12**: the robot removed; RZ the waltzing officer and his wife about 31 to 40 m, passed at their kneeling dip, run or jumped into she goes round them with their turn and sits dizzy (45, APPROVED 2026-12-13); SA two cadets' paper planes from the doors at about 44 and 52 m, a plane in her hair when hit, one met head on in her dash sent back, both washed 20% (APPROVED 2026-12-13); the round's log, deck 9's item 8) | **A placeholder.** The corridor between the captain's door and the officer's round holds only the robot. The proposal's robot spilling the officers' coffee at two doors was not taken: "No, plan a placeholder there, I will fill it when we're implementing that part". One thing here, the user's to say at the bow's step. Its robot bounces her (above) | | |

**Left as they are, each open to change at its step** ("Ok, but those could change when we're implementing"). Looked at
in the game on 2026-12-02 (I had first given them to the user as "nine stretches of 16 to 26 m" from the data alone):
each is a stairs' lobby she arrives by with a door she has business at, or a scene's own floor; the longest free
stretch among them is 17.8 m, where deck 4's approved lobby is 15.9 m. Deck 6: the glass lift's 8 m (88.2 to 96.2 m:
Bumbot rides the lift up as she comes within 4 m, and nothing stands in that picture), the midship and forward stairs'
lobbies, the foyer (195 to 212 m: the stairs she arrives by, the checkpoint). Deck 7: the Arcade and the aft stairs'
lobby (the approved breath with its checkpoint), the forward lobby (the walk home passes it). Deck 8: 101 to 125 m (the
vase's door 8215) and 187 to 205 m (the vase's stand). Deck 9: 105 to 121 m (the linen room's door, the trunk she
arrives by and its checkpoint) and 189 to 208 m (the pantry's checkpoint, the pillows' cart). Deck 10: 181 to 205 m (the
tea's door 10230). Deck 11: 64 to 90 m (two walks out of the one lobby she arrives by) and the spa's reception and
massage room (29.5 to 47 m: her massage is the play there). Deck 12: either side of Champs' fan (the wedding planner at
83.2 m, his handheld at 97.9 m; the user saw those numbers on 2026-11-30). Deck 3's crew corridor (the first screen, its
two hints); the mooring deck and deck 11's bow tip (the finale's); the bridge (near-catch 6).

**Checked: every delivery and every necessary way** ("Please check that all the deliveries are still doable with this
plan, and no other necessary route is broken"; 2026-12-02). 27 ways listed (`routes.py`): each region's way in, the
lunch by its three stairs, the pills, the cone, the canister, the cocktail by both stairs, the coffee, the cake, the
vase, the tea, the pillows, the walk home with Bumbot: none of this part's rows is on any of them. The way into region 4
is the crew trunk's door in Bliss (118.2 m): from the stage she meets nothing new before it; from the bow side only the
case, a plain hop. On the game as built, the 22 cases that carry the loads and walk Bumbot home (`loads` and its cases,
`deliveries`, `region6`, `region8`, `region9`, `finale`): 21 pass, `loads.pills` fails for M2's reason. The measure with
these rows in `docs/part-11-round-3/whole-ship-plan.json`: no fault (nothing on a near-catch's floor, nothing within a
ride). **Every new thing is tried with her jumping on the deck below it** (M1).

**For deck 11's step, found by the same check:** the two sunbathers (115.9 and 117.6 m), expected to become obstacles
"as the old lady's sunbed", lie on the cocktail's way by the midship stairs, the way `region8` carries it. A loaded hop
is 24 px, a sunbed 36. The cocktail keeps its aft way; the six checks' fourth decides whether they stay as they are.
(**Corrected 2026-12-13:** no load comes past them: the pools spill it, so the cocktail has only its aft way. **The
cocktail's whole errand is gone through with the user right after the sunbathers,** their word: "I think it was implemented
automatically, and I never actually tested it." **Done 2026-12-14:** the old lady and her mojito made over, `src/world/oldlady.js`, the round's log "1b, the cocktail".)

**Kept for another place still:** the band's cymbal (`assets/source/things/tries/deck6/cymbal.png`): none of these rooms
has a drummer.

**The cost, a guess:** six new people (the Viking, the technician, the sleepwalker, the hand with the pistol, the seller,
the lighting man), clips for the two at the plaques and Magnum's barman (the rail couple's exist), the rest by rule or
from pictures the game has: about 250 to 300 generations and about three days more of building. Decks 4 to 6 cost
roughly twice their guesses.

## 7g. Part 12: "Washie, washie, happy, happy!" (medium; about 25 to 30 generations, a guess; added 2026-11-21)

**BUILT 2026-12-14 and approved in play, with §7f's 34** (`src/world/washie.js`; docs/part-11-round-3-log.md, "2 and 3, the buffet"). **The same day the whole café was mirrored** (the user, 11BA: "What looks weird to me is that
we wash our hands on our exit from the dining area"): he stands just inside the door from the pool deck, 161.8 m, not by the lifts. What differs from below, the user's: his uniform from
their photo (a cream short-sleeved shirt, black trousers and half-apron); both face us in the duet, which is longer (the first meeting 4.4 s); his two lines repeat while she is near; he
sings louder at her dash. No paw prints. **He is heard too since the same day** (11BT, from the user's own recording of how he sang it, nearly on one note:
`assets/source/sound/washie/`), in place of "No melody is made for the song" below.

The user, 2026-11-21: "In the dining area on deck 11, there was a crew member guy, who was standing at the entrance to
the dining area from the elevators and offering to sanitize the hands of the visitors. He was singing comedically:
'Washie, washie, happy, happy!' That's our inside meme. Suggest a fun way to add this meme into the game: placement,
looks, maybe some mechanics around him." On the design session's five pieces: **"All five."** On his look: "His was an
Asian crew member, maybe Philippine guy. Happy face, black hair. Standard waiter crew uniform." On the duet: "When they
both do the song, they should both do 'Washie, washie, happy, happy!'" On a melody: "No tune, he was just singing those
words."

**The idea:** he is the one person on the ship nobody gets past with dry hands, the cat included, and his song stays
in her head. He is not an obstacle: he never hits her, has no gag, and is not counted among part 11's.

**With the buffet, in one step (the user, 2026-11-30: "Ok"; §7f, "The fill for the whole ship").** He and §7f's 34 are built together, from one mock-up of the whole room, 160 to 196 m. The buffet's new flow runs aft to forward, so it begins where he stands: in past him, the trays, the stalls, the tables. Three things this section did not know: **he counts as someone she has business with** (an `npc_` id), or the wash by place (step 2b: whoever is not in her way is washed like the props where they stand) washes him like the café's props; **his first meeting does not start in the two seconds of blinking after a respawn** (the checkpoint's door, `cp_garden`, is 1.2 m from him); and twelve people eat a thrown tangerine now, so "Everyone else eats it" (piece 4) is true. **The floor from 185 to 194 m stays his:** nothing of the fill within his song's reach.

**Where.** Deck 11, inside, where the Garden Café (160 to 194 m) opens into the aft lift lobby: his real place. About
193.2 m, on the free piece of white wall between the checkpoint's door (`cp_garden`, 192 m; §7e leaves the door
there) and the lobby's pillar (194 m), a sanitizer stand beside him on the pillar's side. He turns to whoever comes. If
he and the stand crowd the door (`tools/check_overlaps.py`), he goes to the lobby's side of the pillar, about 194.8 m,
and the painting there moves. She first reaches him from the pool side, after the kid's jet (a dodge) and the buffet
queue (a hop), 22 m before her husband's table, her hands free.

**His look.** The user's words above, and nothing from a photo. A pro character in the cast's style (the drill's
officer as the style reference, size 64, side view): short black hair, a wide happy smile, a small spray bottle held
up in one hand like a microphone. **His uniform is the real ship's waiters', not the game's waiter's.** The design
session first wrote the cast's `waiter` (a white jacket, black trousers) as the model; the user, 2026-11-21: "No, that
uniform doesn't match. Don't reference him." So the cast's `waiter` is not his model, in look or as a style reference.
What the real uniform is, is not settled: a web search and the user's photo of the café (no crew in it) did not show
it, and one careers site's line (a white long-sleeved shirt, black trousers, a yellow tie) is unconfirmed. **It is
decided with the user at the build** (the user, 2026-11-21: "We'll decide on the uniform look when building"): the
building session asks before his character is generated and shows the tries as always. `python tools/check_people.py --heads washie` before any clip. His clips: `sing` (his loop: he sways from
foot to foot and sings into the bottle), `squirt` (the arm out, two squeezes), `wiggle` (the duet's "happy, happy"),
`wash` (he catches a tangerine, squirts it, polishes it on his sleeve and tosses it: the fruit in his fist until the
frame the hand opens, then the game's). Hers: one clip, facing him: her hands held out, rubbed, then the same wiggle
(skeleton-v3 from her character; `tools/build_heads.py` after her sheet is rebuilt). The squirt itself is drawn by the
game, two fine puffs, as the kid's jet is.

**The five pieces.**

1. **The first meeting cannot be missed.** The first time she comes within about 1.5 m of him with free hands, he
   steps out with the bottle and she stops, for about three seconds and no longer: her hands out, his squirt, she rubs
   them, and both wiggle, **each with the whole line over the head: "Washie, washie, happy, happy!"** (the user). Her
   hands sparkle a moment (the pickups' glint). Flag `washie`, kept in the save. Before she is that near, and ever
   after, he sings alone as she comes within about 4 m: "Washie, washie!", then "Happy, happy!", on his clip's beats.
2. **After that he never holds her.** He sings as she passes, once a pass. Stopping beside him with free hands (or E)
   plays the duet again, and any move key ends it at once. **With her hands full** (a tray, the cone, the canister,
   the coffee, Bumbot in her arms) he sings and waves her through and no scene starts: the cone's 45 s and the
   coffee's 50 s are untouched.
3. ~~**The cat paid too.**~~ **Dropped 2026-11-24** (the user, shown generated prints: "None of those looks like his
   prints. Let's drop the prints entirely": every paw print of his is gone from the game, the dust on deck 8, the balcony's,
   the wet trail from the pool). What it was: from near-catch 5 (`bb5`) until she has eaten with her husband (`table`): a few wet paw
   prints on the floor up to his spot from forward (about 3 m), and past him about 4 m of foamy ones, small heaps of
   suds that glint now and then. No words. **These prints are built here:** ~~the population spec's `sec_pawprints`
   (wet prints from the pool at 131 m aft to the machine at 213 m) was never built and is in no part of this plan;
   the design session told the user they "already run past this spot", wrongly, from the spec.~~ **Corrected
   2026-11-23: a trail was built in step 6** (`src/world/lido.js`, `paws`, `LIDO["paws"]` in `tools/population.py`):
   small blue prints from 141.2 to 213.6 m, shown at the beat and faded out over 90 s (checked by `region6`). So the
   prints by him must be reconciled with it (one trail or the other by his spot, not both), and the pool's sequence is
   being reworked by the user (§9, U17). ~~Only the stretch by him is built. The whole trail stays the user's to ask
   for: 82 m of prints leading aft could read as "go there".~~
4. **A tangerine thrown to him comes back washed.** Everyone else eats it. He takes one that reaches him (thrown, or
   lying within his reach: `people.offered`, `loose.claim`), plays `wash`, and tosses it back to her
   (`world.tossOver`), glinting as it flies; her count is as before. If she has left the café's end by then, it is
   set rolling on the floor toward where she went, a loose tangerine like any other. From how far a lob and a throw
   in a jump reach him is measured by a sweep and said to the user.
5. **The song stays in her head.** Once `washie` is set, about one of her idles in four anywhere on the ship comes
   with a small speech popup over her: "♪ washie, washie…". Never while she carries something, holds Bumbot, or in a
   scene (her idles do not play then anyway).

**Left out on purpose** (said to the user with the proposal): his squirt is nothing to dodge (the kid's jet 40 m
before is that already); the buffet's fruit is not locked behind clean hands (she passes the fruit before she meets
him).

**Texts** (`src/lang.js`, the same words in both languages, as her «Кісюнічка!!!»: it is their joke as it was sung;
the design session's proposal, the user did not object): `washie.a` "Washie, washie!", `washie.b` "Happy, happy!",
`washie.all` "Washie, washie, happy, happy!", `washie.hum` "♪ washie, washie…". If the popups' lettering has no ♪, it
is drawn in its stroke, as × and ∞ were for the HUD. **The duet's two popups stand 30 to 40 px apart and each line is
wider than that:** how they sit (the line broken in two, one higher than the other) is mocked up over a real shot of
the spot and shown to the user first.

**Sound.** No melody is made for the song (the user: "No tune"): the words are the popups. One new effect, the
squirt's two puffs (the design session's addition; the user hears it on the soundboard before it stays).

**Art, about 25 to 30 generations** (a guess): his character 10; `sing`, `squirt`, `wiggle` about 3 each; `wash`
about 5; her clip 2 to 4; the stand 1 or 2 (the atlas has a `sanitizer` of 12 x 26 px that was never placed: looked at
beside her first); the heads' estimates about 2. ~~The prints are a few px each: made at their size by hand, wet and
foamy, and shown enlarged on the café's and the lobby's real floors (the lobby's is patterned blue).~~ (No prints: item
3 dropped, 2026-11-24.) Everything shown
to the user in the chat before it is placed, the clips composed over a real shot of the spot.

**Open for the build:** his uniform (the user's description, above); where exactly he and the stand fit (above); ~~whether the foamy prints read on the lobby's
floor;~~ the duet's two popups; that the first meeting's stop does not start while she is in the air or sliding.

**Tests:** a case `region6.washie`: the first coming with free hands plays the scene, sets `washie`, and she can move
again within 3.5 s; the second coming does not hold her; with the cone in her hand no scene starts and her speed
across 190 to 196 m is unchanged; a tangerine thrown to him comes back and the count is the same; ~~the prints are there
with `bb5` and gone with `table`;~~ the hum shows only after `washie` (the idles' draw seeded). `region6` whole (the
cone's run to the kid, the canister), `lang`, `boot`; `python tools/shoot_people.py washie`;
`tools/check_overlaps.py` lists nothing. The start place `?at=buffet` is 23 m forward of him.

**The documents, as it is built:** `docs/population.md` (deck 11's rows), `GAME_DESIGN.md` §6.1's region 6, `CLAUDE.md`'s row for `src/world/lido.js`, `tools/cast.py`.

**When, and the date.** (2026-11-30: he is built in one step with the buffet, §7f's 34: above.) About a day and a half by the design session's guess (him and pieces 1 and 2 a day; 3 to 5
half a day). Part 11 had used the spare days, so this moves the likely end from near the 25th of December to about
the 27th, and the slow end past New Year's Eve unless something gives. The user was told before choosing. **He is
built before part 11's P2, P1, 14 and 10,** and if the date presses, the balloons (14) and the ladder (P1) are dropped
before any of his five pieces (the design session's ranking, said to the user with the proposal: their own joke is
worth more to the gift than either).

## 7h. Part 13: the balconies' doors (small to medium; added 2026-11-23)

**Built 2026-11-25, in the balconies' remake** (`docs/balconies-remake-log.md`): each balcony's recess has its cabin's
sliding glass door (generated, plain glass), and the six she can use show the same door slid open on the lit cabin with
a sheer curtain in the doorway (`assets/ship/balconies/unit.png`, `unit-ajar.png`, `tools/build_balconies.py`). Left as
they were: out of the doors' wash and pulse (`SKIP_DOORS`).

The user, 2026-11-23, shown the balconies while every other door she can use was made a secret (washed like its
neighbours, revealed by the pulse, `src/highlight.js`): "Leave them as they are, but they don't look like doors at all.
When we're done with this update, remind me to work on the balcony doors."

- **What there is:** five balconies whose cabin she enters from outside (`balcabin8m`, `balcabin8a`, `balcabin9`,
  `balcabin9a`, `guest10`: rooms with a `balcony` door in `tools/population.py`). From the balcony the way in is
  `balcony-ajar`, drawn in code in `src/world/outside.js` (`make('balcony-ajar', 34, 98, ...)`: the glass slid aside on
  the lit cabin), with a curtain blowing out (`balcony-curtain`); the balconies round it show the ship's side, dark
  shut glass in its tiles, not doors. E there takes her in (the ship scene's `routeDoorAt`). Left out of the doors'
  wash at rest and still pulsing as a full-colour thing (`SKIP_DOORS` in `src/highlight.js`).
- **First, for the user:** the balcony and its neighbours as they are, and mock-ups of a balcony door that reads as one
  (by `CLAUDE.md`'s art rule a picture is generated, not drawn in code), composed over a real shot of the spot at the
  game's pixels; the user chooses. Then whether it is washed like what stands round it, as the other doors are.
- **Then:** the picture placed for all five (and its pairing with the cabin's own door picture inside, `Room.full`),
  `tools/check_overlaps.py`, the `highlight` playtest, and a look at each balcony in the running game.

## 7i. Part 14: what is still drawn in code, generated (large; about 3,100 generations with fixes; added 2026-11-25)

**Of the balconies, done 2026-11-25 in their remake** (`docs/balconies-remake-log.md`): the recesses and their doors,
the washing (a line on two poles). Still by rule there, flat by nature: the glass fronts, their rails and posts, the
partitions' edges and fins, the rail towels.

The user, 2026-11-25, after the rooms were redecorated and the cold room's canister generated: "What else is there drawn
in code in the game?", then "Estimate the cost in PixelLab generations if we do all of those. Based on our history",
then the decks' walls and carpets added, and "Include them in the plan, placing the current group 4 last".

**The rule it follows** (`CLAUDE.md`, "Art"): art is generated, not drawn in code; code stays for what is flat by nature
(a band of colour, a wash, a rope's line, water, steam). **Left in code for good:** the sea, the sky's gradient, the far
background (its clouds are generated already), the decks' dims, the effects (steam, the dryer's air, notes, sparkles,
confetti), the signs (`src/signs.js`, a pixel font by rule, the user's), the popups' frames (generated already).

**How each piece is made** (what worked this month): a small thing generated at its size (`create_image_pro_flash`,
5 generations a try, three tries; the canister, the restrooms' door); a thing the game already draws is redrawn from the
game's own picture of it (`edit_image_pro_flash`, "keep every shape ..., change only the finish"), so it keeps its size
and place; a piece in its spot is inpainted into the game's own picture of it and cut out by what changed. Raw tries in
the chat first, then the piece placed in a real shot at the game's pixels, the user's word, then the game. A thing she
or someone holds in a clip keeps matching that clip (the cone, the cloche): look at the clips before replacing it.

**The estimate's basis:** a small prop 15 (three tries at 5); a picture up to 256 px 27 (three takes at 9), wider in
parts; fixes and second rounds about a third more (the chapel 54 on 189; the restroom 51 on a planned 33), half more for
the architecture.

| Group | What (the code's names) | Pieces | Base | With fixes |
|---|---|---|---|---|
| 1 | **First, the last three rooms** (**built 2026-11-25**: A, A, A; her crew cabin redrawn without Bumbot's picture, his picture and a generated flag put back; 117 generations, the flag 15 more), the same way as the others (`tools/redecorate_rooms.py`): her crew cabin (her mirror and bed kept as drawn), cabin 8206 (the shower, the desk and the bed, which close-ups and clips rest on, kept), the lifeboat's inside: **sent to the generator without its portholes** (the round windows taken out of the picture it is given, the hull drawn on through them), **and the current portholes pasted back afterwards on exactly the same pixels** (the user, 2026-11-25: its takes of 2026-11-24 drew them differently in each part, plain in one and rimmed in the other); its parts' join made to agree | 3 | about 85 | **about 115** |
| 2 | **The small placeholder props** (`src/world/world.js`'s "small pictures drawn here until the real ones are made" and the others like them): the pool attendant's hut (`pool-hut`), ~~the painter's bucket~~ (gone with him, 2026-12-14), the switch box (`switch-box`), the big crate and the crate (`crate-big`; `crate` in `src/textures.js`), the party balloons (`balloon`, `balloons`), deck 12's sunbed (`sunbed`), the engineer's toolbox (`toolbox`), the windsock (`windsock`), the theatre's scenery flats (`flat-palm`, `flat-sun`), the stage's microphone cable (`cable`), the gallery's cat painting on its easel (`easel-cat`) and its cat photo (`photo-cat`), the Library's rope stand knocked down (`rope-down`), a towel on a balcony's rail (`rail-towel`), the two looks through doors (`peek-sea`, `peek-knit`), the chess pawn (`chess-pawn`), the hatch's lid (`hatch-lid`), the trays and their loads (`tray`, `tray-18`, `tray-22`, `load-cloche`, `load-cone`, `load-stub` in `src/world/carry.js`), the checkpoints' lamps off and on and the crew doors' card readers (`src/textures.js`). (The balcony door ajar and its curtain are part 13's; the little side table, `sidetable`, part 9's.) | about 26, some in pairs or states | about 400 | **about 540** |
| 3 | **The bubbles' pictograms** (`world.icon()`): tray, pills, book, cart, soft serve, canister, door, camera, cocktail, coffee, cake, horn; one style for all twelve, 16 px | 12 | about 120 | **about 145** |
| 4 | **The venues' furniture and fittings drawn by the ship scene and by hand**: the dining room's reservations desk (`drawReservationsDesk`), the stage (`drawStage`), the basketball court (`drawCourt`), the shuffleboard (`drawShuffleboard`), the chess board (`drawChess`), the sauna's stove (`drawSauna`), the funnel's top (`buildFunnel`), the pergola, the canopies and the sun cover, the bunting, the gangway, the portico, the wave and burl panels, the deck directory, the marquee; the casino's roulette and blackjack tables and its balcony's parapet (`tools/draw_casino.py`); the boats: the lifeboats, the tender, the rescue boat (`tools/draw_lifeboat.py`, with the lifeboat's hatch pieces matching) | about 23, several wide, in parts | about 700 | **about 950** |
| 5 | **The decks' walls and floors** (16 px tiles painted by `draw_tile` in `tools/build_ship_map.py`): about 28 walls (the cabin corridors' cream wallpaper with its lattice, the crew corridors' steel, each venue's own, the end walls) and about 20 floors (the cabin corridors' blue-grey carpet, the lobby, dining, theatre, library, casino, kids', arcade, café, Spinnaker and Bliss carpets, wood, the gym, the bridge, the cantina, deck paint, pool tiles). Each venue's wall and carpet together, redrawn in place from a strip of the real corridor and cut into a seamless repeat, about 27 a venue. **The builder lays a repeat of 64 or 128 px** (each column its slice of the period; a 16 px repeat of a generated texture reads as a stamp), and whatever the game draws as wall in front of her matches it, as the ship's side's tiles did in step 11. **A pilot first: the cabin corridors' wallpaper and carpet** (about 30 to 40), shown at the game's size and zoomed out over a whole deck (a busy repeat reads as a pattern over 250 m) | about 25 venues | about 675 | **about 900** |
| 6 | **Last: the architecture**, laid by rule along whole decks: the stairs (`drawStairs`), the lifts (`buildLift`), the escape trunks (`buildTrunk`), the atrium (`buildAtrium`), the pools (`buildPool`), the corridors' windows, downlights and coffers. Each a system of repeated pieces, tiled as the walls are; only where something looks clearly wrong, on the user's word, piece by piece | about 8 systems | about 300 | **about 450** |
| | **Total** | | **about 2,280** | **about 3,100** |

**What could push it up:** the things carried in clips (the cone and its stub in the kid's and her clips, the cloche):
a new picture may need those clips made again, about 50 to 100 more. Group 5's builder work (two or three sessions with
the user's review) and group 6's tiling are the uncertain parts. **The time is the real cost, not the generations**
(9,135 left on 2026-11-25, the cycle refilled 2026-12-24): groups 1, 2 and 3 are cheap and safe against the New Year (the rooms first: the user,
2026-11-25); group 4 is what she walks past; group 5 after its pilot; group 6 last.

**Then, for each group:** the pieces' data where they are placed, `tools/check_overlaps.py`, the scenarios that touch
them (by name: `grep` the playtests for each piece's key before it changes), `boot`; the art and its jobs in a README
beside it; the progress log.

## 7j. Part 15: the Medical Center, a room she can enter (medium; about 50 to 80 generations, a guess; added 2026-12-07)

**Planned by the Design session and approved by the user, 2026-12-07 ("Yes, approved"). Built the same day by the
Refinement session (branch `refine`), each step approved: about 190 generations (the room 123, the bell 13, the chart 6,
the scale 3, the strip and the bubble 45). Not to be built again.** The log: `docs/progress-decisions.md`, its entries of
2026-12-07; the art: `assets/source/ship/redeco/medical/README.md`. The plan below is as it was written; **what was built
differently:**

- **Where the room is:** the plan's place lay over 3.5 m of her crew cabin (the user asked). It is further forward, 80.8 to
  88.8 m, its door at px 227 and not 59, the pieces in another order: the counter, the couch, the scale, the door, the
  desk, the chart. It has a porthole with the live sea.
- **Its look:** "Modern cruise ship medical bay. Not a clinic" (the user), not the corridor's working look.
- **The eye chart:** covering one eye did not read from behind. She scratches the back of her head, then turns and shrugs
  (the user's).
- **The scale's needle** starts at the bottom left (the user), not at the top; the tangerines' idea kept.
- **The strip is there from the start of the game** (the user: "it is better to be able pick up the pills from the start"),
  not once he has asked; and the HUD shows it while it is in her pocket. It stands on the counter, 10 x 7 px; there is
  no tray.
- **Besides the plan:** her pictures from behind and with her hands full stood 1 px over the floor, lowered; her hair at
  the mirrors made again (6 generations more).

The user, 2026-12-07: "On the deck 3, there's a door to Medical Center. I want to make it enterable. Let's think
thoroughly, what would make sense placing there? I would go for the stage manager's pills, but that move would make his
own room pointless. Also, not sure about the delivery route. I would try to solve it somehow, so that both rooms would
have purpose." On the options: "Let's do D, and C on top of it. Design the room carefully for both purposes. No nurse
needed, no special day after mechanic needed. When the stage manager gets his pills, they go from the Medical Center as
well." On how the pills leave deck 3: "5" (a strip of tablets, in her pocket). On the chart: "Plain chart for now, maybe
I'll update it". On the three moments: "Plain". On the couch: "Background". And: "His bubble has to indicate pills, but
not in a bottle. It should be something more generic, so both pill options would fit."

### What it is

The Medical Center's door on deck 3 opens. Behind it is a small room with nobody in it:

- **from the first minute**, three plain moments by E with empty hands (a desk bell, an eye chart, a scale), and a
  couch behind a curtain that is only background;
- **once the stage manager has asked for his pills** (near-catch 3 over), a strip of tablets on its counter: a second
  answer to his wish. His shelf keeps its bottle exactly as it is. Either one gets her the Entertainment card, and
  whichever she did not bring is gone from its place once he has his pills.

Neither room is pointless: his cabin is the near way with a load that can spill, the Medical Center the far way with
nothing to spill. And the sign on the door no longer leads to a dead door for a player who reasons "pills, Medical
Center".

### What it rests on (read from the code and the running game on `main`, 46f15ffa)

- **It is the first door she faces.** The intro leaves her 56 px forward of her cabin's door, turned forward
  (`WALK` in `src/intro.js`); the Medical Center's door is 3.3 m ahead of her, the ladder up 6.8 m behind her. Both of
  the intro's hints ("← and → to move", "E to interact") are up before she can reach it.
- **Nothing in her hands leaves deck 3.** The service ladder (`TRUNKS`, "crew", 95.6 m) is the deck's only way out and
  she does not climb with a load ("🪜 ✋"). So what the room gives is a pocket thing (the user's choice, 5): the take's
  pocket path is still in the game (`take()` in `src/world/world.js`: `save.items.push(name)`, `closeup(name)`), unused
  since the pills became a load on 2026-11-26.
- **The distances.** Today: the stage (deck 6, 248.5 m), down the theatre's trunk (240.2 m), his door (231.6 m), about
  17 m; back with the bottle by the aft stairs, about 90 m and two flights. The Medical Center: about 163 m from the
  stage each way (deck 4's whole corridor or deck 6's, the midship lift 12 m from the ladder). With her hands free it is
  only a walk, and nothing on it is new.
- **The laundry chute lands 16 m from the ladder** (the laundry, 111.6 m on deck 4): later in the game deck 3 is near.
- **Her cabin's bowl of three tangerines is 4.5 m from the door** (`tan_3_bowl_1` to `_3`).

### The room

`ROOMS` in `tools/population.py`: `dict(id="medical", deck=3, m=85.5, width=384, look="medical", door="crew")`, its door
at the room's 59 px as the other rooms', so it reaches from 84.3 to 92.3 m. No plate of its own: the corridor's plaque
"Medical Center" over the door stays as it is (whether the builder lets a crew door go without a plate is checked
first: `maid6` and `nook` have none, but neither is a crew door), and so do the first-aid cabinet and the bench beside it. The corridor's
background door (`put(crew, CREW_DECK["medical"], "door-crew-bg")` in `tools/build_ship_map.py`) gives way to the
room's own, which rests washed and pulses as every door she can use does. Not a checkpoint (her cabin's door, 4.5 m
aft, is one). A start place `medical` (`?at=medical`), with its line in `docs/start-links.md`.

**The layout** (the rough: `docs/medical-center/rough.png`, drawn flat by `docs/medical-center/rough.py`, her beside
the pieces at her size; it shows a card on the desk where this plan has a wall notice).
Bow on the left; px from the room's left edge, heights over its floor:

| Where | What | Its size | What it is to her |
|---|---|---|---|
| 44 to 74 | The door | the crew door's | The way out |
| 92 to 138 | A desk, a stool pushed under it; on its top a desk bell | the top 33 px up (her waist), the bell 10 px | **1, the bell**: E within 12 px of 114 |
| over the desk | A small wall notice, "RING FOR NURSE" | the corridor's notice look, two lines | Why nobody is here. A label, not a hint |
| 152 to 172 | The eye chart on the back wall | 20 x 30, from 40 to 70 px up: its middle at her eyes | **2, the chart**: E within 12 px of 162 |
| 184 to 215 | The scale: a platform, a column, a round dial; a height rod on the wall behind it | the platform 4 px, the dial's middle 54 px up, the rod to 76 px | **3, the scale**: E within 12 px of 195 |
| 226 to 304 | The examination couch, a curtain on a rail drawn half way across it | the pad 30 px up, the rail 92 px | Background (the user) |
| 314 to 370 | The dispensary: a steel counter, a small tray on it; on the wall over it a glass medicine cabinet with a red cross | the counter's top 37 px up, the cabinet 48 to 88 px | **4, the strip**: on the tray, E within 12 px of 341, only from `bb3` to `pills` |

The five spots E acts at (59, 114, 162, 195, 341) are 33 px or more apart, so the first thing E finds is never in doubt.

**Its look.** Deck 3's working look, as the corridor outside: painted panels over the green dado, tube lights, a plain
floor; clean and a little clinical, not a guests' room. Made as the rooms are since 2026-11-24: the flat rough at the
game's px (the Design session's, to be drawn finer), redrawn in place by `edit_image_pro_flash` ("keeping every shape
exactly where it is"), in two parts cut where the wall is plain (between the chart and the scale, about x 178), two or
three looks shown for the user to choose, the floor's rows the ship's own put back. Above the floor washed 30% toward
its wall in the game, as every room she enters; its door drawn in full colours and washed by the game.

**What is not part of the redraw** (taken out of what the generator is given, or pasted back by its own pixels, so
that each stays one picture in every state):

- the bell (two pictures: up, struck);
- the scale's needle (drawn by rule over the generated dial);
- the eye chart: a piece of its own, built by rule from a list of rows of letters (one big letter, then rows of more
  and smaller ones down to dots), laid on the wall. **Plain for now; the user may give its rows later**, and then it is
  one list changed. If the user wants to draw it by hand instead, it becomes a `-by-hand` file no tool writes;
- the tray's strip (the game's own pickup).

The bottles in the glass cabinet are the picture's, washed with the room, never hers: only the strip on the tray is.

### The three moments (plain: no chime, no count, not secrets)

(**Secrets since 2026-12-13**, the user: `sec_bell`, `sec_eye_chart`, `sec_scale`, each chiming once she has done it to its end.)

`QUIRKS` in `tools/population.py`, in the room as `quirk_stall` is in the restrooms; ids `quirk_bell`, `quirk_chart`,
`quirk_scale`; each again at every E; any key after a moment ends it, as every quirk; each piece pulses where E would
act (`IN_ROOM` in `src/highlight.js`, by its own shapes). Each clip of hers is her own character's (`animate_character`,
skeleton-v3, poses written for it), started from the frame of her built sheet she shows at that moment.

1. **The bell.** She turns to the desk and brings one hand down on the bell: its struck picture for two frames, a
   ding from the bell's place (a new effect, `deskBell`; the user judges it on the soundboard). A silent wait of 0.9 s,
   her look round (`idle-look`), then she turns to us and shrugs (`shrug()`), free as it plays. The captain's door's
   pattern (`knock()` in `src/world/bow.js`), without its chime.
2. **The eye chart.** She turns her back to us, as at the cat photo. One hand goes up over an eye, the elbow out to
   the side, her head leans a little toward the chart; then the other hand, the other elbow; then she turns back to us.
   **The doubt, said now:** a hand over an eye seen from behind reads only by the elbow. If its strip does not read at
   the game's size, the moment falls back to her looking at the chart with her back to us (the cat photo's look) and
   nothing more, rather than rounds of fixes.
3. **The scale.** She steps onto the platform facing the dial (her picture 4 px up while she is on it; the clip made on
   the game's own scale, the scale the world's picture), the needle swings past its mark and settles (by rule, on the
   scene's clock: a damped swing), a creak; she leans to read it and steps back down (a clip of its own or the same one
   backwards: a step down backwards is how one leaves a scale, but it is looked at as a strip first).
   **Proposed, the user's to strike:** the needle rests further round the more tangerines are in her pocket (her
   cabin's bowl is next door), to an end stop; no words anywhere.

### The strip of tablets (the far answer to his wish)

- **The pickup.** `ITEMS`: `"item_strip": ("medical", 341, "item:strip", "flag:bb3", 39, "thing:pills-strip")`, and
  gone from `flag:pills` (an `until`, as the sources have; `ITEMS` has none today). On the tray only once it is hers
  to take (the user, 2026-12-02: "Place all of them there only when they are collectible"), glinting as every pickup,
  pulsing where E would take it. E takes it into her pocket and its close-up shows, as for every pocket thing. Her
  hands stay free: the ladder takes her, nothing can spill it, every hit is its own gag as always.
- **His shelf's bottle is untouched:** still a load, still by the aft stairs, still spilled by a hit with a fresh one
  on his shelf (`item_pills` in `SOURCES`, `until flag:pills`). She may hold both; nothing forbids it.
- **At him** (`pills()` in `src/world/story.js`): today it asks `w.carry?.kind === 'pills'`. It becomes: the bottle in
  her hands (as now, first), or the strip in her pocket. With the strip she turns to him and it comes out of her hand in
  a clip of hers (the hand that offers a tangerine; placed by her fist's pixels frame by frame, never out of the air
  beside her), crosses to his hand as the bottle does, then the same end: his last sneeze, the card, `pills`. The strip
  leaves `save.items` with it. With neither, his bubble hops, as now.
- **When he has his pills, both places are empty:** the shelf's bottle (already so) and the tray's strip, whichever
  she did not bring (the user's word). A strip still in her pocket when she gave him the bottle goes too, silently.
- **Its pictures.** A close-up `strip` (about 100 px: a blister strip of round white tablets on foil, in its own
  colours if the palette spoils the foil: `OWN_COLOURS`), two or three tries for the user to choose. Its world picture
  is not the close-up shrunk: a thing of about 10 x 3 px lying flat is built at its size, feature by feature (foil, a
  row of white tablets, a lit top edge), and shown on the counter beside her, at 1:1 and enlarged, before it is placed.

### His bubble: pills, not a bottle

The stage manager's wish (`bubble=("pills", ...)` on `npc_stagemanager`) shows the bottle (icon 19 of
`assets/source/popups/tries/icons/`). It becomes **two loose pills: a two-coloured capsule and a round white tablet
with its score line**, which fit a bottle and a strip alike. Made as the icons were (18 x 18, the palette's; three or
four tries), shown enlarged and in his bubble in the running game for the user to choose, then `ICONS["pills"]` in
`tools/build_popups.py` points at it: the name stays, so nothing else changes. The old pictogram drawn in code
(`icon()` in `src/world/world.js`, `pills`) is looked at: if anything still shows it, it is drawn again to match; if
nothing does, it goes. The check at the game's size: it must read as medicine, not as sweets or eggs (the capsule's
two colours carry that).

### What it touches besides

- **Tests.** `deck3`: the door opens, each of the three moments plays and hands her back, the tray empty at the start.
  A new case `region3.strip`: after near-catch 3 the strip is on the tray; taken, she climbs the ladder with it; E at
  him gives the card; the shelf's bottle is gone. Its twin in `pills_for_the_stage_manager`: the bottle delivered, the
  tray empty. `highlight` (the door and the four pieces pulse), `sound` (the new effects), `boot`,
  `tools/check_overlaps.py` must list nothing. Only these are run; the whole suite is not started unasked.
- **Looking closely.** The room from the corridor and from inside, in each state (the start; after `bb3`; after
  `pills`); the door's pair laid over each other; the deck above and the outside view (O) with her in the room; every
  piece enlarged beside her; `fill-method.md`'s table run before any preview.
- **The documents, with the build:** `GAME_DESIGN.md` (deck 3's paragraph in §5, the errand in §6.1's region 3, the
  cards' and the people's tables), `docs/population.md` (deck 3's row for 85.5 m, the items, the stage manager's row),
  `docs/progression.md` ("whose pills are down in his cabin on deck 4": or in the Medical Center), `docs/start-links.md`,
  `CLAUDE.md`'s table, the raw art and its ids under `assets/source/`.

### The order, each step shown and approved before the next

1. The room's finer rough, then its looks; the user's choice; the room in the game with its door, nothing in it to do.
2. The three moments, one at a time: its strip and GIF in place, then the game.
3. The strip (its close-up tries, its world picture on the counter), `pills()`, his bubble's icon (its tries).
4. The tests, the documents, the commit; "safe to compact".

**Where it stands in the plan's order is the user's:** it is optional, and the fill's steps and the release's date come
first unless the user says otherwise.

**The cost, a guess:** the room 20 to 35 (two parts, the looks), her three clips 10 to 20, the bell and the scale's
pieces about 5, the strip's close-up and the icon about 10 to 15: 50 to 80 generations, and about a day and a half of
building. `get_balance` says what is left when it starts.

## 7k. Part 16: the visual overhaul, the third round (large; added 2026-12-17)

The user, 2026-12-17, after the promenade and the hull: "check whether any other areas need visual overhaul that we recently did for a lot of places on the ship". The
Refinement session looked over every deck from end to end, the bow, the funnel and the ship from outside, beside the places already redone; the user chose and ordered.

**When:** "We will do that when the deck 12 is closed. ... We're not implementing any of that now." Nothing of it is begun before the user says deck 12 is closed.
**Since 2026-12-18 (the user):** the Refinement session goes on with the Internet Café, then Tradewinds, then the Art Gallery is shown to the user, without waiting for deck 12.

**The order (the user's):**

| | Place | What looks behind the places already redone |
|---|---|---|
| 1 | **The funnel** (168 to 196 m; the horn's scene, region 8) | Its side flat navy with thin crossing lines; "NCL" in an ordinary computer font on plain bands; the pipes brown blocks; the stairway and its railing hairlines, beside the promenade's new ones. Its top's horn, telescope and toolbox are generated and stay |
| 2 | **Le Bistro and Los Lobos** (deck 12, 202 to 214 m): **DONE 2026-12-18** by the Implementation session, with the lamp L4, on the user's word (12AK; the fill's log); their people too (the anniversary couple, the violinist and the extravagant lady, the bartender with his blender) | One dotted wall, one orange wall, a few pieces before each |
| 3 | **The sun deck** (deck 12, 110 to 146 m) | Thin glazing, plain posts, loungers few and scattered |
| 4 | **The Internet Café** (deck 6, 64 to 74 m): **DONE 2026-12-18** by the Refinement session, with the girl's loop (6C; `tools/build_cafe6.py`) | Nearly empty: a pale wall, three desks, a printer |
| 5 | **The Art Gallery** (deck 7, 130 to 150 m): **DONE 2026-12-18** by the Refinement session (7N; `tools/build_artgallery.py`) | A bare white wall, small pictures far apart |
| 6 | **Tradewinds** (deck 7, 172 to 186 m): **DONE 2026-12-18** by the Refinement session, its wall (7F; `tools/build_tradewinds.py`) and its things (7J) | Small things in a row along a bare pale wall |
| 7, **optional** | **The bow** (deck 7's mooring deck, 0.5 to 21.4 m; the finale) | Almost bare, its few fittings hidden behind the railing |
| 8, **optional** | **The cabin corridors** (decks 4, 5, 6, 8, 9, 10, 826 m; deck 4's gangway lobby, 60 to 74 m, **DONE 2026-12-19** by the Refinement session, 4A; `tools/build_gangway.py`) | One flat cream wall and flat orange doors on six decks. The user's photos `reference/photos/corridor.heic`, `cabin_door.heic`: wood doors in steel frames, round ceiling lights, a handrail, gold-framed pictures, a patterned carpet |

**Pictures of each as it stood that day**, with finished places for comparison: `docs/overhaul-round-3/sheet-1.png`, `sheet-2.png` (numbered by the look's own list, not by this order).

**Seen in the same look, offered and not chosen** (not to be begun without the user): the Stardust Lounge's seats and its balcony, ~~Cagney's~~ (made again 2026-12-18, the user's word), ~~the Sushi Bar~~ (the same), ~~Teppanyaki~~ (the same), the Library,
Magnum's, ~~the casino~~ (made again 2026-12-19, the user's word), the Windjammer, La Cucina, the gift shops and photo studio, the Photo Gallery, the pool deck, the Chapel's lobby, Splash Academy, the massage room and the salon.

**What holds for every place, from the rounds before:** one place at a time, its look approved on a rough of the place as the game shows it, then in the game; the layout and what is
played there kept; the user's photos and the real ship first; no view into a far room behind a venue's wall; washes only 35, 20, 12 or 8%; everything placed checked by rule against
what stands there; the hull stays flat, with no seams, joints or lines.

**The cost:** to be asked with `get_balance` when it starts (86 generations were left on 2026-12-17; they refill on 2026-12-24).

## 7l. Part 17: the stairs' blockers, one by one (medium; added 2026-12-17; **done 2026-12-18**, the Refinement session)

The user, 2026-12-17: "Next are the current stair blockers. We already did a good job on a few of them recently: a viking guy, sitting on the stairs, the guys pushing a sofa, the
guy fixing the wall. Let's take a look at every stair blocker and see if they/their position make sense." **One by one, in the order of this list** (the user: "Why not do one by one in the
order you listed?").

**What was found:** in the ones the user likes someone is **on the steps**, and one sees why she cannot pass. In the rest a rope with a sign does the blocking, and the people or things
stand beside the stairs. As they stood that day, as she meets each: `docs/stair-blockers/as-found-1.png` (1 to 4), `as-found-2.png` (5 to 8).

| | Flight, until | What is there | State |
|---|---|---|---|
| 1 | Deck 5 forward, up to 6; until region 2 (`search`) | The security officer, on the second step, looking up | **Done 2026-12-17** (the user's B, then "one stair down. Don't make him turn or shake his head") |
| 2 | Deck 5 midship, up to 6; until region 3 (`cleaner`) | The cleaner on the fourth step, facing up, mopping the step above (`amb_clean_5`, her `mop-stairs`: her own mop clip with the head set on that step by rule, free); under the mop the puddle it leaks through the open steps, 48 px, wet for good (`haz_mop_5`, a drop falling into it); the yellow WET FLOOR stand forward of it (105.0 m); no rope at the foot, WET FLOOR on deck 6's end only. As found: she mopped in front of the dry stairs, in her way, a strip forward of them wet by turns | **Done 2026-12-18** (the user: "there's some leak onto the floor, making the puddle. The cleaner stops bouncing us", then the leak under the mop, the mop to match the stairs, the stand where the rope was, then where the user circled, the puddle a little wider). The lunch hops the puddle now (26 to 44 px short of its middle) |
| 3 | Deck 5 aft, up to 6; until region 3 (`rehearsal`) | The show's two dancers rehearsing their number on the steps (`amb_rehearse_him` on the second step facing up, `amb_rehearse_her` on the fifth facing down: their own `dance`, no new art), behind her; no rope at the foot, REHEARSAL IN PROGRESS on deck 6's end only; `?at=rehearsal5`. As found: a rope, nobody | **Done 2026-12-18** (mock-up 3A, the user: "Swap them, and proceed") |
| 4 | The atrium, deck 5 to 6; until region 3 (`photographer`) | The photographer and the bride on its two arms, PHOTO SESSION on ropes at the foot and both tops | **Left as it is, 2026-12-18** (the user, shown it in both states: "It's fine"; `as-found-4-shut.png`, `-open.png`) |
| 5 | Deck 7 forward, up to 8; until region 5 (`florist`) | The florist's six vases on the flight's first six steps, flowers and roses by turns (`prop_florist_1` to `_6`, a prop's `flight`: behind her), her own art; no rope at the foot, DELIVERY on deck 8's end only; the florist at her two urns as before (`haz_florist_7`); `?at=vases7`. As found: three vases on the floor beside the steps (77.45 to 78.4 m), DELIVERY on a rope | **Done 2026-12-18** (mock-up 5A, a vase on each step; 5B, every other, not taken) |
| 6 | Deck 7 midship, up to 8; until region 4 (`auction`) | The auction's four boxes on the flight's steps 2, 5, 8 and 11 (`prop_auction_box_2` to `_11`, `flight`: behind her), 19 x 20, cut by rule from the user's `crates-by-hand.png` in its own colours, each flat on its step with its back edge where the next one up ends; the easel's whale 16 px further aft (104.94 m); no rope at the foot, ART AUCTION on deck 8's end only; `?at=auction7`. As found: two crates 30 x 42 and the easel on the floor beside the steps (104.6 to 105.9 m), ART AUCTION on a rope, nobody | **Done 2026-12-18** (the user: "Let's put those crates on the steps", mock-up 6B of two, "placed properly, carefully measure and check visually. Move the painting a bit to the right", "their original tone") |
| 7 | Deck 7 aft, up to 8; until region 4 (`scenery`) | The theatre's two paintings on the flight's steps: the palm on the second, the sunset on the fifth (`prop_flat_1`, `_2`, `flight`: behind her), each cut to 22 px by whole columns and set as the boxes; SCENERY MOVE on its ropes as it was, at the foot too; nobody; `?at=scenery7`. As found: the two leaning by the steps (197.3, 198.15 m), SCENERY MOVE on a rope, nobody | **Done 2026-12-18** (mock-ups 7A and 7B, stagehands hidden behind the paintings climbing for ever, turned down: "They cannot be 'on their way up', standing there all the time. Just place the paintings on the stairs as we did with the flowers and with the crates. Leave the rope Scenery Move"; then one step lower, three times) |
| 8 | Deck 11 forward, up to 12; until the cake is delivered (`wedding`) | The flight dressed for the wedding: the Chapel's two stands of white flowers on steps 2 and 5 (`prop_wedding_stand_2`, `_5`, `flight`), its white bows on the handrail's posts with a ribbon from one to the next (`prop_wedding_rail`, one picture by rule: `assets/source/things/tries/wedding-rail/make.py`; `flight="rail"`: just over the rail); PRIVATE EVENT on its rope as it was; all gone with it; `?at=wedding11`. The top, on deck 12, as it was: the couple and their guests. As found: a rope at the foot, nobody | **Done 2026-12-18** (the user's 8C of three) |
| | Deck 10 midship (`sofa`), deck 11 midship (`panel`), decks 10 and 11 aft (`fans10`, `fans`) | The stuck sofa, the carpenter, the Viking | Liked as they are; behind her since 2026-12-17 |

**Nobody is posed in the middle of a way up for good** (the user, of 7: "They cannot be 'on their way up', standing there all the time"): who is on the steps has a reason to be there and stay.

**Her layer on the stairs** (the user, 2026-12-18: "she cannot be behind the upper stairway railing while she's going down"): where a hall's flight comes up to a floor the next one up starts, farther from us. While she is on the lower one the next one's rail, what hangs on it and the ropes at its foot are behind her, and back in their own depths once she is off it (`stairLayers` in src/scenes/ShipScene.js, by her own depth, each frame; up to deck 12, the last, nothing changes). Before it, they were over her in every hall. Checked with the game frozen, the rule on and off, on all 24 flights: only px of hers change, none from outside the hull; `stairs.layers`.

**How each one goes:** what is there looked at in the running game, with what hangs on it (a glimpse, a hazard, a delivery's way); two or three ideas as roughs in place from what the game has; the user's choice; the art, if any, in the chat; built; its start link; the next. The user's
answers are short and exact: nothing more than asked (no turning, no reactions unless asked for).

**What holds for anyone on the steps** (from 1 to 3 and the four before): the hall's steps are 11 px along and 9 up, each carpeted slab's middle on the line from the flight's foot to its top (`step()` in `tools/build_halls.py`); a person is one of the people with `layer="flight"` (`tools/population.py`, `dy` 9 px a step, their
feet's middle on the step's) or a mover at `DEPTH.playerBehind` less a little: **behind her**, since she comes up out of the floor in front of them, and the rail and its glass over both; their own colours unless the user says otherwise (12% was "too strong" on the officer; the sofa's men, the Viking and the carpenter have 12%); a
block with no sign in `BLOCKS` (a thing on a step is a prop with `flight`, at the same depth: the florist's vases, the auction's boxes; **a step's clear room is 11 px, from 3 px before its middle, where the next one up ends, to 7 px past it**: a wide thing with its middle past that would tip, one set on the step's middle cuts through the step above) (`tools/ship_layout.py`) has no rope and gives her the shrug alone; a fourth field (`"top"`) keeps its rope at that end only (the cleaner's, the rehearsal's), and at the other end ↑ gives the shrug alone, no words over her (`flightPasses` in src/progression.js: without it the sign out of sight was written over her). A clip made for the floor is set on the steps by rule where the step it meets is the only thing wrong (the cleaner's mop: `assets/source/people/cleaner-raw/mop_stairs.py`). Whatever she meets on the floor under the flight is hopped with a load too: measure it (`tools/walk.py sweep ... --load lunch`).

**Noticed and not asked for yet:** a rope's sign (WALL REPAIR, and the rest) is drawn over her while she comes up out of the floor, and behind her once she is on deck.

**The cost:** the pool is empty (0.9 generations left at the day's end, 2026-12-17, 15.9 earlier that day; the officer took 2; it is shared with the Implementation session); it refills on 2026-12-24. Past it a job is paid from the credits ($19.82 left), not to be touched without the user's word. Most of 2 to 8 need new art: ask `get_balance`, and settle with the user what waits for the refill.

## 7m. Part 18: the rival's places, then the kid with his squirt (small; added and **done 2026-12-18**, the Refinement session)

1. **The rival off deck 11 and the boat walkway:** done 2026-12-18.
2. **The rival on the sun deck (`riv_sundeck`): a new animation:** done 2026-12-18 (7A, `search`, washed 12%).
3. **The kid with his squirt, deck 11 (`npc_kid`):** done 2026-12-18 (his squirt to the ground; asleep in the low chair once he has had his ice cream).

## 7n. Part 19: the still people get loops (medium; added 2026-12-18, the Refinement session; **La Cucina, both parts of the Seven Seas, the Windjammer and the roulette done**)

The user asked for every background person with no animation loop, decks 3 to 11 (pure scenery only: nobody with a hazard of their own): `docs/still-people.png`, 19 tiles, 66 people, 49 of them the theatre's
audience. **Of it they chose tiles 1 to 5, 7, 12, 13 and 19**; the loops below "Looks right. Let's do step by step: one game location at a time"; "The NPC's that we're redoing, have to be redone properly. If needed,
from scratch"; and the two spare extravagant ladies (`assets/source/people/extravagant-raw/`, `clean/turban/`, `clean/hat/`) take the still ladies' seats in the Seven Seas, mirrored if needed ("Yes" to 5ZE and 5ZI of the
rough `extravagant-raw/seats.png`).

| # | Place | Who | Loop | State |
|---|---|---|---|---|
| 1 | Deck 5, La Cucina (159.8, 164.1 m) | the lady in lilac; the man in mustard | her chin on her hand, a gaze, a sigh, up; he drums his fingers, leans to look for the waiter | **DONE 2026-12-18** (5ZK) |
| 2 | Deck 5, the Seven Seas forward (tables at 175.4 and 184.2 m) | **the turban** for the lady in green (5ZE); the man in burgundy made again | her sip of wine (made); he nods off, wakes with a start, straightens up | **DONE 2026-12-19** (5ZM; `assets/source/people/seas-raw/README.md`) |
| 3 | Deck 5, the Seven Seas aft (213.0 and 221.8 m) | **the plumed hat** for the lady in navy (5ZI); the man in white made again | her sip (made); he checks his watch (new), straightens his bow tie, looks up hopefully | **DONE 2026-12-19**, swapped (he at 213.0 m, she at 221.8 m; 5ZO; `assets/source/people/seasaft-raw/README.md`) |
| 4 | Deck 6, the Windjammer (139 to 146 m) | the guitarist's four | 7A taps his knee and nods; 7B sways, sips her cocktail; 7C taps his foot, a swig of beer; 7D sways with her eyes closed, sips | **DONE 2026-12-19** (6G: the same pictures, in their own colours; `assets/source/people/windjammer-raw/README.md`) |
| 5 | Deck 7, the casino's roulette (157.3, 158 m) | the old lady; the croupier | the croupier spins the wheel, waits, sweeps the chips in; the old lady leans in, then slumps back as she loses (these two in step) | **DONE 2026-12-19**, with the casino's tables, chairs and walls made again (7T, 7W; `assets/source/people/roulette-raw/README.md`, `assets/source/casino/README.md`) |
| 6 | Deck 7, the Arcade (187 m) | the teen, his back to us | the stick and the buttons, he leans with the game, now and then throws up his arms | **next** |
| 7 | Deck 11, the spa's reception (35.8 m) | the receptionist | she writes in her book (new, with a pen), looks up, tucks her hair back; her `bow` stays | |

**How each is done** (La Cucina's way, `assets/source/people/cucina-raw/README.md`): a rough of the game's own furniture on green with the person as they were at 0.92 of their source (the build had shrunk them to 0.8);
`edit_image_pro_flash`, `method="reference"`, the style `cagneys-raw/pair.png`; the still shown in its place and approved; PixMiniMax clips back to their start; each frame the still's own pixels but for what moves; shown
as a GIF in its place and approved; into the cast (`canvas`, `own_colours`), the population with a `cycle` and `hear="own"`; a check in the region's scenarios. Neighbours on rounds of different lengths. Washed as their place.
Nothing reaches them: no cry, no tangerine, no dash. What to mind in the Seven Seas: the two ladies' pictures have Le Bistro's table and teal chairs in them, to be taken out (their gowns made whole where the cloth covered
them); the waiter serves and clears tables 2 and 4 (`haz_waiter`'s `serve`, the plate at the vase's level), the cloth and the armrests are drawn over the sitters today (`cover`); the ladies sit about 10 px taller than the
old sitters. The next free label on deck 5 is **5ZP**.

**Still and not chosen:** Bliss's DJ, the theatre's audience (stalls and balcony), the evening's photographer and his lady on deck 8's stairs.

## 8. Optional, each only on the user's word

- **The Library's rolling ladder** (`sec_ladder`, `docs/population.md`): pushed along the
  bookcase and climbed; never built, and the odd book it led to answers E from the floor. Ask
  whether it is still wanted (medium; one piece of art).
- People who stand still: the wedding's guests (talk, laugh), the security officer's wave from
  the bridge floor, the stage manager's talk, deck 12's chefs, waiter, shuffleboard player and
  one of Champs' three, a second look for the sunbather when startled.
- The string trio on the atrium floor; the Seven Seas' other two tables of diners
  (`docs/population.md` asks three, one is built); deck 5's open cabin with a guest at the
  window (`amb_robe_5`; the knitting lady's open cabin fills that stretch now).
- (Bumbot's own clips for the fly rope and the vent's squeeze: moved to §7a, 2026-11-19.)
- The Photo Studio's flash as a hazard "when paired with a cart" (a gag only, today).
- The ship's side: the funnel's white base, the open decks' bulwarks and the sun cover are
  still plain (`tools/shell_paint.py`).
- The places the audit found empty and no plan names: deck 4's last 14 m, the Internet Café, Le
  Bistro, four of the five balcony cabins. ~~Those left empty by choice stay so~~ (none is left empty: §7f's second round, 2026-11-21) (the aft ends of
  decks 9 and 10, Magnum's, the Spinnaker's balcony, behind the flares).

## 9. Waiting for the user

| # | What is owed | Then |
|---|---|---|
| U1 | A photo of her husband (or a description in words) | His own character and clips (sit with a cone, eat, wave, laugh, give, a pose for the cabin) in place of the stand-in |
| U2 | The pictures for six photo slots (a seventh, her crew cabin's, `pic_crewcabin`, **done 2026-12-09** from the user's photo of Bumbot by the fruit bowl, `assets/source/photos/crewcabin/`; ~~deck 7's forward plaque wall~~ **done 2026-12-06**, `pic_plaque`, added 2026-12-05 by row 90: the user's watercolour of a reader, "BO", `assets/source/photos/plaque/`, small on the wall in the certificate's place, "BT", `plaque-reader`; ~~the lifeboat~~ **done 2026-11-25**, the user's "I ❤ BAT YAM", `assets/source/photos/lifeboat/`; the lighting bridge, deck 8's first balcony, ~~the chapel~~ **moved and done 2026-12-06**: the Sushi Bar's wall (deck 12, 180 m, `pic_sushi`, the secrets' refinement 26, 2026-12-06): the user's photo of Bumbot eyeing a packet of crab sticks, from the start, resting washed 12% and pulsing up to full colour, `assets/source/photos/sushi/`; ~~the table~~ La Cucina's wall: **done 2026-11-23**, the user's photo at La Cucina's window table, `assets/source/photos/cucina/`); "once the game is tested and verified" | Pixel art from a cutout, candidates shown; today a heart in a frame |
| ~~U3~~ | ~~The win screen's own message, in both languages~~ **None** (the user, 2026-12-05) | `WIN_MESSAGE` taken out |
| U4 | The names on the crew doors (BOSUN, PURSER, DJ, STAGE MGR stand in) and on the captain's | Lines of data |
| U5 | Whether the chapel's wedding is anyone in particular; whether the rival has a name | As answered |
| U6 | **Their ears on the sound:** no record of any of it having been heard (about 130 effects, the ambience, and those added since: the lunge, the pocket, the dog, the papers, each gag's) | The soundboard, <http://localhost:8000/tools/soundboard.html>; changes as asked |
| U7 | Music, or none ("No music for now") | Only if wanted |
| U8 | The bridge and the spa hidden until she enters them (`LOCKED_PARTS`, off since 2026-11-08 "until we settle how the ship is split") | A switch and a look |
| U9 | Deck 7's stern strip: "maybe a secret place later"; today she can only leave it by jumping off | As decided |
| U10 | V4 and V5 of the audit: she is hard to see on the Spinnaker's balcony and at the promenade's enclosed ends ("Leave as they are for now") | Cut the side open there, or draw her in front of the glass |
| | **U10, 2026-11-21:** answered in part by §7f's second round: the Spinnaker's balcony gets look-out 4, she drawn in front of the glass; the promenade's aft enclosed end is chained off. The forward enclosed end stays as it is | |
| U11 | The mooring deck can be reached from deck 8's forward terrace before the sunset, its door shut, and the hint that covered it went with every popup. Acceptable so? | As decided |
| U12 | Functional signs stay English in the Ukrainian version: the answer was "Ok", taken as yes | A confirmation |
| U13 | A pause, a map ("at least for now" neither); a controller button for the outside view (O) | Only if wanted |
| U14 | **The seated diners never redrawn** (found 2026-11-25 while nine big-headed people were redrawn; **the sushi bar's two done 2026-11-26**, new people on side-on stools, the NPC check): the sushi bar's two (`sushi_a`, `sushi_b`), the bistro's couple (`bistro_her`, `bistro_him`) and two of Teppanyaki's (`teppan_1`, `teppan_2`) have heads of 16 to 18 px on bodies shrunk to 0.8, where the other seated people's are 13 to 14, and read a little chibi. Shown to the user, not raised by them | Redrawn the same way (pro mode, the style characters; about 10 generations each), only on the user's word |
| U14 | The real Xbox controller through the whole route (the mapping and rumble are built, the test drives a fake one); with the controller alone the game may stay silent until a key or click | The user's own run |
| U15 | The user's own touches to the livery (`assets/source/livery/livery-by-hand.png`) | The user's own |
| U16 | Fine placement of everything, and the numbers, in play: the cry and the lunge, ~~the pocket's roll~~ (gone with 1.2a: now how often a hit sends her back, and how far), how often she runs dry, each gag's length, the glide, the checkpoints' spacing | Her playtest and the user's |
| ~~U17~~ | ~~**The pool's sequence, near-catch 5, fixed by the user**~~ (2026-11-23: "it plays and looks very broken"; kept, not removed). **Done 2026-11-24:** remade by the design session on the user's word and approved by them in play; the record is `docs/pool-remake-log.md` | Closed |
| U18 | **The near-catches' walk-up, reach and crouch, fixed by the user** (2026-11-23, "especially her crouching sequence after Bumbot escapes") | Notes below |

**U17, the pool's sequence (`bb5`; `poolWatch`, `poolBeat` in `src/world/lido.js`; the drain in `src/world/world.js`,
`drainPool`).** **Remade and approved 2026-11-24** (`docs/pool-remake-log.md`: what each note below became is its
section 4; the hatch is at 128.5 m now, the paw prints dropped (every print of his, the user), part 6's new clips of Bumbot are
played by name as they come, and the scene has a clip of her own, `swim-reach`). What it had to keep, and what was
found round it on 2026-11-23:

- **It is not on the way to the finale, but it opens an optional area.** The hatch in the drained tank's floor is the
  only way into deck 10's midships hallway: its lobby doors open only from inside (each stays propped open once she has
  walked out through it), and none of its balcony doors is ajar. Delivery 2 (the tea, book 13), that hallway's hazards
  and its two tangerines hang on it. The lifts stop at deck 10's lobbies from region 4 on, at its shut doors; the drain
  changes nothing in them. Keep the hatch working (`door_hatch_pool`; the drain finds its pool by the hatch's place).
- **The kid hangs on it:** `npc_kid_tub` until `bb5`, `npc_kid` on patrol after; his cone errand, and through it the
  machine's chain (the canister, her husband's cone), start only after the beat.
- ~~**The wet paw prints** (`paws` in `src/world/lido.js`, 141.2 to 213.6 m, 90 s) were built with it; part 12's own prints
  by him (§7g item 3) must be reconciled with them.~~ Every paw print was dropped, 2026-11-24 (the user).
- **His exit:** he runs off the screen along the pools, 24 m short of deck 11's door; the scene ignores his `exitX`
  (approved as it was in 2026-11-17's door review). Decide where he really goes.
- **Part 6 (Bumbot made again, §7a)** remakes his `bat` and `shake`, which this scene plays: a fix made first is timed
  again once his clips change.
- Tests: `region6` (the near-catch from the water, the drain, the lever, the hatch), `golden`, and the
  `?did=bb5` cases (`jet11`).

**U18, the near-catches' shared scene (`nearCatch` in `src/scenes/ShipScene.js`).** Her walk up to him, her reach and
her crouch after he escapes, played by every near-catch that is not `custom` (1, 2, 3 and 6; the linen room's 4 and the
pool's 5 have scenes of their own since 2026-11-23 and earlier). Found broken while building near-catch 4's cart version
(2026-11-23); that version was dropped for the shelf's own scene, and the shared one was left as it was for the user.

## 10. Once, at the end (on the user's word)

1. **Documents out of step with the game, found while reading** (text only; `CLAUDE.md` and
   `README.md` were brought up to date on 2026-11-18):
   - **Done 2026-12-05** (the user's cleanup of `CLAUDE.md` and `GAME_DESIGN.md`: §8 is now a pointer, its record before
     the build moved to `docs/progress-decisions.md`, §4 and §6.1.3 brought up to date): `GAME_DESIGN.md` §8: "Next up" is dated 2026-11-03, and about fifteen boxes are open that
     are built or dropped (the locks "off for now", the checkpoints, the outside, the finale's
     art, the sun emblem, the glyphs, the gulls); §4 opens with "None of it is in the game yet"
     (Bumbot's six beats and his glimpses are all placed); §6.1.3 and §6.1.11 still describe the
     stern strip's slot (moved to deck 8's first balcony).
   - `docs/build-plan.md`: the intro's entry still ends at her mirror and waits for her
     photos (dropped); "the ten titles".
   - `docs/population.md`: no rows for region 1's new things; rows that no longer match
     (`slot_stern`, `sec_ladder`, `haz_pit`, the breakfast, the notice, the trolley at 130 m);
     glyphs named after the no-hints rule; the tangerine table "as first written".
   - `docs/audit-2026-11-15.md` was never marked with what was fixed (V1, V2, V3, V6, V7).
   - `docs/start-links.md`: three places under the wrong deck.
2. **Saving on:** `DEV_FRESH` to false ("Set to false before the gift"), and a pass over what
   the save must now hold (`save.loose`, `save.keeps`, `save.broken`, the heaps, a tangerine
   left on the steward's cart; the verb still named `dash` in the save).
3. **The whole route walked with the locks as they are** (step 0's exit, never recorded), and
   finished once without spending a tangerine (the audit's C10 was read from the data, not
   played). The whole suite, on the user's word.
4. **Her playtest**, and what it changes (U16).
5. **The release:** GitHub Pages back from the `placeholder` branch to `main`; the links
   without `&tangerines=infinite`.

## 11. Checked by hand (2026-11-18)

- `MISHAP_SCENES` in `src/config.js`: the scenarios with no `gag` are 1, 2, 7a, 9a to 9d, 10e,
  11a, 11b, 12a, 12b, 13b, 14a, 14b, 15, 21 to 24 (21 to 24 and 7a built since: `stairs`, `parasol`, `sorry`, `sledge`). `src/world/mishaps.js` still returns `13b`.
- `tools/playtest.py` has no `mishaps`, `keeps` or `deliveries`.
- `KEY_CARDS.required` is `true`; `src/progression.js` knows no `locked`.
- `DEV_FRESH` is `true`; `WIN_MESSAGE` is empty (taken out 2026-12-05: no message, the user).
- `main` and `three-uses` hold the same files (`0c99e7d` is the merge).
- PixelLab: 4,388 generations left, Tier 2, the cycle ends 2026-12-16. (Since 2026-11-24: Tier 3, 10,000 a cycle,
  refilled on 2026-12-24, the user's upgrade.)

Not checked by hand, taken from the readers: each row of `docs/population.md` against the game
(363 ids by script, about sixty looked at); where the cabin numbers are drawn (§6 says to find
it first); whether the two `deck4` checks still fail on the stepped clock.

## 12. Looked at and closed (do not reopen without the user)

- The stern's tiers climb and deck 7's stern-strip slot: cannot be played, left out; the slot is
  on deck 8's first balcony. The orchestra pit: the rival goes down the trap door.
- The close-up at her mirror in the intro (`docs/intro.md`'s last part): built and dropped on
  the user's word; her portrait and her photos went with it.
- Every hint popup but "E to interact". The "LOST: CAT" note.
- More tangerines on decks 4 to 6: "leave their number and their location unchanged". A trail
  of small pickups: decided against. (2026-11-19: the number was looked at again and stays 56;
  what twelve of them lie on is mended in §7d, on the user's word.)
- The audit's I1, I5, I8, I11; V9 and V11 (choices, not faults); V1, V2, V3, V6, V7 (fixed).
- 13b, 4c, 10b's squirm, 7b's fold "shut on her" (the collapse was taken).
- **A tangerine lost to a hit, everywhere but the gulls' three (20 to 22)** (the user,
  2026-11-19; §3 1.2a): the tangerine knocked out of her pocket to roll off behind her, her
  short reactions to a hit, the tangerine held out at a "Do Not Disturb" door, a tray saved by
  a tangerine, her "bats the towels off".
- The controller's mute (keyboard only). A whole suite before each merge ("The old rule").
- A gust carries her twice what its data says: known since region 7, every gust is tuned to it.
- After the sunset, the stairs to deck 8's forward terrace are a way round the glide: left in,
  "a crew member's shortcut".
- Two sessions building in workspaces of their own, each with half of this plan: set up on
  2026-11-18 and taken down the same day on the user's word ("too convoluted and hard to
  track"). One session builds; one designs.
