# Bumbusik

A browser platformer, a gift for the developer's wife: she plays Bumbusik, a cruise ship crew member
chasing the stowaway cat Bumbot around a Norwegian Sun-like ship. **`GAME_DESIGN.md` is the design reference**:
what the game is; read the relevant section before any design or content work, and record new design decisions
there (tagged Decided / Proposed / Open / Later). **`docs/plan-the-rest.md` is the working plan** (what is left, in
the order to build it; §7f, part 11's fill, is the current work), with **`docs/fill-method.md`** (how a batch is built).

## Stack and running

- Phaser 4.2.1, vendored (`vendor/phaser.min.js`); plain JS ES modules; no npm, no build.
- Run: `python tools/serve.py` (caching off, so reloads are never stale), open <http://localhost:8000>. URL flags:
  `?play` skip the welcome screen and the intro; `?intro=<part>` start the intro at a part; `?reset` clear save
  (**nothing is saved for now**: every load a new game, `DEV_FRESH` in `src/config.js`; `?real` keeps the save, and
  every playtest opens with it); `?debug` bodies + state; `?stay` after a hit she comes back where she was hit (play-testing a deck; `&at=deck7` deck 7's forward end); `?cards=all` every lock open and every verb known (**the
  locks are on**, `KEY_CARDS.required` in `src/config.js`; no other flag turns them off; `?cards=deck`, or a list,
  starts her with those cards only); `?did=<flags>` start with story flags set (`README.md` has examples);
  `?tangerines=infinite`; `?carry=lunch` start with that load in her hands; `?items=strip` with that thing in her pocket; `?at=pool` start at a named place (list
  in `README.md`, a link for each in `docs/start-links.md`); `?sound=off` (M mutes in the game); `?lang=ua`.
- Keys: D is the cry and the lunge (with a load, "Excuse me!!!" and no lunge: `cry.excuse`, `cryOut`), F the throw,
  in a jump too (`THROW.air*`, her clip `her-airtoss`). The whole mapping: GAME_DESIGN.md §3.1.
- To be hosted on GitHub Pages from `main` root: every asset path must be relative. **Pages serves the orphan branch
  `placeholder`** (her silhouette, no words): a push to `main` does not publish the game, and `placeholder` is never
  merged. Switching Pages back to `main` is a step of the release (`docs/plan-the-rest.md` §10).

## Layout

| Path | What |
|---|---|
| `src/config.js` | All tuning: scale, speeds, jump, `CRY`, `LUNGE`; `MISHAPS` (every obstacle that can hit her, by name: `scareContact(fromX, name, { vx, dir })`) and `MISHAP_SCENES` (each scenario of a hit; **a hit is its gag and her checkpoint whatever she carries**; only a gull that comes down on her, `pocket: true`, takes a tangerine instead: `pocket()`); which scenario a hit is: `src/world/mishaps.js` (docs/plan-three-uses.md §1.6); `TALLY` |
| `src/scenes/ShipScene.js` | The game: map, objects, player modes (play, ladder, stairs, trunk, lift, scripted), scares, D (`tryCry`; `lungeSafe()`), checkpoints, card-locked stairs, escape trunks, elevators, `bulkhead` walls, Bumbot's near-catches (`nearCatch`; `BEATS` in `tools/population.py`, his glimpses in `src/world/`) |
| `src/progression.js`, `src/save.js` | The locks and what opens them (`passes()`), from the map's data; the save (written at every checkpoint). **Nothing is kept between loads for now** (`DEV_FRESH`, "set to false before the gift") |
| `src/main.js`, `src/scenes/BootScene.js`, `src/textures.js` | The Phaser config; the loading of every sheet, atlas and map; the few sprites still drawn from text pixel maps (`FRUIT`, the tangerine) |
| `src/controls.js`, `src/rumble.js` | Keyboard and Xbox controller mapped to the same actions (GAME_DESIGN.md §3.1), the last touched in use; the rumble only with the controller. **Whether she can use a thing is `world.usable(t)`, never `shown(t)`** (what is inside is shown wherever she is; the `sides` playtest tries every one from both sides). **Whatever closes a window by a button calls `controls.used()`** (or runs in a `world.cut`), or the same press is her dash or jump as well. The `gamepad` playtest drives a fake one (`Browser.fake_pad()`) |
| `src/lang.js` | **Every text the game says, in English and Ukrainian**: `t(key)`. A new text goes here in both languages, never as a string where it is shown (the `lang` playtest fails when one language lacks a key). The ship's own signs and plates stay as they are in both, and her «Кісюнічка!!!» |
| `docs/intro.md` | **The user's own document, never edit it**: the welcome screen, the start sequence and the intro's scene |
| `src/intro.js` | The welcome screen, the start sequence and the intro: one clock (`T`), everything a function of it, its parts in `PARTS`; `intro.seek(part, k)`, Esc ends it. Its sky: `tools/build_sky.py` (plan-the-rest §7b) |
| `tools/build_sky.py` | The sky's art (intro clouds and sun, god rays from the clouds, bloom, far strip, the sunset's `DUSK_*`) into `skyart` (`assets/sprites/sky.png`) + `sky-layout.json`; clouds generated, in their own colours (`assets/source/sky/tries/README.md`) |
| `src/popup.js`, `tools/build_popups.py`, `tools/build_heads.py` | **Every popup over a head** (speech, thought, shout, plate), built into `popups.png` + `popup-layout.json` (jobs: `assets/source/popups/README.md`). The tail comes from the middle of the speaker's head and stops 3 px over it: `assets/sprites/heads.json` by `tools/build_heads.py`, kept **by clip**. **A way roped or chained off has no words over her**: she shrugs and the sign lights (`blockedBy`, `flashSign`, `shrug`); a padlock keeps its popup. Her own popup leaves the screen with her only during a scare; else every popup is kept in the view |
| `src/pause.js`, `docs/plan-pause.md` | **The pause screen** (the user's design, 2026-12-10): Esc, or the controller's Menu (B is the dash), wherever she plays, scenes too (not while Esc is something else's: `canPause`). The ship scene paused and **the game's time held** (`installClock`, `holdClock`: every step given the loop's time less the time spent paused, so the ~250 reads of `time.now` go on with no jump), its sound held (`sfx.freeze`). PAUSE in the name's lettering; three options in the rows' lettering (load from the last checkpoint, as a fright and keeping every find, once no scene holds her; restart, the save kept as a backup, to the welcome screen; the language, at once), nothing chosen until ↑ ↓, the first two asking first (Enter or A yes, Esc or B no); only once the ending is over (`home`; the user, 2026-12-13) a second line and the win screen's rows (`foundRows`) above nothing, "n of N" but the tangerines. `PAUSE` in the config; `pause` playtest |
| `src/highlight.js` | **What she can use pulses where E would act** (plan-the-rest §7c), and stops the moment E acts. **The pulse's depth is the thing's own** (the user, 2026-12-09, "evened-out pulse"; `even`, `EVEN`): worked out from its pixels so that every thing's colours move by one amount (a mean Lab distance of 11.5 for a small thing down to 9 for a door's size), toward the wall's colour, or toward a shade of it for a thing too pale to show that (a steel or glass door, a mirror); a thing washed at rest comes up from its wash as she arrives. **What she picks up (a book, a thing to find, the socks, the parasol, a key card lying out) does not pulse:** full colour, then a band of light across it every 2 s (`GLINT`, `glintMake`); the pickups' spark (`world.glint`) is gone, the tangerines' own glint stays. **A thing drawn into a room's picture is cut by its true shape** (`shape`, tools/build_use_shapes.py), a glass door's see-through panes filled so that it pulses whole; a thing may say how it rests itself (`rest: { k, wall }`: the claw machine, toward the Arcade's night blue). Rest washes: every usable door like what stands round it (background doors 35%, a room 30%, a lone trunk door 20%; `restDoors`); books lying out 15% (`restBooks`); people not in her way as the props where they stand (`restPeople`). Never: people and Bumbot, a trunk's arrows, the MONEY JACKPOT sign; left as they are (no wash at rest): the lifts, the glass doors across the deck, deck 11's steel door, the balconies' doors, the lifeboat's hatch, the shower's door. `PIECES`, `IN_ROOM`; `highlight` playtest |
| `src/signs.js` | **The ship's signs at their own size**: looks in `SIGN_LOOKS` (crew plates `steel`/`navy`, `rope`, `notice`, `bulletin`, `plaque`, `painted`, `card`), a 5 px font (`GLYPHS`), one canvas texture each; `sign(scene, x, y, text, look)`. The brass name plates and deck plaques are still text |
| `src/hud.js`, `tools/build_hud.py`, `assets/source/hud/` | **The HUD**: each count shows with its first find and stays (tangerines left, then the kinds as faces in the order found, the four cards under them, her utilities top right). Pictures from the user's Paint files `socks-by-hand.png`, `parasol-by-hand.png` (magenta empty). `hud.expect()`/`release()`, `hud.state()`; ids in `assets/source/hud/README.md` |
| `src/pixeltext.js`, `tools/build_menu.py` | The welcome screen's menu (brass plates, Press Start 2P with its own Ukrainian capitals) into `assets/sprites/menu.png`; `pixelText()`. **A new menu word needs its letters there** (`missing()`; the `lang` playtest fails otherwise). `MENU` in `src/intro.js` |
| `src/editor.js`, `docs/editor/` | **The placement editor**, `?edit` only (never writes the game's data): the user moves pictures and saves to `docs/editor/<stamp>/placements.json` (via `tools/serve.py`); `?edit=<folder>` reopens one. What they save is applied by hand, only what they moved, the scene compared before and after |
| `docs/start-links.md` | A localhost link for every `?at=` place: add a line when the builder gets a new `place` |
| `src/sfx.js` | **Every sound, synthesised** (~130 effects in seven groups, each with a line saying what it is for); `sfx.name()` at her ears, `sfx.at(x, y[, route])` from the world (silent from another deck, and across the ship's side: `sfx.listen`, `sfx.speaker`; **muffled behind one shut door across the deck or a room's wall, silent behind two**, the lifeboat and the shaft their own areas, deck 8 muffled up through a shaft grille she is over: the soundscape's `between`, `SOUND.muffle`, the user, 2026-12-09); ambience; mute (M). `SOUND` in the config. A gag's own sounds play on its clips' frames (`GAGS[...].sounds`) |
| `src/world/soundscape.js` | Ambience levels by where she stands, footsteps by floor, rungs, wheels, strokes; places' steady sounds (`PLACES`) |
| `tools/check_sound.py`, `tools/soundboard.html` | Every effect rendered offline and measured: must end "all within bounds". The soundboard (<http://localhost:8000/tools/soundboard.html>) is where the user listens |
| `src/sea.js`, `src/background.js` | The sea and the far background drawn in code (GAME_DESIGN.md §5.2), the windows' view (`addWindowView()`), the sunset (`setDusk`, §6.1.9; colours divided by `DUSK_LIGHT`) |
| `src/sea.js` (the surface), `tools/build_sea.py`, `tools/sea_lab.html`, `assets/source/sea/` | **The sea's surface, drawn by rule each frame** (the user's overhaul, 2026-12-10): at the game's own px size from the waterline down (`Surface`), only while the waterline is on the screen, **laid in the world on the waterline once the update has moved the camera** (the ship scene's `laySea`, on `postupdate`; a margin wider than the screen for the camera's follow after it; fixed to the screen and laid with the sky it stood a frame behind the ship: a strip of the deep's flat blue along the waterline in her fall overboard and in the life ring, the user, 2026-12-11): the water's blue by depth (`assets/ship/sea/sea.json`, worked out from the approved generated still `near.png`) in short streaks of the next blue, small crests that grow, lift, shrink away and drift aft; close up one of its px is a world px, from afar (the intro, O, a look-out) a third of the size with the horizon 6 blues darker, between the two by the zoom, smoothly (the intro's dive); the far sea's band over the waterline streaked too while overboard (`layBand`); under the intro's sun its own path of light, lit crests and glints (`seaView.sun`, set by the intro each frame; its old glitter and ripples are gone). **Every way of moving a still picture of the sea was turned down** (bands, one piece, swaying rows, colour cycling, PixelLab loops): its README. Motion is chosen on the test page, <http://localhost:8000/tools/sea_lab.html>: versions live side by side at the game's size, the user naming the closest |
| `tools/ship_layout.py` | **The ship's layout** in metres from the bow (bow left); edit positions here. `CREW_DECK` (deck 3's corridor, the start); `PLAYABLE` decks 4 to 12 |
| `maps/ship.json` | Tiled map of the ship, **generated** by `python tools/build_ship_map.py` |
| `docs/ship-profile.svg` | Side schematic, by `python tools/draw_ship_profile.py` (GAME_DESIGN.md §5.3) |
| `reference/` | **Git-ignored**: NCL's ship map PDF and profile, the user's photos. Copyrighted, never commit |
| `assets/source/<char>/` | Raw PixelLab frames, kept so sprites can be rebuilt without regenerating |
| `assets/sprites/` | Built sheets: run `python tools/build_sprites.py` after changing sources |
| `assets/ship/` | The ship's art atlas (each piece with a muted `-bg` twin), by `python tools/build_ship_art.py` from `assets/source/ship/`; each cabin deck's pictures (`DECK_PICTURES`). Its options: `height`, `join`/`from_x`, `flat`, `legs`, `caption`, `keep`, `-lt`, `OWN`, `BRIGHTEN` |
| `tools/draw_cabin.py`, `tools/draw_chapel.py`, `tools/draw_linen.py`, `tools/draw_rooms.py` | Rooms drawn by hand in code: cabin 8206 and its shower, the Chapel (run after `build_ship_art.py`), the linen room (mirrored: door aft, chute's hatch over the laundry's cart; its door washed 20%, `ROOM_DOOR_WASH`), the plan's rooms (`assets/ship/rooms/<id>.png`; a room with no drawing is bare; `Room.in_front()` makes `<id>-front.png`) |
| `tools/build_use_shapes.py` | **The shapes of what she can use inside a room** (the user, 2026-12-09), into `assets/ship/rooms/use-shapes.json`, read by `src/highlight.js` (`shape`): a door, a mirror, the lifeboat's ladder, cabin 8206's bed pulse and rest washed by their own pixels only. A door stood from the atlas by its piece's outline where the picture has it pixel for pixel; a cabin door's inside face by its edges; the rest by rules of their own (`DOORS`, `THINGS`: a balcony's glass door whole, less the curtain blown in over it). **Run it after any room builder, with `--sheet DIR`, and look at the sheet.** A new thing drawn into a room's picture gets its shape there; with none, the game floods the wall's colour away from a box, which is right only on a flat wall (the shower, the chute) |
| `tools/redecorate_rooms.py`, `assets/source/ship/redeco/` | PixelLab in-place redraws laid over the hand-drawn rooms (`CABINS`, `cutouts`, `images`, `blend`), what she plays on pasted back pixel for pixel. **A change to a room's drawing that moves a protected piece needs its box here too.** A room's window shows the live outside when its panes are listed (`windows` in `tools/population.py`, `roomView`) |
| `assets/source/her-mishaps/`, `tools/build_gags.py`, `tools/build_towels.py`, `tools/build_drill.py` | Her mishap gags (docs/plan-three-uses.md §1.6), each one picture of her with the thing: `her-mishaps.png` (`HER_MISHAPS`; `rideGag`, `fallGag`, `cartGag`), `gags.png` (step 4a's; `thingGag`), `towels.png`, `drill.png` (`crawlGag`); `GAGS` in the config; ids in each source folder's README. **A gag clip longer than a sheet's row is refused** by `build_gags.py` |
| `assets/source/her/`, `assets/source/her-towel/`, `assets/source/her-cat/` | Her clips and states (towel turban `e2632c97-…`, with Bumbot `6905f308-…`); each clip's README has its jobs. `tools/estimate_skeleton.py`: skeleton estimates (0.1 generations each) to give a state an existing clip's motion |
| `docs/sequence-remake-plan.md` | **How a sequence is remade from start to finish** (eleven steps, two stops, PixelLab used freely). **Read it before remaking or refining a sequence as a whole** |
| `src/world/pass.js`, `tools/build_pass.py`, `assets/source/pass/` | The Seven Seas' pass and near-catch 1 (deck 5): `docs/near-catch-1-remake-log.md` |
| `src/world/quiet.js`, `tools/build_quiet.py`, `assets/source/quiet/` | The Library's aft end and near-catch 2 (deck 6): `docs/near-catch-2-remake-log.md`. `?at=quiet` |
| `src/world/stage.js`, `tools/build_stage.py`, `assets/source/stage/` | The Stardust's stage and near-catch 3 (deck 6; the stage washed 12%, the theatre's own pieces round it 6%, `-w6`): `docs/near-catch-3-remake-log.md` |
| `src/world/steward.js`, `assets/source/people/steward-raw/`, `assets/source/things/tries/linen-load/`, `pillow-hand/` | **Deck 9's steward's round** (the user, 2026-12-13): his trolley of pillows in the way, the fort the way behind it (crawling learned there, `fortHint`), pushed past three doors (`PUSH_MORE` in `tools/population.py`: `doors`, `gap`, `block`; `stopAt`, `release()` on the pushable), the card, he is gone (`steward_gone`). One trolley, his clips of him alone (`apart.py`); `STEWARD` in the config; composed first in `docs/part-11-round-3/deck9/r18_scene.py`. `?at=steward`; `region4` |
| `src/world/linen.js`, `tools/build_linen_pillows.py`, `assets/source/linen-pillows/` | The linen room's pillows and near-catch 4 (deck 9; the cart a wall until `bb4`, `PUSH_WALL`): `docs/near-catch-4-remake-log.md` |
| `src/world/towelwar.js`, `tools/build_towelwar.py`, `assets/source/people/towelwar-raw/` | **Deck 11's towel war** (the user, 2026-12-13): two ladies tug the ship's towel between the chess set and the first pool; either bounces her (46), the towel springs her up and on over the far one (`carries`, `spring`; `sprung` in the ship scene's `updatePlay`), her dash sends it up like a sail, a tangerine springs off it. `TOWELWAR` in the config; `?at=towelwar11`; `region6.towelwar` |
| `src/world/oldlady.js`, `tools/build_oldlady.py`, `assets/source/people/oldlady2-raw/` | **Deck 12's old lady and her mojito** (128.5 m; made again from scratch, the user, 2026-12-14, the round's log "1b, the cocktail"): on the ship's standard lounger (`sunlounger-long`), her own sheet in her own colours (cells of 132 x 96: reading, the glare, the mojito taken, two sips, the glass back, her book held out, asleep, up off the lounger from sleep or from her book, her hurried steps); the people's `npc_oldlady` keeps only her place and her wish (its sprite is never seen). **Nobody passes her until the horn:** an invisible wall, `LADY` in `tools/population.py` (`hers: true`: a tangerine is not stopped by it but bounces off her, `offered`, back to its own side). E with the mojito: `mojito()`, from either side, for book 8; without it before the horn the book is left on the lounger (`book_8`, `flag:horn&!flag:lady`). The horn's scene: `leaves(T)`. The mojito is one (`lift`), its tray generated (`assets/source/things/tray-mojito/`). `OLDLADY` in the config; `?at=sundeck&carry=cocktail`; `region8.lady` |
| `tools/build_pool.py`, `assets/source/pool/`, `src/world/lido.js` | The pool's scene, near-catch 5 (deck 11): `docs/pool-remake-log.md`. Her swimming (`assets/source/her/swim-rich/`, `swimShow`, `SWIM`); **no swimming without the winter swimmers' badge** (flag `morsow`, from deck 6's binoculars: `coldRim`, `PROBE`; `region6.cold`) |
| `src/world/bridge.js`, `tools/build_bridge.py`, `assets/source/bridge/` | The bridge's forward end and near-catch 6 (deck 10; a soft call, never the cry): `docs/near-catch-6-remake-log.md`. `?at=bridge&did=horn` |
| `src/world/balcony.js`, `tools/build_balconies.py`, `assets/source/balconies/` | The balconies of decks 8 to 10 (region 7) and **every climb in the grip socks**, the same everywhere: round a partition, up and down its fin, and the sun cover's two posts at the Great Outdoors (`POSTS`, `tryPost`). No wall jump: a second press in the air is the parasol's everywhere; the hot tub's canopy is not climbed. A partition is climbed only where both decks have a balcony each side of it; no crawling on a balcony. On a balcony she wears the socks (`her-socks.png`). **The five open balcony doors reach the floor**, seen through the rail's glass (`unit-ajar.png` down to its threshold, `AJAR_H`; the shut ones still end at the rail), **and their checkpoint lamps hang from the recess's ceiling** (`lamp-ceiling`: its glow cut at the ceiling's edge, its pop and sparks downward; no light on the hull; the user, 2026-12-10). **A washing line** (`LINES` in `tools/population.py`, `Laundry` in `src/world/outside.js`) stands where a partition is folded: the ship's side leaves that partition and its fin out (`line_units()` in `tools/build_ship_map.py`, which the world builder reads too) and the game fills the gap with the recess picture's own wall; she wades through the washing at half her speed, as deck 4's garment rail (the user, 2026-12-10); each line its own laundry (`washing[-n].png`, `assets/source/balconies/tries/README-washing.md`). **An occupied balcony** (`OCCUPIED`, `Occupied` in `src/world/outside.js`) is seen from the rail and never entered (24); deck 9's card players play a loop of their game (`loop:balc-cards`, `tools/build_balc_cards.py`, `OCCUPIED_LOOP`; the user, 2026-12-12). **Run `python tools/build_balconies.py` after `tools/build_sprites.py`.** `docs/balconies-remake-log.md`. `?at=balcony&cards=all` |
| `tools/build_shaft.py`, `assets/source/shaft/` | The ventilation shaft from the linen room to deck 8 forward, at its true place (`SHAFT`): `docs/shaft-remake-log.md`. `--mouth` cuts the mouth against `assets/source/shaft/gen/room-corner.png`. Its dark is drawn under her: what a deck draws over her layer in its view must go under it (`Balloons`). Her crawl: `assets/source/her/crawl-level/` (run `build_shaft.py` after changing it); `region4.crawl`. Its fan, gusts and spiders: `src/world/shaftwind.js`, `SHAFT.wind`, `region4.wind` (a test crawls it by `shaft_crawl`) |
| `tools/build_laundry_chute.py`, `assets/source/ship/laundry-chute/` | The laundry chute (`chute`, `chuteDrop` in `src/world/story.js`, `CHUTE`); jobs in its README. **A secret** (`sec_chute`, the nineteenth; the user, 2026-12-09): the chime as she pops up in the towels, the first time only |
| `tools/build_funnel_top.py`, `assets/source/funnel-top/` | The funnel's top: horn, cord, toolbox (`src/world/topdeck.js`, `HORN_FISTS`) |
| `src/world/horn.js`, `tools/build_horn.py`, `assets/source/horn/` | The horn's scene (region 8): `docs/horn-remake-log.md`. **Run `tools/build_sprites.py`, `tools/build_balconies.py`, `tools/build_heads.py` after `tools/build_horn.py`.** `?at=funnel&did=engineer` |
| `tools/build_checkpoint_doors.py`, `assets/source/ship/checkpoint-doors/` | The checkpoints' own doors (run `tools/build_ship_art.py` after); a checkpoint's door is the fifth field of `CHECKPOINTS` in `tools/population.py`. **She has one checkpoint, the lamp she passed last; with a load in her hands a lamp does nothing** (`reachCheckpoint`, `checkpoint()`; then 2 s of blinking, `POCKET.respawnMs`, off in the playtests by `window.__noRespawnGrace`; the `checkpoints` playtest) |
| `tools/build_atrium.py`, `assets/source/atrium-stairs/`, `src/world/horseshoe.js` | **The atrium's double staircase and its two glass lifts** (the user's stairs overhaul, 2026-12-11: "I just want it to look more like on the ship"; "two glass lifts, one next to the other. Both working and usable"; "make the stairs go around them"; "only decks 5-6, as on the ship"): one foot in the atrium's middle on deck 5 (two base steps between two brass newels, a landing), an arm to either side across its glass tube's front and away round the tube's side to deck 6; the lifts serve **decks 6 to 10** (no deck 5 landing). The game's own flights 6-7, 7-8, 8-9 and the CARPET WORKS rope are gone. **Worked out as a plan and shown from the front** (`HORSESHOE` in `src/config.js`, the same numbers in the builder): an arm is an arc round a point 30 px from the middle, 120 degrees in 16 steps of 8 px; flat roughs by rule (`roughs_stairs.py`, `roughs_lifts.py`) redrawn by PixelLab on green in two layers, behind her and in front of her, the left half the mirror; the pier of burl wood, a deck tall, repeated; a generated car (its sill and corner posts drawn again in front of whoever rides, its doors two 26 px leaves by rule); deck 5's glass tubes by rule; into `assets/ship/atrium/`, in their own colours, **washed 12% toward the corridor wall** (the user, 2026-12-12: "wash out the new atrium columns, glass lift columns", of 12%, 20% and 35% shown in the game "Let's do 12"; then the staircase, of 8% and 12%, "12"): the staircase's two pictures, the pier, the columns and the pilasters between the windows (`WASH`, `washed()` in the builder). **Her on it** (`Horseshoe`, the ship scene's `stairs` mode; the map's one flight `stairs-atrium-5-6` has `horseshoe`): the base steps, the landing, an arm; ↑ at the foot goes on up the arm on the side she faces, ← and → on the landing choose, ↓ at an arm's top comes down; **her climb is her own four clips** (`assets/source/her/stairs/`, by poses on her character: `stairs-up`, `stairs-up-away`, `stairs-down`, `stairs-down-to`; set in her sheet by the floor row of their canvas, never by a frame's lowest pixel), eight frames to two steps, her floor row on the line through the treads' nosings, **the frame set from how far along a step she is, never by a clock**; let go between two steps she finishes the step; her back to us on the base steps and from step 8 up (the user's "Ok"), facing us coming down. A block's rope stands at the foot and at each arm's top (`ends`). `?at=atrium-stairs&cards=all`; the `atrium` and `lift` playtests |
| `src/world/guest.js`, `assets/source/people/guest10230-raw/`, `assets/source/things/tray-tea/` | **Deck 10's guest of 10230** (173.5 to 180.5 m; part 11's fill row 65, the Refinement session, 2026-12-12): a `QUEUES` line of one with his own mover (`guest`), his frames on one clock (`GUEST` in the config): in his dressing gown he paces, his watch at each end (`watch`, `watch-l`: his watch is on his left wrist, so each way has its own clips); 10f run into; her dash past his front, his look back (`glance`), from behind only out of her way; a tangerine he eats. **The tea is his:** once it is hers and he is out of the picture he waits at his open door (187.6 m) turned to her; the delivery's door asks its movers (`takes`, `take`, `reachFor`: E within 40 px), and he takes it from her hands on the side she stands (`take`, `take-l`: the game's own tray and pot laid into the clips at the px where her hands hold them, `tries/take/lay_load*.py`), book 13 hers, the door shut on him, the delivery's flag last (it retires him, `until`). The tea's tray is generated (`tray-tea.png` as `tray-22`, `TRAY_LIP` 2). `?at=guest10`, `region4.guest` |
| `src/world/goggles.js`, `assets/source/people/goggles-raw/` | **Deck 10 aft's two brothers in swim goggles** (227.6 to 231.6 m; part 11's fill row 66, the Refinement session, 2026-12-12): `Shuttle`, a mover of its own on `Hurry`'s model (`SHUTTLES` in `tools/population.py`, kind `shuttle`; `GOGGLES` in the config): one round of four legs (the user's: armbands A to B, snorkel B to A, armbands B to A, snorkel A to B), one out at a time, the corridor's own doors ajar as one comes out or goes in, the next out 0.5 s after; run into, the kids' tag (27), a hop clears either; her dash, his `startle` (1 px lower); a tangerine lying on his way, or thrown and reaching him, his `scoop` on the run, the fruit at his front fist per frame (`FISTS` in the file) and in with him. Two of the user's Paint edits in the folder (`tries/snoD-north-by-hand.png`, `raw/sno-scoop2-by-hand.png`, magenta empty: never written by a tool); `export.py` writes `goggles_arm/`, `goggles_sno/`. `?at=goggles10`; `region4.goggles` |
| `src/world/towelart.js`, `assets/source/things/tries/towel-animals/`, `assets/source/her/towel-fold/` | **Deck 10 aft's linen cart and the towel animals she folds at it** (241.05 m; part 11's row S, the Refinement session, 2026-12-13; **a secret**, `sec_towelart`, the user, the same day): E, her back to us folding (`towel-fold`), round with the animal on her forearms, to the last cabin's door, the deliveries' hand takes it in, a heart, a tangerine tossed back out of the gap (`towelThanks`; `save.given`, counted as found: the tangerines' count has no "of" since); one animal until her next respawn (`used` on the thing, cleared by its `respawned`: never `done`, which takes the thing away); seven in turn. `TOWELS` in the config (each animal with how far out it is held), `TOWELCARTS` in `tools/population.py` (its `clear` takes the corridor's own washed cart away). White, from photos of real towel animals. `?at=towels10`; `region4.towelart` |
| `src/world/sofa.js`, `tools/build_sofa.py`, `assets/source/sofa/` | **The sofa stuck on the midship stairs** (deck 10 up to the pool deck; the Refinement session, 2026-12-13, in place of the towel animals' table): what keeps her from region 6 until she has come the long way (`BLOCKS["sofa"]`). A newcomer heaves, the old hand sits over it, scratches his head and points the other way: four pictures set from one clock (`SOFA` in the config), at her own depth on a flight, the railing in front. **A block with no sign has no rope and no padlock: she shrugs** (`plain`). Washed 12%. `?at=sofa10`; `region4.sofa` |
| `src/world/carpenter.js`, `tools/build_carpenter.py`, `assets/source/people/carpenter-raw/` | **The carpenter on the midship stairs** (deck 11 up to deck 12; the Implementation session, the user, 2026-12-14, 11AI, in place of the painter by the lift's doors): his wall panel slips out, he catches it, heaves it back and is pleased, again and again (6.2 s), behind the rope's "WALL REPAIR" (the block `panel`) until the horn; then he and the hole are gone. One round of pictures with their times (`steps`); the panel one picture turned by rule at each angle, only the man from the generated frames. In the background: no hit, no dash, a tangerine flies as if he were not there. `?at=carpenter11`; `region6.carpenter` Since 2026-12-17 (the user's K1) the panel is cut from the redecorated hall's own cloth (**run `tools/build_halls.py`, then `tools/build_carpenter.py`**), he and it one step higher, and the hall's picture there is down until he has gone (`hallArt`) |
| `src/world/buffet.js`, `src/world/washie.js`, `tools/build_cafe.py`, `assets/source/ship/cafe-stalls/`, `assets/source/people/washie-raw/`, `cafe-diners-raw/`, `cafe-eaters-raw/`, `queue-reach-raw/` | **The Garden Café's buffet and Washie** (deck 11; part 11's 34 with plan-the-rest §7g; the Implementation session, the user, 2026-12-14, from a mock-up of the whole room laid into the running game; after their photo of the room inside): a wall of grey-green tiles with a lit strip, five stalls under hanging green signs (the look `buffet` in `src/signs.js`), the trays' stand, an oak and lattice-glass screen at each end, the tables and chairs in profile (`cafe-table-side`, `cafe-chair-side`: the aft two too). Flat roughs by rule redrawn on one sheet by PixelLab, in their own colours (`CAFE` in `tools/build_ship_art.py`); the wall, the signs and the screens are laid by the ship scene (`drawCafeWall`). **The line** (`Buffet`, a `Queue` of its own, `BUFFET` in `tools/population.py` and the config): one by one out from behind the forward screen, aft along the stalls (`way` in `QUEUES`), in behind the aft one; at a stall, six times in ten, their back to us and a reach, out of her way; walking they hold her back, never a hit. Four diners, each a loop of one picture over their table (`Diner`, `DINERS` in `tools/population.py` and in the builder), washed 12% where the room's props are 20% (the user: at 20% "their wash is too strong"). **Washie** (`npc_washie`, `WASHIE` in the config): "Washie, washie, happy, happy!", the user's and the player's own joke: his two lines over and over while she is near; the first meeting (4.4 s, one clock, the flag `washie`) with free hands, from either side at the same spot; the duet again by standing beside him or E, any key ends it; louder at her dash; a tangerine washed and tossed back; after it "♪ washie, washie…" over about one idle in four, anywhere but beside him. **His song is heard** (11BT, the user's own recording made a younger man's: `sfx.washie(s, how)`, `WASHIE_TAKES` in `src/sfx.js`, `assets/source/sound/washie/`): once each time she comes near, in the duet, louder at her dash, hummed over her idles; the rest of his rounds the bubbles alone. **The room mirrored the same day** (the user, 11BA: he had stood at the aft lifts, his real place, and she met him on her way out): he stands just inside the door from the pool deck (161.8 m), which swings out onto the deck; he and the checkpoint's door (193.4 m) were not mirrored. In his own colours (on the palette his cream shirt went mint). Two who sing at once have their popups side by side (`setText(text, { side })`). Her clips `wash-hands`, `washie-wiggle`. Run `tools/build_cafe.py` before `tools/build_ship_art.py` and `tools/build_sprites.py`. `?at=cafe11`, `?at=washie11`; `region6.buffet`, `region6.washie` |
| `src/world/domeman.js`, `assets/source/people/domeman-raw/` | **Deck 10's man photographing the dome** (the atrium's gallery, 84.5 to 89.5 m; the Refinement session, 2026-12-13): facing the dome (aft) the whole time, never mirrored, he shuffles backwards with his long lens up at it, takes the picture, lowers the camera, walks back; the bounce (10f), a hop clears him, he never backs into her standing; her dash his near-topple; a thrown tangerine bounces up off him and he catches it, one on the floor he does not notice (the user: not up into his hand from the ground). The shuffle is a generated walk played backwards; the camera the same in every pose because each pose is a frame of a clip from the approved picture. `DOMEMAN` in the config, `?at=dome10`, `region4.dome` |
| `src/world/sportsbar.js`, `tools/build_sportsbar.py`, `assets/source/ship/sports-bar/` | **The Sports Bar on deck 11** (the user, 2026-12-15, 11BY, 11CD; their two photos of the real one, git-ignored): the whole room one picture, 384 x 128, in two states, closed until region 8 and open after (`SPORTSBARS` in `tools/population.py`). `rough.py` the layout to scale by rule, the halves redrawn from it by PixelLab with crops of the photos as the reference, `compose.py` both states from one set of pieces (the stools and chairs turned over by rule), the builder calms the colours (35% weaker, washed 12%). Nothing of it is in the map. `?at=bar11`, with `&regions=1,2,3,4,5,6,7,8` open; `region6`, `region8` |
| `src/world/barwaitress.js`, `assets/source/people/barwaitress-raw/` | **The Sports Bar's waitress** (row 67; the user, 2026-12-15, 11BY, 11CG, 11CM): `QUEUES` `haz_barwaitress_11`, until region 8, then behind the counter in `src/world/sportsbar.js`. `stills.py` draws the column of four from one whole mug, `clean.py` lays it into every frame where the frame has it, with the wobbles by rule (`SWAY`, `KICK_SWAY`), takes out the whistle the first clips were made with and the ball drawn in her kicks (the game's own tangerine is there); its `clips/` are copied into the people folder `barwaitress/` (`walk-mugs` as `walkmugs`). `BARWAITRESS` in the config; `region6.waitress` |
| `src/world/reader11.js`, `assets/source/people/reader11-raw/` | **The Great Outdoors' reader** (row 71; the user, 2026-12-15: 11CS, 11CV, 11CZ with a real cover): an old lady with a tablet in the terrace's own patio chair (`QUEUES` `haz_reader_11`, 236.6 m): shuts its cover and lays it down (the tell), slides back with the chair (the map's own piece, moved by `READER11.slide`), stretches in Bumbusik's way, sits again. Her clips were made on a flat set (`sets.py`: green, the chair magenta, the table yellow: only she moves, and `cut.py` reads the chair's place off each frame); `cover-by-hand.png` is the user's; `others.py` her looks, the startled drop, the catch, the bites, the game's own tangerine put where the drawn one was (`fruit`). `to_sheet.py` writes the people folder `go_reader/` and prints the config's numbers. Every frame set from one list of [clip, frame, ms]. Her umbrella (`parasol-tall`, behind the table) and her candle (`table-candle`) are pieces of their own. `?at=reader11`; `region6.reader` |
| `src/world/hatpair.js`, `tools/build_hat_pair.py`, `assets/source/people/hatpair-raw/` | **The couple and the sun hat** at the Great Outdoors' last table (the user, 2026-12-15: "3", 11DH; `HAT_PAIR`, 241 m): he sleeps; she leans across and sets her sun hat on his head, sits down laughing, freezes as his head comes up, takes it back; round and round, 22.4 s. The background, washed 20%: "Neither the dash nor the tangerines affect them". Her clips on the reader's kind of flat set, 144 x 104 with both chairs (`sets.py`), cut by `cut.py`; `scene.py` is the round on one clock in layers (his body breathing on a round of its own; his head and the hat; she), which the builder lays into `assets/ship/hatpair/` with the chairs' near armrests cut out and her chair's place by the moment. `?at=hatpair11`; `region6.hatpair` |
| `src/world/wrongcolour.js`, `tools/build_salon.py`, `assets/source/people/wrongcolour-raw/` | **The wrong colour** (deck 11's salon, the forward mirror, 57 m; the user, 2026-12-15: "giving the hair dresser and the lady their own sequence", "1", 11DR, the two mirrors swapped and the pair turned round): the stylist dyes his client's hair green, blue, pink, her own red, horrified each time; she scrolls on her phone all the while, looks up once and shakes her head; 25 s, round and round. The background: neither the dash nor a tangerine reaches them. Two sheets: the two without her phone, each picture of the round once, and her phone's sixteen on a clock of its own (it rests while she looks up). Her hair, the foam and the bottles are one set of clips in the base red and blue, turned into each colour by rule (`scene.py`); the feed on the phone drawn by rule, up with her finger. `?at=salon11`; `region9.colour` |
| `src/world/sneezer.js`, `tools/build_salon.py`, `assets/source/people/sneezer-raw/` | **The spa's salon and the man under the hood dryer** (deck 11, 55 to 65 m, row 70; the user's own, 2026-12-15: "let him sit at the hairdryer chair ... Sometimes he sneezes, and the cucumbers fly out"; 11DJ, 11DM, 11DO): the room's pieces made again in one style (two dressing tables, a chair, the manicure table, the dryer with its chair: `<piece>-2` sources, run `tools/build_ship_art.py` after), all of it and its people at 12% (`PLACES`), its places in px in the map builder. The man (`SNEEZER`, 64 m) on one clock, 7.5 s: asleep with cucumber on his eyes, "Ah... ah...", "ACHOO!", both slices fly forward; a fresh one out of his robe. A slice at Bumbusik's front: the built sit, the slice on her eyes by her head's place in each frame (`wear`, 47); at her back it bounces off her hair; her dash goes through them and he hears nothing; a tangerine bounces off him. `SNEEZER` in the config; `?at=salon11`; `region9.sneezer` |
| `src/world/stairfan.js`, `tools/build_stairfan.py`, `assets/source/people/fans-raw/` | **The fans waiting for the Sports Bar** (the user, 2026-12-14, 10BH; 2026-12-15, 11BY): the bearded one sits on the aft stairs and is what closes them, no rope, no sign (`BLOCKS`: `fans10` until region 6 on the flight from deck 10, then `fans` until region 8 on the next one; `STAIRFANS`, `after`); the two in the lobby are people with the cut `waiting` (`blk_fan_a`, `_b`), at the screen after (`amb_sportsbar_*`, the middle one `watch`, from behind). `?at=fan10`; `region4.stairfan` |
| `src/world/lockedout.js`, `assets/source/people/balcony_guest-raw/` | **Deck 10's guest locked out on his balcony** (236 m; the Refinement session, 2026-12-14, 10BD): one clock, the same round whatever she does: he waves, pulls at his door's handle, knocks, pulls, lets go; a padlock alone in his cloud; a tangerine bounces off him, her dash does nothing. **His balcony door is one of its own**, a white door with a window, shut or open (`guest-shut`, `guest-open`, `tools/build_balconies.py`; from inside `guest_door` in `tools/draw_rooms.py`, the shut leaf the room's `-front` picture, taken off once he is in), his face seen through it from the cabin (`assets/ship/guest/`). A door locked by a flag stays so under `?cards=all` (`doorPasses`). `?at=lockout10`; `region7.lockedout` |
| `src/world/capofficer.js`, `assets/source/people/officer_10-raw/` | **Deck 10's officer who tosses his cap** (the officers' corridor, 54 to 70 m; the Refinement session, 2026-12-13, 10AT): he throws it up and catches it on his bald head, **every second throw he drops it, whatever she does** (the user: "Let's not overthink and overcomplicate the logic"), and it rolls ahead of him on its side, he after it, bent; at her feet she trips (`cap`, 25a, 25b), one hop clears both; her dash, a salute; a tangerine caught in the cap and eaten, but bouncing off him while the cap is off him and stopping the rolling cap. The cap is the game's own from his hand on (`assets/ship/officer-cap.png` + `.json`), with his clips written by `setup.py` there; run `tools/build_people.py`, `tools/build_heads.py` after. `CAPOFFICER` in the config; `?at=officers10`, `region9.cap` |
| `src/world/hidegirl.js`, `assets/source/people/hidegirl-raw/` | **Deck 10's girl at hide-and-seek** (the atrium gallery's last two columns, 97.1 and 101.4 m; the Refinement session, 2026-12-13, in row 74's place): behind a column, her braid out, a peek; once Bumbusik is past with her back to her she tiptoes along behind her to the other column; turned round to, a finger to her lips and the shush; her dash, a start and to the nearer column; a tangerine, a look. Never in her way. Drawn between the wall and the columns' own pictures. **The atrium railings' gold bar is 21 and 22 px over the floor:** a small figure's face and hands are kept above it. `HIDEGIRL` in the config, `HIDERS` in `tools/population.py`, `?at=hide10`, `region4.hide` |
| `tools/build_bedsheet.py`, `src/world/bedsheet.js`, `assets/source/people/bedmaker-raw/sheet/` | **Deck 10's bedmaker shaking out a sheet in her doorway** (163.6 m; part 11's fill, 10F, the Refinement session, 2026-12-12, in place of rows 25 and 64; the cabin being made up behind her taken out, its door left open, `amb_makeup_door`): one picture of her and the sheet, every frame on one clock (`BEDSHEET` in the config): her loop (fling, arch, fall, flat, gathered); **caught only as it starts to fall** (its frame 12), she under it between its tip and 1 m short of the doorway: eased to the nearest of three places, the drape, the ghost (hit 43, her hidden sprite kept under its head for the word), then her checkpoint; **with a load near or in her dash the sheet folded into its bundle** (the fling played backwards, or on through the gathering), held, a startle as she dashes past; a tangerine into the sheet bundled and tossed into the cabin (her own back frame); **the sheet behind her on every frame they are both shown**; washed 20% while passable (`highlight.restPicture`). Every frame in one sheet of 256 x 112 cells (the README has the jobs and the cut scripts). `?at=sheet10`, `region4.sheet` |
| `tools/build_atrium.py` (`walls()`), `assets/source/atrium/` | **The atrium's walls** (the user's visual overhaul of the atrium, 2026-12-12: "Let's start with the background"; of three looks B, then "Let's not put windows on deck 5" and Guest Services "more like on my photos"): four generated pieces (its README has the jobs) laid by rule along each deck into `assets/ship/atrium/` (960 x 128 a deck): `wall-upper` (decks 8 to 10: cream, a white cornice and band, a plain field where the paintings hang), `wall-6`, `wall-7` with the ship's tall windows fitted between the columns and the lifts' pier (deck 7's plaque walls solid), `glass-6/7` (drapes, sheers, mullions, crossbar over the live sea), `wall-5` (cream, Guest Services' fluted wall behind the aft bay), `column` (a burl column at each of the four pillars' old places), `counter`, `walls.json`. In the game (`buildAtrium`): a deck's wall under everything (`decor - 0.5`), its panes added to `windowView`'s mask, the glass picture over the live view, **the columns pictures of their own over the walls, the windows and deck 7's plaque panels, behind every prop and person**, the counter a prop in front of the receptionist; the sign's look `lit` (`src/signs.js`). The column and the pilasters washed 12% (`WASH`). The skylight, the railings, the floors and deck 7's panels are as they were |
| `tools/build_bliss.py`, `assets/source/bliss/`, `src/world/bliss.js`, `src/world/twist.js` | **Bliss Ultra Lounge** (deck 6; the user's redecoration from their photos, 2026-12-15, "the evening of your video"): the whole back of the room one picture (`assets/ship/bliss/room.png`, 672 x 128, washed 20% toward its plum wall): the wall, columns, paintings, the BLISS sign (by rule), the stage with its star curtain, the bar's hatch, **and the sofa, tub chairs and table (so they cannot be moved in `?edit`)**; the map holds only the speakers and the DJ's booth. The game draws what lives on it (`BLISS` in `src/config.js`): the curtain's small lights, the lamps' colours; **while she dances the lamps change to the beat, their beams sweep and the disco ball sends its rays** (`world.bliss.wake(ms)`), behind everybody. **The old couple at the twist** (`haz_twist_6`, where the fog machine was; `TWIST`): too tall to hop standing, hopped when low, 10f, they dance on whatever happens, a tangerine bounces off them. **The lady with the martini** (`amb_bliss_lady`). The builder also writes both people's folders: run `tools/build_people.py` after. `region2.bliss`. `?at=bar` |
| `tools/recolour_suitcase.py` | Deck 5's red suitcase (`suitcase-rolling-red`, `redcase-*`). Run before `tools/build_things.py` and `tools/build_sprites.py` |
| `tools/build_spinnaker.py`, `src/world/spinnaker.js`, `assets/source/spinnaker/` | **The Spinnaker Lounge** (deck 12; redecorated from the user's photos, 2026-12-15, as Bliss): its whole back one picture, 648 x 128, washed 12%, its panes cut out over the live sea (`windowView`); the bar's counter before the barman; its two guests on the seats in the picture, people of their own with their rounds here (`assets/source/people/spin_lady-raw/clean.py`, then `tools/build_people.py` and `build_heads.py`); the bandstand's seven lamps, calm until she plays, then their beams and colours by her notes (`SPINNAKER` in the config). **Her four songs** (`SPINNAKER_SONGS` in `src/sfx.js`, the user's, the next one each E): a song is one effect, `pianoSong`: the engine takes one effect twice within 0.03 s for one (`GAP`), so notes sent key by key are lost. `?at=spinnaker`; `region9.spinnaker` reads the notes back out of the sound |
| `tools/build_seasons.py`, `src/world/roompicture.js`, `assets/source/seasons/` | **The Four Seasons** (deck 5, 168 to 194 m; redecorated from the user's photos, 2026-12-15): its whole back one still picture, 1248 x 128, put together from one generated window, column and wall (cherry wood, a window and a chandelier at every table, three paintings), washed 20%, its panes cut out over the live sea; `roomPicture` lays any room's such picture (an ent `roompicture` in `tools/build_world.py`, the texture `<id>-room`, the json `<id>` with its `panes`). In front the map's: the tables where they were, grey velvet armchairs (`velvet-chair`; its near arm, `velvet-chair-arm`, over who sits in it: `cover`; `--chairs`, then `tools/build_ship_art.py`), the two cabinets at 12%. **No view into a far room behind a wall** (the user: "fake depth"). `?at=seasons`; `region1.seasons` |
| `tools/build_excursion.py`, `assets/source/excursion/` | **The Excursion Hall** (deck 5, 110 to 150 m: Shore Excursions, Restaurant Reservations; redecorated from the user's photo, 2026-12-15): its whole back one still picture, 1920 x 128, laid by `src/world/roompicture.js` as the Four Seasons': the atrium's own cream wall, columns and slatted wall (**run `tools/build_atrium.py` first**), and new pieces washed 20%: Shore Excursions' long counter with two lit maps of the cruise (the Baltic's real coast, by rule: `COAST`, `charts`), gilded frames round the map's four posters (`POSTERS`: a poster that moves needs its frame moved here too), burl wood with brass letters and the padded counter at Restaurant Reservations (**its top 34 px up, where the desk flags and her flag stand**), three windows on the sea. The small props are the map's, at deck 5's 20%. `?at=hall5`; `region1.excursion` |
| `tools/build_champs.py`, `assets/source/champs/` | **Champs Bar** (deck 12, 82 to 102 m; redecorated after the real bar, 2026-12-17): its whole back one still picture, 960 x 128, laid by `src/world/roompicture.js`: the navy penny mosaic (laid by rule: generated, it came as noise) with CHAMPS in white, the bottles between white shutters, the honey counter with its stools, the screen the fan with the foam finger watches, two windows on the live sea, the old leather sofa in navy with his handheld on it (`keep_handheld`); washed 20%. A room here, though open-air on the ship (the user). `?at=champs`; `region8.champs` |
| `tools/build_restaurants.py`, `assets/source/restaurants/` | **Le Bistro and Los Lobos** (deck 12, 202 to 214 m; made again after the ship's own rooms, the user's 12AK, 2026-12-18): each one's back one still picture, 288 x 128, over the live sea (`src/world/roompicture.js`), washed 20%; their names, ends and mends by rule, their floors the map's tiles (`BISTRO_CARPET`, `CANTINA_FLOOR`); at the window the anniversary couple, one picture with their table and chairs (`amb_bistro_pair`, `assets/source/people/anniversary-raw/`: hand in hand, then his kiss; nothing disturbs them). **The terrace's lamp** (`cp_12_terrace`, L4): a checkpoint's `wall:<metre>` hangs the lamp in profile on the face of a wall across the deck. `?at=terrace`, `?at=bistro`; `region8.terrace` |
| `src/world/violinist.js`, `assets/source/people/violinist-raw/`, `extravagant-raw/`, `assets/source/sound/violin/` | **Le Bistro's violinist** (53, the user, 2026-12-18; `VIOLIN`, `haz_violin_12`): 4 s at the extravagant lady's table and 4 s at the couple's, her back to us, passable; walking between them in the way; she times the couple's kiss; dashed through, a wrong note; a tangerine batted back with the bow. **Her music is a real violinist's CC0 recording** (generated "solo violin" always came with other instruments: `alone.py` measures it), looped where its harmony leads back to its start (`cut.py`), as loud as she is near (`sfx.loop`'s part and `level`, `sfx.reaches`). Two more extravagant ladies, their sips done, wait for a place in `extravagant-raw/clean/`. `?at=bistro`; `region8.violin` |
| `src/world/blender.js`, `tools/build_blender.py`, `assets/source/people/lobos-raw/` | **Los Lobos' bartender and his blender with no lid** (deck 12; the user, 2026-12-18: 12AT; `BLENDER`, `haz_blender_12`, the gag 50, no word over her): he flips a bottle; as she comes he presses the button, it judders, bursts, and comes down in front of the bar over her and him; he ducks under the counter and is back clean with it full. His own sprite, not one of the people (his bottle flies higher than their cell). Her cry near him: he nearly drops the bottle; a tangerine: squeezed into a glass that stays. **A clip's ground is green, or blue where something green is in it, never magenta** (repainted in every frame). `region8.blender` |
| `tools/build_cagneys.py`, `assets/source/cagneys/` | **Cagney's** (deck 12, 164 to 174 m; made again, the user, 2026-12-18: 12AV, washed 8%): one picture (`roompicture`) of a steakhouse round its open kitchen, its sign lettered pixel by pixel (`sign.py`: never the books' or the plates' font on a venue's own sign), the technical ladder in the kitchen's shaft; its json's `front` draws the counter again over the pastry chef (`layer="behind"`, `dy=10`); the wedding cake is taken from the counter. `region8.cagneys`. **What answers a key held down answers once a press** (`ladderShut`, `shutAt`), and a relative tween is never begun while one of its kind runs (`nudge`) |
| `tools/build_sushi.py`, `assets/source/sushi/` | **The Sushi Bar** (deck 12, 174 to 182 m; made again, the user, 2026-12-18: 12BE, washed 12%): one picture (`roompicture`) after the ship's own bar: the striped counter and canopy, the window's table, the live sea; the glass case's top 40 px over the floor, which the chef's trade (`SUSHI` in `src/world/topdeck.js`) rests on; its sign of thin lit tubes (`sign.py`). Its three people on loops, painted in the style of the dining rooms beside it (2026-12-19), `assets/source/people/sushi-raw/` (`clips.py` prints the trade's measures for `SUSHI`); **someone with a wish is in full colour unless marked `wash_by`** (the old master, 8%). `?at=sushi`; `region8.sushi`, `throw.sardines` |
| `tools/build_teppanyaki.py`, `tools/house_style.py`, `assets/source/teppanyaki/`, `assets/source/people/teppan-raw/` | **Teppanyaki** (deck 12, 182 to 194 m; made again, the user, 2026-12-18: 12BO, washed 12%): one picture (`roompicture`), its counters over their chefs; six people in the style of Cagney's couple; the girl and her dad answer every flame (`guests` in `FLARES`), the right chef's shrimp caught and missed by turns (`ShrimpToss`, `TOSS` in `src/world/topdeck.js`); the flame stands on the hot plate (`plate`, `up`). `house_style.py`: a figure on the game's palette with plum outlines, free (used by none since 2026-12-19). **Every new person is made in the style of Cagney's couple** (`edit_image_pro_flash`, `method="reference"`, `assets/source/people/cagneys-raw/pair.png`), and a seated adult is about 52 px tall, measured before its clips. `region8.teppanyaki` |
| `tools/build_halls.py`, `assets/source/halls/`, `src/world/halls.js` | **The stair and lift halls** (three on each of decks 4 to 12; redecorated from the user's photos of the aft stairs and the forward deck 8 lobby, 2026-12-17): one back for all twenty-seven (`hall.png`, 384 x 128: taupe cloth panels with mirror strips by the stairs, washed 35%; coral veneer by the lift, 12%, the user's), on its five panels pictures of their own, another set in each hall (`halls.json`, the atlas `halls-art`; a panel left bare where a door opens over it, a board or a sign hangs: `bare` in `tools/build_world.py`, `swings_in` in the map builder). The flights are pictures in their own colours, so that they stand out from the wall: the steps with their shadow behind her, the rail in front (`hallFlight` in the ship scene; the line she climbs is the map's, unchanged), **by rule, one step sixteen times over** (11 x 9 px, whole px; open carpeted slabs 4 px thick on a cream beam: the user's A of 2026-12-17, the generated flight's steps being no two alike, "garbled"), the rail stopping at the floor over it but on deck 12; whatever stands on them (the sofa, the fan, the carpenter) is set by those steps; the lift's frame, doors and dark bronze car too (`lift-frame`, `lift-leaf-l`, `-r`, `lift-car`), the disc's number `liftDisc` in `src/signs.js`. The directory boards hang over the handrail. The real stairs studied in its README. The `halls` playtest **Whoever stands on a flight** (the security officer on deck 5's, `amb_search_5`, `layer="flight"`; the sofa, the Viking, the carpenter) **is drawn just behind her** (`DEPTH.playerBehind` less a little): she comes up out of the floor in front of them, the user, 2026-12-17; the blockers still to do: `docs/plan-the-rest.md` §7l |
| `tools/build_sevenseas.py`, `assets/source/sevenseas/` | **The Seven Seas** (deck 5, 202 to 250.7 m; redecorated from the user's photo, 2026-12-15): its whole back one still picture, 2336 x 128, laid by `src/world/roompicture.js` as the Four Seasons': taupe cloth in white mouldings, white columns on mahogany, travertine below, a window under gold swags at each of the six tables, the lit glass of the waves in the middle, the case of menus by the host; washed 12%, **and every prop in it** (`tools/wash_levels.py`); its navy carpet a tile of its own (`SEVENSEAS_CARPET`). **Whoever is seated follows the props round them by the game itself (`restPeople` in `src/highlight.js`): never a `wash` in `tools/cast.py` as well** (washed twice, the diners were "too pale"). The host, the trays and near-catch 1's counter keep their own colours. `?at=seas5`; `region1.sevenseas` |
| `tools/build_aerobics.py`, `src/world/band.js`, `assets/source/aerobics/` | **The aerobics studio and its elastic band** (deck 11, 65 to 74 m; the user, 2026-12-17): its whole back one still picture, 432 x 128, laid by `src/world/roompicture.js`, washed 12%: four windows (one generated one), wall bars, honey-coloured panelling. The man (`bandman`, a `QUEUES` line of one, `band`) pulls a band tied to the bars across her way on a plain round, low to hop, high to crawl under; run into, it stretches with her and slings her back (48, `GAGS.band`: her clip `band-strain`, then the usual bounce). The band is drawn px by px from his fists and her waist, measured in every frame (`BAND`). He and it are over her depth: `behindShell`. `?at=aerobics11`; `region9.band` |
| `tools/build_gym.py`, `src/world/barbell.js`, `assets/source/gym/` | **The gym and the man with the barbell** (deck 11, 82 to 102 m; the user, 2026-12-17, after their photo of the real one): its back one still picture, 960 x 128 and the floor's 4 rows under it, by `src/world/roompicture.js`, washed 12%: wooden columns, tall windows on the live sea, mahogany, mirrors. The man is a sheet of his own (112 x 104, the barbell in his pictures, `barbell.json` its height in each): a plain round, up over his head (she runs under), down on the floor (two hops, its plates solid). Run into, her pictures are chosen by the bar's height (`bar-up`, `bar-kick`, `bar-sit`, 49); her cry: he snatches it up; a tangerine: one hand. `?at=barbell11` (a start place may have `passed`, a lamp counted as passed); `region9.barbell` |
| `tools/check_sits.py` | **Her seat's level in every gag that ends with her sat** (the user, 2026-12-17: "We're returning to the same mistake here, over and over again"): the lowest row of her seat, from the built sheets and the config's `sits`, against the floor's own row. **Run it for every such gag before showing it**; one drawn by its mover goes into its `OWN`. Must end "all within bounds" |
| `tools/build_piano_play.py`, `assets/source/ship/spinnaker-piano/` | The Spinnaker's piano (deck 12, secret 10): the piano a finished picture in `grand-piano`'s place (`picture`, its own colours), her playing clip made at it, one strike a note (`piano()` in `src/world/bow.js`, `PIANO_BEAT`) |
| `tools/build_chess.py`, `assets/source/ship/chess/` | Deck 11's giant chess set (secret 14, the user, 2026-12-05): six generated pieces cut from one row (the user's try 1) and the white king's fall (a PixMiniMax clip from the game's own king, its first frame checked px for px) into `assets/ship/chess/`; the board drawn by rule, one row of eight squares (`drawChess` in the ship scene), the pieces on squares 1, 2, 3, 5, 7, 8 (`CHESS` in the config); E pushes the pawn from 5 to 4 once, the king falls behind the knight, the chime (`chess()` in `src/world/lido.js`) |
| `tools/build_jackpot.py`, `assets/source/her/jackpot/`, `src/world/jackpot.js` | **The casino's jackpot** (secret 16, the user, 2026-12-06): the map's pair of slot machines at 153.1 m hidden and drawn again by its pieces from its own picture, by rule: the pair with its right machine's lever's knob and shaft taken off, the lever (`lever-<d>`, its knob `d` px down a pull of 14, chrome with a red knob, on the machine's own pivot), the three reels (their own symbols, spinning, stopped one by one on a tangerine, `won`), the lights (two frames), each an atlas of washed `<n>-lt` and full `<n>` frames so that they pulse as the map's muted pieces do, into `assets/ship/jackpot/`. Her pull `lever-pull` is her character's by poses (the README has the jobs). Played by `Jackpot` (a mover of the world's; `JACKPOT` in the config): one clock from her letting go; the knob in her fist by `grip`; the tangerines out of the tray to where the world's own lie (`tan_7_jackpot`, 3), then those take their places. **The chip machine** (`haz_chips_3`, 166.8 m, the same pair; the user, 2026-12-06) is built by the same tool (`slot-reels`: its own green sevens and cherry, a win on three sevens, five losing mixes; `slot-lady`: the casino lady's reach, pull and letting go on the pair's stool, from `assets/source/people/slotlady-raw/`, cut and mended there, its README) and played by `ChipMachine` in `src/world/chips.js` (`SLOT` in the config: her pull with the knob in her fist, half her pulls win at random, the lights, 60 chips poured out of the tray behind her, 4 s on the floor and a slip on them; her next pull 1.5 s after the reels' stop or the chips' going); it replaced the old `Spill` |
| `tools/build_hot_tub.py`, `assets/source/her/hot-tub/`, `assets/source/ship/hot-tub-water/` | Deck 11's hot tub (secret 15, the user, 2026-12-05): her clips `in`, `soak`, `out` made on a green copy of the tub's spot, cut and set to her sheet's colours, into `assets/ship/hot-tub/her.png` + `her.json`; the tub's bubbling water (one loop of the game's own tub, the water and its bubbles kept, the bubbles over the back rim) into `water.png`, an atlas of washed `<n>-w20` and full `<n>` frames so that it pulses as a washed map piece does (`sec_hottub` in `src/highlight.js`); played by `hotTub()`, `drawSteam()` in `src/world/lido.js` (`HOT_TUB` in the config). Deck 12's tub keeps its still water |
| `tools/build_slide_ride.py`, `assets/source/her/slide-ride/` | Her ride on the kids' pool's slide (deck 12, secret 11): her climb and her ride down, clips made on the slide's own picture, her legs behind it as she climbs baked into the frames; played by `slide()` in `src/world/bow.js` (`SLIDE_RIDE`), the water's own entry after |
| `tools/build_windsock.py`, `assets/source/windsock/` | The windsocks, hung by their eye on the pole (`windsock()` in `src/world/outside.js`) |
| `tools/draw_key_cards.py` | The key cards in the world, upright and lying. Run `tools/build_things.py` after |
| `tools/build_gym_ball.py`, `tools/build_cheese_wheel.py` | The gym's two balls and La Cucina's parmesan wheel, rolling frames for `Roller`. Run before `tools/build_things.py` |
| `tools/build_popcorn.py` | The theatre's popcorn (`Popcorn`, `POPCORN`). Run `tools/build_people.py`, `tools/build_heads.py` after. `?at=popcorn7` (the man, on the Stardust balcony's first seat since 2026-12-05), `?at=popcorn6` (the woman) |
| `tools/build_tarp.py`, `assets/source/things/tarp/`, `src/world/tarp.js` | **The boat walkway's tarp** (row 78 made over, the user's BW, 2026-12-06): its round (`round.png`, 256 x 80: the corner lying on the deck, its lift, flutter and settle, PixMiniMax edits of one generated stack, CJ, each frame the stack's own pixels with only the corner generated) and her wrap (`gag.png`, 256 x 96: four clips by the phase of her run, each starting on her own run frame with the world's flap at her face and ending on one shared pose, and the pull-off to her own stand; made on a green copy of the bay, `gag/cut.py`, `gag/mend.py` rejoins the frayed rope), set to her sheet's colours and the round's. In the game (`Tarp`, `TARP` in the config): a nuisance, not a hit (held 2.7 s, she goes on); it answers her running aft at it; the stack is solid and walked on. `?at=tarp7`; `mishaps.tarp` |
| `src/world/conga.js`, `assets/source/people/conga-raw/`, `assets/source/her/conga/` | **Deck 8 forward's conga line** (row 52, the user, 2026-12-09): three generated party guests (`conga_*` in `tools/cast.py`, one height 0.74, their own colours: `tools/build_people.py`'s `own_colours` shrinks too), each kid's step a PixMiniMax clip from its pose; the line a leader and his trail (a point a px), each kid at its place on it, a turn a half circle so the line snakes at each end (`CONGA` in the config). She is swept in (scripted): into the tail from behind, or head-on once the leader has turned 40 px short of her; let go at the stretch's end with a dizzy shake (`her-conga-shake`). **In her dash she passes through them** (no turn for her, not held, not taken in: people-rules 29; the user, 2026-12-09: "We just pass them"). **Her step `her-conga` is her approved lean from the waist up over her character's own walk** (`compose_walk.py`): PixMiniMax strides and kicks with the near leg only, in every try; the engine's walk alternates the legs. `?at=party8`; `region5.conga` |
| `assets/source/people/bagslady-raw/look/`, `BAGS`, `bagging` in `src/world/hazards.js` | **Deck 8's lady with the bags** (`haz_bagslady_8`, the atrium's gallery, 84.2 to 90.4 m; the user, 2026-12-09): a walker in her lane who bounces her (10f). A tangerine reaching her bounces into her red bag (`fed: 'bag'`): in its flight she is still in her way; once it is in the bag she is passable and washed 20% (**a person's own wash, `wash` on a line, read first by `figureLevel` in `src/highlight.js`**) while she sets the bags down, looks, searches the red one, looks and picks them up (`BAGS.plan`, frames set from one clock), then walks on. Her clips: an edited end pose, PixMiniMax pinned to it, the look by rule (generated looks gave her another face); every frame set by her back heel (`clips.py`). `region5.bags` |
| `src/world/polisher.js`, `src/world/filmer.js`, `assets/source/people/polisher-raw/`, `filmer-raw/` | **Deck 8's steward polishing the handrail and the gent filming the atrium** (the user, 2026-12-10; `POLISHER`, `FILMER` in the config): `Queue` lines of one with movers of their own (as the Arcade's girl), their frames set from one clock. The steward kneels at the corridor's rail between two cabin doors (140.45 to 142.75 m: crossing a doorway his raised cloth read as cleaning the door), polishing at stops where his cloth is on the rail, shuffling on his knees between them; he eats a tangerine, starts at her dash. The gent faces us at the gallery's railing (97.6 to 100.4 m), filming, side-stepping, never mirrored; he films a tangerine where it is going and her going at her dash. Both bounce her (10f), both in their own colours. `?at=polish8`, `?at=gallery8`; `docs/part-11-round-3/deck8_two_checks.py` |
| `src/world/flamingo.js`, `assets/source/people/flamingo-raw/`, `assets/source/her-mishaps/flamingo-bounce/` | **Deck 8's flamingo dad** (row 62, the user, 2026-12-10; `FLAMINGO` in the config): a pool dad with a pink pool flamingo ring round his waist, a `Queue` line of one with a mover of his own, his frames set from one clock, walking 153.2 to 157.3 m; at his door (155.6 m) half turned to it he fumbles in his side pocket. **His towel is on his right shoulder in every view, so nothing of his is mirrored**: every side picture and clip has its `-l` twin (west from the user's own Paint file `flamingo-raw/east-west-by-hand.png`: never write it). Run into, or jumped into, his ring throws her about 1 m back onto her bottom (mishap `flamingo`, 10g; her `flamingo-walk` / `flamingo-jump` in the gags sheet, played from where she is by his `ride()`, a jump at once in the air: `ride.now`, the ship scene's `mishap`); no hop over him. Her dash: the ring squeaks, he hugs it, glances back if she passes behind him; a tangerine rolls by; a load or "Excuse me!", his back. `?at=flamingo8` (`&cards=all` for her dash) |
| `src/world/choir.js`, `assets/source/her/listen/`, `assets/source/sound/choir/`, `assets/sound/` | **Deck 8 forward's choir door** (the user, 2026-12-09): the plain cabin door at 35.3 m (`CHOIRS` in `tools/population.py`; the game finds the corridor's own door there). Notes out of it while she is near (the party door's look); E and she leans in at its edge on her side, facing it (her `listen`: a PixMiniMax clip into the user's own pose, `poses2/4-noglass-by-hand.png`, **the user's Paint file, never written by a tool**), and a Chinese choir from the user's video loops (`CHOIR` in the config). **The game's first recorded sound:** `sfx.loop(url, gain, fadeIn)` (through the master, so M mutes it; `stop()` fades out in 0.08 s), `sfx.preload(url)`, `sfx.looping`; the video's audio cut by ffmpeg (`imageio-ffmpeg`'s binary) as its README says. Any key of play ends the listening in the frame it is pressed (`held(input)` from the world's update), the key acting as it would. `?at=choir8`; `region5.choir` |
| `src/world/waltz.js`, `planes.js`, `golfer.js`, `scooter.js`, `capekid.js` | **Deck 9's people in her way** (part 11; each file's head has the user's choices): the waltzing couple (passed in their dip; 45), the two cadets' paper planes (44), the putting golfer, the granny on her scooter, the kid in a towel cape. Sources `assets/source/people/<name>-raw/` |
| `src/world/honeymoon.js`, `tools/build_honeymoon.py`, `assets/source/people/honeymoon-raw/` | Deck 9's honeymooners and the picture she takes of them (2026-12-13) |
| `src/world/coffee.js`, `tools/build_coffee_burn.py` | The Great Outdoors' coffee station (E held fills the cup; overflowing, her burnt gag, 34) |
| `tools/build_marquee.py`, `build_hatch.py`, `build_feather_toy.py`, `build_reading.py`, `cut_reading.py`, `frame_nook_thumb.py`, `recolour_nook_photo.py`, `livery_photo.py`; `src/wire.js` | One thing each, its story in its head: the Stardust's entrance, the lifeboat's roof hatch, Bumbot's feather toy, her reading clips (two), the small framed pictures, the nook's photo, the livery's inputs; every boat's wire rope |
| `tools/build_hammock.py`, `assets/source/things/hammock/`, `src/world/hammock.js` | **The crew's hammock at the boat walkway's forward end** (row H, the user, 2026-12-06: CY striped canvas, CW its forward end tied inside behind the hull's outer wall, its aft end on a ceiling strap; the first lifeboat, the rescue boat and the column between them moved 3 m aft for it): E anywhere along it, she runs to its middle and gets in (her clip, DG her pose, `de/dg-by-hand.png` the user's), reads as at the armchairs (`Library.read()` takes a seat with clips of its own: `seat.clips`, `seat.hide`), Esc and she gets out onto her standing frame. No reading sway (the user). `HAMMOCKS`, `?at=hammock7`, `region7.hammock`. **The walkway's climb to deck 8 is only at its aft column now** (`CLIMB_COLUMN` in `tools/build_world.py`, the user's CS) |
| `src/world/dolly.js`, `assets/source/things/tries/duty-carton/` | **Deck 7's duty-free carton on its cart** (row 31, the user, 2026-12-06: try E widened from its own plain columns and rows, `widen.py`, 44 x 23, in its own colours): in Tradewinds' middle (180.5 m), a solid; every hop onto it rolls it `roll` m (2.5) the way of the hop (her speed as she lands, else her facing), slowing evenly (`DOLLY` in the config), she held standing where she lands (the scene `scripted`) until its speed is down to `free`; it carries her as the delivery robot does (its step to her picture and body after the physics) and looks at the pickups while she is held; its only limits the shop's glass doors (`stopShort`), where from its top E opens the door (`atDoor`, asked by `useBulkheadDoor` and `src/highlight.js`); drawn over the tangerines, behind her. `DOLLIES` in `tools/population.py`; `?at=carton7`; `region3.carton` |
| `src/world/perfume.js`, `assets/source/people/shopper-raw/` | **Tradewinds' perfume tester** (row 23, the user, 2026-12-06): the shopper (`amb_shopper`, 173.8 m) with her bottle in every clip (her pictures EQ, **her profile the user's Paint edit `shopper-raw/bottle/side-by-hand.png`, never written by a tool**, read by `bottle/match.py`; her clips cut by `spray/cut.py`, her old shirt's blues kept); about every 3.7 s she holds the bottle at arm's length and presses twice, the spray back at her face and a pink cloud over her (`PERFUME` in the config; drawn as the steam is, behind Bumbusik); caught in it, the Library dust's coughing fit (32, `Duster.ride`). The carton (row 31): rolling near her, her spray held and any cloud gone, she faces us tapping her foot (`tap`); stopped in front of her, it blocks her until moved off. Her frames from one clock, as the cork's barman's. `PERFUMES` in `tools/population.py`; `?at=carton7`; `region3.perfume` |
| `src/world/cocktails.js`, `tools/build_magnums.py`, `assets/source/people/magnums-raw/` | **Magnum's sitters and cocktail waiter** (row 32 made over, the user, 2026-12-06 and 07): three sitters facing us in the new club chairs (each one picture with their chair, `MAGNUMS_SITTERS`; the pieces `club-armchair`, `cocktail-table`), sipping; a waiter (`cocktailwaiter`, `haz_cocktails_7`, a Queue with its own `bump`) between the two tables, at each with his back to us taking a glass off his tray, passable and washed 14% (`COCKTAILS.washBy`); walking he bounces her (35, `GAGS.cocktails`, no word over her): head on his tray lands on her head and the glasses smash on the floor, from behind the tray ends on the floor too, and he scratches his head. A tangerine rolls past him. All in their own colours. **His picture with his hand empty is the user's Paint edit, `magnums-raw/waiter/side-empty-by-hand.png`, never written by a tool** (read by `waiter/cut.py`). `?at=cork7` (walk aft); `region3.cocktails` |
| `src/world/cards.js`, `tools/build_cards.py`, `assets/source/people/cowboy-raw/` | **The casino's angry poker player** (row 50 made over, the user, 2026-12-07): the cowboy at the card table (`amb_player_cowboy`, `CardSharp`, `CARDS` in the config, `CARDSHARPS`): as she comes he shakes, slams the table, his cards fly both ways, then he throws up to three, low to hop, high to stay under. Every card in the air hits her, **sticks where it hit** (`parts` in `assets/ship/cards.json`: her head, chest, skirt and legs in each frame, by her colours; run `tools/build_cards.py` after `tools/build_heads.py` whenever her sheet, the mishaps' or the gags' is rebuilt) and drops straight off once she is down: on her face the groping (36), else the jogger's throw (37a) or her fall from behind (37b). He is in his own colours. `?at=chips7`; `region3.cards` |
| `src/world/entourage.js`, `tools/build_entourage.py`, `assets/source/entourage/` | **Entourage's racing drone and vending machine** (deck 7, the user's play-test's 3, 2026-12-07): one mover (`Entourage`, `haz_entourage`, `ENTOURAGE` in the config) that also lays the room's pieces (the rings, the TV, the pilot in her beanbag). **The drone crosses a ring only by its opening**, its route random between (`choose`), never lower than her crawl; on her, 38: the jogger's spin with it on her head (in a jump from the hit on: `spinner`, `inAir`), her sit at the floor's level (`GAGS.drone.sitPx`, `dazedPx`). The cans trip her rolling or lying (1). Both over with the catch. `?at=entourage7`; `mishaps.entourage` |
| `src/world/claw.js`, `tools/build_claw.py`, `assets/source/arcade/claw/` | **The Arcade's claw machine** (deck 7's play-test, 7; 2026-12-09; its README has the jobs): a mini game on a close-up (the user's IG, IS: the machine's whole front, one canvas drawn each frame at 2 of the game's px to one of its own over the dimmed world; `CLAW` in the config). ← → steer the trolley, the claw a pendulum under it ("rock left and right a little bit, according to physics"), the joystick tilting; E or Space drops it (the button down) until its prongs meet the car (in front of the heap), a plush or the floor. Squarely over the car: caught, up, and **she steers it to the drop box herself** and opens the claw with E ("I don't want it to go to the drop box automatically"); the weak claw lets it go on the way now and then, never more than twice running; a little off, it slips on the way up; a plush (six, each whole, laid in two rows) always slips back. Into the box behind its front pane and down through its bottom band; the prize door swings open with the car's top in it; the screen closes, she leans to the machine's door (her `reach`) and the car's close-up shows (`keep:cat:car`, Bumbot's). No plate ("The controls are quite intuitive"). In the world its own picture (`CLAW_MACHINES`, 188.0 m; small.py's mended try), in its full colours, washed 24% at rest and pulsed where E plays it by the highlight itself, as every thing (`CLAW.wash`, the thing's `rest`; the user, 2026-12-09: "it comes under the evened rule too"). **`claw-shut-by-hand.png` is the user's.** `claw` |
| `src/world/vrgirl.js`, `tools/build_vrgirl.py`, `assets/source/people/vrgirl-raw/` | **The Arcade's girl boxing in a VR headset** (deck 7's play-test, 7; 2026-12-07): a `Queue` of one (`haz_vrgirl_7`, `VRGIRL` in the config) with her own round (`walk`, `swing`, `puff`, `win`); **her planted foot stays put**: she is moved on by what it goes back in each frame (`step`, `push`). Hits 41 (`GAGS.vrpunch`: the jogger's throw, then 21's last scene, `stairs-dazed`) and 41b. `?at=arcade7`; `mishaps.vrgirl` |
| `tools/build_arcade.py`, `assets/source/arcade/` | **The Arcade's pieces** (deck 7, made over 2026-12-07): already washed toward the room's own wall, into `assets/source/ship/arcade-*/`; run `tools/build_ship_art.py` after. `?at=arcade7` |
| `src/world/florist.js`, `tools/build_florist.py`, `assets/source/people/florist-raw/` | **Deck 7's forward lobby's florist** (the play-test's 3, 2026-12-07): a `Queue` of one (`haz_florist_7`, `florist`, `FLORIST` in the config) with her own round (`walk`, `set`, `fuss`, `take`) between two urns she draws herself; the bouquet in the urn is her `serveSprite`, so it is washed with her. 39 head on (the bouquet on Bumbusik's head), 39b at her back. `tools/build_florist.py` writes her people's frames too: **run `tools/build_people.py`, `tools/build_heads.py` after it**. `?at=lobby7`; `mishaps.florist` |
| `src/world/fitter.js`, `tools/build_fitter.py`, `assets/source/people/fitter-raw/` | **Deck 7's carpet fitter and the bulge under his carpet** (the play-test's 4, 2026-12-07; 86.6 to 95.6 m): a `Queue` of one (`haz_fitter_7`, `fitter`, `FITTER` in the config). He jumps on the bulge; **only his landing moves it**: a ripple under the carpet, a tremble, up at random (half the time where she is or will be), never under the CARPET WORKS sign (`clear`). Under her standing 40 (bumped up, on her bottom), running or run into 40b (flat), `thingGag`s set from one clock out of the jogger's and her own frames. His jump's frames and lift from one clock (`stomp`); a tangerine while he gathers cancels the jump. The bulge's pictures are drawn by rule at every height from the generated one's outline. Until the catch. `?at=carpet7`, `mishaps.fitter`. After the builder: `tools/build_people.py`, `tools/build_heads.py` |
| `tools/build_stagetech.py`, `assets/source/people/stagetech-raw/` | The Stardust balcony's stage tech on his ladder at the lamp (row 93; `LampSparker`, `LAMPS`): the ladder, the lamp and his `work` and `flinch` in one frame of 88 x 136 each, washed 10% (`stagetech-raw/ladder/compose.py` composes the still from the user's ladder; `clips/cut.py` cuts his clips). `?at=lamp7`; `mishaps.lamp` |
| `tools/build_binoculars.py`, `assets/source/binoculars/`, `src/world/binoculars.js` | The view through deck 6's binoculars (the winter swimmers; the first look earns the badge, `morsow`). `swimmers/swimmers-by-hand.png` is the user's Paint file |
| `tools/build_balloons.py` | The party's balloons on deck 8, every balloon of the party in one art (`Balloons`, `BALLOONS`). `?at=party8` |
| Part 11's fill: `src/world/viking.js`, `sleeper.js`, `doorjet.js`, `cork.js`, `tech.js`, `splash.js`; `tools/build_painting.py`, `build_pianist.py`, `build_sleeper.py`; `assets/source/people/*-raw/` | The walks' things (the waiter, the gallery's painting, the Viking, the rail couple, the sleepwalker, the door kid, the cork, the pianist, the technician, Splash Academy's kids, …): each in `docs/part-11-round-3-log.md` and its sources' README; `?at=` links in `docs/start-links.md`. **A figure whose clips are cropped is turned by a scale of -1, not `flipX`**; the Viking's and the technician's clips are never mirrored (each way they face has its own); deck 5's standing and walking people stand 1 px down, level with her (`dy` -1); rooms stand with their row 128 on the floor (`ROOM.height`) |
| `assets/source/things/tries/crate-galley/`, `src/world/crate.js` | **The galley's crate** (secret 19, the user, 2026-12-06): a generated pine crate, 20 x 18, a small tangerine painted on its side by pixels (`make.py` to `assets/ship/crate-galley.png`, loaded as `crate-galley`), 18 px from the galley's left wall. Broken by the dash (`splinters` on the breakable): `CrateBreak` (`CRATE` in the config) throws its own picture's pieces and splinters of its wood, which tumble by quarter turns, lie and fade by 1.5 s, and hops its two tangerines out toward where she came from; each is hers only 0.5 s after it lands (`held`, the ship scene's `checkPickups`). The approved animatic is `animatic.py` there. Deck 11's stack is two of it, broken the same way. Deck 7's auction crates (not breakable, until region 4) are generated, `assets/source/things/tries/auction-crates/` (`mend.py`; **`crates-by-hand.png` is the user's**, never written by a tool), `auction-crates`. No crate uses the old `crate-big` drawing **Come down on, a crate gives way** (the user, 2026-12-17): `stompOn`, `stomping`, `spent` in `src/world/world.js`, `give` in `crate.js`, `CRATE.stomp`; a stack is a breakable for each crate (`up`, `on`, `slot`; `rows` of one picture, `stays`, `cuts` for the wine's). `region6.crates` |
| `tools/build_cat_photo.py`, `src/world/catphoto.js`, `assets/source/things/tries/cat-photo/` | **The Photo Gallery's cat photo** (secret 21, the user, 2026-12-06): Bumbot sitting on a deck in the gallery's own frame (try 2, the approved mock redrawn), the upper photo of its last column, 158.8 m. A quirk (`still:1` or ↑, `up`): she looks at it, her back to us; he yawns and strolls out of the picture; the chime; her shrug. Empty until her next respawn (the world's `respawned`, from the ship scene's `respawn`) or a reload. His round is his own game art shrunk frame by frame by each pixel's commonest colour (the user's idea and choice; a yawn made at his game size, `shrink/raw-yawn-s11/`), baked as whole framed photos with their times into `assets/ship/cat-photo.png` + `.json`, washed at its place's level (`tools/wash_levels.py`). The gallery's browsers keep off its column (`apart` in `tools/population.py`'s `haz_gallery`) |
| `tools/build_promenade.py`, `assets/source/ship/promenade/`, `assets/source/ship/lifeboats/gen/` | **The promenade, the boat walkway and the ship's boats** (the user's overhaul, 2026-12-17; generated on flat roughs by rule, jobs in the two READMEs): strips the length of it (`back`, `walk`, `front`), pieces and `promenade.json` (places, the boxes the `promenade` playtest checks) into `assets/ship/promenade/`; the numbered lifeboats, the tender, the rescue boat. Places in `PROMENADE` (`tools/ship_layout.py`); where davits, rings, brackets stand is rules, an overlap stops the build. Then `tools/build_things.py` (the hatch) and `tools/build_ship_map.py` |
| `tools/draw_casino.py`, `tools/draw_lifeboat.py` | Casino tables and the Stardust balcony's parapet, and the flat drawings the boats were generated on, with their sizes and hooks |
| `tools/build_livery.py` | The ship's sun livery to `assets/source/livery/livery.png`; `build_ship_map.py` cuts it by deck. Placement (`SHIFT`, `DROP`, `DISC`) is the user's. **`assets/source/livery/livery-by-hand.png`** is the user's hand edit, used in its place while it is there: never write it, and say so when `build_livery.py` is run while it exists |
| `tools/render_ship.py` | The whole ship from outside, every deck closed (`%TEMP%/bumbusik-playtest/exterior`); O in the game |
| `tools/shell_paint.py` | The ship's side painted by rules into the map's tiles; **flat, no seams or plates' joints** (the user, 2026-12-17: "Looks like bricks"), only soft patches (`weather()`, the livery too) and marks |
| `docs/plan-the-rest.md` | **What is left, as one plan**, in the order to build it; §7f, part 11's fill, is the current work. **The building session works from it and marks what it builds** |
| `docs/fill-method.md`, `docs/part-11-round-3-log.md`, `docs/part-11-round-3/` | **How a batch of things is placed on a walk** (one preview and one play per walk, everything measurable measured first, **a correction mended where it was made and only offered elsewhere**, its table of corrections). **The log holds the round's state: read its head before the round's next step** |
| `docs/people-rules.md` | The rules for people in her way (see the rules below) |
| `docs/population.md` | **The population spec**: every person, hazard, item, room and scene in place; §2.9 the table of hits and where each is checked |
| `docs/progress-decisions.md` | **The build's log**: every change or addition to the plan, with its reason |
| `docs/build-plan.md`, `docs/plan-three-uses.md`, `docs/audit-2026-11-15.md`, `docs/plan-visual-fixes.md`, `docs/plan-fast-tests.md` | Older plans, all built: the step plan, the three uses of a tangerine (§1.6 the mishaps' table, §1.8 doors stop movers), the user's audit, the visual fixes, the stepped clock |
| `tools/draw_regions.py` | The progression plan (§6.1) drawn on the ship; needs `tools/render_ship.py`'s picture |
| `tools/epaulettes.py`, `assets/source/her/epaulettes/` | **Her navy epaulettes and the pink specks' cleanup** on every sheet of hers (the user, 2026-12-07): pixel edits by clip and frame, applied by each builder as it saves. A clip of hers made again or new needs its own (the README there): the build names those not found |
| `tools/palettize.py` | Resurrect 64 (`assets/palette/`); `blouse_grey`, `water_blue` |
| `tools/population.py` | **The plan's world as data** (rooms, checkpoints, tangerines on their `SEATS`, never bare furniture, pickups (`from`, `cover`), ledges `PLATFORMS`, beats, pushables, people and their `cycle`); `tools/build_world.py` turns it into `maps/world.json` (written by `build_ship_map.py`) |
| `src/world/world.js`, `verbs.js` | The world in the game: builds `maps/world.json`, answers E and ladders; her verbs (crawl, glide, push; the socks' climbs are `balcony.js`) |
| `src/world/people.js`, `carry.js`, `story.js` | The people (`under`, `cover`, loops and `door()`, `heard`, `lunged`, eating from the hand: `eat()`, `FISTS`, `BITE_AT`; **a new eater's clip is made as the approved ones are**, `assets/source/people/tries-eat/README.md`); carrying and the deliveries (plan-the-rest §5 3.2; a load is drawn at her depth, turned with her); the story's moments, one part per region |
| `src/world/tangerine.js`, `tools/hold_tangerine.py` | A loose tangerine (thrown, rolls, rests, offered each frame to takers: `world.offered(t)`); the tangerine in her fist in the toss and the air throw |
| `src/world/library.js`, `movers.js` | The Library's books and reading, the page panel, her nine photos; the things that move by themselves (`Roller`, `Fetcher`, `Skimmer`, `Breakfast` and `Rounds` (one door-to-door round, each with its kit: the breakfast stewardess's trolley and tray, deck 8's housekeeping steward's cart and towel stack, made again 2026-12-11), `OwlGull` with Bumbot's owl toy (his collar bell until 2026-12-02; `keep_owl`, the flag `owl_dropped`), `GarmentRail`, `Sparker`, `Hurry`, `Lookout`, …); `world.handPulls()`: a thing at a cabin door taken in by a generated hand that grips its end and pulls it in, out of sight past the gap's far edge (the deliveries, the breakfast round, the steward on his rounds, the papers; `HANDOVER`; the user's NH, 2026-12-11) |
| `tools/check_corridors.py`, `tools/corridors-built.json` | **What stands in her way**, from the data: **run after every placement; it must end "NEW: 0"**; a new kind of thing gets its line at the tool's top; `--write-built` is never run to hide a new fault |
| `tools/walk.py` | A walk looked at before the user sees it (`strip`, `sweep`, `record`; `docs/fill-method.md` step 1) |
| `src/world/lido.js`, `hazards.js`, `outside.js`, `topdeck.js`, `bow.js`, `spa.js`, `finale.js` | Each region's things and its part of the story, mixed into the Story (6 the pool deck, 7 the outside, 8 deck 12 and the funnel, 9 the bow, the spa's massage, 10 the finale and the way home); her with Bumbot in her arms is the ship scene's `holding` (`HOLDING`) |
| `tools/unchair.py`, `tools/untable.py` | Take a generated chair or table out of her seated clips |
| `tools/cast.py`, `fetch_people.py`, `build_people.py` | The people's characters, their frames, **the sheet in parts** `assets/sprites/people-<n>.png` (at most 96 rows each, `ROWS`; listed in `people.json`'s `sheets`; laid into one texture `people` by `peopleSheet` in `BootScene`, frame numbers the whole grid's; tools read it whole by `people_sheet()`) (`OFF_THE_FLOOR`, `own`, `BY_HAND`). Every folder in a person's `assets/source/people/<name>/` is built as a clip: tries go in `<name>-raw/`. `tools/fetch_her.py <animation>` for a clip of hers |
| `tools/check_people.py`, `tools/shoot_people.py`, `tools/check_overlaps.py`, `tools/check_layers.py` | The checks of "Looking closely" below |
| `tools/build_court.py` | The court's two players and their ball (`Balls` in `src/world/topdeck.js`) |
| `src/world/wedding.js`, `tools/build_wedding.py`, `tools/no_mic.py`, `assets/source/people/wedding-raw/` | **The wedding in the way** (deck 12; made over with the user, 2026-12-17; `WEDDING` in the config): nobody passes the planner (`plannerStands`, no bounce); E with the cake: she takes the tray, the couple cheer, the party's walk into the Chapel with the camera (the user's: "let's not remake the camera thing, I like that"), `weddingWalk`. Her clips with the tray are the party's own sheet (`wedding.png`); from behind by `back_arms.py`. `?at=wedding12`: the whole sequence; `region9` |
| `src/world/ceremony.js`, `tools/build_ceremony.py`, `assets/source/people/ceremony-raw/` | **The ceremony in the Chapel** (the user, 2026-12-17; `CEREMONY`): the kiss, the bride's throw, the bouquet batted on; **she is never held**; caught by a jump (`sec_bouquet`, the 25th secret; the flag `bouquet`: the vase in cabin 8206, `prop_bouquet_vase`); missed, the old man tosses it back and it is thrown again until caught, after the ending too. Two clocks: `T` from the kiss, `cerR()` the round's. `region9.ceremony`, `finale.vase` |
| `assets/source/things/wedding-cake/`, `tray-cake/`, `cake-fall/`, `tools/build_cake_fall.py` | **The cake, balanced** (the user, 2026-12-17): on its table from the start, hers at any time; `BALANCE`, `Carry.balance()` in `src/world/carry.js`: walking leans it back, a step the way it leans rights it; over, `topple()` plays the generated fall (`FALL`). No hint ("it is not need here") |
| `src/world/shuffle.js`, `tools/build_shuffle.py`, `assets/source/people/shuffle_b-raw/` | **Deck 12's shuffleboard** (54, the user, 2026-12-17; `SHUFFLE`): one disc to and fro on a steady round; it trips her running or standing (25a at her front, 1 at her back); a tangerine is knocked off past the far player, never pushed by them. `?at=shuffle12`; `region8.shuffle` |
| `src/world/birdwatcher.js`, `assets/source/people/birdwatcher-raw/` | **Deck 12's birdwatcher** (69, the user, 2026-12-17; `BIRD`, `haz_bird_12`): to and fro under the pool's real gull (`gull_pool`'s round), at each end at the rail, his back to us, passable, washed 20%; run into, 10f; her dash, he looks after her; a tangerine he holds up and the gull takes it (`FoodGulls.grab` with `asked`). `?at=sundeck` starts between the sunbather and him; `region8.bird` |
| `src/world/taichi.js`, `assets/source/people/taichi-raw/` | **Deck 12's tai chi class** (55, the user, 2026-12-17; `TAICHI`, `haz_taichi_12`): a teacher and two pupils, one clock: at the rail passable and washed 20%, a step into her lane (full colour from its first moment, in her way 0.55 s later), the pose (10f; a hop clears each, 2.5 m apart), back; whoever steps in where she stands lets her go first; her dash, only the man wobbles and the class waits for him; a tangerine bounces off whoever is in her way and flies by the rest. Reach on the floor to their stretched-out foot, in the air to their body (`reach`, `body`). `?at=taichi12`; `region8.taichi` |
| `src/world/fan.js`, `assets/source/people/champs_fan-raw/` | **Champs' fan with the foam finger** (56, the user, 2026-12-18; `FAN`, `haz_fan_12`): one clock for her, the ball and the goal on the bar's screen (drawn over the room's one picture) and the man in green's cheer: watching she is passable and washed 20%, a crouch in full colour is the tell, at the goal she leaps, spinning round to us (the leap's frames stand on the floor in the sheet, `rise` lifts them), in the way from her landing for 1.5 s (10f; a hop clears her), then she turns back; never down on top of her; dashed through she points the foam finger after her; a tangerine is batted back by its height where the swing meets it, over 50 px it flies over her, and at her back it flies by. **The bar's others are set there too** (`beside`, `FAN.bar`; the user, 2026-12-18; `assets/source/people/champs_bar-raw/`): the two guests on the match's clock, the bartender rubbing his mug on his own, the counter drawn again over him. `?at=fan12`; `region8.fan` |
| `src/loadbar.js`, `tools/build_bars.py`, `assets/source/hud/bars/` | **The bar of what melts, cools or sways in her hands** (the ice cream, the coffee, the tea, the cake), under her: the generated holders, mirrored, their channels cleared so that what fills them is drawn behind; `BARS` in the config (its place, the colours). `?carry=cone`, `coffee`, `tea`, `cake`; `deliveries.bars` |
| `src/world/meter.js`, `tools/build_cone_fall.py`, `assets/source/things/cone-fall/` | **The bars she fills by holding E**, the ice cream's and the coffee's (`METER` in the config: grey, green, red, 28/6/6 px; let go in the red or full to the top, the cone falls or she is burnt), and **the cone's fall** (`toppled` in `src/world/lido.js`; the gull then pulls the cone out of its splat: `grab`'s `took`). What she fills is the ice cream she carries (`coneTexture` in `carry.js`). `?at=icecream&regions=8`; `region6.meters` |
| `src/world/guestservices.js`, `tools/build_guest_services.py`, `assets/source/guest-services/` | **Guest Services** (deck 5's atrium; the user, 2026-12-14): the letter left for her at the desk (`gs_letter` in `QUIRKS`, `GUEST_SERVICES` in the config): the receptionist's clip (PixMiniMax on a green copy of the counter, its end pinned) laid over the counter, her own sprite at alpha 0 meanwhile (the people set `visible` themselves); Bumbusik's reach is her bell's clip; the page `letter-<lang>.png`, its words from `letter-en.txt` and `letter-ua.txt`, **the user's own, never changed by us** (twelve lines, the paper made 11 px taller for them, `TALLER`). (`src/world/guest.js` and `assets/ship/guest/` are another's: deck 10's guest of 10230.) **The counter has no card holder since** (it read as the letter; the clip was cut against `counter-with-card.png`, kept). **The paging microphone** (`sec_mic`, the twenty-fifth secret; `GUEST_SERVICES.mic`): her tap a clip on a green set (`tap.png`), it squeals (`sfx.micSqueal`: one dead level note; a slide and a wobble "more like a ghost"), the camera out to the atrium's floor at half its zoom, glass door to glass door (960 px, the screen exactly), everyone on it through their `wince` clip (`held` keeps a `QUEUES` line still), the people of other decks put out of sight meanwhile, all looking at her, her shrug. `?at=guest5`; `region2.letter`, `region2.mic` |
| `src/world/lampbar.js`, `tools/build_lamp_bar.py`, `assets/source/lamp-bar/` | **The lighting booth's bar of lamps** (deck 7; the user, 2026-12-14): across the catwalk, on the way to the scratched words (`sec_engraving`), a wall for her until E at the booth's console (`booth_console`, its own press clip) raises it, once and for good (the flag `lampbar`), its three lamps on one by one; `LAMPBAR` in the config.  `?at=catwalk`; `region3.lampbar` |
| `src/world/medical.js`, `tools/draw_eye_chart.py`, `assets/source/ship/redeco/medical/` | **The Medical Center** (deck 3, plan-the-rest §7j): the desk's bell, the eye chart (its letters: `ROWS`; the same look at the Art Gallery's cat portrait, `sec_cat_look`, a secret since 2026-12-09, its chime as she shrugs: `region3.portrait`), the scale with its needle by rule (`MEDICAL` in the config); **each of the three a secret** since 2026-12-13 (`sec_bell`, `sec_eye_chart`, `sec_scale`: the chime when done to the end). `quirk_*`'s `frame` gives a quirk a picture of its own, which pulses. Its strip of tablets (`item_strip`) is a pocket thing from the start, the second answer to the stage manager's wish (`pills()` in `story.js`), on the HUD while she has it (`POCKET` in `src/hud.js`). `?at=medical`, `?at=manager6&did=bb3&items=strip`; `deck3`, `region3.strip` |
| `tools/build_closeups.py`, `assets/source/closeups/` | **The close-ups** of each thing to find and each card (ids in its README), shown by `world.closeup()`; the world's sprite is its close-up shrunk (`FROM_CLOSEUP`) unless its README says otherwise; playtests skip them (`Browser(closeups=False)`) but `keeps`, the one scenario with them shown; some keep their own colours (`OWN_COLOURS`). By-hand files: `pad-`, `sardines-`, `flag-`, `tshirt-logo-by-hand.png` (`tools/draw_tshirt_logo.py`; `--write-built` writes `tshirt-logo.png`) |
| `tools/build_things.py`, `draw_pages.py` | The things atlas (`assets/sprites/things.png`; tries in `assets/source/things/tries/README.md`; `BY_HAND`, `MAGENTA`, `CUT_ROWS`, `BY_MAJORITY`); the books' pages (`assets/source/pages/`) |
| `tools/build_desk.py`, `tools/arrange.html` | Cabin 8206 seen close, the desk and the bed: **the user's own arrangement** (`tools/arrange.html?scene=desk`/`bed`, saved to `assets/ship/<scene>/arrangement.json`, drawn by `world.drawArranged`); only the bare pictures are the build's. `?keeps=desk`, `bed` |
| `tools/build_covers.py`, `tools/pixelzone.py`, `assets/source/covers/` | The books' covers (ids in its README), the row's small covers (the books lying in the world are drawn by rule in `src/world/world.js` from their big cover's three colours, `BOOK_STOPS` in `src/world/library.js`: the user's A, 2026-12-09), the nook's, La Cucina's and the Sushi Bar's photos (`pic_sushi`, the Chapel's until 2026-12-06: `assets/source/photos/sushi/`, resting washed 12% on its wall, `PICTURE_REST` in `src/highlight.js`). **Pixelzone is always drawn through `tools/pixelzone.py`** (its Й/й mended in the font file, the user's choice) |
| `tools/playtest.py` | Headless Chrome playtests with real keys, on the stepped clock (`docs/plan-fast-tests.md`): `python tools/playtest.py [scenario]`, `-j 6`, `--failed`, `--times`, `--real`, `--seed N`; `boot` and `sound` always real time; a case `scenario_a__b` is `a.b`. **A new thing on a load's way adds its line to `loads`**; `mishaps` checks every hit (`docs/population.md` §2.9) |

## Rules that are easy to break

- **Words and pictures over a head are popups** (`src/popup.js`): `world.say` (her words; `{ kind: 'plate' }` for a hint, `{ from: 'bumbot' }` for his), `s.alert`, a person's `bubble` (a wish, a thought cloud); never an `add.text` box. **After rebuilding a sheet of hers, a gag sheet or the people's, run `python tools/build_heads.py`**; a new clip of hers that is not upright, or a gag, needs its heads estimated first (`--missing DIR`, `tools/estimate_skeleton.py`, `--from DIR`, 0.1 generations a frame), or its popups stand over where she is with their tails short of her.
- **A sign on the ship is `sign()` with one of its looks** (`src/signs.js`), never an `add.text` box: kept to its place and about the size of what is round it (the user turned down plates sized to a font: "oversized and do not fit their places"). A new look goes into `SIGN_LOOKS`, a letter it lacks into `GLYPHS`; a new look or a sign in a new kind of place is mocked up beside the old one in the same shot first.
- **Her picture is drawn `PLAYER.sink` (1) px lower than her body's foot**: anything new drawn in front of her that
  stands on her floor line must reach that much lower too (`withFoot` for an image, a px taller for graphics), or
  her lowest row shows under it; on the promenade's deck the row is left off.
- Scale: one deck = 144px; she is 59px tall in an 84px cell, feet on the cell's bottom row. Every
  human-sized thing (doors, furniture, railings) is sized to her, never to the ship.
- **A thing a mover places is made where it starts** (2026-12-15): no mover's update runs through the intro, and one made at (0, 0) hung there, a speck in the sky ahead of the bow
  (the drone, the towel swan, deck 9's pillows). Set its place in the constructor, not only in `update`.
- **Her body never grows at once** (2026-12-15): twice as wide on hands and knees the moment ↓ was pressed, right against a cart, she was deeper in it than the physics
  puts back, and crawled through every cart, crate and trolley. It widens over an eighth of a second as she sets off (`crawlBody` in `src/world/verbs.js`); a new pose with a
  bigger body does the same. `region4.crawlstop`.
- No death: failures are "scares" (run off, long fall out of frame, life ring overboard). Never use
  the word death, in code or on screen.
- Nothing floats: every object rests on or hangs from something plausible.
- **The people in her way follow `docs/people-rules.md`**: who eats a thrown tangerine, who turns their back,
  pockets, hops or looks; how an eating clip is made (a holding pose, a clip pinned from it back to it, the hand
  traced, the fruit over it, three bites, the eaters' wash); who bounces her and when (only coming at them, never
  walked into standing, the guards), which gag (10f; the spin only for a runner or the lamp), and how a hop clears
  them. Read it before making or placing anyone in her way or any eating clip.
- **Doors and walls across a deck stop whatever moves, not only her** (docs/plan-three-uses.md §1.8): a moving
  thing stops short of a door's face (`stopShort`, `spanOn` in the ship scene), never on it; a person walking a loop
  opens a door with no lock and goes through (`door()` in `src/world/people.js`), a locked one turns them back. A
  new mover uses these, never its own range across a door.
- **Files the user edits by hand are never written by a tool** (magenta #FF00FF is empty unless noted):
  - `assets/source/sky/clouds-by-hand.png` (six clouds of the intro and the binoculars on one sheet, each in its box, `clouds-by-hand.json`:
    `by_hand` in `tools/build_sky.py`, used by `tools/build_binoculars.py` too; run both after an edit)
  - `assets/source/livery/livery-by-hand.png` (the ship's livery since 2026-12-15, in place of `livery.png`; white empty, its
    canvas `livery.png`'s own: `livery_by_hand` in `tools/build_ship_map.py`, run it after an edit)
  - `assets/source/closeups/tshirt-logo-by-hand.png` (used in place of its built twin)
  - `assets/source/hud/socks-by-hand.png`, `assets/source/hud/parasol-by-hand.png` (both have pure white in them;
    read by `tools/build_hud.py`)
  - `assets/source/people/reader11-raw/cover-by-hand.png` (six frames of deck 11's reader shutting her tablet's cover; read by `byhand.py` beside it)
  - `assets/source/things/guitar-pick-by-hand.png` (his guitar pick's world picture, magenta empty; its close-up is not made from it)
  - `assets/source/things/handheld-by-hand.png` (his handheld's world picture; **white** is empty: `BY_HAND` in
    `tools/build_things.py`)
  - `assets/source/people/husband-raw/dance/couple-by-hand.png` (the couple's dance at Bliss, all its frames in one
    strip; `tools/build_couple.py` builds from it; the user cleans it by hand)
  - `assets/source/closeups/pad-by-hand.png` (her massage pad's close-up, `BY_HAND` in `tools/build_closeups.py`;
    its world picture and desk piece are made from it)
  - `assets/source/closeups/sardines-by-hand.png` (Bumbot's flamingo's close-up, the same `BY_HAND`)
  - `assets/source/things/snack-tube-by-hand.png` (Bumbot's cat sticks' world picture: `BY_HAND`, `MAGENTA` in
    `tools/build_things.py`)
  - `assets/source/closeups/flag-by-hand.png` (her flag's close-up, `BY_HAND` in `tools/build_closeups.py`) and
    `assets/source/things/flag-ua-by-hand.png` (its world picture, `BY_HAND`/`MAGENTA` in `tools/build_things.py`)
  - `assets/source/things/bookmark-book-by-hand.png` (her Casio clock's world picture, the same)
  - `assets/source/things/desk-bell-by-hand.png` (the Medical Center's bell) and
    `assets/source/things/coffee-cup-by-hand.png` (the coffee station's cup), the same
  - `assets/source/photos/bumbusik/p5-by-hand.png` (her photo 5, fully opaque, copied as it is to
    `assets/ship/photos/bumbusik-5.png`)
  - `assets/source/things/drink-cup-by-hand.png` (deck 6's rolling cup, its 32 frames in a row; read by
    `tools/build_cup.py`, skipped by `tools/build_things.py`)
  - `assets/source/binoculars/swimmers/swimmers-by-hand.png` (the binoculars' swimmers; `tools/build_binoculars.py`)
  - `assets/source/people/stagetech-raw/ladder/ladder-by-hand.png` (the balcony stage tech's ladder, magenta empty; read
    by `stagetech-raw/ladder/compose.py` in place of the mended generated one)
  - `assets/source/things/tries/auction-crates/crates-by-hand.png` (deck 7's auction crates, the glasses touched up;
    magenta empty; read by its `mend.py`)
  - `assets/source/people/magnums-raw/waiter/side-empty-by-hand.png` (Magnum's waiter with his hand empty, magenta empty;
    read by `cut.py` beside it)
  - `assets/source/things/hammock/de/dg-by-hand.png` (her pose in the walkway's hammock, fully opaque, 160 x 96; read by
    `assets/source/things/hammock/clips/start.py`)
  - `assets/source/arcade/claw/claw-shut-by-hand.png` (the claw machine's claw shut, 16 x 16, magenta empty; read by
    `tools/build_claw.py`)
  - `assets/source/her/push2/frame-4-by-hand.png`, `frame-5-by-hand.png` (two frames of her push, facing left, magenta empty; what
    they change is carried into the source frames by `mend_by_hand.py` there)
  - `assets/source/things/bouquet-vase-by-hand.png` (the wedding bouquet's vase in cabin 8206: `BY_HAND`, `MAGENTA`, washed 12% by the build: `WASH` in `tools/build_things.py`)
  - `assets/source/things/book/book-by-hand.png`, `book-left-by-hand.png`, `assets/source/people/waltz-raw/dip/dip-by-hand.png` (the waltz's held dip; read by
    `knee.py`), `assets/source/people/husband-raw/scope-bowl/at-machine-by-hand.png` (her husband at the ice cream machine; read by `byhand.py`): each folder's README

  When the user is given a file to edit, a build must not write that file on its next run.
- Sprites face east; west is `flipX`. Background props are muted so they never read as interactive.
  **How much is the place's** (chosen deck by deck): a background prop is placed with its `-bg` name and
  `tools/wash_levels.py` gives it its place's twin, `-bg` (35%), `-w20` (20%) or `-lt` (12%), in the map builder's
  `put()` and the world builder's last pass. Most decks are at 20%, the Library and the Sports Bar at 12%, Magnum's
  at 8% (`-w8`), Bliss in its props' own colours (its doors still rest at 20%); **the guest cabin corridors stay at
  35%** on every deck (their props are laid by the ship scene itself), as do decks 8 and 9 inside, doors she cannot
  use and railings; the casino's slot machines at 12% wherever they stand (`PIECES`). A new venue or a change of
  level goes into that table, never a new suffix by hand.
- **What she can use is shown by its pulse, not by its colours** (`src/highlight.js`): where E would act, the thing
  pulses, as deep as its own colours need (never a depth set by hand or by its place: `even`); what she picks up shows
  a glint instead. **Every door she can use is washed at rest like what stands round it** (the background doors beside it,
  else the props, inside a room the room), so it reads as a background door until she is at it: "they will work
  like secrets". The pictures still draw every door she can use in its full colours (`Room.full` in
  `tools/draw_rooms.py`, `keep` in `draw_cabin.py`, `draw_linen.py`, `draw_chapel.py`; inside every room she enters
  the rest above the floor is washed 30% toward the wall, as in cabin 8206): the game washes them. **The plates
  beside them are washed 20%** (`WASHED_PLATES` in the ship scene): a new room door's plate goes into that list. A
  new door is found by `restDoors` by its picture's name (`door` in it); a new thing she uses whose picture is a map
  piece goes into `PIECES` there, one drawn into a room's picture into `IN_ROOM` (GAME_DESIGN.md §2.1).

## Looking closely: the check on everything placed

Wide screenshots and tests of behaviour miss what the user sees at once (mixed proportions, a thing not in her hand,
a figure facing away from what it uses). **So every person and thing a step places is looked at enlarged, next to
her, before the step is called done,** and these are asked of each:

1. **Proportions:** is it drawn to her standard (a person: `python tools/check_people.py`, the
   head ruler; a thing: its real size next to her 59 px)? The same in every frame of its clips?
2. **Does it read?** Shown alone at the game's size, would the user name it without being told?
   A thing drawn in code that is only a few rectangles usually would not: draw it properly or
   make it a PixelLab map object.
3. **Which way does it face?** A person using something faces the end they use (a treadmill's
   console, a bar's counter, a screen, a table's middle). Look at the piece's art to see which
   end that is: the data's `face` is a guess until it is seen.
4. **What does it overlap, and in what order?** Someone inside or at a piece of furniture has
   the part nearer to us drawn in front of them (`cover` in `tools/population.py`: a handrail, a
   counter). A body through a post, a head through a sign, feet in a table are wrong.
5. **Is it held?** For anything in a hand, hers or theirs: find the fist's pixels in every frame
   of the clip, put the thing's grip there, and draw the hand over it (the thing behind the
   figure), not the thing over the hand. Compose the sprite and the thing at the game's offsets
   and look at it at 8x before trusting it.
6. **What holds it up?** Nothing floats, and nothing stands that could not: a furled parasol
   leans on something, a cup is on a surface, a seated person has a seat under them.
7. **Before and after:** look at the spot in each state the story gives it (the old lady there
   and gone), since what a thing leaned on may leave.
8. **What are they doing?** Would the user, shown this person alone, say what they are doing
   and why here? A pose needs its reason in the picture: the seat, the tool, the person they talk to.
9. **Doors, plates and signs clear of everything:** a door with furniture on it, a plate across
   a speaker stack, a checkpoint's door in a window wall are wrong whichever is drawn on top.
   This one is checked by rule, not by eye: `python tools/check_overlaps.py` must list nothing.
10. **Nothing shows through the ship's closed side:** `python tools/check_layers.py [--shots] [decks]` (she stood on
   every deck every 6 m, inside, outside and in every room; what is drawn over the side and lies on a deck she is not on)
   must list nothing at a step's end. What is drawn over her layer inside a deck fades with its deck's cut-away
   (`behindShell`; a world thing's items get it by themselves, a mover's do not).
   **Nothing already approved is changed because a check listed it** (the user, 2026-11-30: "I want an explicit
   strict rule that forbids automatic fixes based on the check. I have to see it and approve it first"): a fault in
   what is built and approved is shown to the user with its picture and what the fix would change, and mended only on
   their word for that fix; its `ALLOWED` and its rules likewise. A fault in the new thing of the step under way is
   mended as part of building it (it is approved before it is committed in any case).

Tools: `Browser.close_up()` in `tools/playtest.py` (a spot enlarged, a deck cut open while she is
elsewhere); `python tools/shoot_people.py [ids]` (every person in place, tiled);
`python tools/check_people.py` (proportions, heads, clips); `python tools/check_overlaps.py
[--shots]` (every door, plate, sign and wall picture against what stands by it, from the real
bounds in the running game; what is meant is listed in its `ALLOWED`, each with its reason).
**When a picture is looked at for one thing, look at all of it.** Composing sprites offline with PIL at the game's
offsets is exact and needs no browser. When one instance of a fault is found, look for the rest of its kind at once,
**and measure it, every one**: `python tools/check_people.py --heads` with every new or redrawn figure's name before
its clips are made, and its head against the ruler, not a glance at the sheet.

## Art: PixelLab (MCP)

- **Generations cost money:** `get_balance` says what is left. State the cost and ask before spending generations,
  **except for pictures** (the user, 2026-11-16: "Don't hesitate to generate new/updated props in order to implement
  things properly visually. Use the generations."): made without asking, the report says what was made and what it
  cost, shown enlarged as always. Up to ten jobs run at once.
- **Art is generated, not drawn in code, and not put together from other scenes' props** (the user, 2026-11-16). Code
  drawing stays for what is flat by nature (a band of colour, a wash, a rope's line, a jet of water), thin or turning
  parts in the picture's tones, and the rooms already drawn that way. Cutting rows out of a generated picture to size
  it, and putting its colours on the palette by hand, are fine.
- **A person with a thing is generated together** (the user, 2026-11-16): her dazed with butterflies is one clip of
  her with them, a lady in her armchair one picture. Props placed by code stay for things truly separate in play.
- **Every generated picture or clip is checked frame by frame before it is shown as a candidate** (the user,
  2026-11-18), enlarged and measured by pixels, and fixed first: (1) overlaps that make no sense; (2) anything that
  breaks a seamless hand-over, seen (shape, colour or place changing between the world's picture and the clip, or frame
  to frame) or in time (a hold, a delay, a jump in speed); (3) anatomy in every frame; (4) alignment (feet and things
  on the floor line, things on what holds them, nothing drifting). Say in the report what was checked and fixed.
- For her animations use `skeleton-v3` mode: it moves her stored sprite instead of redrawing it. Template mode drifts.
- Save raw output to `assets/source/`, convert with the palette tools, never commit reference photos.
- Her PixelLab character (all her animations come from it): **"Bumbusik (final)"**,
  id `ebd5dadc-1318-4717-b0c0-6f429a7a58f0`, 4 directions, 64px. Earlier tries are kept on PixelLab; don't animate those.
- **Bumbot is one picture, not a PixelLab character:** `assets/source/bumbot/remake/still.png`, 36 x 26 px on a 64 px
  canvas, **in his own colours, never palettized**. Every clip of his is `animate_image_pixminimax` from it, or from a
  pose an earlier clip ended in (its README has the jobs; `cut.py` cleans the frames into `clips/`; `BUMBOT` in
  `tools/build_sprites.py` builds the sheet). His old character `81f4c718-6c1b-43aa-b3e0-da0cfdd7c855` is not built.

## Rules learned

The scene-level kinds of correction are in `docs/sequence-remake-plan.md`, the checks on a placed thing in
`docs/fill-method.md`'s table, the people in her way in `docs/people-rules.md`, each thing's story in its own log
(`docs/*-remake-log.md`, `docs/part-11-round-3-log.md`, `docs/progress-decisions.md`).

### PixelLab generation

- **Describe the body only, never a cause, a thing or a comparison:** "bends down to pick up a cat" drew a cat, "water
  pours down on her" a blue column, "like a hurdler" a hurdle, "hanging over a rail" the rail.
- **Files:** frame URLs from `get_character`; backblaze needs a `User-Agent` and the `?t=` token; upload by
  `get_upload_url` + curl, `upload:<id>`, never base64. A download is refused (HTTP 423) while an animation is being
  made. Skeleton estimates two at a time (`xargs -P 2 -n 1`); a stopped run's children go on (`Win32_Process`).
- **People:** `create_character(mode="pro", style_character_id=...)`, size 64, view "side" (10): the officer
  `3ed991ae-cf74-4ce1-a636-8549344290a6` for men, the maid `4677d8f1-5586-41e1-b13e-53d9bdd49ffc` for women (v3 from
  text comes chibi one time in five). Seated: `"scale": 0.8` in `tools/cast.py`; `"canvas": True` when a thing beside
  the figure comes and goes. Map objects draw no people. A new face for a crowd, or a sitter without the chair:
  `edit_image_pro_flash`, "a different person in exactly the same pose ... remove the chair" (5).
- **Her new clips are her character's,** joined to her sheet by position: templates (`running-8-frames`, `jumping-1`)
  in skeleton-v3; poses by `animate_character` skeleton-v3 (a first call without poses returns her numbers, free) or
  `tools/estimate_skeleton.py` + `animate_with_skeleton_v3` (poses padded 16 px into 96 px frames, `z_index` whole, a
  mirrored estimate replaced). Custom poses are humanoid only; library moves ("sneak") redraw her. A walk the
  generator strides wide is laid out as skeletons by rule. Her front (her badge) is drawn facing us, elbows down.
- **A new state of her** (`create_character_state`, 10) may lose small features: compare at the px. The base
  character's animations do not extend to a state. On a bigger canvas it may come out bigger than her: a clip v3 from
  her own sprite padded into the frame keeps her size, an end frame steers its last pose.
- **A template clip redraws a figure and may shrink it half a head:** skeleton-v3 with the same `template_animation_id`
  (3) keeps it, `arm_swing` 0 keeps a hand on what it holds. A new pro character's first clips: `animate_character`
  `move` (salsa, hop_back, idle, run), 3 each. v3 text clips may turn the figure or add sparks or lather: ask "seen from
  the side the whole time" and look at every frame.
- **PixMiniMax (`animate_image_pixminimax`, 1 to 2)** holds a figure's look and holds hands on one px where v3 swings
  them. A loop is pinned with its start as its last frame; a run is asked twice. **A scatter or a key beat is pinned to
  an end picture** of its own pieces lying roomily apart (cramped, they move as one block); smeared in-between frames
  are left out. It climbs what the set gives it to climb. A new pose of hers in a place is animated into from the start
  picture: a whole-picture edit drops the scene.
- **A clip to be cut out is made on a green copy of the game's own picture** (its shapes kept, so the motion follows
  them) and cut by colour; a figure sinking into water on a flat set of the water's colour. A generator matches what
  it is drawn on (a grey face on a grey wall). When the clip misses, the set's piece is moved, never the clip's feet.
- **A redraw in place:** `edit_image_pro_flash`, "keep every shape ... change only the finish", restyles a room, or
  steel drawn flat by rule with the real thing's features (PixFlux img2img gave the drawing back). Paste back px for px
  what a clip or play rests on: doors by their own pixels (a box carries the old wall), generated pieces, the floor
  rows. Restyle one approved try into the other looks; a style reference moved furniture. Parts are brought to one
  mean tone, or faded into each other over a wall (`blend`).
- **A pasted piece shows the redraw's copy round it:** paste a few px wider, or keep the redraw's own where nothing
  rests on it. A piece the user cares about is taken out before the redraw and put back (a code-drawn one by its own
  shape). A thing redrawn round a pulsing thing then pulses with it: cut the pulse by shapes (`keep`).
- **A new piece or a variant is inpainted into the game's own picture of its place** and cut by what changed
  (`inpaint_image_pro_flash` keeps every other px): it takes the scene's light. The canvas reads back black:
  `game.renderer.snapshot()`, halved. Mask only the piece's area; move a prop rather than keep the generator's copy.
- **Wider than one generation (512 px) or one redraw (256 px):** tiles at a third of the scale with a second pass (the
  livery); halves cut where the picture is plain and its lines meet, or matched row by row and the join inpainted; a
  symmetric place as half, mirrored; a strip in overlapping pieces, the outer ones redrawn with the middle as reference,
  joined on least-difference seams feathered.
- **Side views:** `create_map_object` `view: "side"` with "completely flat front elevation, no depth"; else
  `edit_image_pro_flash` "redraw this same ... in strict side profile" (5). "Facing left" in a description is not
  reliable. One long piece: "one ... filling the whole picture from the left edge to the right edge". A person on
  furniture on a canvas its size (seated adult 40 x 52). Furniture asked by its shape ("tall slim ... thin legs"), not
  its name. Sheets draw every piece her height: `height` in `tools/build_ship_art.py` (`join`, `from_x`).
- **Small art (the user's ruling): generated at its size,** a picture of the same kind as style (Bumbot 48 x 32 on his
  HUD face; a HUD icon on a HUD icon, at the size of the icons beside it, asked for by its contrast). **A map object (32
  px at the least) is shrunk by each pixel's commonest colour** (`BY_MAJORITY`, `shrink` in `tools/build_horn.py`),
  never averaged. **A picture near its size has whole rows or columns cut where it is plain** (`CUT_ROWS`, the features'
  rows protected), never resampled. A prop near life size reads best at its generated size; the world's picture is not
  always the close-up shrunk; a thing of a few px is built feature by feature from a clean front view.
- `edit_animation` restyles a clip and keeps its motion to the px (4 frames a call at 128 px, 10 each, one seed and
  wording): its redrawn first frame becomes the thing's standing picture.
- **From a photo** (`image_to_pixelart`, 1): cut the subject out first (GrabCut) onto a flat pale ground, which keeps
  the user's room out; recolour a black cat by rule. A finer drawing of a sprite: it enlarged smoothly 64 to 512, output
  256. A real product or edition from the user's photo, words painted out and set back by us; a ship's fitting looked
  up first (cruisedeckplans.com). A face of 24 px: a pro character from the photo, its face cut from it.
- **Small text is a scribble in generated art:** paint it out, stamp pixel letters (slanted by whole letters); a user's
  touch from a `-by-hand` file. Pixelzone through `tools/pixelzone.py` (hinting bends it); a font's strip cut to every
  row its letters reach (Ї, lamed, ogonek); glyphs it lacks (×, ∞) in its own stroke; canvas bands by `source-atop`.
- **The palette:** neutral greys go green (put them on its purple greys by hand, `SOOT`), white paper pale green (by
  lightness), browns mauve (`OWN`, `BRIGHTEN`); muddy reds swapped (`RECOLOUR`). A figure of close dark tones keeps its
  own colours (`own` in `tools/build_sprites.py`), and such a thing stays so everywhere (`OWN_COLOURS`, the cast's
  `own`). Look at the built sheet, not the sources. Washed twins darker by a factor (`SHADE`), not through the palette.
- **Recolours:** in the source frames at full size by hue and saturation; a part found by its outline (a flood fill),
  not its colour; a colour picked by count picks the outlines. A rule that recolours her is looked at on her whole
  figure, every clip, before its output is a source.
- **Kept from the generator:** things of one colour with what she collects out of a heap (no oranges); a moving thing
  as a flat magenta panel on green, the game drawing the real one; a figure turned round by an edit may keep its front on
  its back: compose from its own view. A gesture at 60 px is steered by an end picture; look for the arm it took away.

### Clips and hand-overs

- **A clip starts from the frame the game shows at that moment, from the built sheet** (`assets/sprites/her.png`, cell
  84, feet on the bottom row), never the sources, from the clip she is in, one clip per phase of her stride. **The
  people too**, from the built picture of the clip they are in. A face that must not change is not generated: their
  own frame, only what moves laid over it, the jaw by rule.
- **Caught while she runs,** the clip starts from her run frame and carries her forward at her run's px a frame; never
  slow a hand-over frame, start nearer. A thing that falls on her falls when she is where its clip has her, not on a
  timer; a sway eases to the clip's first pose.
- **A world thing in a clip is the world's own:** in the start frame, taken out of every frame, the world's drawn and
  moved by the game; a thing that only sits on her is pasted back. Someone working at a moving world thing is one
  picture of the two, the world's cut from that clip's frame; a clip for every way they move together.
- **A thing handed from a clip to the game** is the clip's until the hand opens, then the game's from where it was in
  the frame before, never still in the air; taken up, the game's until the hands are on it. Its depth follows what it
  passes; a washed figure's thing fades between its pictures (0.2 s). A thing given is tossed (`world.tossOver`). A
  together clip hands over by its own pictures, its last frame held until something moves.
- A gag that ends in her pose ends on her own frame, px by px; dazed loops leave out their clip's first frame. A clip
  played backwards moves things the way they do not face: the way back is a clip of its own.
- **A walk is paced by its planted foot before it is shown** (missed twice): the lowest row's slide a frame times
  frames a second is its speed; a walk's round sets how far it carries. A person's idle is named `idle` or `idle<n>`
  (`PEOPLE_IDLE`); compare a clip's frames a second with a neighbour's. Her clip from her stand plays at the run's
  leftover `anims.timeScale` (her idles rely on it); anything else sets 1 and gives it back (`shrug`, `shrugDone`).
- **Set on the floor frame by frame** (`"feet"` in `tools/build_sprites.py`, `OFF_THE_FLOOR` in `tools/build_people.py`).
  A clip with a rise of its own is set on its lowest px, never added to a tween's arc; one reaching under the floor
  keeps those rows (`BUMBOT.under`). A flipped frame anchored at column c takes origin `(cell - 1 - c) / cell`.
- **A flapping sprite is hung by what stays still;** a thing it carries follows each frame's point (`GULL_BEAKS`) on
  `postupdate`. Data about a sheet's frames is kept by clip and frame-in-clip (`<sheet>-meta`); a clip remade with
  another count of frames leaves stale data (heads, sounds, tests).
- **A line whose ends move** (a lead, a rope) is drawn by rule from ends measured in every frame, inside a generated clip
  too. A generator moves world lines it was given: take its copy out, fill her across, the game draws its own.
- **States of a thing:** one picture plus the part that changes; two states share one frame (`level_frame`,
  `reframe`, the atlas `foot`, `setDoorArt()`), handle and hinges on the same side. A muted twin turns back to full by
  `c = (m - 0.35 w) / 0.65`. A world picture that is also a clip's frame keeps a picture of its own (`door-cabin-dnd`).
  A thing on a swinging door goes with the point it hangs from; a picture warped column by column breaks round parts.
- **A thing that turns is drawn at each angle,** a mark on it moved, never redrawn; a ball rolling in a side view turns
  in the picture's plane, its light still; a card turning face up is thinned to its edge.
- **Things leaving a moving thing are cut in two layers** (on it, in its px; in the air, in the room's px), the clip
  paced so the mover is where the clip has it as the last leaves.
- **A person with a thing:** look at what their clip shows before using it; count the arms in the staging. Turned down
  for its staging, a clip is restaged; for its figure, find what it is compared with in the game. A figure's idle is
  laid beside its standing picture before it is placed.
- **Her hands are on something in every frame** of a climb or hold: hold the hands, move the body; a pull's fist is
  measured per frame. A pose on a slope is made on that slope; something kept over her head through a loop is in its
  start and end frames; a lying pose is an edit of her lying, not her stand turned.
- **Gags:** set on the floor of the place, not at her feet; stopped short of a wall or door (`stopShort`); what one
  reads of her is read at the hit (`thingGag`): record each case. From her feet a gag never puts her on a thing. **A
  hit in the air at a thing she could land on** is met at its top while she is over it (`People.ahead`), one way into
  the pose, never down and then up; **at a person whose gag is the common bounce** (10f; `person` in `MISHAPS`, `back` in
  `GAGS`) she is thrown back there and then, the clip's frames in the air over her own fall (`throwBack`); **any other air
  hit** waits for her landing (`gagPending`), her picture set on her body's foot first, her arc kept unless `drop` in `GAGS`.
- **A sequence is one clock and pure functions of it,** not chained tweens: any moment shown alone, a skip is the clock
  at its end, switched states set from the clock each frame so seeking back undoes them.

### Layering, depth and cut-away

- **What is drawn in front of her inside a deck is in front of the ship's side:** it fades with the cut-away
  (`behindShell()`); look at `tools/render_ship.py` after a step that adds things over her.
- **A thing of a deck drawn over her layer is drawn only while she is on that deck** (`onDeck`), by route and deck,
  never her distance alone; a scene's things over her go on the deck's list (`shellSlopes`, `balcony: true`); a piece
  crossing into another deck's space is cut at the line. A deck's cut-away and dim reach 16 px under its floor. After
  adding anything over her depth, walk the rooms and corridors behind it, and the deck below and above.
- **The view in the air keeps the deck she left** (`airScare`, the railings' `floorDeck`); a scripted or gated way
  between decks holds its deck (`world.deckHeld`) and cuts her picture (`world.herCut`).
- **Dims:** `roomDim` is over her depth; `viewOverride` drops the decks' dim (`dimHeld`) and lets go when she is hers
  again; a dim that must cover other decks' things goes above her and clears her part.
- **Rooms:** one entered from outside keeps the side closed (`inDeck` false); what the outside draws in front of her is
  not drawn across a room she is in. Someone in a doorway is inside the room: cropped to it and washed as it is.
- **Outside:** a prop never takes `back`; things on the promenade go in its open part; a thing running on under the
  side goes behind the plate (`underSlopes`); an open deck that keeps the side closed is `outdoors`. **Whoever stands
  behind a railing is obscured by it.** What a world's update shows is hidden where it does not run (the outside view).
- **An opening she crawls into, seen in profile,** is layered as the shaft's mouth (from its inner edge outward behind
  her as one band, its body in front); a hole she goes down into is drawn a little from above, wider than her. A figure
  going in is placed by the opening as drawn; holes inside a piece's outline are filled.
- **Depth order:** who makes way keeps their layer; who stands aside goes behind people, never the wall's plates
  (`ASIDE_BACK`); a heap on the floor is behind her; a thing lying across a door must read in front of it. Through a
  ring only the ring is in front.
- **The ship's side:** windows get their owner by `span_owner()`, never `"fixed"`; a copy of it (`plateCopy`) has only
  its tiles; what the game draws in its white carries its pixels (`plateTiles()`).

### Placement and measuring

- **Sized to her:** rough a new fitting beside her before generating (a lever to her chest was "way too big"); figures
  added by an edit come at the size of what describes them: compare the heads with her 17 px.
- **It reads in its place** at the game's size, 1:1 and enlarged: no dark figure on a dark set; a tell looked at on its
  wall; a reused effect sized to its cause; a small effect on a pale wall has a darker tone; water drawn on the floor's
  face, seen a little from above.
- **A block looks like one:** drawn taller than her jump (her feet rise 65 px); a rail that ends in the air reads as a
  way off (a post at the end).
- **Points are measured by hand,** never found by colour, then checked in every state. A small thing rests on a flat side.
- **Levels:** a drawn level is checked against the art it lies on, and where a drawing ends from how it is drawn; a
  thing drawn thinner than its tiles shows their other half; list what lies on a thing before resizing it; a pose is
  sized against the place (the pool 28 px deep: she kneels).
- **Doors:** placed against the builder's pieces within a metre, then `tools/check_overlaps.py`; in a cabin corridor a
  door removes any cabin door within 100 px (`CABIN_DOOR_CLEAR`). A doorway she cannot go through is a door. A thing that
  lands or grows is measured against every door and everything E acts on along its floor.
- **Reach:** a lob is laid over what it passes at every frame; a throw's reach is found by a sweep and said to the user;
  what the player would try decides the mechanic. A reaction coded for `play` only does nothing on stairs.
- **Loads:** a hazard on a load's way is measured against the load's hop before its picture is approved (the tray's
  peaks at 26 px); every way a load can take is walked to its end, each hazard's hit with it. A new path through old
  code is tested with each hazard on it (`world.touched({ x, y })` carries the height).
- **Ledges and moves:** a ledge a few px over her jump's top is swept from the floor, both sides (`onto`); a thing she
  jumps off is measured against the ceiling. A move is given to a place that has what it needs (what she pushes off,
  holds, stands on). A balcony's floor is not a way down: check the deck under it.
- **Floors:** a tile has a face only where the tile over it is open (`roomFloor`); a new kind of place she stands on is
  walked wall to wall with real keys. Loose things need bodies on a floor she walks by script (`treads`); a taker comes
  to a thing where it lies, on its own floor.
- **One Bumbot at a time** (`BUMBOT_ORDER`, `oneBumbot`); a new thing outside the hull or on an open deck is looked for
  in the outside view at the game's start.
- **Washes:** whoever is not in her way is washed like the props where they stand (`restPeople`; one who touches her
  needs `touch`, `blocking` or `inWay`), toward a pale cream (`WALL` in `src/highlight.js`). "Less visible" is washed,
  never see-through. A wash is the user's to set per place; past about 15% a dark picture looks foggy; an unwashed box
  in a washed room is a pale patch.
- **Repeats:** a crowd of one picture reads as copies; "the same chair" is the same pixels (one seat split in two round
  each sitter). A cut-off line in a texture is a seam.
- **Seated people** sit in the room's chair, side-on, back 1 to 2 px in front of its backrest's inner edge, thighs on
  the seat, `cover` over them; furniture drawn from the front or at three-quarters is redrawn side-on.
- **A number written where a name should be breaks** when the thing changes: grep the number. A plan's number for a
  place is checked against the place; "reached only after" against `STEPS` in `tools/draw_regions.py`.
- A bare place a thing must lie on is furnished by hand (`BALCONY_SET`). Someone who stops mid-way lets go of what he
  holds. A scene holds her only as long as she must.
- A stretch with its own way back gives it by rule (`respawnFor`: the bow's, `src/world/finale.js`).

### Phaser 4 gotchas

- No `setMask` in WebGL: the Mask filter, `obj.enableFilters(); obj.filters.internal.addMask(gfx)`, `gfx` from
  `this.make.graphics({ add: false })` in world space (it hid her sprite whole).
- `flipX` crops wrong, and a cropped mirrored sprite draws unmirrored: a scale of -1 crops true but moves a physics body
  (`balconyPic`); hide a lowest row by drawing under an edge, not by a crop.
- Blur (`addBlur`) darkens the
  edges: the camera 48 px bigger; size a camera before centring it. Scroll-factor-0 layouts run after the camera moves.
- **The camera is given to her by `s.followHer()` only** (the user, 2026-12-17: one level over every floor, `CAMERA.level`); a scene pans back to `y - CAMERA.level` first. Phaser's `startFollow`
  without its offset and `setDeadzone` both put the camera straight on her: a jump of the picture.
- `Graphics.fillPoints` cannot fill an outline that crosses itself. A float meant to reach 1 stops short: snap it.
- No `setTintFill`: `setTint(c).setTintMode(Phaser.TintModes.FILL)`. `Phaser.BlendModes.MULTIPLY` works.
- Tweens keep a wall clock of their own: move a thing on `update` with `time.now`; kill a sprite's tweens before a scene
  moves it. Per-frame `duration` in an animation is ignored: set frames from one clock (`setFrame`).
- The world layer sorts by depth: a copy takes the depth of what it lies over. Inside a Layer `setDepth` does not
  reorder: move the child in its `list` (`Phaser.Utils.Array.MoveBelow`). A text object at a `resolution` is not an
  image's texture: copy its canvas into one.
- **Two things that move together are placed one from the other after the physics** (`postupdate`): a mover that
  carries her adds its step to her picture and body together there; a half-px gap flickers under `roundPixels`. A ride
  is checked in real time too.
- A key counts only in the frame it is pressed. A mover's field never takes a method's name (`this.heard = {}`); a
  thing's timer is never called `until` (the world reads it as a condition).

### Tests and tools

- **A link or start place is walked exactly as given before it is given** (three misses), and again when a mover or a
  beat is placed near it (`docs/start-links.md`). Under `?cards=all` `flagSet` says yes to every flag and every verb is
  hers: record a scene with `?did=` only. `?carry=<load>`, `?books=`, `?keeps=` start a scene with its things.
- **A check that teleports her stands in whatever has been placed there since:** grep the playtests for teleports near
  a new scene or hazard. A test that sets a flag may start that flag's scene; a test can set off the game's hazards
  (trace `respawn`); a test that empties her pocket gives it back.
- **Grep before use:** a playtest's field when a mover's fields change (a renamed field fails silently); a config name
  (`PLAYER.speed` is not one); a new picture's name (`rc-car`); a settings key (`GAGS[sc.gag].<key>`); what names a
  piece before it is taken out. A flag read by a rule it was not set for: list who sets it.
- **Shots:** look at a scenario's screenshots before calling it passed; shoot moving things without pausing; a
  close-up's scale comes from the canvas; give fades a second after moving her by hand. A layering check keeps the
  game's own visibility. A scene can set itself off in a shot, and a ghost may be a scene playing.
- **Her hits:** keep her safe by `scareContact = () => false` and put the game's own back (`window.__sc`) before any
  shot of play; clear `lastMishap` before the move; her blink (`safeUntil`) differs between shots. An `eval` that
  returns a live game object breaks the clock: `void`. A field the playtests read whole holds no Phaser object.
- **Sweeps:** a headless sweep of jumps finds "sometimes" bugs; it stops at her landing, its run-up fits the place
  (`--run`); a window a twentieth of a second wide is tested by distance. Walk at a thing with real keys before trusting
  a scenario; a walk that ends at a door ends by teleport or `hold_until` with px to spare.
- **The stepped clock:** `__advance` runs each camera's `preRender`, gives the browser its turn for `await`s and keeps
  `game.loop`'s time and delta. A real-time pass can be luck of timing: a find, never a padded wait; a check that must
  catch a thing in its round waits for its phase (`wait_js`). Real-time scenarios fail under `-j 6`. A scenario's cases
  open with `?reset`. `Browser.open()` starts at the gangway; only `boot` and `deck3` use the game's own start.
- **GIFs:** PIL merges repeated frames and counts hundredths: time a GIF from the game's clock (`advance(0.05)` is 4
  frames, 67 ms). Clear recorded frames before the next recording. A composite keeps the game's layers (a marker box at
  their depth), its background shot without the thing composed.
- **Previews:** compare the built thing with its approved preview px by px (PIL's `ImageDraw` writes an RGBA colour,
  it does not blend); PIL's `getbbox()` of an RGBA difference looks at alpha only.
- **Builders:** before changing one, run it and see it gives back what is committed; a cut by what differs from a
  picture breaks when that picture is redrawn (keep the picture it was cut against). Drive the game's own modes, not its
  internals. `render_ship.py` starts at y 0. Sheets are packed in rows, no texture over 8,192 px (the people's 36 a row,
  `cols`, and in parts of 96 rows: a part's texture source must keep its own size, or its frames draw as nothing
  while every test passes; `boot` checks it), no clip longer than a row. In `check_overlaps` a kept canvas counts its empty part, and a thing moved to
  another depth leaves its band.
- **Patch scripts:** in a file in %TEMP%, not a heredoc; never named after a standard module; written with
  `encoding="utf8"` and in bytes (`b"\r\n"`: text mode turns every line end); a block replaced by its first and last
  line takes what stood between with it.
- **Git:** `git add -u` plus new paths by name, never `-A`; never stage in a shared folder before the commit; `git show
  <branch>:<path>` (`git checkout <branch> -- .` overwrites the tree); fetch `main` before a close. Whether a glitch is
  new: the spot on `main` from a worktree; what draws a pixel: hide groups of objects and bisect.

### Sound

- **I cannot hear.** A sound is rendered offline and measured (`sfx.render()`, `tools/check_sound.py`); whether it
  sounds right is the user's to say on the soundboard: say so plainly, never call a sound good.
- **A new effect:** its line in `src/sfx.js` in its group, with a comment saying what it is for, and the call
  (`sfx.at(x, y)` for anything on a clock of its own); nothing else (the soundboard, checker and `sound` playtest read
  the groups). Balance by measuring: noise through a narrow filter is fainter than a tone of the same number.
- **Never a sound each frame:** a lasting state re-triggers on a timer of its own; a sound that runs while something
  runs is held (`sfx.hold(name)`) and stopped (`handle.stop()`) on every way out.
- **Sounds on a clip's frames go in a table,** never by a timer or a distance: `CLIP_SOUNDS`, `HER_SOUNDS`,
  `GAGS[...].sounds`, the intro's `CUES`.

### Showing and asking

- **A finding is checked against the documented rules before it is reported** (GAME_DESIGN.md §5.3 for the dim), and
  who a screenshot shows is found in the running game (everyone on those decks, place and state), not guessed.
- **When one word could mean two things:** choices open at one stop never share their letters; a word that could answer
  two questions is asked about; where a wrong build is cheap and one reading likelier, build it and say which; a fix
  that could be a mend or a replacement is said before it is done.
- The user's numbers follow the order of the last list shown. Directions in words are shown, not assumed. "Candidate"
  only for alternatives to choose from. Questions one at a time, each with its context (AskUserQuestion).
- **Ask what the cause is before timing a scene** (the horn: "What moves things around is running Bumbot").
- **Show the composition before its art:** a rough of the shot first; a cutscene's plainest version end to end first (I
  only see stills); a style or a UI chosen on whole-screen mock-ups over a real shot at the game's px, in both
  languages, one change a round; raw tries in the chat alone first; tries that differ placed side by side in the game;
  "more visible" is a small step (a few strengths, the one before among them).
- UI scale is changed in the art, never by scaling in the game. A word wider than its slot is mocked in the fullest case.
- What the user meets first in play is the case to build first. A reward goes through a person's hand where one is
  there to give it. Don't take a deck's or an area's size from photos without asking: the layout is the game's.

Lessons learned (2026-12-12, the atrium's walls):

- **The live window view is drawn over the decor** (`windowView`, `decor + 0.005`): a pane laid under a decor panel shows the
  sea through the panel. A wall with windows has no pane where anything of the decor hangs (deck 7's plaque walls are solid
  bays), and whatever stands in front of a window (a column) is a picture of its own above the view.
- **A wider piece at an old place is checked against what stood clear of the old one:** the columns, 28 px where the pillars
  were 10, came under deck 7's plaque panel (7 px) and under a card reader on decks 9 and 10; `tools/check_overlaps.py` found
  the reader, a close look at every deck found the panel.
- **Paintings and a panelled wall:** a raised panel's frame cut across the pictures hung by metre; the field where things hang
  is plain, the panels below it.
- **A redraw's parts are laid by rule, one source for what runs on:** the cornice, the band and the skirting come from one
  redraw along every deck, or each redraw's own tone shows as a seam where a solid bay meets a glazed one.
- **A first mock of options may be uniform; the build is fitted:** windows start at a column's edge, a second window runs on
  behind the lifts' pier, nothing is cut by a column at random.
- **The game is loaded once after every patch to its code, before anything else:** `prop` is `buildObjects`' own helper, not
  the scene's; used in `buildBulkhead` it threw at the start, and the user's server serves the working tree.
- **A check that parks a mover by its class finds nothing once the mover is made again:** `region3`'s chips check parked the
  steward's `Rounds`, gone since deck 8's fill, and never the poker player placed beside the chips later; it failed on main.
  When a hazard is placed or remade, grep the tests that teleport within its reach.
- **A thing and her shown together keep one layering on every frame** (the user, 2026-12-12, of deck 10's sheet: "At some
  frames she is behind the sheet, at some frames the sheet is behind"): never switch a depth by where she stands; where she
  must end up under it, a clip of the two together takes over.
- **A clip's loose pieces are looked for by size against the figure, not by a fixed few px:** the startle kept glove-yellow
  specks of 13 to 24 px that a 12 px filter let through ("weird yellow artifacts"); keep the figure's one large piece.
- **A place a gag can start from is checked against what the thing is doing there:** 0.8 m from the doorway the sheet was
  still in the bedmaker's hands at her waist and cut through Bumbusik's head ("Look at it carefully"); the place went.
- **A thing handed from her hands into someone's clip is laid into its frames from the running game's measure:** the tea's
  tray composed offline sat 1 px off; measured in the game (her tray and his first frame, px by px, both sides) it passed on
  the same px. The generator's copy of the thing is cleared in the box it was made with, never the new thing's.
- **A flag that retires someone is set last:** the delivery's flag, set as the book was handed, ended the guest's line
  (`until`) in the middle of his take and the scene never finished. And one who is gone is `p.gone`: the people's
  `refresh` shows again anyone it thinks shown.
- **Someone waiting for her comes from where she can use it, not round them:** she walked round the guest to hand him the
  tea ("That makes no sense. She is coming from the left"); a handover is from the side she stands on, its E reaching to
  where she hands it over ("it only works when I'm too close to him").
- **Every case an answer names is built:** 10R was "a tangerine that reaches one of the running kids (or lies in his way)",
  and only the one lying on his way was taken; a thrown one flew through him (the user: "do they pick up the tangerine or do
  they not?"). Before a play stop, list each case of each answer and walk it in the game.
- **A clip that plays while a mover goes on is generated going on:** a scoop made on the spot (a stop, a crouch, a rise) for a
  kid who "scoops it up on the run without stopping"; made again pinned to his run's stride, his legs stepping, it reads at
  his run's pace. And a run pinned to a still loops through the still: a hitch every stride; pin it to a stride frame.

Lessons learned (2026-12-13, the towel animals):

- **A thing that must read as made of something else (an animal of towels) is made from photos of that very thing, not from
  words:** "a towel folded into an elephant" drew a white elephant every time. What held: real ones' photos cut out (GrabCut) and
  whitened, the best converted to pixel art (`image_to_pixelart`, 1 generation) as the style, each subject's own cut-out as
  `create_image_pro`'s reference, at the game's size (16 to 64 tries for 10 generations). A soft grey outline reads as cloth, a
  hard black one as an animal. A third party's photos are never committed.
- **"Strict side view" is drawn flat by rule first** (only edges: no table top, no far legs), then redrawn over it
  (`edit_image_pro_flash`): asked for in words it came with its top showing.
- **A thing held is placed by what it would hide:** a tall one held at a tray's place covered her face. Each has its own distance:
  tall ones clear of her face, low long ones in over her forearms (out at the end of her hands they hung by their tails).
- **A preview of something in the world is shot in the running game at its own depth, not pasted over a shot:** pasted over, the
  two men on the stairs stood in front of the glass railing, and two rounds of corrections were the mock-up's fault, not the art's.
- **Count the hands.** A figure redrawn with one arm raised kept the old one too, then the raised one came out of the back of his
  head: follow each arm from its shoulder to its fingers before showing a figure.
- **Taking a block away is asked of the order of the game first:** the midship stairs' towel animals are all that keeps her
  from the pool deck before the linen room; what stands there instead is built before they go.

## Working with the user

- **Start each session from `docs/plan-the-rest.md`** (what is left, in the order to build it; part 11's fill with
  `docs/fill-method.md` and its log's head). The user often starts new sessions, and power outages have cut sessions
  off, so progress lives in the repo (the plan, the logs, this file, commits, pushed to `main` once approved), never
  only in local memory or uncommitted files.
- Design is settled by numbered question lists; the user answers by number.
- **Part 11's fill from deck 9 on: two sessions, the decks in turn** (the user, 2026-12-12): the Implementation session
  decks 9 and 11, the Refinement session decks 10 and 12; each deck's choices labelled apart (the Implementation
  session's two letters, the Refinement session's `10A`, `10B`, ...). `docs/plan-the-rest.md` §7f, "The order".
- **Before furnishing a deck, check NCL's plan** (`reference/norwegian-sun-ship-map.pdf`: its
  profile lists each deck's rooms by part of the ship; `pdftotext -layout` or PyMuPDF's words) and
  the user's photos of that deck, then propose the layout and the art cost.
- When a generated piece doesn't read as intended, offer to drop or replace it rather than re-rolling
  again and again: the user prefers removing it to over-iterating. Free fixes are fine to just do.
- Work on a feature branch; merge to `main` and push only when the user approves.
- **Game links carry what the thing to try needs, nothing by habit:** `&tangerines=infinite` where tangerines are
  what is tried (the cry, the lunge, a throw), and not where a gull's take would get in the way of its gag (20 to 22).
  **Whenever you ask the user to try or check something, give the link**, starting as near the spot as `?at=`
  allows, and say where to walk from there.
- **A proposal is closed in three separate words of the user's, and none stands for the next.** Their answers to
  its questions are answers: whatever an answer leaves open is put back to them. Their approval of the final version
  is the word to write it into the plan document, and nothing else. Building, and any generation spent on it, waits
  for its own word, and may be another session's.
- **After each change, show the result and stop for the user's review** (screenshots in the chat,
  plus the link when there's something to try). Don't carry on into test runs, commits or the next
  change before they answer. Commit, and record any new design decision in `GAME_DESIGN.md`, once per approved round.
- **After each approved step: commit, save and record everything, then say it is safe to compact.** That is: the
  step marked in `docs/plan-the-rest.md`'s row, the step's log entry (`docs/progress-decisions.md`, or the round's
  log), this file's table and rules, the memory notes (progress, any new rule), the raw art and its ids kept in the
  repo, the commit on the feature branch, the tree clean; then one line: "safe to compact", with what is next.
- **The tests: the stepped clock** (`docs/plan-fast-tests.md`): stepped, the whole suite runs in about a minute six at
  a time, every check with the same result as in real time. **The rule:**
  - **after a change:** the scenarios it can touch, stepped (`python tools/playtest.py boot region9`),
    a few seconds each; say which were run and that the rest were not;
  - **never start the whole suite unasked**, not before a merge either; when the user asks for it,
    `python tools/playtest.py -j 6`, and the real-time set `python tools/playtest.py --real boot
    sound deck3` if asked for (the real loop, the sound's own clock, the game's own start);
  - **whatever is judged by eye** (motion, pace, a gag) is the real game: the user's play, and recordings stepped by
    hand.
  A failure is read, not run again until it passes: `--failed` reruns only those, `--seed N` replays
  the random draws.
- **A wait in a test waits for the thing, not for a time:** stepped, a fixed wait tuned in real time ends a few
  frames short. Wait until the state is reached (`hold_until`, `wait_for`, a loop on `now()`), with a limit; time a
  key press from the thing it answers, not from the start.
- **Tests run with the sound off** (the user: "When you're testing, please test with sound off"). The test browser is
  muted at the browser (`--mute-audio` in `tools/playtest.py`'s `Browser`, which every tool uses), so the game's
  sound still runs and the `sound` scenario still checks it. Never launch a browser for a test any other way.
- **No progression hints; every new mechanic explained once** (the user: "no game progression hints, like 'go
  there', or 'jump down here'. But every new mechanic introduced, has to be explained once"; "Labels and namings are
  not considered hints"). Never a text or a sign that says where to go or what to do next. But the first time a
  mechanic is hers, a hint says how it is used, in the keys or the controller's buttons, whichever she plays with
  (`hint.*` in `src/lang.js`, both languages; **every hint has its `.pad` twin**, its directions as arrows, as the
  keyboard's). **A hint holds the game** (the user, 2026-12-06): `world.hint(key)`, on the hints' brass plate in the
  middle of the screen over a dim, a smaller line under it ("Esc to continue", "B to continue"), she held as in a
  close-up until Esc or B (`HINT` in `src/config.js`); it waits until a scene, a close-up or a tangerine's flight to
  the HUD is over, then a beat. The reading rows' two keep their plate over her. Signs, plates and the people's
  pictogram bubbles are fine.
- Do only what was asked: when a request could reach further (another deck, a layout change),
  ask first rather than assume.
- The user circles things on screenshots and numbers them; fix each, show the result as
  screenshots in the chat, and say plainly what changed.
- **To approve a piece of art, show the user the image in the chat** (a preview or screenshot) and
  ask; don't send them to launch the game for it.
- **Every visual change, update or new prop is approved before it is placed in the game or
  tested** (the user: "make me approve visual changes/updates/new props before you start placing them in the game
  and testing them"): a generated picture, a cut-out, a clip, a mended edge, shown enlarged (beside what it comes
  from, or beside her), then stop for the word. Only then the sheets, the code, the playtests. **Shown in the chat
  itself, and a clip in its context:** the candidates read into the chat, a clip as its frames composed over a real
  screenshot of the spot where it plays, at the game's offsets, enlarged (a GIF saved beside it); the game shown
  after, for play.
- Test in headless Chrome (the user uses Chrome, not Edge). Keep image viewing and tool output lean:
  the user watches session usage.
