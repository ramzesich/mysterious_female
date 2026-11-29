# Part 11, the third round: the log

The plan: `docs/plan-the-rest.md` §7f, "The third round". The method: `docs/fill-method.md` (eleven steps, each ending
at the user: their check, a commit, "safe to compact"). **This file holds the round's state, not the conversation: a
step begins by reading its head.**

## Where the round stands

| Step | What | State |
|---|---|---|
| 0 | Set-up: the branch, the worktree, this log | done, 2026-11-29 |
| 1 | The tools | **done 2026-11-29: the user's "Yes"; committed `a4bddb38`** |
| 2 | Deck 5's preview (the lamp, 26, 17, N1, 18, 19, 20, 27, 21) | next |
| 3 | Deck 5's build and play | |
| 4 | Deck 6's preview (28, N2, 22, 29, N3, 30, 33) | |
| 5 | Deck 6's build and play | |
| 6 | Decks 7 and 10's preview (31, 23, 32; 25) | |
| 7 | Decks 7 and 10's build and play | |
| 8 | The buffet's mock-up (34) | |
| 9 | The buffet's build and play | |
| 10 | The close: the documents, `main` taken in, the merge on the user's word | |

**What the next step needs** (deck 5's preview; the method's steps 2 to 5, nothing placed in the game):

- §7f's rows for the lamp (`cp_5_trunk`), 26, 17, N1, 18, 19, 20, 27, 21, and the three guards for the passengers.
- For each: its spot shot in the running game, every built piece within 2 m, the deck above and below; its metres set
  against them and run through `tools/check_corridors.py` (see "What the measure will say of the planned metres" below);
  each story state; the three questions.
- A rough of every new thing on deck 5's strip (`tools/walk.py strip 5 76 254 --add ...`), then the art, then one
  preview message with every choice numbered.
- `get_balance` before the first generation (7,861.6 on 2026-11-28; the cycle refills 2026-12-24).

## The user's corrections

Each in their words, the thing it was made on, whether they said it holds elsewhere, what was offered and answered.
**A correction stays where it was made** (`docs/fill-method.md`).

| # | When | On what | In their words | Does it hold elsewhere? | What was done |
|---|---|---|---|---|---|
| 1 | 2026-11-29, step 1 | The measure's spacing rule (§7f's rule 2), shown as "62 places where built things break the new spacing rule" | "All these examples that you found are actually good examples for the places where the gameplay feels engaging and not empty" | Asked how the round should treat closeness, of three ways: **"Loosen it"**: for the whole round | The 62 left as they are. In the tool only a real break is a fault (`ride`, `scene`); `pair`, `read` and `near` are notes. §7f's rule 2 and the method amended. The planned metres stand; a walk's preview may propose a thing nearer a door or two as a pair, each shown. **Not taken:** reworking the twenty's places toward clusters (the third way offered) |

## The user's words, as given

- 2026-11-29: "Let's start implementing the fill, applying the fill method."
- 2026-11-29, step 1 to commit: "Yes". Of the stage's hatch: "Does she lose the pills when she drops there?"
- 2026-11-29, of my link for the galley's hole (`at=seven-seas`, a place that does not exist): "That link places me at
  deck 3". Of the hole: "Yep, there's a hole in the floor. It has to be fixed properly (the reason has to be found),
  not monkey-patched." And: "Another small fix: when playing with controller, I think the interaction hint still says
  'E to interact' instead of 'X to interact'".
- 2026-11-29, of the two fixes and the win screen's line offered with them: "All approved. Let's continue".
- 2026-11-29, on step 1's report: "Explain your finding 1 simply"; then, of the built spots the measure had listed as
  breaking the spacing rule: "All these examples that you found are actually good examples for the places where the
  gameplay feels engaging and not empty". Asked how the round should treat closeness: "Loosen it".

## Set-up (step 0)

- Branch `fill`, worktree `../mysterious_female-fill`, from `main` `e1655975` (fetched 2026-11-29: unchanged).
- Tests run with `TMP` and `TEMP` set to `%LOCALAPPDATA%\Temp\bumbusik-fill\tmp` (the pictures land in
  `bumbusik-playtest/` under it); every tool takes a free port of its own (`Browser`).
- The pictures shown to the user are copied into `docs/part-11-round-3/`.

## Step 1: the tools (2026-11-29)

Nothing in the game changed. Four things were made:

**1. `tools/check_corridors.py`, made the measure** (§7f's test 1). From the data alone, no browser.

- Its table: each walk of the main way in the order she walks it for regions 1 to 3 (legs from metre to metre, the
  story's state at that moment), the later regions' stretches either way; the things that can hit, those in her way, a
  thing every so many metres, the longest gap, the gaps over 26 m, what answers E, the pickups, the idle people.
  `--walks [decks]` lists every thing of each walk with its span and the gap before it, each gap named (a rush under
  8 m, steady to 14 m, a breath to 26 m, EMPTY beyond).
- **A span by kind** (`span_of` is the long `if` at its top, each line with where its number comes from): a standing
  thing 1.1 m each side; a slip its patch and 0.5 m; a roller its lane and 0.5 m; a puff its reach and 1 m; a sprinkler
  its rain and 2 m; a towel stack 2.1 m; a swinging door 3 m aft of it; a darting vacuum its reach and dart; someone
  walking who bounces her, the round and 0.5 m; a near-catch's floor (`SCENES`).
- **Two faults, since the user loosened the rule** (correction 1): `ride` (someone walking, a line or a tall thing
  within 5.5 m of a lot of trays or a vacuum: her ride goes through it) and `scene` (a thing on a near-catch's floor).
  **Three notes**, never a fault: `pair` (two spans over the same floor at the same time), `read` (a span within 3 m of
  a flare), `near` (a span within 1.5 m of a door across the deck or a place she stands still, 2 m of a door she steps
  out of). Things never there together (one's `until` is the other's `after`, or by the regions' numbers) are neither;
  pairs made together are named (`TOGETHER`).
- **What was built before 2026-11-29 is kept in `tools/corridors-built.json`** (62: 54 `near`, 6 `pair`, 2 `ride`;
  `--built` lists them) and not listed as new; the tool ends with "NEW: 0" and exit code 0 today, and lists new notes
  under it. `--write-built` wrote it, once; it is never run again to hide a new fault.
- `--free`: per deck, the floor of 4 m or more clear of every span and place. `--decks`, `--all`: the tool as it was
  (the longest walk without a beat and without a reward).
- **The places are more than the plan's own check had** (it had the doors across, the stairs, the lifts, the trunks,
  the checkpoints and a hand-made list): now also every room's door, every thing E acts on, every thing to find (its
  close-up holds her), everyone with a wish, the reading chairs.

**2. `tools/walk.py strip <deck> <m0> <m1>`**: a stretch as one picture at the game's own pixels (the renderer's
snapshot, the deck cut open, the camera moved screen by screen), in rows with a metre scale. `--add pic.png@m[,dy[,depth]]`
stands a picture that is not in the game on the floor at its metre (`textures.addBase64`): the preview's picture. She is
elsewhere, so what a deck draws only while she is on it (a sprinkler's rain) is not in it.

**3. `tools/walk.py sweep <deck> <m> [--load L] [--live JS]`**: her jump against a thing from both sides, a take-off
every few px: past, on top, stopped, hit, or never reached. With `--live` the thing moves and its x is read each frame;
the result says whether it was coming at her or going from her. **Never under `?cards=all`** (every flag reads as set:
what goes at a flag is gone).

**4. `tools/walk.py record "<link>" <deck> <m>`** and, under it, `walk_to`, `stairs_to`, `her` in `tools/playtest.py`: a
walk with real keys only. `walk_to(b, deck, m, hops, waits, excuse)` runs, E at each shut door across the deck, a jump
at each take-off metre, a stop at each (metre, condition, seconds) until the condition holds, "Excuse me!!!" (D) at
whoever of `excuse` is 90 px ahead; it returns why she did not arrive: `hit: <mishap>`, `lost: <load>`, `left the deck`,
`stalled`, `waited`, `time`. `record` puts a frame every tenth of a second on a sheet with her state under each, a GIF at
the same pace (100 ms a frame), and a log of what changed.

**5. The `loads` playtest** (§7f's test 2; `python tools/playtest.py loads`, 15 s): the three ways this round touches,
as the ship is built, each walked with real keys from the moment the load is in her hands. Passes on seeds 1, 2 and 7.

- `loads`, the lunch: near-catch 1 played, E at the pass, deck 5 forward (three lots of plates hopped, "Excuse me!!!"
  at the waiter, seven doors), down the forward stairs, the porter waited out, E at the officer: the Deck card.
- `loads.pills`: out of his cabin when the vacuum has gone by aft, onto the cart, up two flights, the popcorn waited
  out, the lamp's swing waited for, **the stage's open hatch hopped**, E at the stage manager: the Entertainment card.
- `loads.tea`: onto the trolley, over the trays, the sprinkler waited out, E at 10230 in 26 to 28 s (it cools in 45).
- **A new thing on a load's way adds its line there** (its hop's take-off from a sweep, its wait's condition).

### Numbers a later step rests on (all measured in the game, 2026-11-29)

| What | The number |
|---|---|
| With the lunch, a lot of plates (deck 5, 226.8 m) | Cleared from take-offs 28 (going forward) or 32 (going aft) to 52 px short of its middle; nearer or farther is the tray's hit (3). Her feet 24 px up |
| With the lunch, a standing cart (deck 4, 90 m; 21 by 25 px) | Onto it and off from 12 to 44 px short (going forward), 12 to 60 (going aft) |
| Deck 4's laundry cart (144.9 m) | With the lunch: none of 18 take-offs. Hands free: all from forward; from aft only from 44 px short or nearer: farther back she is under the feather's shelf (146.4 m, 66 px up), which cuts her jump at 6 px |
| Her hop with a load | 24 to 25 px high, 61 px long; a take-off is seen by a test up to 7 px late (`HOP`, `ONTO`, `OVER` in the playtest are set that much early) |
| The stage's hatch (deck 6, 246.56 m), open after near-catch 3 | Stood on within 10 px, it drops her into the galley, her load with her, no scare (`world.update`, built 2026-11-19). A hop from 36 px short clears it |
| The stage's lamp (245.9 m) after near-catch 3 | Period 3.2 s, 55 degrees each way on 74 px: low only near its middle. A load passes as it crosses its middle going forward (`swing` in `loads.pills`) |
| The popcorn's patch (deck 6) | 226.85 to 228.15 m (the man at 226.5 m and the clip's own `span`). **§7f says 225.6 to 227.4 m: wrong by 1.2 m.** 30 (232.4 m on) and N3 (to 220.5 m) are still clear of it; to be looked at in deck 6's preview |
| `x_of(m)` in the playtest | A tile's middle, 8 px past the metre; `exact_x(m)` is the metre. `walk_to` and `tools/walk.py` use `exact_x` |

### What the measure says of the ship as built

| The walk | Floor | Hits | In her way | A thing every | Longest gap |
|---|---|---|---|---|---|
| Region 1: her door to near-catch 1, by deck 5 | 198 m | 4 | 1 | 40 m | 104 m |
| Region 1: back with the lunch to the gangway | 180 m | 4 | 0 | 45 m | 100 m |
| Region 1 to 2: the gangway to the midships trunk | 59 m | 2 | 1 | 20 m | 23 m |
| Region 2: deck 6 from the trunk to near-catch 2 | 70 m | 0 | 2 | 35 m | 31 m |
| Region 3: the theatre to near-catch 3 | 56 m | 1 | 0 | 56 m | 31 m |
| Region 3: his pills, deck 4 aft and up by the aft stairs | 99 m | 3 | 1 | 25 m | 55 m |
| Region 3: deck 7 forward to Magnum's trunk | 134 m | 6 | 0 | 22 m | 62 m |
| Region 4: deck 9's corridor | 84 m | 4 | 3 | 12 m | 26 m |
| Region 6: deck 11 | 146 m | 6 | 2 | 18 m | 21 m |
| Region 8: deck 12 aft of Champs | 102 m | 4 | 1 | 20 m | 29 m |
| Region 7's hallways (optional) | 309 m | 21 | 4 | 12 m | 38 m |

It agrees with §7f's own table where the rows are the same floor (region 2: 70 m, 0, 2, 35 m; region 4: 84 m, 4, 3,
12 m; region 6: 146 m, 6, 2, 18 m; the hallways: 309 m, 21, 4, 12 m). Region 1 is cut here into her three walks, and the
deck's wind (the sun deck's gusts) is no longer counted as a thing in her way. The picture shown:
`docs/part-11-round-3/step1-deck5-as-built.png` (deck 5 from 76 to 254 m, as built).

### What the measure will say of the planned metres

The plan's metres were checked against fewer places than the tool has now (above). **Deck 5's preview runs each planned
thing through it before anything is drawn.** Since correction 1 a thing close to a door, an E or another thing is not
moved for that: the plan's metres stand, the tool's notes for each are said in the preview, and a thing moves only
for a fault or for what is drawn at its spot. Deck 5's floor clear of everything today, by `--free`: 83.5 to 88.0,
111.5 to 123.2, 127.2 to 132.5, 142.2 to 148.5, 155.8 to 164.5, 203.5 to 218.7 m, and between the lots of plates.

### Found by the way, offered to the user, nothing changed

1. **62 places where built things break the spacing rule as it was first written** (`--built`): about half a hazard
   beside who or what it belongs to (the kid's jet by the kid, the sunbed by the old lady, the lamp by the stage
   manager), about half a hazard close to a door she uses (deck 4's two vacuums at the trunks' doors, the dog at the
   crew ladder's door, deck 9's second sprinkler at a balcony cabin's door), eight two hazards over the same floor.
   **The user: these are where the game feels engaging; the rule was loosened (correction 1) and they stay.**
2. **The stage's open hatch on the pills' way** (above): passable by a hop, and no test walked it until today. The
   user: "Does she lose the pills when she drops there?" **Looked at in the game, 2026-11-29: no.** She lands in the
   galley with them in her hands (no scare, the flag `trapdoor`), walks to the galley's door and out by E onto deck 5
   at 250.1 m, still carrying them (the galley's checkpoint lit); from there it is the aft stairs and the theatre again.
   What can take them on the stage is the lamp, 0.7 m forward of the hatch: in one run it struck her first (a spill).
3. **A hole in the galley's floor, found on that check** (`docs/part-11-round-3/found-galley-aft-end.png`): inside the
   galley, 0.8 m aft of its door (250.9 m; the room is drawn to 251.3 m), there is no floor and no wall. Walking aft
   she falls out of the room and comes back at her checkpoint, whatever she carries dropped. The same hands free and
   entered by the door (after near-catch 1), so it is the room's, not the hatch's. Forward the room is walled
   (245.5 m). **The user: "Yep, there's a hole in the floor. It has to be fixed properly (the reason has to be found),
   not monkey-patched."** The reason: in a room only the deck's floor holds her, the tiles over it are let through;
   the galley's last 32 px lie over the deck's end wall (from 250.67 m), and a floor tile under a wall's tile has no
   top face (Phaser gives a tile a face only where its neighbour is open). So the floor she can stand on ended at
   250.67 m, and the room's own wall stops her middle at 250.92 m: 5 px past where her body leaves it. Of the 22 rooms
   only the galley lies over structure (checked tile by tile). **Mended at the cause:** a room's floor row is given its
   top face across the room's width (`roomFloor` in the ship scene, called as each room is built). A new scenario,
   `rooms`, walks every room to both its walls with real keys; it fails on the galley without the fix. Picture:
   `docs/part-11-round-3/galley-fixed.png`.
4. **The interact hint on the controller** (the user, 2026-11-29: "I think the interaction hint still says 'E to
   interact' instead of 'X to interact'"): it did, `hint.interact` had one text. `hint.interact.pad` ("X to interact",
   both languages), chosen as the move hint is and changed with the device while it is up; the `intro` scenario checks
   it. Every hint now has its controller's twin. The win screen's "Press E: the ship is still yours to wander" named the
   key only: offered, and on the user's "All approved" mended the same way (`win.go.pad`, "Press X ..."; `finale`
   checks it). Picture: `docs/part-11-round-3/hint-interact-pad.png`.

### Spent

| Step | Generations |
|---|---|
| 1, the tools | 0 |
