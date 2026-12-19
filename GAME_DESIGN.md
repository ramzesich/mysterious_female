# Bumbusik — Game Design

A browser platformer about my wife, built as a gift for her to play. Sister game to
[mysterious_feline](../mysterious_feline) ("Bumbot"): also a browser game, with a different feel.

Status legend used throughout: **Decided** — agreed, build it this way. **Proposed** — a suggestion
waiting for a yes/no. **Open** — not discussed yet. **Later** — deliberately postponed until the
rest of the game is done.

---

## 1. Vision

| | |
|---|---|
| **Hero** | Bumbusik — my wife (§3). **Decided** |
| **World** | **The ship is the game.** One cruise ship, sailing on a sunny day over small waves, explored freely deck to deck. There are no levels. **Decided** |
| **Goal** | Catch Bumbot, our cat, who has stowed away. He shows up at places on the ship and slips away each time, until she finally catches him. **Decided.** Where he shows up and where she catches him: §6.1.8 |
| **Discovery** | The goal is **never stated**. She works out that she is chasing Bumbot by playing. **Decided** |
| **Player** | Her. It is a gift, and she wants a **real challenge** — Bumbot-level difficulty, not a gentle walk. **Decided** |
| **Tone rule** | **No death and no negativity.** Failing is a *scare*: she runs off, or bobs in a life ring, and pops back out of her checkpoint's door (§5.5, §5.6). **Decided** |

---

## 2. Platform

**Decided:** Bumbusik is a **browser game**, playable with keyboard or an **Xbox Series controller**,
and it has to work when **hosted on GitHub Pages**, as Bumbot does.

**Decided:** Bumbusik is its **own, much bigger project with a nicer look**. Bumbot's code and
lessons are **not** a constraint. We do whatever makes the most sense for Bumbusik.

### 2.1 Art

**Decided:** Bumbusik has to **look nicer than Bumbot**. Bumbot's sprite is **not** reused; he is
redrawn in the new style. What makes a game look good is mostly **consistency**: one style, one
palette, one pixel scale, everywhere.

- **Style: pixel art**, drawn at a low internal resolution, **480×270**, and scaled up crisply to
  fill the screen.
- **Source: PixelLab, connected to Claude Code** through its MCP server, so assets are generated,
  checked and dropped into the game from here (how it is used: `CLAUDE.md`, "Art: PixelLab").
- **One fixed palette** for everything, enforced by script, so pieces from different sources match.
- **Reference photos** of her and Bumbot, for the AI tool, are **never committed**: the repo is public
  through GitHub Pages. They live outside the repo.
- **Background props are washed toward their place**, so they never read as interactive (§5.8, the
  wet floor sign): how much is the place's, deck by deck (35%, 20% or 12%, or a place's own colours),
  `tools/wash_levels.py`.
- **What she can use pulses where E would act on it** (`src/highlight.js`): every door she can use
  rests washed like what stands round it (the background doors beside it, the props, inside a room
  the room) and pulses up to its full colours while she stands where E would open it. Inside every
  enterable room everything above the floor is faded 30% toward the room's wall, as in cabin 8206.
- **Everything is placed where it makes sense.** Nothing floats in the air: a tangerine sits on a
  table, a counter, a tray or in a fruit bowl; a key hangs on a hook; a card lies on a desk. Same for
  every object on the ship.

**The palette is Resurrect 64** (`assets/palette/resurrect-64.hex`). PixelLab only draws in a fixed
palette in its expensive Pro mode, so everything is generated freely and converted afterwards by
`tools/palettize.py` (nearest colour by perceived difference, plus per-character colour swaps).

**Asset pipeline:** raw PixelLab frames are kept in `assets/source/<character>/`, and
`tools/build_sprites.py` converts and packs them into `assets/sprites/<character>.png` + `.json`.
Reference photos never enter the repo.

---

## 3. The heroine — Bumbusik

**Decided:**

- **Name:** Bumbusik is what I sometimes call her.
- **Story:** she **works on the ship**, and Bumbot has **stowed away**. That explains why she can go into
  crew-only areas, and why the passengers and machinery around her are obstacles
  rather than villains. It is true to life: she worked on cruise ships for 11 years, managing
  personnel and doing QA, which is a good source of in-jokes and quirks.
- **Appearance:** Ukrainian, white skin. Dark straight hair, curled up at the ends, a little below
  shoulder length. Small earrings. No glasses.
- **Outfit:** the women's uniform of cruise ship personnel: white short-sleeved blouse with navy
  epaulettes (navy on every sprite: Decided, the user, 2026-12-07), navy knee-length skirt, a small neck scarf, a name badge, dark flat shoes.
- **Personality / quirks:** they feed idle animations, reactions, the scare moments, and jokes on
  board.

- The hair curl and the earrings are what make her recognisable at sprite size, so they get
  exaggerated slightly.
- **Size:** **59px** tall at the 480×270 internal resolution, about 22% of the screen height: the
  size her PixelLab sprite came out at, kept rather than shrunk, because downscaling pixel art ruins
  it. Bumbot is stylised larger than a real cat would be next to her, or he would be a speck.
- **Her sprite (Decided):** her PixelLab character "Bumbusik (final)" (natural proportions, longer
  hair flipping outward at the ends, fair skin), converted to Resurrect 64. Every clip of hers is
  animated from it, most in PixelLab's skeleton mode, which moves her standing sprite rather than
  redrawing it, so her hair stays the length it is when standing still. Her clips:
  `tools/build_sprites.py`.
- **Idle (Decided):** standing still is her plain side pose. After 4 seconds one idle plays once,
  then another every 6 to 10 seconds, never the same twice in a row; any move ends it at once.
  Two so far: hands on hips tapping a foot (the taps repeat), and looking back over her shoulder,
  held for about a second. More can join the rotation as her quirks come up.

### 3.1 Controls

**Decided:**

| Action | Keyboard | Xbox controller |
|---|---|---|
| Run | ← / → | Left stick / D-pad |
| Jump (hold for full height, tap for a hop) | Space | A |
| Climb ladders | ↑ / ↓ | Left stick / D-pad up/down |
| Crawl, once learned | ↓ | Left stick / D-pad down |
| On a balcony, in the grip socks: round a partition; up or down to the next balcony (§5.3, region 7) | Space at a partition; ↑ or ↓ with Space | A at a partition; ↑ or ↓ with A |
| "Кісюнічка!!!": the cry and the lunge, once learned (§3.2); one tangerine each press | D | B |
| Throw a tangerine (§3.2): a roll; with ↑ held, a lob | F, ↑ + F | RT, ↑ + RT |
| Activate: doors, buttons, card readers, whatever we add as we build | E | X |
| The welcome menu: choose, press | ↑ / ↓, Enter or Space | Left stick / D-pad, A or Menu |
| Skip the intro | Esc | Menu or B |
| The whole ship from outside (§5.3) | O; Esc leaves it | Right stick click; again or B leaves it |
| Zoom in that view | + / − | RB / LB |
| Sound off and on | M | (keyboard only) |

Activate has its own key rather than ↑, so standing at a ladder next to a door is never ambiguous.

**The Xbox controller in full (`src/controls.js`):** the mapping above; on the stick, up and down
count only while it points mostly up or down, so running with it tilted a little down never crawls
her or drops her through a walk; whichever connected controller was touched last is read, whatever
slot the browser gives it. The `gamepad` playtest drives a fake one (headless Chrome has none); the
user's real one is the final check. Browsers start a page's sound only after a key or a click: with
the controller alone the game may stay silent until one.

**Rumble (`src/rumble.js`):** only while she plays with the controller, and
only at these moments, so that a rumble always means something: a scare (a bump, bonk or splash: a
short sharp jolt; a long fall: a heavy thud; overboard: a big splash that fades); landing on her
feet a deck or so down (a tiny thud; not after a glide); the lunge starting (a short burst); a tray
spilled (a light tick); Bumbot bolting at a near-catch (two quick light pulses); the ship's horn (a
deep rumble for the length of the blast); the bridge's alarm (four pulses with its lights); the
pool draining (a faint low rumble for its five seconds); a gust pushing her on the balconies, the
funnel's stairway and over the bow (a faint tremor while it blows); the catch (two soft pulses, a
heartbeat).

**M** switches the sound off and on; the choice is remembered in the browser.

**A press that closes a window does nothing else** (Decided, the user, 2026-12-17): B and A are her dash and her jump too, so the one that closes the pause
screen, the whole-ship view or a thing seen close counts for that alone, until it is let go and pressed again.

**She uses a thing, or sets it off, only on her own side of the wall** (Decided, the user, 2026-12-17): nothing inside answers E, or her standing still, from
the promenade, the boat walkway, a balcony or another room, and nothing pulses there.

**Crates break under her feet too** (Decided, the user, 2026-12-17): come down on, by a jump or a fall, a crate gives way as her dash breaks it: the lid holds her a moment, her
knees bent, then she sinks through, its boards down under her, its sides tipping over ("explode under her feet" was turned down). One crate a jump: of a stack the next one
holds her until she jumps on it again; the dash takes the stack whole. The galley's, deck 11's two (a tangerine in each), and deck 5's two of wine, empty, their dolly left.

**A pause screen** (Decided, the user, 2026-12-10): Esc, or the controller's Menu; load from the last checkpoint, restart, the language; and, only once the ending is over, what she has found (until then no counts and no second line: the user, 2026-12-13; `docs/plan-pause.md`, `src/pause.js`). No map, at least for now.

### 3.2 Special move — "Кісюнічка!!!": the cry, and the lunge

"Кісюнічка!!!" is what she happily screams every time she sees a random cat on the street, so
it is her battle cry here.

**Decided: a tangerine has three uses** (`docs/plan-three-uses.md` §1 and §2, which has what each
person, animal and hazard does): D (B on the controller), the pocket, and the throw (F, RT on the
controller).

- **Before the dash is learned D does nothing** (no tangerine spent). It is learned at the Seven
  Seas' pass (near-catch 1, the save's verb `dash`); from then on **every D costs one tangerine**.
  With none on her nothing happens, and the HUD's count blinks once. (`?tangerines=infinite` never
  uses one up, for testing.) Not while she crawls, climbs, swims, or holds Bumbot.
- **The cry comes with the dash:** "Кісюнічка!!!" in her bubble, her sound, and the people and animals
  within 4.5 m on her deck are startled for three seconds: a walker in her way (the porter, the
  waiter, the jogger) stops and stands aside with a "!", the buffet queue turns aside, the steward
  on his rounds pulls his cart in, the gulls go up (a dive still in its tell is called off), the
  kid with the water pistol turns and squirts at her at once, the winchman holds the boat a beat,
  Teppanyaki's chef flares late, the librarian shushes her and her rope's sign rattles, Bumbot
  looks up at his spot (the beat is what it was), and at the tip of the bow he backs off. A "Do
  Not Disturb" door within 3 m opens on someone not dressed for visitors: "Startled". Anyone else
  standing about turns to look; a heart over the few who like cats, a finger to the lips in a
  quiet place (`hear` in `tools/population.py`). Machines do not hear; no door or venue answers
  it. Each person startled is deaf to the next cry for eight seconds.
- **The lunge:** one second at twice her speed the way she faces, the
  trail behind her. During it and a breath after, **nothing frightens her by contact**: what
  touched her gives way in its own manner (the porter's cart rolls off and he runs after it, the
  jogger spins like a top, a basketball is headed back onto the court, a sprinkler leaves a few
  drops on her, a flare a wisp of smoke); the luggage, the crates and the piñata break, the
  vacuums spin, the towels topple; trays on a hallway's floor scatter and their door flies open
  after she has gone. A jump taken in it carries about twice as far. Falls and the sea are what
  they are; solid things stay solid.
- **With a load in her hands: no dash, and "Excuse me!!!"** («Щоб вас дощ намочив!!!»; `cry.excuse`),
  still one tangerine, heard as the cry is.
- Numbers in `src/config.js` (`CRY`, `LUNGE`). The lunge stays under Bumbot's 300 px a second.

**Decided: the pocket is the gulls' only.** A gull that comes down on her (the balcony rails', the
funnel's on the stairway, one across her glide) takes a tangerine and she keeps her place (`pocket: true`
on 20, 21 and 22 in `MISHAP_SCENES`); with a tray (not food) in her hands it takes a tangerine and she
keeps the tray. **Every other hit is its gag and her checkpoint whatever she carries, and no tangerine
is lost or knocked out of her pocket**; a "Do Not Disturb" door and the occupied balcony are the "Oh,
sorry!" gag always; a bump with a tray, a cone or a delivery in her hands is always a spill. A tangerine
is otherwise spent only by her own choice (the cry, the lunge, a throw), and the lunge is the one way a
tangerine gets her through a hit.

**A tangerine she gets flies to the HUD's count** (0.4 s, on an arc, one after another): the save has
it at once, the number changes as it lands, and the icon bumps (`TALLY`). A tangerine loose in the
world bounces and rolls, lies where it stops (`save.loose`), and is hers again by walking over it; off
the hull it falls into the sea, gone; in a pool it floats in the water (mostly under, seen through it; it dips as it falls in
and bobs: the user, 2026-12-13), to be swum to (`LOOSE` in `src/config.js`).

**The throw:**

- **F throws one tangerine underarm the way she faces: a roll**, low, one bounce, about six
  metres. **With ↑ held, a lob**, high and short: its top is about 2.3 m ahead, a hand under a
  corridor's ceiling. In a jump too (`THROW.air*`). Hands free (not with a tray, crawling, gliding,
  in a lunge or with Bumbot); with none on her the count blinks. On her feet she stands for half a
  second while she throws (her `toss` clip, the tangerine in her fist until it leaves her hand).
  **Its hint**, once, the first time a tangerine is hers: "F to throw a tangerine, ↑ + F to lob"
  (RT with the controller).
- **What it meets answers it**, each in its own way (`plan-three-uses.md` §2's fourth column): people
  stop for it, take it or eat it, gulls go for it, the vacuums swallow it and choke, a lob brings the
  piñata down, scores through the court's hoop, plays a note on the Spinnaker's keys; **Bumbot at a
  spot bats it straight back to her**; at the tip of the bow he backs off. What nothing takes lies
  where it stops. Numbers: `THROW` in `src/config.js`.

---

## 4. Bumbot — the runaway cat

**His beats are decided in §6.1.8**: six near-catches, three glimpses and the catch, one per region,
each at the lock she cannot pass yet. All of them are built (`BEATS` in `tools/population.py`, his
glimpses in `src/world/`).

**Decided (the mechanic and the look):**

- Bumbot appears at **a few places** on the ship, each one a **near-catch moment**: a mini-scene where
  she almost grabs him and he slips away with a funny animation, then play continues.
- Until she reaches him, he is **doing something cat-like** in his spot, and each spot gets something
  different: asleep, washing himself, eating, fishing with a paw, and so on.
- **Each near-catch is a scene of its own**, a short scripted sequence that holds her, in which he
  escapes up, into or through something she can't follow yet (§5.1): the scenes are in §6.1.8 and
  each one's remake log (`docs/near-catch-1-remake-log.md` to `-6-`, `docs/pool-remake-log.md`).
- He is a black Bombay cat, redrawn in the game's art style (§2.1).
- **His sprite (Decided, plan-the-rest §7a):** one generated picture, the realistic one of seven looks,
  with its warm brown-black coat as it came (`assets/source/bumbot/remake/still.png`). He stands
  **26 px tall and 36 long, in his own colours, not the palette's** (on it he is a flat purple
  silhouette). In her arms he is drawn as he was, in the new coat, a tone darker than its main one.
- **His animations (Decided):** every clip animated from that one picture (PixMiniMax), all
  approved: standing, walking, running, jumping, sitting, washing, batting, fishing, eating, a crawl,
  lying down asleep and waking, and the rest; the list is `BUMBOT` in `tools/build_sprites.py`.

**Decided:** between his spots he also turns up in **background glimpses**: a tail vanishing
round a corner, a cat silhouette on the deck above, a shape passing a window. He can't be reached
there; they only remind her he's on board.

---

## 5. The ship

### 5.1 Structure

**Decided:**

- The game is **one ship, with all its decks**. No levels. It is meant to be a big game.
- **Free movement** in all directions: forward and back along a deck, up and down between decks.
- The ship opens up as she plays: the exploration/backtracking loop of a Metroidvania. How it is
  split and locked: the plan in §6.1.
- **The ship is the Norwegian Sun**, used as the reference for its dimensions, layout, venues,
  stairwells, elevators and ladders. We have both been on it, so she can find her way **without a
  map**, from memory.
- **The name is never stated at the start.** She has to recognise the ship herself. Name markings
  may appear in areas she unlocks later. **Later**
- **She starts on deck 3, at her crew cabin's door**: in the crew corridor, the ship already at sea.
  The service ladder behind its door takes her up to deck 4, where the gangway lobby is, its shell
  door closed.
- **She can go outside:** open decks, railings, the promenade, lifeboats.
- **Side view of a top-down plan:** the real deck plans are seen from above, but the game shows the
  ship from the side, so each deck shows one slice along its length. That slice follows the deck's
  **main route from bow to stern**, with venues at their real positions along it. **Doors** along
  the way lead into **small separate rooms** (cabins, offices, venues off that route).
- **Stairs** are walked **diagonally**, like normal stairs, at the real stairwells' positions.
  ↑/↓ steps onto a flight, and holding the key carries her through a landing onto the next flight.
- **Ladders** only where real ones exist: crew and technical areas, the pool, lifeboat stations, the
  mast and funnel, emergency escape shafts. Guests don't climb ladders on a real ship.
- **Escape trunks (Decided):** some crew doors along the decks open onto a vertical ladder shaft, as
  a real ship's emergency escape trunks do: shortcuts up and down beside the stairs and elevators.
  The five are `TRUNKS` in `tools/ship_layout.py`.
  - One ladder runs up the shaft past a door on each deck it serves. Most link two decks; a few
    link more, and a shaft may pass a deck with no door on it.
  - **Two small amber arrow lamps above the door, ▲ and ▼**: a lit arrow is a way she can go from
    that door, an unlit one a way she can't. They don't look like a checkpoint's green lamp.
  - **E opens the door**, revealing the ladder behind it; then ↑/↓ takes the ladder in a lit
    direction. A door closes by itself once she steps away from it.
  - **No cutaway and no fade:** inside, the walls and decks hide her naturally, seen only in an
    open doorway, and the camera follows her up or down.
  - She can stop at **any door along the shaft**: **reaching a door opens it** from inside, then
    ←/→ steps out, or she climbs on and it shuts behind her. Letting go of ↑/↓ just short of a
    door settles her level with it.
  - **One-way shortcuts, in a few places:** the lower doors stay shut from outside ("opens from
    the other side": the door rattles, its arrows unlit) until she has come down through the
    shaft once; from then on it works both ways for good.
- **Elevators:** guest elevators are free to use. **An elevator
  never opens onto an area she can't reach yet.** She stands at the doors and presses **E**; they
  open and a button panel shows decks 4–12, the ones she can reach lit and the rest greyed out.
  ↑/↓ picks a deck, **E confirms**; the panel goes (the camera following the car shows the ride),
  the doors close, and they open on that deck.
- **Elevator details (Decided):** one elevator door in each of the three cores, aft
  of the stairs, with the deck number lit above it. ←/→ at the panel backs out, and the doors
  close once she steps away. She steps in and turns to face us; the car travels out of sight (the
  walls and decks hide it, as in an escape trunk) with the camera following; a ding, and the doors
  open. While the glass car comes to fetch her, the panel's display counts its decks.
- **The glass elevators (Decided; two since 2026-12-11, the user: "two glass lifts, one next to the other. Both
  working and usable"):** the atrium's two glass elevators, side by side on one burl-wood pier, work like the others,
  each with its own car, but the cars are **seen**: each runs up and down its channel of the pier (**decks 6–10**: no
  deck 5 landing, the staircase's foot stands before them there), she rides visible inside it, and if it's on another
  deck when she presses E, it comes down or up to fetch her first.

### 5.2 At sea

**Decided:**

- The ship is **sailing** throughout the game. It is **sunny**, with **small waves**.
- The waves are **visual only**: a gentle swell on the water and a little sparkle. The ship does
  **not** rock under her, because tilting floors would fight precise platforming.
- **Midday sun** for the whole game. **Sunset only for the final catch scene**: it comes on the
  balcony forward of the spa, and lasts through the catch and the way home, until the day after.

- Outside areas show open sea and sky behind the ship, the sea scrolling past slowly to sell the
  sailing. Indoors, portholes and windows show the same sea.
- **Sound:** a soft sea and engine ambience outdoors, quieter inside, synthesised like everything
  else: five layers set by where she stands (`src/world/soundscape.js`): the sea's wash (out on deck,
  most on the low open decks), the engines' throb (most low in the ship), the wind (the open decks,
  more the higher), the ventilation's hush indoors, water lapping by a full pool.
- **The sea, drawn in code** (`src/sea.js`; its surface remade by the user, 2026-12-10, chosen on the test page
  `tools/sea_lab.html`): its surface is drawn by rule each frame onto the screen at the game's own pixel size, from the
  waterline down. The water is the blues of an approved generated still by depth (light at the horizon, deep blue
  below), laid in **short streaks of the next blue** (not bands, "stripes that contrast too much"); over it **small
  crests** each grow from their middle, lift a pixel at their fullest, shrink away and drift slowly aft, smaller and
  slower toward the horizon. Close up (overboard) one of its pixels is a world pixel, and the far sea's band between the
  horizon and the waterline is streaked the same way; from afar (the intro, the outside view O, a look-out) it is the
  same sea a third of the size, the horizon 6 blues darker; between the two it follows the zoom smoothly (the intro's
  dive). Under the intro's sun its **path of light** is the sea's own: the crests under the sun lit pale and white, and
  glints coming and going along it. At sunset every blue has its evening twin. A still picture of the sea moved as a
  whole (in bands, as one piece, swaying, by colour cycling or as a generated loop) "looks awful": the sea is never
  that. White foam along the waterline from the stem to the stern, **running on past the stern and breaking up into the
  wake**; a bow wave heaped against the stem, with spray; the wake streaming aft from the stern, widening and fading.
  **Decided**
- **The background, drawn in code** (`src/background.js`): a
  **Baltic archipelago** in two layers far away in the haze, the far one smaller and paler: low
  smooth granite skerries, most under a dense dark pine forest, now and then a red cottage with
  white corners in a clearing or a white lighthouse with a red band on a bare rock, surf at their
  feet. The far sea fades into the haze at the horizon, faint glints growing toward the near sea.
  Fair-weather clouds, half see-through so they sit back in the sky, standing well up in it.
  **From outside (O) the sky stands in the world, not on the screen**: it deepens over a
  fixed stretch up from the horizon, and the clouds are in three rows, small and faint low over
  the horizon, bigger higher up. **The horizon** is fixed to the screen from moment to
  moment, far away as it is: while she is in the air it holds still, so a jump doesn't move it;
  while she is on her feet (or on stairs, ladders, lifts) it glides to its place **58 px over the
  floor she stands on**, about the top of her head, so the camera's slack never leaves it out of
  place. It shows past the railings, over the open decks and through the
  glass; the islands drift slowly aft (the far layer slower), shift a little as she runs, the
  clouds slower still. **The sea-view windows show the same live background** (the bridge, the
  Spinnaker, the dining rooms, the buffet, cabin 8206's picture window): a copy of it cut to their
  panes, its horizon level with the sea outside, curtains, mullions and glints over the glass.
  **Far gulls:** four tiny dark "M"s, hazed, crossing the sky over the islands at
  their own heights and paces (30-80 s across the screen), flapping, now and then gliding; the
  same birds in the windows and the outside view. **In the outside view** the horizon lies on the
  waterline, the ship and the horizon low in the frame (lowered by half the ship's height), the
  islands and clouds kept at a visible size on the screen, the clouds half way up the sky. **Decided**

### 5.3 The reference ship — Norwegian Sun

Real-world figures ([NCL ship map](https://app.ncl.com/sites/default/files/Ship_Map_SUN_06142022.pdf),
[deck plans](https://www.ncl.com/cruise-ship/sun/deck-plans),
[CruiseMapper](https://www.cruisemapper.com/deckplans/Norwegian-Sun-735)):

- Length **258 m** (848 ft), gross tonnage 78,309, about 1,900 guests.
- Passenger decks are numbered **4 to 12**; the decks below are crew and machinery.
- Deck 11, aft: an open-air diner with a self-service ice cream machine.

**The reference for real proportions** is NCL's ship map ([PDF](https://app.ncl.com/sites/default/files/Ship_Map_SUN_06142022.pdf)):
its lower half is a **side profile** of every deck, with the stair cores, the atrium and each
venue's position along the ship. Use it whenever a position or proportion needs checking.

- **It is drawn with the bow on the right. The game flips it: bow on the left.**
- A local copy is kept, not committed (it is NCL's artwork and the repo is public), in the
  git-ignored `reference/` folder: `norwegian-sun-ship-map.pdf`, a render of the profile
  (`norwegian-sun-profile.png`) and the same flipped to the game's orientation
  (`norwegian-sun-profile-flipped.png`; its text reads mirrored). If the folder is missing,
  download the PDF again and render the profile with PyMuPDF (`pip install pymupdf`), page 1,
  clip y 425–585 pt.
- Measured off the profile: the ship is ~1,620 px long at 150 dpi, so ~6.3 px per metre.

**Decided (layout):** from that profile.

- **The bow is on the left**, the stern on the right.
- Three stair-and-elevator cores: **forward** (~79 m from the bow), **midship** (~96 m) and **aft**
  (~198 m). The **atrium** spans decks 5–10 (its two glass elevators 6–10, its double staircase 5–6) between
  the forward and midship cores. The funnel stands over the aft half.
- **The gangway is on deck 4, forward**, beside the forward stairs.
- **Floors and open spaces (Decided):** corridors and rooms have solid floors. Two places open up
  through the decks, as on the real ship, and both work the same way, as **side walks**:
  - **The atrium** is a real open space, its floor on deck 5 (Guest Services, whose letters for her take turns, one at each E, since 2026-12-18, the Atrium Café;
    the Atlantic Deck), open up through the decks above to a
    domed skylight: oval balconies with cream fronts and glass-and-brass railings, burl-wood
    columns with a gold foot band, the two glass elevators in the middle (§5.1), the double
    staircase round them from deck 5 to deck 6 (below). **Its walls are from the user's photos** (the atrium's
    visual overhaul, 2026-12-12; `tools/build_atrium.py`, `assets/source/atrium/`): the ship's tall windows with
    drapes on decks 6 and 7, the live sea in them (deck 7's two plaque walls are solid); a cream wall under a white
    cornice on decks 8 to 10 and on deck 5 ("Let's not put windows on deck 5"); on deck 5 Guest Services as in the
    photos: a dark fluted wall with a small light under each batten, a long pleated counter with a brass band, a lit
    sign under the ceiling. **A letter is left for her there** (the user, 2026-12-14): an envelope in the receptionist's
    cloud until the first E; E gives it every time, full screen; S.O.S Pets Israel's urgent find
    about Shprotik, the last living Bumbot (the user's text, in both languages); not a secret. **Its architecture is washed 12%** toward the corridor wall (the user, 2026-12-12: "Let's do
    12"): the columns, the pilasters between the windows, the lifts' pier and the double staircase.
  - **Deck 12 over deck 11's open area** is a side walk along the ship's side, its floor
    continuous, with deck 11's pools below and behind it.
  - **The atrium is 20 m long, two screens**: NCL's profile draws it about 10 m, which looked
    narrow next to its five levels, so the midship core stands 10 m further aft than on the profile.
  - **Side walks are level with their deck's floor**: she simply runs
    along them, the look kept (balcony fronts, the glass railing, the open space below).
    **↓ drops her through no floor** (the user, 2026-12-17: deck 12's walk over the pools kept such a drop until then,
    "It serves no purpose"); in the atrium it only ever takes the stairs.
  - **The double staircase goes round the two glass elevators, decks 5 to 6 only, as on the ship** (the user's stairs
    overhaul, 2026-12-11, from their photos: "I just want it to look more like on the ship"; before, four flights of the
    game's own zigzagged past one elevator from deck 5 to deck 9): one foot in the atrium's middle, two base steps
    between two brass newels up to a landing; from it an arm to either side, across its glass tube's front and away
    round the tube's side to deck 6 beside the tubes; the inner rail unbroken from arm to arm. Cream bands, deep teal
    carpet, a brass balustrade of nested rings, a cherry handrail at her waist. **She climbs it by her own clips**: her
    back to us on the base steps, side on up the sweep, her back to us again from where the arm turns away; coming
    down, the reverse, facing us (`src/world/horseshoe.js`, `tools/build_atrium.py`). Above deck 6 the atrium has no
    stairs: the stair cores and the glass elevators.
  - **Drops keep the fall rule** (§5.6): one deck down is fine; longer, the camera lets her go,
    she falls out of the frame and comes back at her checkpoint. (It is not a fright;
    overboard stays as it is.)
- **Decks 11 and 12 have glass side walls**: glass windbreak panels with a handrail along the
  ship's side, instead of open railings.
- **The pools:** she can jump into a pool, and swims a **side-on breaststroke, her head above the
  water**. Two pools on deck 11 (119-131 m and 134-140 m), sunk two tiles into the deck; she walks
  or drops in with a splash, ←/→ swims, jump climbs out. Not a scare. Her stroke is sixteen frames
  (her arms pull in, her knees draw up, the kick, the glide); **at rest she comes upright**, kneeling
  on the pool's floor with her head out of the water, bobbing with her arms sculling, and goes back
  down into her stroke when a way is pressed; rings go out along the surface from where she breaks
  it, a short trail behind her while she moves (`swimShow`, `swimY`, `swimRings` in the ship scene,
  `SWIM` in the config).
  **Only with the Gdańsk winter swimmers' badge (Decided):** the badge (the flag `morsow`) is earned
  by her first look through deck 6's binoculars (region 2), and is a utility, a key to the game's way:
  deck 11's first pool is on the only way to near-catch 5. Without it, walked up to a rim she stops
  just short of the water, her toe goes to it (a ring in the surface) and back, and she shivers
  hugging herself, trembling, with "Brrrr!" and a chattering sound; pushing on, she is held there;
  she probes again once she has stepped back or turned to the water with her back to it. Jumped in,
  a splash, she goes on down to her shoulders in her fall and jumps straight back out onto the rim
  she came from, then the shiver and "Brrrr!" there. Only her "Brrrr!": nothing tells where the
  badge is, and no hint for swimming. `?cards=all` gives the badge. Her clip `probe`; `PROBE` in the
  config; the ship scene's `coldRim`, `coldProbe`, `coldWater`, `tremble`; `region6.cold`.
- **Below deck 4 only deck 3's crew corridor is played** (Decided): NCL's plan names one place on
  deck 3, the Medical Center, just aft of the forward stairs: the corridor is there, 82 to 98 m,
  under deck 4's cabins between the forward and the midship stairs (`CREW_DECK` in
  `tools/ship_layout.py`). Bow to stern: the fire point (hose cabinet, extinguisher), **the Medical
  Center's door** with its plaque, a first-aid cabinet and a seat to wait on, the crew's notice
  board, **the door marked CREW** (her cabin, a room she can go into: patterned wallpaper, a desk
  under a mirror, a porthole, her bed, for one, and over it a picture of Bumbot lying by a bowl of
  fruit, made from the user's own photo of him (one of the pictures since 2026-12-09, `pic_crewcabin`: E opens the photo, §6.1.11); its door is the first checkpoint, lit from the
  start), a clock and the water cooler, the way out's sign, **the service ladder's door** (an
  escape trunk, decks 3 and 4) and the deck's plaque. It is a working corridor, plainer than the
  guests' decks: painted panels over a green dado, a steel handrail, a pipe, the fire main and a
  cable tray under the deck above, tube lights, vinyl on the floor. A bulkhead closes each end, and
  the forward stairs and lifts do not come down to it: the ladder is the only way up. The rest of
  deck 3 stays closed, and shows at the bottom of the screen when she is on deck 4, as it naturally
  would. There are no other crew or engine decks to explore.
- **The Medical Center is a room she can go into** (Decided, the user, 2026-12-07; built the same day,
  `docs/plan-the-rest.md` §7j): a modern cruise ship's medical bay, not a clinic, with nobody in it. Bow to stern: a
  counter, a couch under a porthole with the live sea in it, a scale, the door, a desk with a bell, an eye chart. It runs
  80.8 to 88.8 m, a little past the corridor's forward bulkhead, clear of her cabin. Three moments by E with empty
  hands, again at every E, each a secret since 2026-12-13 (§6.1.11, 29 to 31): **the bell** (a notice over it says RING FOR NURSE: she rings, waits,
  looks round, nobody comes, she shrugs), **the eye chart** (her back to us, a hand at the back of her head, then she
  turns and shrugs; its letters are plain until the user gives others), **the scale** (she steps on and leans in to read
  it; its needle starts at the bottom left and swings further the more tangerines she carries). On the counter, from the
  start until the stage manager has his pills, **a strip of tablets** for her pocket: the second answer to his wish
  (§6.1.3, region 3).
- **The map builder places venues by their real position** along the ship, deck by deck, from a
  list (`tools/ship_layout.py`).

![The ship from the side, bow on the left](docs/ship-profile.svg)

The schematic is drawn from `tools/ship_layout.py` (`python tools/draw_ship_profile.py`), the same
list the map builder reads: edit positions there, not in this picture. Spans are approximate,
true to the order and rough size of things on the real ship.

**The real ship's look** (Decided): **authenticity first**; the ship should look and
feel like the Norwegian Sun as the user saw her in **summer 2026**. **The user's own photos come
first**: 64 of them, named by what they show, in the git-ignored `reference/photos/` (HEIC; small
JPEG copies in `reference/photos/small/`). Never commit them, and never upload ones with people in
them to an art tool. Public galleries
([Cruise Deck Plans](https://www.cruisedeckplans.com/ships/pictures.php?ship=Norwegian-Sun), 2015 to
2023; they may mix in the sister ship, Norwegian Sky) only fill gaps, where they agree with hers.

From her photos:

- **Cabin corridors** (`corridor`): light, not dark. Cream walls, a white panelled ceiling with
  round downlights, a wooden handrail along the wall, framed pictures. **Cabin doors: terracotta
  wood** (orange-brown) in a wood frame, a brass key-card lock and lever, a small number plate
  (e.g. 8259). **Carpet: blue-grey with a white wave pattern.** Occasional framed pictures on the
  walls. **Most cabin doors are plain; a few carry vacation stickers**, different on each door.
- **Modern corridors near the lounges** (`corridor_near_bliss_lounge`): grey 3D-geometric
  wallpaper, black door frames and trim, dark carpet with grey and white dots, large framed art.
- **Crew area** (`view_via_an_open_door_into_the_crew_area`): white steel walls, pipes and ducts
  on the ceiling, fluorescent tubes, a **blue speckled floor**, hard hats on hooks, a steel
  watertight door. Crew doors are plain white steel.
- **Doors to the open deck** (`doors_to_outside_deck`): varnished wood with a round porthole, a
  yellow-and-black striped sill, a "WATCH YOUR STEP" sign.
- **Promenade, deck 6** (`deck_6_promenade`): **tan non-skid deck with blue WALKING / JOGGING
  markings** and arrows. White railings and stanchions; orange life rings hung on the railing;
  green assembly station signs. **White lifeboats hang overhead** on white davits, "NORWEGIAN
  SUN" on their hulls; white steel frames and ceiling.
- **Elevator lobbies** (`deck_6_elevators_on_the_left`, `deck_8_elevators`): mahogany panelling,
  **bronze-toned elevator doors**, a deck number lit above each, a cream panelled ceiling with
  downlights. Deck 6: purple-navy carpet with a gold pattern. Stair cores: blue carpet with a
  diamond pattern, brass handrails on dark wood (`stairs_aft`).
- **Bars and lounges:** Windjammer Bar: dark mahogany, coffered ceiling, brass lamps, **tufted
  teal-green leather club chairs**, tan leather bar stools, a ship model in a glass case (public
  photos agree). Library: dark wood shelves, a red-and-cream patterned carpet. Bliss: dark, a
  dotted carpet, a wooden dance floor. Spinnaker Lounge: cream armchairs with dark wood arms,
  tall windows.

**The outer shell (Decided):** the ship is seen **from outside**: an
off-white shell (plating `#e8eaec`, mostly white, a little grey) over every deck, its outline from
NCL's profile and the user's photos, with no square corners. **The deck she is on is cut away**
along its whole indoor length, like a cut-out in the wall; every other deck shows the outside.
**On the stairs and in the elevators one deck is lit at a time, the rest dark, and the light goes from one to the next
in 0.45 s by the dim alone** (the user, 2026-12-17: the ship's side coming and going over her at every deck was "too
much going on"; `DECK_SHIFT` in `src/config.js`). On stairs the camera stays on her deck until her head has gone through
its ceiling (down: through its floor), then goes over with the light, and she comes up out of the next deck's floor. In
an elevator the doors shut, the deck goes dark, the decks passed stay dark and hers lights up as the car comes to it; the
glass ones light each deck they pass, since she is seen in them. In an escape trunk the light and the camera go over half
way between two decks, where no door shows her; a deck it passes with no door on it stays dark, the camera going on with
her. The two ladders between decks inside (the bridge's hatch, the funnel's) lead out into the open: the side closes once,
at the top. **The camera is at one height over every floor she stands on, however she came there** (the user, 2026-12-17;
`CAMERA` in `src/config.js`): where a jump leaves it; in the air it lets her go a little before it follows. The cut-away eases
when she lands on another deck. The ship's very front and back always show the wall: every
indoor deck end stops short of the hull (2.7 m of structure, `STRUCTURE_COLS`), the cut's edge a
little shaded. **The cut-out's edges are in shadow**: a soft dark gradient inside the opening
wherever the shell goes on, deepest under the deck above, fading in with the cut (`CUT_SHADOW` in
`src/config.js`); no hard line.
**Around the deck she is on, the rest of the world is dimmed** (Decided), as
round a room she is in (`ROOM_DIM`): the other decks, the sky and the sea, and the walls at the
deck's own ends, doorway walls included. **Out in the open nothing is dimmed**: wherever no ship's
side stands beside her at that deck's height (the bow's mooring deck, the terraces, the open parts
of decks 11 and 12, the pools), and on the promenade and in the outside view (O). It fades as she
comes out from behind a wall, and never falls on her on stairs.
Where a deck ends in the ship's wall, a 32 px strip of that wall is drawn over her (`END_COVER`),
so running into it she goes behind it; no window straddles or crowds the cut's edge, a cabin's
pair of windows both or neither.
No line along each deck's floor and no rounded corner tiles on the shell (they read as stray
marks); all round windows (deck 5's and the lower hull's, in line) are 24 px across, every 160 px
(`PORTHOLE_R`, `PORTHOLE_PITCH`).
- **The shell's outline:** the `exterior` tile layer, `EXT` tiles cut, `EXT_FIXED` never
  (`updateCutaway` in the scene); where a deck steps back by up to 8 m the shell slopes across the
  step (`shell_slopes`), so the bow's superstructure front (`FRONT_WALL`) and the stern's tiers run
  smoothly; **two crew decks of hull (1-2) show above the waterline** (`HULL_DECKS_BELOW`), so the
  ship is ~7.6 times as long as tall, near the profile's 7.8; **under deck 3's floor the transom
  curves forward down to the waterline** (a counter, as in the side photo: plumb at its top, raking
  in more toward the water; `COUNTER`, `stern_x` in the map builder).
- **The details on the shell** (`shell_details`): round portholes on the lower hull, a navy
  waterline band, square windows on the cabin decks, balconies on decks 8-10 midships and aft, big
  windows on the public rooms, the bridge's window band, the white bulwark and glass windscreen on
  the open parts of decks 11-12 (**deck 12's by the kids' pool and along the sun deck and the court is a tall glass wall, on its
  far side too**, the user's photo, 2026-12-14: 96 px, posts every 96 px in line with deck 11's, `GLASS_WALL_12`), the roof's edge, the navy funnel with its grille, the white mast,
  three radar domes.
- **Deck 6's promenade, two routes (Decided):** along deck 6 she can walk **inside** (the rooms,
  cut away as on any deck) **or outside on the promenade**, switching through varnished doors with
  porthole windows (the user's `doors_to_outside_deck`): **E** at a door, a quick fade. On the
  promenade the rooms are hidden and nothing on the deck is cut away (`route`, "inside" or
  "promenade"); the rooms' stairs, elevators, trunks and ladders are out of reach. **The promenade
  is two decks tall**: white columns between bays, **the lifeboats hanging high up** (deck 7's
  level), a beige deck strip, a white railing with a mahogany handrail and life rings in front of
  her. Its fore and aft parts are enclosed by a wall with **large glassless window openings**, rounded, steel-edged, each
  with its sill, drawn in front of her, so she is partly concealed there (a sill hiding her legs). **Overhauled
  2026-12-17 after the user's photos** (`tools/build_promenade.py`): the walkway a steel edge on brackets with the crew's
  white railing; white davits standing on the deck under the big boats' hooks; tall windows two decks high, oval portholes,
  assembly stations' signs, life rafts' racks on the walkway, hose boxes; ladders of steel with yellow grips. Its ends are
  closed: back in only through the doors. Its span, enclosed ends and doors: `PROMENADE` in
  `tools/ship_layout.py`. Only a few windows on the promenade's wall, none on deck 7 where the
  boats hang; deck 5's windows there are round. `?at=promenade` starts on it, `?at=library` inside.
- **Lifeboats:** as the real ones (the user's photos), a **red-orange canopy roof over a white
  hull**, hanging from white davits; generated on their old outlines (2026-12-17, `tools/build_promenade.py`), every red
  lifeboat in one design (round windows, the boarding hatch's outline), numbered 1, 3, 5, 7, 9 from the bow (5 the one she
  climbs into), about five times her height; the two white tenders and the two orange rescue boats likewise. They hang at
  deck 7's level from the davits (the rescue boats from the deck over them), and fade when she is inside deck 6 or 7.
- **The sun livery** is the real one: generated with PixelLab from the user's side photo, centred
  about 40 m from the bow on deck 6, its ribbons running aft to about 142 m (`tools/build_livery.py`).
  **The user's own touches to it go into `assets/source/livery/livery-by-hand.png`**, a hand-edited
  copy of `livery.png` that the map builder uses in its place while it is there.
- **The side is flat** (the user, 2026-12-17, of its seams and plates' joints: "They make the ship look somewhat like a
  building", "Looks like bricks"; they had been there since step 11): no seams, no joints, only broad patches a shade
  lighter or darker, hardly seen, over the livery too; shade under the forecastle and the roofs; faint streaks under some
  portholes, under the scuppers along the promenade's foot and the outlets low on the hull, faint rust under the sills of
  the promenade's walled ends; a dull band over the boot topping; two shell doors on deck 3, the draught marks, the bow
  thrusters' marks, the load line. Painted by rules (`tools/shell_paint.py`) and cut into the map's tiles.

### 5.4 Scale

**Decided:**

- The ship has the **real Norwegian Sun's dimensions**, at one uniform scale.
- **The screen shows** her in the middle, the deck she is on, and a small part of the deck above and
  the deck below, where they exist.

That works out to:

- One deck (~3 m real) = **144px** at the 480×270 internal resolution, about 53% of the screen
  height, so the deck above and below still show at the edges.
- So 48px per metre, and the 258 m ship is **~12,400px long**, about **26 screen widths** per
  full-length deck. Including hull and funnel, it is roughly 2,900px tall.
- She is drawn at about **three quarters of true scale** against the ship, so a deck's ceiling sits
  at about 2.2× her height: close enough to feel like a ship's corridor, with room left to jump. (A
  first try at half scale made the decks feel like halls.)
- **Everything human-sized is sized to her, never to the ship**: doors (~1.25× her height), furniture,
  railings, counters, signs. Sizing some props to the ship and others to her made a gangway door
  twice the height of the crew cabin door beside it. The ship's overall dimensions stay real.

### 5.5 Checkpoints

**Decided:**

- **One checkpoint, the lamp she passed last:** "She only has one checkpoint active, where she
  actually respawns. She does not respawn at more than one place, the place is always
  deterministically defined." Every lamp she passes becomes her checkpoint: it lights and the one
  before goes out (its door shut again, its lamp dark). **While she carries a load, a lamp does
  nothing**, and her checkpoint stays the one she had before she took the load ("to reduce the need
  to walk all the way back to the load in order to pick it up again"); free of it (handed, set down,
  spilt), the next lamp she passes is hers, the one she stands at too. A lamp the story lights is
  hers the same way (her crew cabin's at the start, the galley's as near-catch 1 ends, the technical
  door's as the engineer unhooks his chain). After a hit she always comes back there, wherever she
  was hit; only the bow keeps its own way back (`respawnFor`). In the code: `reachCheckpoint`,
  `darkCheckpoint`, `checkpoint()` in the ship scene, `save.lastCheckpoint`; the `checkpoints`
  playtest. Where the lamps are: `CHECKPOINTS` in `tools/population.py` and the rooms' own doors.
- **Out of her door after a respawn, 2 s when nothing touches her:** her picture blinks between her
  own tone and half see-through (`POCKET.respawnMs`, `respawnBlink`; the same `safeUntil` as a
  gull's take).
- **A checkpoint is a door with a green lamp over it**, and when she comes back after a scare she
  **steps out of that door**. **The door is its place's own** (padded theatre doors, burgundy in the
  foyer and navy in the Arcade; dark wood ones, walnut in the Library and mahogany at Cagney's; the white crew door in corridors and lobbies; the pool's hut; over a trunk's own door, above
  its arrows); the green lamp over it is what says checkpoint everywhere.
- **An activated checkpoint must be obvious** from across the deck, not a small indicator: the door
  stands ajar with its own lit twin (`tools/build_checkpoint_doors.py`) and the green lamp above it
  glows. Activating one gives a short burst of light and a chime.
- **A checkpoint stays only if a scare sends her back to it, and taking it away would cost her
  hazards to do again**, not only an empty walk: none inside a run of hazards, none on a calm
  stretch. The funnel's top has none: a scare on its stairway or its top brings her back at the
  technical door, the climb again.
- A scare keeps everything collected (cards, keys, opened doors). Only her position resets. Unlimited.
- The game **saves at each checkpoint** (in the browser), so she can close it and continue later.
  **Off while the game is built:** every load is a new game (`DEV_FRESH` in `src/config.js`; `?real`
  keeps the save), switched on before the gift (`docs/plan-the-rest.md` §10).

### 5.6 Scares (instead of death)

**Decided:** there is **no death and no death animation**, anywhere. One hit is still one failure,
which keeps the challenge, but it plays as a scare:

| What happens | What she does |
|---|---|
| Touches an enemy or a hidden trap | **A mishap of that obstacle's own** (`docs/plan-three-uses.md` §1.6): which one is read from the side of her it is on and from who was moving, she or it (into the porter's cart, she goes over it; it pushes into her as she stands facing it, she sits down; it reaches her back, she sits into the luggage). Then the fade and her checkpoint. During it the keys do nothing; a hit in the air plays it when she lands. At a "Do Not Disturb" door she covers her eyes, blushing, and tiptoes off (gag 23); on an occupied balcony the same, to its partition (gag 24). A slow thing she stands looking at (a paper sliding at her shoe, the suitcase rolling at her) does not knock her over. |
| Falls **one deck** | Nothing. She lands and carries on. |
| Falls **further than one deck** | The camera **stops following** once she passes one deck, and she drops out of the bottom of the screen, as Bumbot does. |
| Falls **overboard** | No drowning. A splash, then she bobs up **smiling in a life ring, waving one hand**, for about a second. |

Then she steps out of her checkpoint's door, the lamp she passed last (§5.5).

Every hazard, its scenarios, its gag, its sounds and the playtests that check it are one table,
`docs/population.md` §2.9. A gag has sounds of its own on its clips' frames (`GAGS[...].sounds`); the
`mishaps` playtest makes each hit through the thing's own code.

**In a lunge** (§3.2) nothing frightens her by contact, for its second and a
breath after: she is through. Falls and the sea are what they are. Her own cry at a "Do Not
Disturb" door is no contact: that fright stands, lunge or not.

**A gull that comes down on her** (the pocket, §3.2) takes a tangerine and is gone with it, and she
keeps her place (she ducks). Every other hit is its gag and her checkpoint, whatever she carries.
Falls and the sea are never forgiven.

The word is **"scare"**, never "death", on screen and in the code alike.

### 5.7 Areas

The ship's areas and what is in each are the regions of §6.1.3 and the venues of `tools/ship_layout.py`;
every person, hazard and thing in them is placed in `docs/population.md`.

### 5.8 Enemies, hazards and other people

**Decided:**

- **Passengers in her way bounce her; deck 11's buffet queue alone only holds her back.** Run
  into, it is her gag and her checkpoint: head-on into one walking at her she is spun like a top (9a), into one
  standing or into a back she bounces off and sits (10f). Only when she comes at them: one who walks at her standing
  still stops and turns; no bump in her first second out of a door. With a load in her hands, or at her cry, they turn
  their backs and let her by. One stopped at a picture with their back to us is out of her way.
  **Whoever is not in her way is washed as the props where they stand are** (the nearest washed prop
  on their floor, a guest cabin corridor's doors, the place's level; in a room the room's; nothing in
  La Cucina, Bliss and Cagney's, whose props keep their own colours); in full colour are those her
  body meets while they are in her way, those she has business with, and the rival. Someone getting
  out of her way (at a picture, at a table, stood aside) is washed over a fifth of a second
  (`restPeople` in `src/highlight.js`).
  **Those who stand in her way** are standing lines who bounce her (10f), are cleared over the head
  and turn their backs to a load: on deck 5 the photographer and the lady he photographs (by the session's screen, once the atrium's stairs are open),
  the Seven Seas' host, the wife and the clerk at Restaurant Reservations (one hop over the two); on
  deck 4 the lady in her bathrobe; the two paper rounds' stewards on the forward corridor. Left as
  they were: the boy with the remote (his car passes in front of him) and La Cucina's waiter. The
  other decks follow, deck by deck (`docs/plan-the-rest.md` §7f).
- **On the ship:** seagulls, a kid with a water pistol, robot vacuum cleaners, the porter's luggage
  cart, a delivery robot, a jogger on the promenade, a waiter with a tray, an old lady guarding her
  sunbed, and many more; with **hidden traps** alongside the visible hazards (a floor hatch that
  opens, a slippery wet patch, a towel stack that collapses, a sprinkler that triggers). Each, with
  what its hit does, its sounds and its checks: `docs/population.md` §2.9; where each stands and why:
  §6.1.6, §6.1.7 and `docs/plan-the-rest.md` §7f (every long run has its obstacles, and every end a
  purpose).
- The wet patch is **fair but hidden**: a "wet floor" sign stands among the background props,
  washed as they are, so it is just one of them unless she is paying attention.
- **Passengers and machinery are the obstacles.** No crew member hunts or scares her: the security
  officer is her comic rival, a cat-hunter whose blunders open the ship; crew at work may stand in
  her way as the passengers do (the paper rounds' stewards, above; the cleaner did until 2026-12-18, she is on the midship stairs since).
- **"Washie, washie, happy, happy!"** (built 2026-12-14): the crewman with the sanitizer at the Garden Café's door from the pool deck (at its
  aft door, his real place, until the room was mirrored the same day, so that she meets him coming in), the
  user's and the player's own joke: their first meeting, the duet, a tangerine washed, his song over her idles after; heard
  aloud once as she comes near, from the user's own recording of how he sang it. No
  obstacle: `src/world/washie.js`, `docs/plan-the-rest.md` §7g.
- **Secrets** exist: §6.1.11.

---

## 6. Progression

### 6.1 The plan (Decided, 2026-11-10)

The plan the game is built from (how it came about: `docs/progress-decisions.md`, at its start). The user steers and
can overrule any item; what then changes is recorded here. The maps come from `python tools/draw_regions.py` (after
`python tools/render_ship.py`). **Every entity in place, with its position and behaviour, is in
`docs/population.md`**: where it is finer than this section, it is the later word. The way through alone, step by
step: `docs/progression.md`.

#### 6.1.1 The premise (never stated on screen)

A stowaway cat has been spotted at sea. The ship's **security officer**, a clumsy man with a net and a
pet carrier, has the ship in a soft lockdown for his search: he stands on the guest stairs himself,
looking up them, while the crew go about by their own ways, each department's card opening its own.
Bumbusik is crew, doing her colleagues' rounds for them, and she wants the cat for herself.
**Every way on into the ship is a crew way** (a card, a trunk, a pantry), **a cat way** (a door he
leaves open, a hatch he trips) **or an outside way** (the balconies, the boats); **the guest stairs
catch up behind her** and reopen as shortcuts as the ship goes on with its day. The security officer
is her comic rival: his blunders open the ship, and at the end his card is the master key.

Two more threads run through the ship. **She reads whenever she can:** the library's lost books are
scattered over the ship, and bringing them home, one by one, is her own quiet game inside the game
(§6.1.2). **Her husband is aboard as a guest**, at his table by the ice cream machine at the Great
Outdoors, where he was in real life; the machine is his, and it has its own mechanics (§6.1.3,
region 6). At the very end he is in the cabin when she brings the cat home.

#### 6.1.2 The rules of the world

**The four kinds of lock:**

| Kind | How it reads | The rule |
|---|---|---|
| **Department cards** | A coloured reader on a crew way: a crew door, a crew trunk, a crew room | Deck (blue), Entertainment (red), Housekeeping (green), Officer's (gold). Each opens things on several decks (§6.1.5). The Officer's card opens every reader. **Public stairs and public doors are never card-locked** (the user, 2026-11-11: a fire door can't appear on a public staircase, and an escape route never locks): they are roped off by people or the ship's routine (below). A card door may open freely from one side (the officers' corridors from inside). **Fire-exit doors** with a push bar on one side only are the one-way doors (docs/plan-three-uses.md, step 4a: shut, seen edge on, the bar's end and a door closer on the free side, nothing on the other; open, the leaf with a plain steel push bar across it; it swings away from its free side, as it is pushed; once she has come through from its free side it stays propped open for good, so it never opens from its plain side) |
| **New ways to move** | A pickup, each explained once the first time it is hers | Five, through the game: the lunge (region 1; the cry is hers from the start), the Gdańsk winter swimmers' badge (2: no swimming without it, 2026-12-03), crawling (4), grip socks (6), the parasol (8). Each makes old places new, and each tames a hazard (§6.1.7) |
| **Bumbot changes the ship** | A scripted scene | The doors he leaves open, the pool he drains, the alarm he trips (§6.1.8) |
| **People and the ship's routine** | A person, a crowd or a thing on a flight; the older ones with a rope and a sign, the newer on the steps themselves with neither (the user, 2026-12-17: `docs/plan-the-rest.md` §7l) | A cleaner mopping, a photographer, a carpet being relaid, a sofa stuck on the stairs, a carpenter and his loose wall panel, a crowd of fans, a wedding party. Each block lifts on an event: the next region opening, or an errand done. The flight then stays open: that is how the guest stairs become shortcuts (§6.1.4) |

**Carrying.** Two classes of thing. **Pocket items** (cards, books, the Medical Center's strip of tablets) have no rules. **Trays**
(a lunch, a cone, a coffee, a cocktail, a cake box, the ice cream mix's canister, the stage manager's pills, the
bottle alone in her hands) follow tray rules:
**stairs and elevators only** (no ladders, trunks, crawling, swimming or the dash), **a low
hop instead of a jump**, and **a hit from a hazard or a person is a spill**: its things are set down on the floor
by their height, and only a floor tray plays its gag as well (the user, 2026-11-19, 2026-11-23). She fetches
another from the same place, which always has more. Some trays **melt or cool** (a
bar under her) so her fastest known route is the test. E hands the thing over. Her hands full show
in her sprite.

**The bar of what runs out (Decided, the user, 2026-12-07):** the ice cream's, the coffee's, the tea's and the wedding cake's
(how steady it stands) is under her, in the dark of the deck below, in a holder made of the thing itself, whole at the right
end, melted, frozen or crumbling at the left, where it runs out to. A drink's colour goes from hot to cold, the ice
cream's from cold to hot, the cake's from green through yellow to red.

**The HUD's utilities (Decided, the user, 2026-11-26):** the grip socks and the parasol show at the HUD's top right
once hers, from the right in the order she gets them, each popping in as its close-up closes; their pictures are the
user's own Paint files (`assets/source/hud/socks-by-hand.png`, `parasol-by-hand.png`). **The strip of tablets shows there
too while it is in her pocket** (Decided, the user, 2026-12-07: "it has to be shown somehow, that we're carrying it"),
left of the utilities, so that nothing moves when she gives it away.

**Books (her own thread).** Fifteen books are out on the ship, each in a place and a
situation of its own (the list is below; the titles are the user's: real books she loves). A book
is a pocket item; the HUD counts the ones she carries. **The library's return trolley** takes them
(E), and **the librarian shelves each one into its gap** on the shelf behind her desk, so the shelf
shows how far the collection is. **Reading (Decided, the user, 2026-11-21; built):** E at any of the
Library's seven armchairs or on her bed in cabin 8206 sits her down (facing us in an armchair, up against the
pillows on the bed); **the books she carries show in a row** over a soft dark backdrop, in the order she got them;
← and → choose, E reads, Esc gets her up; **↓ shows the chosen book's cover** as when she got it, the row hidden, and a
direction or Esc brings the row back on the same book (the user, 2026-11-28; given back ones too). **The page is the
book's real first page**: its opening, readable, in its own language and script, whole sentences covering the page
("Text only for all the books"). Any book she carries, as often as she likes; a hint says how, once. **The row shows
every book she has found** (the user, 2026-11-22), a book she has given back greyed with a green check stamp and
RETURNED beside its title, not to be read; the HUD's count never goes down. **At the return trolley** with more than
one book on her the row opens and she chooses which goes back, one at a time, until none is left or she keeps the
rest. **The reading nook:** when all fourteen are shelved, E at the odd book
on the bookcase's top shelf: it tips and clicks, the bookcase shudders with puffs of dust at both its sides and slides
to the right behind its neighbour (the screen still), leaving the nook's entrance, a wooden casing round a washed view
of its lamp and armchair. Inside: the armchair, where **all fifteen books are hers to read again**, a lamp, a
porthole, a picture of a black cat asleep on a book, and a photo slot, her own armchair at home (the user's photo).

**The books' titles and where they show (Decided, the user, 2026-11-18; built 2026-11-22).** Their titles are real
books of hers, read off photos of her bookshelf (`reference/photos/Books/`, git-ignored). **Each is written in its own
language and script**, whatever the game's language, with its author. A title shows **when she gets a book** (picked
up, or handed to her as thanks): the screen is dimmed slightly and **the book's cover is shown in the centre of the
screen, its title and author on it**, until a key is pressed; each cover is made from her own copy's
(`tools/build_covers.py`), so that they all look different. In the reading row ↓ shows it again (above). A naming,
not a hint (§7.1).

| Book | Title | Author | Where it is found |
|---|---|---|---|
| 1 | Atomic Habits | James Clear | Her husband's, at the table (since 2026-11-23, the user's swap with 6) |
| 2 | Harry Potter and the Chamber of Secrets | J.K. Rowling | The lifeboat |
| 3 | Танґо смерті | Юрій Винничук | The dancers' dressing room |
| 4 | Unexpected Lessons in Love | Lucy Dillon | The honeymoon couple's thanks |
| 5 | Її війна | Євгенія Подобна | **Her own, on the bed in cabin 8206 (the user)** |
| 6 | Harry Potter and the Philosopher's Stone | J.K. Rowling | Deck 5, the shore excursions' brochure stand, its bottom row's middle pocket (2026-11-23, the user; the Atrium Café's table turned down) |
| 7 | Понаїхали | Артем Чапай | The balcony guest's thanks |
| 8 | Niebieskie nitki | Małgorzata Gutowska-Adamczyk | The old lady's thanks for her mojito; left on her lounger after the horn if she never had one (2026-12-14) |
| 9 | Двор | Аркадий Львов | The engineer's, at the funnel's top |
| 10 | Боря, выйди с моря | Рафаил Гругман | The captain's, on the bridge's chart table |
| 11 | נערה במעיל כחול | מוניקה הסה | The boat walkway's end, beyond the boat drill |
| 12 | Poczwarka | Dorota Terakowska | Deck 8 midships, the thanks for the flowers |
| 13 | Daughters of Warsaw | Maria Frances | Deck 10 midships, the thanks for the tea |
| 14 | Pachinko | Min Jin Lee | Deck 9 forward, the end of the officers' corridor |
| 15 | Diary of a Wimpy Kid | Jeff Kinney | Splash Academy's bookshelf, on the way home with Bumbot in her arms (2026-11-27; its cover and text the user's copy, 2026-11-28) |

The titles are the user's ("The order is random"); **which title lies where is Decided** (proposed by what each name
fits: the tango with the dancers, the sea with the captain, the chamber of secrets in the hidden lifeboat; the user,
2026-11-18: "Good"). Book 11's author is written as on her Hebrew copy (the user gave the spelling).

**Ice cream (his machine).** The soft serve machine at the Great Outdoors' entrance is worked by her:
she crouches with a cone in her hands, **hold E and the swirl grows; release in the green band** for a perfect cone; early (or at
once) and she looks into it, puzzled, and drops it, the coffee's cup the same (the user, 2026-12-19); in the red (or filled to the top) and it topples onto the deck, ice cream first; the gull pulls the cone out of
its splat. **The machine's bar and the coffee station's are the same** (Decided, the user, 2026-12-07): grey, green, red,
28/6/6 px. A cone is a melting tray (about 45 seconds). It is
empty until the mix's canister is fetched from the Garden Café's cold room and poured in, once, before the first cone
(region 6; the user, 2026-12-17): E at it shows the can in its bubble; from then on it never runs out, and her husband keeps it. E with a cone
(or the old lady's mojito, 2026-12-19) and nothing there to use it on tosses it down; the mix's can goes back on its shelf by E there. **A cone is gull bait:** a diving gull takes
the cone and leaves her be.

**People.** Fellow crew are friendly and never scare her. Passengers and machinery are the
obstacles, and **a passenger who is a hazard can become an errand-giver**: service is a crew member's
superpower. A person, hazard or idea may be met again, never one right after the other (the user, 2026-11-21: §5.8,
`docs/plan-the-rest.md` §7f). Every request is **a speech
bubble with a pictogram** (a tray, a cup, a pill bottle, a cake, a canister), never words, so the goal
is never stated and nothing needs translating. People stand or walk where they plausibly would;
blocks on flights have a rope and a sign until each is gone over (`docs/plan-the-rest.md` §7l): then who or what is on the
steps says why, with neither. On a blocked way ↑ or ↓ still held from a climb only stops her at that deck; her shrug is for
the key pressed there (the user, 2026-12-17).

**Hazards.** Every hazard has **a tell** (a handle turning before a door
swings, a wet-floor sign in the muted background), **a response** (jump, wait, crawl, go round) and
**a verb that tames it** on the way back (§6.1.7). One hit is a scare that fits what got her (§5.6).
The long cabin corridors are where risk lives: a gauntlet of a few hazards between two checkpoints.

**Checkpoints.** One, the lamp she passed last: the rule and every place are in §5.5.

**The lunge and the tangerines (Decided; the lunge since 2026-11-15, §3.2).** The cry is hers from
the start; the lunge is **learned, not given**: at her first sight of Bumbot she screams
"Кісюнічка!!!", and from then on D lunges with the cry, one tangerine each, as §3.2 says (what it does to each
hazard is there too). It is **never required**: breakables (stacked
luggage, stacked deck chairs, crates, a piñata) hide shortcuts and secrets, never
the way on. **58 tangerines** are on the ship, each where food plausibly is (§6.3), three of them a person's thanks (the old
lady's two; since 2026-12-13 one out of cabin 9245's door for the pillows);
scarce enough that each one counts. Since 2026-12-13 one more for each towel animal she folds (deck 10 aft, one until her
next respawn), so their number has no limit and the count never says "of" (the user; §6.3).

**The glass elevators' panels are the progress meter:** each lights the decks she can reach (none in region 1, since
2026-12-11: they start at deck 6; 6-7 in region 2; 6-10 from region 4). The cores' elevators do the same (4-5, then 4-7, 4-10, 4-11,
4-12). An elevator never opens onto a place she can't reach yet (§5.1).

**Hidden pictures** (§6.4's hidden extras, the user's photos) get **slots**: six, a framed picture in a hidden
place that E opens full screen (§6.1.11).

#### 6.1.3 The regions and the order they open in

![The ship's regions](docs/ship-regions.png)
![The order the ship opens up](docs/ship-unlock-order.png)

| Step | Region | What it covers | What opens it | The verb it gives | Bumbot |
|---|---|---|---|---|---|
| 1 | Lower ship | Decks 4 and 5, deck 3's crew corridor | The start, at her crew cabin's door on deck 3 | The dash | Eating the officer's lunch at the Seven Seas: near-catch 1 |
| 2 | Atrium + promenade | Deck 6 from the bow to the Library, the promenade, the atrium on 6-7, the boat walkway's gate | The Deck card, on the midships crew trunk up into Bliss | Swimming: the Gdańsk winter swimmers' badge, at the promenade's binoculars (2026-12-03) | Rides the glass elevator up where she can't; in the Library, near-catch 2: asleep on the return trolley, he bolts through a roped-off door and leaves it open |
| 3 | Showtime | The theatre, its balcony, deck 7 from Magnum's to the Arcade | The door he left open | | On stage in the spotlight: near-catch 3, the rival on the lamp, he up the fly rope |
| 4 | Housekeeping | Deck 9 midships round the linen room, the atrium's walks and midship lobbies on 8-10 | The Entertainment card, on the crew trunk from Bliss up to deck 9 | Crawling, at the children's fort (pushing a cart is nothing to learn: two in the game, both hers to push from the start; the user, 2026-12-13) | Asleep on the linen room's shelf: near-catch 4, into the vent, the cart's pillows scattered |
| 5 | Deck 8 forward | Deck 8 forward of the atrium, cabin 8206 | The ventilation shaft from the linen room, dropping her past the corridor's shut door | | (A glimpse, planned: his tail up the forward stairs) |
| 6 | Lido | Deck 11 from the forward lobby aft: gym, pool deck, Garden Café, Great Outdoors and his ice cream machine | The forward stairs on up from deck 8 | Grip socks (climbs: a balcony's partition, the sun cover's posts) | Fishing at the pool: near-catch 5, he falls in and drains it; the hatch into deck 10 |
| 7 | Outside | The balconies of decks 8-10, the boat walkway, the hallways inside | Grip socks, out through the balcony cabin on deck 9 or up from the boat walkway | | A glimpse: swiping at a gull on a rail a deck up |
| 8 | Top deck + funnel | Deck 12 from Champs aft, the roof, the funnel's stairway and top | Grip socks: up a post of the Great Outdoors' sun cover (↑ and Space) and along it to deck 12's aft terrace | The parasol (a glide) | On the horn's top bar; at her pull on its cord he bolts for the bow |
| 9 | The bow | Deck 12 forward (chapel, kids' pool, Spinnaker), the spa, the officers' cabins, the bridge, the kids' clubs | The wedding cake clears deck 12's forward lobby; the Officer's card opens the gold doors down the bow | | On the bridge: near-catch 6, the rival hits the alarm, the hatch opens |
| 10 | Sunset | The balcony forward of the spa, the air, the mooring deck, the tip of the bow | The hatch | | The catch |

Wide in the middle: region 6 opens regions 7 and 8 at once; **region 7 is optional** for the finish
(its hallways are the fast way fore and aft, and its cat glimpse, guest, book and secrets are the
lure). Everything else is in order. Each region below: what it covers, the way in, its blocks, the
people, the hazards, the cat beat, its book, the shortcuts it opens and its secrets (the checkpoints: §5.5).
Positions are in metres from the bow and approximate; the build sets them exactly.

**Region 1: Lower ship (decks 4 and 5).**

- **The way in:** the start, at her crew cabin's door on deck 3 (90 m), and up the service
  ladder (95.6 m) to deck 4; forward through the stair lobby to the gangway (67 m), the shell
  door shut.
- **The errand:** the **gangway officer** at his post by the shell door can't leave it; his bubble
  shows a tray. His lunch waits at the pass by the Seven Seas' crew door (deck 5 aft, 250 m). **Near-catch 1**
  (remade 2026-11-24, the user's; `docs/near-catch-1-remake-log.md`): the pass is a serving counter by the galley's
  door (a walnut one, generated), Bumbot on it at a plate of the lunch, the fruit bowl on its forward end, a covered
  lunch beside him from the start. 110 px from him she stops and cries, and after a little pause dashes at him ("She
  has to learn the dash here"); he looks back, turns and bolts along the counter behind her into the bowl, which falls
  off the end, its three tangerines rolling out; he leaps down and is off through the restaurant; she turns after
  him, shrugs, and is free, one plate: "D to dash", under it "Costs a tangerine" (the user, 2026-12-17). Held 2.4 s.
  She takes the covered tray off the counter (one tray: gone from it while she has it, a fresh one there if she spills
  it, none once he has his) and carries it the length of deck 5 to the forward stairs and down to the gangway (or down
  the midship stairs and along deck 4's forward half; deck 4's whole length is cut for a load by the feather's laundry
  cart at 145 m, two pillows there which a load hops): the first carry, under tray rules. **Deck 5 is filled**
  (part 11's third round, `docs/plan-the-rest.md` §7f): a guest's cabin bag between the cafe's tables (84.6 m; a hop),
  the photo session at the atrium's staircase (made over 2026-12-12, the user, with the double staircase: while its
  stairs are shut the photographer stands on the staircase's forward arm and the wedding's bride on its aft one, his
  camera's flash going off every 6 s only to be seen, and the session's screen with its two flashes stands idle forward
  of the staircase, 88.375 m; once they are open nobody is on the staircase, he stands forward of the screen and the old
  lady aft of it, both in her way, and in front of the screen its two lamps' flash poses her and shows her photo,
  nothing with a load; until the catch, when both are on deck 8's stairs), deck 6's couple strolling on the atrium floor (93 to 97.5 m; until
  the lunch is delivered, then at their rail), the puddle under the cleaner's mop (105.35 to 106.35 m, since 2026-12-18: she mops the midship stairs' fourth step and it leaks through
  the open steps, wet for good, a drop falling into it; run onto it, a slip; a load hops it; until region 3), four passengers along Shore excursions' posters (111.8 to
  123 m: at a picture their backs to us and out of her way, walking they bounce her; the man who stood at the desk
  among them), the lamp over the midships trunk's door (125.2 m, a checkpoint), a boy's remote-control car (127.6 to
  132 m; a trip; her cry stands it 3 s), a wine delivery on a dolly by La Cucina's door (148.2 m; a hop), and pasta
  flamed in the waiter's pan at his cheese trolley (157.6 m, every 4 s; singed). Her cry turns the passengers' backs
  and stands the car; her dash carries her through them and sends the car to its run's end. With the lunch she lands
  on the bag and the wine, hops the car as it comes at her, waits out the wet floor and the flame, and the passengers
  turn their backs (`loads` walks it). He eats and hands her his **Deck card**: she is
  doing his rounds now. As the midships crew trunk's reader lights, a glimpse: Bumbot's tail going up
  the forward stairs, right behind the security officer on them, who doesn't notice.
- **The book:** in the shore excursions' brochure stand (deck 5): the first one,
  found before she knows what it is for; the HUD shows it, and the library explains it.
- **Blocks:** the forward core's 5-6 flight (**the security officer on it**, his first appearance: on its
  second step, net in hand, looking up; no rope, no sign, and nothing she does stirs him (the user, 2026-12-17; the rope
  with its "SEARCH IN PROGRESS" and he past the lift until then). Once region 2 opens he has moved on. The way on is the midships crew trunk, blue); the midship core's 5-6 flight (the
  cleaner on its fourth step mopping the one above, her puddle under the mop, the yellow WET FLOOR stand forward of it, no rope at the foot, WET FLOOR
  on a rope at its top on deck 6; the user, 2026-12-18); the aft core's 5-6 flight (the show's two dancers rehearsing their number on its steps, no rope at the foot, "REHEARSAL IN
  PROGRESS" on a rope at its top; the user, 2026-12-18); the atrium's
  staircase 5-6 (the photographer's session on it since 2026-12-12, he on its forward arm and the wedding's bride on its aft one;
  the rope with its sign at the foot and at each arm's top;
  with no glass elevator down to deck 5 since 2026-12-11, nothing in the atrium goes round it until region 3).
- **Hazards:** the robot vacuum on deck 4's long corridor (110-194); the porter's luggage cart rolling
  back and forth in the gangway lobby; the waiter serving two diners at the Seven Seas' forward tables (deck 5,
  170-192 m): at a table he is busy and she passes in front, at his loop's ends he stands, bumped into she sits and
  he steadies his tray.
- **Shortcuts:** the forward-cabins trunk (deck 4-5, 50 m) is free from the start: the trunk lesson.
- **Secrets:** the galley's crate, inside the galley behind the Seven Seas' crew door (the dash breaks it into
  splinters; its two tangerines hop out and are hers after a moment; 19). Tangerines: the bowl (3), the Atrium Café (1), La Cucina (1), the crate (2).

**Region 2: Atrium + promenade.**

- **Covers:** deck 6 from the bow to the Library (cabins, the Internet Café, the forward lobby, the
  atrium walk, the midship lobby, Bliss, the shops, the Windjammer, the Photo Gallery, the Library,
  20-194 m); the promenade (100-231 m) through its four doors; deck 7's forward and midship lobbies
  and its atrium walk (74-110 m); the glass elevators between decks 6 and 7; **the boat walkway's gate** on the
  promenade (a lifeboat station's ladder at 125 m, blue), a dead-end foothold up at deck 7's height
  under the boats, with the lifeboat secret, until the socks.
- **The way in:** the Deck card on the midships crew trunk (4-5-6, 125 m), up into Bliss.
- **The library (160-194 m), her place on the ship:** the **librarian** at her desk, the shelf with fourteen
  gaps behind her, the return trolley with a "RETURN" pictogram, the seven armchairs to read in, the rolling ladder
  on the bookcase, the chess table and the globe. Her bubble: a book and the gapped
  shelf. Each book goes onto the trolley and she shelves it (§6.1.2).
- **Bumbot:** a glimpse in the atrium: **he rides the glass car up** past deck 7 to deck 9, seen
  through the glass while the panel's upper decks are dark (the cat is the map). **Near-catch 2 in
  the Library** (remade 2026-11-24, `docs/near-catch-2-remake-log.md`): **he is asleep on top of the return
  trolley** by the librarian's desk (the user: "He sleeps on top of the book return basket"), he, the rope and the
  door in one picture. 64 px from him she is taken; the librarian's finger goes to her lips; she creeps up on tiptoe
  and reaches for him at his height; he wakes, leaps off the trolley and bolts aft straight through the "QUIET PLEASE"
  rope: the stand goes over into the Library's aft door, which swings open away from the knock and stays so, the stand
  lying in its doorway: the way into region 3. The librarian starts and looks at the door; she shrugs; held 2.6 s.
- **Blocks:** the Library's aft door (the rope, until Bumbot); deck 7's midship lobby door into
  Magnum's (a "CLOSED" rope, until region 3); deck 7's forward lobby door into Entourage (gold); the forward core's 7-8
  door (green). (The atrium's own flight 7-8 and its "CARPET WORKS" rope went with the game's flights above deck 6,
  2026-12-11; the carpet fitter still chases a bulge under the atrium walk's carpet, 2026-12-07.)
- **Hazards:** gentle. **The delivery robot** in deck 6's forward cabins (a tall tray-carrying robot
  that trundles the corridor, stops and beeps when she is in its way, and carries her along if she
  hops onto its top: a slow platform, never a scare); **the jogger** on the promenade, running laps
  on the JOGGING lane without looking (a moving obstacle: hop him, or step onto the WALKING lane
  by the wall as he passes); **the Photo Studio's flash**: she stops and poses for a second, the
  screen whites softly, and one of her nine photos from the ship shows in a gold frame (the user's own, redrawn; a
  shuffled round of all nine; the same in front of deck 5's photographer's screen, once the atrium's stairs are open). The flash comes from its lamps: the two softboxes
  warm as the tell, then burst and light the place (the user, 2026-12-02).
- **Shortcuts opened:** the forward stairs 5-6 for good (the search rope lifts as region 2 opens).
- **The book:** **in the lifeboat** (someone has been reading in there: a book on the bench).
- **Secrets:** the odd book, which opens **the reading nook** (§6.1.2; 18); Bliss's dance floor (standing still on it,
  she dances; 2); the Photo Gallery's cat photo (21: Bumbot in it yawns and strolls out of the picture as she looks at it). (The lifeboat holds a picture, §6.1.11; the
  reading chairs are no secret.) Tangerines: the Windjammer's bar (1).

**Region 3: Showtime.**

- **Covers:** the theatre (deck 6, 202-255 m) and its foyer, the Stardust balcony (deck 7, 202-254 m),
  deck 7 from the Arcade forward to Magnum's (110-194 m), the aft core's flights 5-7, the theatre's
  one-way trunk down to deck 4 (240 m).
- **The way in:** the Library's aft door, left open by Bumbot.
- **The rehearsal:** the **stage manager** (crew, a headset) and two dancers in their show costumes are
  rehearsing at the stage's aft curtain, he turned to them; behind his back Bumbot sits centre stage in a
  spotlight, washing himself, the fly rope's loop over him. **Near-catch 3 on the stage** (remade 2026-11-24,
  `docs/near-catch-3-remake-log.md`; the stage one generated picture since): in front of the forward curtain,
  154 px from him, she is taken and starts toward him on tiptoe; the stage manager turns, starts and thrusts his
  clipboard at the cat, which stops her mid-step and brings Bumbot's head up; the dancers stop; the rival bursts out
  of the forward wing ahead of her with his net, and she starts back; Bumbot leaps into the loop; under the hanging
  lamp the rival leaps at him, his net swung overhead, and the net catches the lamp: he dangles on it, and the
  lamp, the other end of the rope's line, comes down as the loop takes Bumbot up behind the valance, out of reach
  for good; the rival drops onto the stage's hatch, which gives way, and is gone into the galley's flour (a
  one-deck drop, so no harm); the lamp, let go, hangs low and swings from then on; she looks up after Bumbot and
  shrugs, free in 4.35 s; the stage manager sneezes for the first time (his allergy: not before he has seen the
  cat), and his bubble shows two loose pills (a bottle until 2026-12-07). **The errand:** the pills are in his cabin on deck 4 aft
  (a crew cabin door with his name plate, 232 m): down the theatre's trunk (she comes down it, so it
  works both ways after) or the aft stairs 5-6, which open now, the rehearsal stopped; back with the
  pills. **Decided (the user, 2026-11-26): the pills are a load, the bottle alone in her hands**, on his shelf once
  near-catch 3 is over: not up the trunk's ladder with them (her hands full), so back by the aft stairs, 4 to 6, past
  deck 4's second vacuum (a hit spills the bottle, her gag and her checkpoint, a fresh one on his shelf) and under
  the stage's swinging lamp, which stays the last test (the user: "Keep it"). **Or the Medical Center's strip of
  tablets** (deck 3; Decided, the user, 2026-12-07): hers to take from the start of the game, a pocket thing, so any
  way back will do and nothing can spill it. Either is enough, and the other is gone from its place, or from her pocket,
  once he has his pills. He hands her the **Entertainment card** (he is cruise staff).
- **Then:** the aft stairs 6-7 (open) to the balcony; forward through the Arcade, Tradewinds, the
  casino, the Art Gallery, Magnum's; the midship lobby's door, its "CLOSED" rope gone now: the shortcut
  back to the atrium on deck 7. **The way on to region 4:** the crew trunk at 118 m (the layout's
  `magnums` trunk, now decks 6-7-9: doors in Bliss and Magnum's, none on 8, one in deck 9's corridor
  beside the linen room), red.
- **Blocks:** the aft core's 7-8 door (green).
- **Hazards:** the stage lights swinging after the rival trips them (a timed hazard over the stage);
  **the trap door** in the stage (hidden, a square seam: she drops one deck into the Seven Seas'
  galley, no scare, and finds a shortcut out through its crew door); **the casino's chip spills** (a
  slot machine's lights race, then it pays out onto the floor: chips underfoot are a slip; the glinting
  machine is the jackpot instead, §6.1.11).
- **The book:** **in the dancers' dressing room** backstage, on the make-up table (the stage door at
  the stage's stern end, red).
- **Secrets:** **the Art Gallery's cat portrait** (Bumbot as a nobleman: a second still, or ↑, she looks, scratches her
  head and shrugs; 4, the user, 2026-12-09); **the casino jackpot** (one slot machine with a glint; E: lights, a ding, tangerines pour out; 16); **the
  lighting bridge**'s engraving (the balcony's lighting booth is a red crew door: a catwalk over the stage, the words
  scratched into its handrail; 22; on the way to them a bar of stage lamps hangs across the catwalk till E at the booth's console raises it, for good,
  Decided, the user, 2026-12-14); the spotlight (standing in it on the stage after near-catch 3, she bows; 3). Tangerines: the jackpot (3),
  Tradewinds (1).

**Region 4: Housekeeping.**

- **Covers:** deck 9's midships corridor (110-194 m) and the linen room (at 115.4 m); deck 9's midship lobby
  and atrium walk; the atrium walks and midship lobbies of decks 8 and 10 (82-110 m); the atrium's
  staircase up to 9 and its elevator to 10; the midship and aft cores' flights 7-10 (their 7-8 blocks
  lift as region 4 opens).
- **The way in:** the Entertainment card on the Bliss/Magnum's trunk, up to deck 9.
- **The steward's round (Decided, the user, 2026-12-13; `src/world/steward.js`):** his trolley, heaped to the ceiling with pillows, fills
  the corridor at 182 m; he pulls at it from its forward side and it only gives a little. Neither a jump nor her lunge clears it ("a
  dash wouldn't clear anything in that interaction"). The way behind it is the family's two cabins (in at 175.6 m, out at 183.6),
  **on hands and knees through the children's fort: crawling is learned there**, its hint with it. From behind she pushes (E, then
  walk) and he pulls, walking backwards; at three cabin doors (179.6, 175.6, 171.6 m) he lets go and steps aside, an arm takes two
  pillows in and the pile drops onto the trolley. Empty, he thanks her and tosses her the **Housekeeping card**, wheels the trolley
  off aft, in at the crew door at 191.6 m, and is gone for good. She goes on forward to the linen room. (It takes the place of the
  luggage stacked at 180 m, and of his trolley jammed behind it: that pile, an optional puzzle of 2026-11-13, had come to bar the way
  to the card when he moved to the corridor's aft end.)
- **The corridor's life:** **The honeymoon couple** at their door (their bubble:
  a camera): E and she takes their picture with it (they pose, the flash); their thanks is **the book** they found
  in their cabin. **The balcony cabin** (150 m): a cabin with a balcony, its door green, the card's
  first use; inside, a balcony door out: a view, and a dead end until the socks; from its balcony she
  sees Bumbot a deck up, on deck 10's rail. A cabin mid-cleanup (its door open, the vacuum inside, towels stacked in
  the doorway). A "Do Not Disturb" door (opening it, a startled guest: a scare). A cabin door that
  swings open as she passes (its handle turns first).
- **The corridor is the way (Decided, the user, 2026-11-18):** the card is earned at its aft end, past the honeymoon
  couple, the vacuum, the towel stack, the sprinkler, the balcony cabin's green door still locked, the swinging door,
  the "Do Not Disturb" door, the cart to hop and the children's fort, and brought back to the linen room.
  - **The way back is the corridor changed, not the corridor again:** the towel stack stays
    fallen until her next respawn (then, or on a reload, it stands again: the user, 2026-12-06: "19. Respawn", "22. Respawn"; "a respawn has to also include a reload case in itself, logically"); the door, the vacuum and the sprinkler
    reach her from the other side (other scenarios of docs/plan-three-uses.md §1.6); the balcony
    cabin at 150 m opens to the card now: its tangerine, Bumbot's glimpse.
  - **The glass door at 194 m is shut from the aft lobby's side** until she opens it from the
    corridor, like the same doors on decks 8 and 10: she cannot come up behind him by deck 7 and
    the aft stairs, past the fort. Opened once, it stays propped open for good, and that loop is a second way back.
- **The "Do Not Disturb" doors** (seven, decks 8 to 10): the sign is a white hanger with a half-round top
  and a crossed red circle, hung on the lever where it is mounted (the user's design); it swings round with the door,
  and once the leaf is past edge-on it is behind it, its edge peeking past. Cabin 8206's door has the same inside, the
  occupied balconies' partitions the same. Opened, **gag 23**: "Oh, sorry!", a startled hop, both hands over her eyes,
  blushing; she turns away from the door and tiptoes off, quick, to the next wall or door across the deck, or out of
  the screen; then her checkpoint. Climbing onto an occupied balcony, **gag 24**: the same, away from its guests to the
  partition ahead.
- **The linen room:** **Bumbot asleep on the second rack's bottle shelf.** **Near-catch 4** (remade 2026-11-24 on the
  user's own structure, Decided; `docs/near-catch-4-remake-log.md`): "The laundry cart has
  stack of pillows on top of it. We cannot jump past it, or on top of it. We only have to push it. When we push it,
  Bumbot jumps (like now), the pillows scatter, and we are able to jump on top of the cart and enter the vent." The cart
  is the empty one (`laundry-cart-empty`), four generated pillows in it, a wall to the ceiling while they are there.
  Pushed, it bumps his shelf (its front 6 px past his nose) and he is off, she not held: his spring knocks
  the top two pillows aft, over her, to the aft rack; the lower two ride the cart 0.7 s more (the push goes on by
  itself that long) and slide off behind it, low under the chute's hatch, the door clear. The cover begins its fall as
  his paws reach it and he goes in over it, at the opening's own height; the cover lies on the floor. The hint
  of crawling ("↓ to crawl") is the children's fort's since 2026-12-13, which she passes first; here only for a game that
  comes to the cart without it, the first time she stands on it once he is gone. Then the cart on to the mouth, up onto its rim, ↓ and ←.
  **The room and the shaft (the user, 2026-11-23; `docs/shaft-remake-log.md`):**
  - **The linen room is mirrored:** its door at its aft end, the wide rack and Bumbot's shelf forward of it, the
    shaft's mouth on its forward wall; its corridor door at 115.4 m, clear of the lift hall. She comes in, pushes the
    cart forward, and goes on forward: one way throughout. **The chute's hatch stands straight over the laundry's cart
    on deck 4** (between the wide rack and the door; a narrow rack aft of the door); the laundry cart starts parked in
    front of the hatch.
  - **The mouth** is the end of a duct standing out of the forward wall, seen from the side, its louvred cover on its
    end until Bumbot knocks it off. Its floor is level with the laundry cart's rim: the cart, pushed to its stop, ends
    against it; ↓ on the rim puts her on hands and knees, ← takes her in, the room in view behind her. Standing, the
    mouth's end is a wall to her. **On hands and knees at the mouth she is behind its near side** (the user: "the
    shaft should obscure us, to give us a feeling that we are getting inside of it").
  - **The shaft is at its true place and length:** behind the wall a slope down into the slab between decks 9 and 8
    (her slide, one way), then forward for 2,200 px (about 25 s) to a grille at 66.2 m over deck 8's forward corridor.
    Back at the slope's foot she stops inside the shaft, short of its flange. **Her crawl** (made again, Decided 2026-12-07)
    has her hands, knees and shoes on one floor line; stopped, she ends her step and rests on all fours.
  - **The looks down are the ship itself, each one a landmark:** everything round the shaft is black; a cone of light
    under each grille shows deck 8 as it is there, each grille straight over a thing that says where she is, one to a
    place and well apart: the midship lift hall's DECK 8 plaque and lift (108.7 m), the midship stairs' exit sign and
    directory (103.7 m), the atrium's two glass lifts (92.7 m; its staircase too until 2026-12-11), the forward lift hall's plaque and
    lift (80.7 m), the forward stairs' exit sign (75.7 m), the party's door with its balloons (71.6 m). **Only the
    grille she is over opens its view**; every other one is its lit slats in the shaft's floor.
  - **The fan, its gusts and four spiders (Decided 2026-12-07):** a fan upright at the forward end behind its grille, slow in the
    calm, fast in a gust. Every 6 s dust stirs, then 1.2 s of wind down the whole shaft: it slides her back about 2 m, unless she
    has stopped at one of the shaft's joints and holds on. Four spiders hang on their threads in her way, up from the dust's
    stirring until 1.5 s after the gust: she slips under as the wind drops. Crawled into, or down on her where she lingers, one is
    tangled in her hair, she tears at it, and it is her checkpoint. About 45 s of crawl played carefully.
  - **Nothing of Bumbot in the shaft** (the user: "Bumbot is long gone when we're crawling in the shaft").
  - **The last grille gives way under her**: a creak, and she drops out feet first where the shaft ends, into deck 8's
    forward corridor, past its lobby door, which then opens from inside for good (region 5). It hangs open after.
    The shaft's dark gives way straight to the decks' dim (2026-12-07).
- **Also here:** **the laundry chute** (a hatch in the linen room's wall, green): a slide down to the
  **laundry** on deck 4 (a crew room at 112 m: machines, carts, steam; its door opens onto deck 4's corridor).
  One-way, down. E at the hatch: she turns her back to us, crouches, pushes the flap in and slides in head first;
  the room fades into the ship's closed side and the view drops with her down the hull for 2 s, nothing of her shown;
  the laundry fades in, she falls head first out of the chute's outlet in its ceiling into the cart heaped with towels
  and is gone in it; she stands up in it with a towel on her head (the first time, the secret's chime as she pops
  up: `sec_chute`, §6.1.11, the user, 2026-12-09) and climbs out over its side; the towel slides off
  the moment she moves or jumps and falls like cloth to lie flat, then fades. **The pantry** (deck 5, a green crew
  door by the restaurants): a small room with two doors and a tangerine.
- **Blocks:** the lobbies' doors into the corridors of decks 8 and 10, and deck 9's aft one (shut from the lobby
  side); the midship core's 10-11 flight (a sofa stuck on the stairs, two men at it, no rope and no sign; a table of towel animals until 2026-12-13);
  the forward lobbies of decks 9 and 10 (gold, the officers' area).
- **Blocks lifted now:** the midship and aft cores' 7-8 flights (the atrium's own 7-8 flight is gone since 2026-12-11).
- **Hazards:** standing carts to hop; the swinging door; **the towel stack** (hidden: it falls on her
  as she runs past the mid-cleanup cabin); **the sprinkler** (hidden, in a doorway, its wet-floor sign
  in the muted background); the vacuum in the mid-cleanup cabin, its second and last place.
- **The book:** the honeymooners' (above).
- **Secrets:** the laundry chute (the chime as she pops up in the towels; 27, the user, 2026-12-09); the shaft's looks
  down are no secret. Tangerines: deck 5's pantry (1), the balcony cabin's
  basket (1).

**Region 5: Deck 8 forward.**

- **Covers:** deck 8's forward corridor (21.4-74 m), its forward lobby, the forward terrace at the bow
  end, **cabin 8206** (41.4 m) with its door open and the steward's cart outside, its shower (`tools/draw_cabin.py`).
- **The way in:** the shaft's last grille, which gives way under her. Then the lobby door from inside, the forward
  core's 7-8 door (free from above) and the atrium walk on 8 all connect.
- **Calm:** no one in her way. Only the party behind its door at 71.6 m, the birthday girl dancing there until the
  catch, and its balloons drifting on the floor by it (she wades past one still lying, a hop pops one, back on the floor at her next respawn or a reload; gone after
  the catch: `BALLOON_DRIFT`). The cabin is the surprise, as agreed: nothing gives it away before.
- **The book:** **her own, on the bed in cabin 8206**, the one she was reading on the cruise (the title
  is the user's). E on the bed sits her up against its pillows to read (§6.1.2).
- **Bumbot:** a glimpse at the lobby, his tail up the forward stairs 8-9 (planned; not built).
- **The way on:** the forward core's flights 8-9, 9-10 and 10-11 are open; the lobbies of decks 9 and
  10 are the officers' area (their doors fore and aft gold), so she passes through them on the stairs
  without leaving the stairwell; deck 11's lobby opens aft onto the gym.
- **Secrets:** the shower (built; 24). Tangerines: the cabin's welcome basket (2).

**Region 6: Lido.**

- **Covers:** deck 11 from the forward lobby aft (74-244 m): Fitness, the pool deck, the Garden Café,
  the Sports Bar, the Great Outdoors; the pool's hatch into deck 10's midships hallway.
- **The way in:** up the forward core from deck 8.
- **Grip socks:** on the free treadmill in the gym (89.2 m). **Decided (the user, 2026-12-03):
  the socks work the same everywhere, as the hint says: ↑ and Space to climb.** On the balconies, her three moves
  outside the rail (region 7); inside, **up the Great Outdoors' sun cover's two posts** (226 and 233 m, `POSTS` in
  `tools/population.py`): she takes hold of the post (her own clip, made on the post, `assets/source/her/post-climb/`),
  climbs it with the balconies' climb frames from the floor until her raised hand is at its top, and hops onto the
  canvas, the way to deck 12 (`tryPost` in `src/world/balcony.js`). The first time she stands at a post, the balconies'
  climb hint, once for both. Wet tiles no longer slide her. **There is no wall jump** (the user: "A second jump usually
  just ends in her opening her parasol, which it should"). The hot tub canopy's posts are not climbed (the user:
  "Canopy doesn't make sense to me. Her head is poking through the floor above"): its tangerine is reached from
  above, ↓ through deck 12's walk.
- **Bumbot:** **fishing at the pool's edge** (batting at the water). **The scene as remade (the user, 2026-11-24;
  `docs/pool-remake-log.md`): from the water it is watched (Decided, the user, 2026-11-25; the log's §8): it starts
  when Bumbot and the hot tub behind him are both in the picture, 81 px short of the rim; she stops there, comes
  upright with her head out of the water and calls, a hand by her mouth; he fishes on until he hears her, then sits
  up; he comes down in the water in front of her, not behind her; she is not moved, and is hers again, still
  upright, as he goes** (the reach, `swim-reach`, is still hers after her dive from the deck beside him); the kid
  stands up in the hot tub behind him (he is in it, behind its near wall, his cap peeking over it before) and squirts
  him in the back with his water pistol (light green with blue lines); out over her head he goes and into the water
  behind her, in sight under it, tinted as she is; he paddles back past her to the rim, hops out, shakes himself dry,
  and is away aft by the nearest high thing: up onto the grip of **the drain's lever** (a generated valve on a stand,
  knee-high, by the rim), which goes over under him toward the hot tub and throws him across it; he runs off along the
  second pool's far side. **The pool drains** over five seconds down a grate in the tank's floor at its aft end: a
  funnel in its surface, the tank's wall wet above it, puddles as the last of it goes. **A maintenance hatch lies on
  the tank's floor**, seen a little from above, 2.5 m from the aft rim (128.5 m): there from the start, washed out
  under the water, in view as the water leaves her. E: she bends to its ring and heaves the lid up against the tank's
  wall, goes down its ladder (before the lid, behind the hatch's near edge), and drops out of a ceiling panel in
  deck 10's hallway (one-way, no fade); its lobby doors open from inside, so deck 10 midships is the first hallway,
  the early taste of region 7.
  In the dry tank her picture is drawn 5 px lower than her body, on the floor's strip of pale tiles; the pools' water
  is drawn down to the foot of the tank's wall; the pool ladders reach the tanks' floors; deck 10's laundry line is
  not shown from deck 11.
  **The hatch is the only way into that hallway**: its lobby doors are shut from the lobbies'
  side until she has walked out through each, and none of its balcony doors is ajar. So everything in it hangs on
  this beat: delivery 2 (the tea, book 13), its hazards and its tangerines. Not on the way to the finale, but not a
  mere shortcut either. The lifts stop at deck 10's lobbies from region 4 on, at the hallway's shut doors.
  **The kid hangs on it too:** he stays in the hot tub until the beat and patrols the aft pool deck only after it, so
  his cone errand and the machine's chain after it start there.
  **Near-catch 5** is at the pool's edge before he falls: from the deck beside him she dives at him flat, he hops
  over her dive and comes down where he sat, and she is in the pool (a splash, no scare); she comes up under him
  and the scene goes on as from the water.
- **The Great Outdoors' entrance, his place:** **her husband** (the user; his sprite from his photo,
  as hers was) sits at the first table by the self-service station, in holiday clothes, a cone in
  hand, looking at the wake. **The ice cream machine** is worked by her (§6.1.2: the swirl). The first
  cone is for **the kid with the water pistol**, who patrols the pool deck's aft half (135-160 m) and
  squirts when she is in front of him within a few metres (the "splashed" scare; hop over him, or the
  dash scares him off); his bubble: a soft serve. It melts in about 45 seconds, and the way back crosses the pool deck's open gap, where
  gulls dive at food (the first use of a cone as bait, or of the covered stretch under deck 12's
  walk). He eats (his own clip with the cone, from a step away, she free at once), and then **he walks to the low chair
  by the parasol and falls asleep in it for good** (the user, 2026-12-18; he squirted at the gulls until then, none of them in the picture), and the pool
  deck's gulls stay off (they wheel in the sky over deck 12, and dive past its band until then). After the ending he is asleep there, ice cream or not.
  His squirt comes down to the deck. **The machine
  runs empty** after that cone (**until 2026-12-17: now it is empty until filled, before any cone, and his bubble is an ice cream until his first**); **her husband's bubble shows the canister**: the mix is in the Garden
  Café's cold room (a green crew door at 170.5 m); the canister is a heavy tray (no jumps at all),
  carried back past the buffet queue; E at the machine refills it, and **it never runs out again**:
  he keeps it. **A perfect cone for him:** she sits down with him and they eat looking at the wake (its photo slot,
  the two of them at La Cucina's window table, hangs on La Cucina's wall on deck 5 from the start: "The picture always
  hangs there"), and **he gives her the book** (*Atomic Habits*) he borrowed from the
  library. (The rival searching under the loungers here, squirted by the kid, was taken out: the user, 2026-12-18.)
- **Deck 6's Internet Café (Decided, the user, 2026-12-18; `tools/build_cafe6.py`):** made again after the ship's own: burl wood, three curtained windows on the live sea, the indigo banner.
  Its girl types, nods to her headphones and laughs at the screen; the technician and his jammed printer as they were.
- **Deck 7's Art Gallery (Decided, the user, 2026-12-18; `tools/build_artgallery.py`):** a salon, sage walls in white mouldings, nine pictures in gold, silver and black frames, the large ones under brass lamps,
  the dancer and the bronze in lit niches; no dark wood ("we already have too much of it"). The easels, Bumbot's portrait, the benches and the two carriers as they were.
- **The still people get loops (Decided, the user, 2026-12-18; `docs/plan-the-rest.md` §7n):** fourteen of the background's people, each made again and given a small loop of their own, a place at a time; La Cucina's two, the Seven
  Seas' four (the two extravagant ladies among them) the Windjammer's four and the roulette's two are done. Nothing reaches them, neither her cry nor a tangerine.
- **Deck 4's gangway lobby (Decided, the user, 2026-12-19; `tools/build_gangway.py`):** made again after the user's photo: the security point at sea, its steel side door shut (the live sky in its portholes), the
  officer's desk and card reader, the bag scanner off, a "WELCOME ABOARD" banner. Scenery only: the porter, the officer's lunch and the checkpoint as they were.
- **Deck 7's casino (Decided, the user, 2026-12-19; `tools/build_casino.py`):** made again after the ship's own Sun Club: red lacquer in plain gilded frames, marble pillars with gold tops, long panes of amber glass
  along the ceiling, lit signs over the games; ivory and gold tables with emerald leather, casino chairs. Few things, each bay centred on what stands in it. The croupier and the old lady play a round after round;
  the card player, the machines, the jackpot and the cash machine as they were.
- **Deck 7's Tradewinds (Decided, the user, 2026-12-18; `tools/build_tradewinds.py`):** made again after the ship's own shops: light cherry wood, lit cabinets, clothes on emerald panels, the board over
  the checkout; what stands on its floor is under the cabinet it belongs to. The perfume tester faces the testers' table; the carton on its cart as it was.
- **The Sports Bar (Decided, the user, 2026-12-15; `src/world/sportsbar.js`, `src/world/stairfan.js`):** made again after the user's photos of the real one
  (cherry wood, the long bar with its brass rail, the big screen over the cabinet of sports gear, the buttoned black bench, pale green chairs). **It is closed
  until she has been on deck 12:** the screens and lights off, the shutter down, the stools and chairs up; **three fans wait for it** (the user: "If there is a
  big game, why would they be at the stairs?"): one first in the queue peering in, one looking at his watch, the bearded one sat on the stairs with an empty
  mug, and he is what closes them, no rope and no sign. Nobody in the hallway is in her way; she is crew and goes through the bar. Open, the match is on and
  the three are in, the middle one with her back to us. The stairs from deck 10 open when she first comes to deck 11 (the lift beside them goes there by then).
  **Its waitress** (Decided, the user, 2026-12-15; `src/world/barwaitress.js`), ginger, in a referee's striped shirt: while it is closed she carries columns of clean
  mugs from the crate by the big screen to the counter, her hands empty back; at both her back is to us and Bumbusik passes, walking she bounces her. Dashed at she
  looks back, the mugs wobbling a little; from behind only the mugs. A tangerine she stops with her foot and passes back. Once the bar is open she is behind the
  counter, wiping a mug, and neither is anything to the other.
- **The wrong colour (Decided, the user, 2026-12-15; `src/world/wrongcolour.js`):** at the salon's forward mirror the stylist rubs a dye into his client's hair under a towel and whips it
  off: green. He freezes, reads the next bottle's label with care; blue; pink; at last her own red, and he stands proud. She has scrolled on her phone through it all; now she looks up, shakes
  her head, and he slumps and reaches for a bottle. Background: passed in front of, and nothing Bumbusik does reaches them.
- **The man under the hood dryer (Decided, the user, 2026-12-15; `src/world/sneezer.js`, deck 11's salon, region 9):** a big man with a moustache sleeps under the dryer by the salon's
  door, a slice of cucumber on each eye. Every 7.5 s he sneezes ("Ah... ah...", "ACHOO!") and the slices fly across the room. In Bumbusik's face: she sits down with the slice on her eyes,
  then her checkpoint; from behind they bounce off her hair. Behind him she is safe. Her dash goes through them and he hears nothing; a tangerine bounces off his belly. The salon's
  furniture and the stylist's client were made again with him, to everyone's size, all washed 12%.
- **The couple and the sun hat (Decided, the user, 2026-12-15; `src/world/hatpair.js`):** at the next and last table a man in sunglasses is asleep and his wife sets her sun hat
  on his head, leaning right across the table; she sits down and laughs behind her hand, freezes as his head comes up, and once he sleeps on takes the hat back. Background: passed
  in front of, and nothing Bumbusik does reaches them.
- **The Great Outdoors' reader (Decided, the user, 2026-12-15; `src/world/reader11.js`):** at the first parasol's table an old lady reads on her tablet (a book on the table
  "might imply that it can be collected by the player"). Now and then she folds its cover shut and lays it down, the warning, slides back with her chair, stands and stretches in
  Bumbusik's way, two seconds, and sits again: wait, hop over her, or run into her and bounce. A dash past her reading is looked after; at her stretching she drops into her chair at
  the shout. A tangerine thrown at her stretching she catches and eats in her chair; reading she takes no notice. Her umbrella is taller than the others, behind the table; a
  candle in a glass jar stands on it. Washed 12% while out of the way.
- **The towel war (Decided, the user, 2026-12-13; `src/world/towelwar.js`):** between the chess set and the first pool two ladies,
  one in a coral turban, one older in a purple tracksuit, tug one of the ship's towels over the one free lounger. "Either one of
  them bounces her. When she jumps over, she lands on the towel, and is bounced up and forward (her direction). The towel does not
  go down, they tug it and it stays pulled tight between them." Her dash goes through in front of them and the towel flies up like a
  sail; a tangerine springs off the towel as she does, nobody lets go for it; with a load she passes. Out of the pool with the way
  held she is only stopped.
- **Hazards:** **the wet patch** by the showers (its wet-floor sign in the muted background; the shower over it
  runs, its tray brims over, and a puddle lies on the floor's face; she slides with her momentum into the pool, fine,
  or into **the deck chair** standing at its aft end: a scare, gag 7a, face first onto it, it folds flat and she
  sleds on it); the kid; **the buffet queue** in the Garden Café (six passengers with
  trays along its five stalls since 2026-12-14, forward to aft, each stopping at stalls with their back to us, out of her way; walking they are a
  moving block to hop or to wait out); gulls
  over the Great Outdoors and the pool's open gap (they dive at food); the Sports
  Bar's crowd spilling onto the aft stairs (a block).
- **Blocks:** the midship core's 11-12 flight ("WALL REPAIR": a carpenter on the stairs whose wall panel will not stay in, until the horn; the user, 2026-12-14, in place of the painter); the aft core's 10-11 and 11-12
  flights (a fan waiting for the Sports Bar to open, sitting on the stairs, no rope: below); the forward core's 11-12 flight (the wedding party in deck 12's
  forward lobby); the spa's door at 74 m (a "FULLY BOOKED" rope, until region 9). **Lifted now:** the stuck sofa
  (midship 10-11).
- **The ways on:** **region 7**, the balcony cabin on deck 9 or the boat walkway, with the socks;
  **region 8**, with the socks, up either post of the canvas sun cover (226 or 233 m, ↑ and Space) onto the
  canvas, then up its curve to deck 12's aft edge (220 m) and over the aft terrace's rail: the climb to the top
  deck starts at the Great Outdoors, by his machine.
- **The book:** her husband's (above).
- **Secrets:** **the hot tub** (E: she sits in it, steam rising, a relax idle; 15); the giant chess set (E: she moves a
  pawn; 14). (The table with him gives La Cucina's picture, §6.1.11.) Tangerines: the Garden Café's fruit counter (2),
  Topsiders' bar (1), the Great Outdoors' service station behind stacked crates (breakable, one in each of the two: the galley's crates, broken the same way).

**Region 7: Outside (optional).**

- **Covers:** the balconies of decks 8-10, midships and aft (the rows start about 73, 66 and 63 m);
  the boat walkway at deck 7's height (100-231 m) and the promenade below; **the hallways** inside:
  deck 8 midships (110-194) and aft (202-251.5), deck 9 aft (202-249.5), deck 10 aft (202-247); the
  decks' aft terraces, reached through the aft hallways.
- **The way in:** the socks, out through the balcony cabin on deck 9, or up from the boat walkway by one of its
  white columns, the aft one (219.23 m, under deck 8's partition: ↑ and Space at its foot, the same climb as a
  partition's, below; the others are not climbed since 2026-12-06, the user: from them she went up over nothing).
- **The climb** (remade 2026-11-25, `docs/balconies-remake-log.md`, `src/world/balcony.js`): a balcony has no wall to
  kick off, and the only way from one to another is outside its rail. A partition is a panel from the floor to the
  ceiling, seen edge on, with a fin that runs on up the slab to the balcony above. In the socks, three moves of her
  own, each drawn: **Space at a partition** takes her round its outer edge onto the next balcony (0.6 s); **↑ or ↓
  with Space**, from anywhere on a balcony, takes her to its nearest partition with that way, onto the rail on her
  own side, onto the fin, and up or down it to the rail of the next balcony and in off it (about 2.3 s; once begun it
  runs through). Between deck 8 and the boat walkway the way is the walkway's aft column, climbed the same way. **Her
  picture's layer is a rule of the rail's top:** what of her is under the top of the rail of the balcony she is
  inside of is behind its glass, its rail and its partition; what is over it, and all of her on the fin, is in front.
  Nothing takes her through a balcony's floor or out over its rail. At a row's end there is no way on. Without the
  socks a balcony is a dead end. **She wears the grip socks while she is on a balcony** (the user: "it is very
  unclear that she actually uses them here"): her sheet's own frames in the socks, by rule
  (`assets/sprites/her-socks.png`). One hint each, the first time she can use it: "Space at a partition to climb round
  it", then, after a crossing, "↑ or ↓ with Space to climb up or down". **The look:** the rail at her waist (32 px,
  as every other railing), each recess with its cabin's sliding glass door (plain glass), the doors she can use the
  same door slid open on the lit cabin.
- **The hallways:** on each corridor stretch **one balcony door stands ajar**, housekeeping airing the
  cabin: in through the cabin, out its corridor door, and the hallway's lobby doors open from inside
  for good. With all of them open, decks 8-10 are the fast way fore and aft, through the cores' green
  doors.
- **Bumbot:** a glimpse, from the balcony cabin's balcony: **on the next balcony's rail, swiping at a gull beside
  him** (the gull flaps off), then off along the rails out of the picture.
- **People:** **a guest locked out on his own balcony** (deck 10 aft; he pulls at his door and knocks, his bubble: a padlock, 2026-12-14): she enters
  the hallway by another balcony, comes to his cabin door inside and opens it with the green card;
  his balcony door becomes an entry too, and his thanks is **the book** he was reading out there. A
  sunbather behind a "Do Not Disturb" sign (entering his balcony: the startled scare). **The boat
  drill** on the walkway: two crew lowering a lifeboat on its davits, the boat swinging out across the
  walkway and back (a timed obstacle; a rope and a "DRILL" sign). (The rival looking
  into another boat was taken out: the user, 2026-12-18.)
- **Hazards:** **gusts** (every few seconds a gust sweeps aft along the ship's side: the towels on the
  rails flap first, then a line of spray; in the air she is pushed aft about a metre: jump between
  gusts); **gulls** perched on the rails, a swoop when she lingers (it rising over her tells); **laundry
  lines** on two poles across some balconies, two made one (she hops them); **room-service trays** left on the
  hallways' floors (step on one and it clatters, and the nearest "Do Not Disturb" door opens on a startled
  guest: hop them, or walk); the drop.
- **Shortcuts opened:** the hallways; the boat walkway's ladder both ways once she has come down to it.
- **The book:** the balcony guest's (above).
- **Secrets:** none of its own. **Deck 8's first balcony**, at the forward end of the row, holds a
  picture: a painting on an easel (the photo slot `pic_balcony`).
  Tangerines: balcony tables (2).

**Region 8: Top deck + funnel.**

- **Covers:** deck 12 from Champs to the aft terrace (82-220 m); the roof over its rooms (the ladder
  beside the funnel); **the funnel's stairway** up its sloped front and **its top**: the engineer's
  platform, the horn's cord, the telescope.
- **The way in:** the socks: the climb from his machine onto the sun cover and up to the aft terrace.
  **Lifted now:** the fan on the aft stairs (11-12; the 10-11 flight is open since region 6): a shortcut, and **the Sports Bar opens**. **At the horn:** the carpenter (midship 11-12), and the
  midship elevator's deck 12 lights (the user, 2026-12-14): the stretch of deck 12 forward of the old lady is reached only past her lounger,
  so his t-shirt, his handheld in Champs and the wedding planner wait for the horn too.
- **The birdwatcher** (Decided, 2026-12-17): an old gentleman on the sun deck, to and fro under the pool's gull with his binoculars up; he bounces her as any passenger, she passes him while he stands at the rail;
  a tangerine he holds up for the gull.
- **The tai chi class** (Decided, 2026-12-17): a teacher and two pupils on the sun deck, past the old lady, stepping into her lane together and back to the rail in one slow rhythm; she runs by them at the rail, hops them in their pose; her dash
  makes only the big man lose his balance.
- **Champs' fan with the foam finger** (Decided, 2026-12-18): she watches the match on the bar's screen; at each goal she leaps round into her way and cheers a second and a half, then goes back to the match; run by while she watches, hopped or
  dashed through while she cheers (she points the foam finger after her); a tangerine thrown at her then she bats back.
- **People:** **the old lady** on the sun deck (128 m; made again from scratch, the user, 2026-12-14), lying on one of the ship's
  loungers across the walk with her book, a glare for whoever comes near. **Nobody passes her until the horn** (an invisible wall:
  "We cannot jump over, dash through, or pass in any other way"). Her mojito (optional: Topsiders' bar, one, on a round bar tray; off the
  bar while she has it, back if she spills it, none once given; the pools spill it, so the way is the aft stairs): the old lady drinks
  it, sets the glass back; the tray is gone before she holds out **her book** (8), which Bumbusik takes from her hand as the honeymooners';
  then she falls asleep; she is no less in the way. **The engineer** at the "TECHNICAL, CREW ONLY" door at Cagney's forward end (165 m, the
  roof ladder's foot: the funnel's base is solid and its stairway climbs the forward face, so the
  ladder comes up forward of it); his bubble: a steaming cup. **His coffee** comes from the coffee machines beside the
  ice cream at the Great Outdoors (deck 11, 212 m): a hot tray with a "keep it hot" meter, the opposite
  of the cone; the way is up the aft stairs and through Teppanyaki past the chef's flare. He drinks,
  **hands her his book** with his thanks, waves her up, unhooks the ladder's chain and goes back to his door, where he
  stays (the user, 2026-11-27). She climbs (no tray now): the roof, the stairway up the funnel's
  front, the top. **The ship's horn** (remade 2026-11-27, `docs/horn-remake-log.md`): nobody is up there. Bumbot sits
  on the horn's top bar out of her reach, the cord hangs beside her and pulses where E would pull: the pull is her own
  try at getting him down, a near-catch of its own. The blast is 1.5 s (the top shakes, the pipes cough, she claps her
  hands over her ears); it sends only Bumbot off: straight up in a fright, down onto the platform behind her, away down
  the stairway. **What follows is his doing, not the horn's** (the user), shown by the camera, which pans to the sun
  deck, on to the bow and back to her: on the sun deck the security officer, on his knees at the loungers, is off them
  into the air as Bumbot shoots under him, and **his card flies out of his pocket**; Bumbot leaps the old lady's
  lounger and she is up in a fright and away barefoot, **her parasol and her bags left** where they
  were (and her book, if she still had it); the officer goes after him, over the sunbed in his stride. At the bow he runs by the kids' pool and its gulls
  go up one by one as he reaches each; the windscreen's go a moment later. She shrugs, and is hers: 13 s. After that
  the cord gives a toot. Also up there: **the telescope** (aimed aft and down; E standing at its eyepiece: she bends to it,
  the view swings to the Great Outdoors' soft-serve machine, where her husband overfills a bowl, eats a spoonful, smiles
  and walks off; she shrugs; §6.1.11), his toolbox and his lunch box.
- **The card and the parasol:** the **Officer's card** glints on the sun deck where he dropped it;
  the **parasol** stands at the empty sunbed. The parasol **opens only while she holds jump in the air**, a press made
  in the air (the user, 2026-11-19: "it should open only on the second jump press (when we're in the air)": a jump
  from the floor held on does not open it); letting go shuts it: she drifts down slowly and steers; gusts push her;
  falling without it is still the long-fall scare. It shields her from gulls and sprinklers while open. New glides:
  down the atrium from deck 10's walk to 5; off deck 12's end onto the Great Outdoors; the finale.
- **Bumbot:** on the horn's top bar, against the sky, as she comes up; at the blast he shoots straight up, comes down
  behind her and is gone down the stairway, through the sun deck and by the kids' pool toward the bow.
- **Hazards:** gusts and gulls on the funnel's stairway (in a gust she crouches and holds on
  to the rail until it drops; a gull dives straight at her from its flight, every few seconds between
  gusts: gag 21, "Ow-ow-ow!", she sits down hard and bumps down on her bottom step by step to the foot, dizzy there
  with butterflies over her head; a slip onto the roof is one storey, fine; from
  the top, the long fall); **basketballs** bouncing out of the sports court's cage (146-164 m), one
  every few seconds (a "bonked" scare); **Teppanyaki's flare** (the chef's grill flames up every few
  seconds as she passes the counter: a "singed" scare, she pats her hair); the old lady (a block);
  gusts on the aft terrace.
- **The books:** the old lady's, for her mojito (on her lounger after the horn if she never had one); the engineer's, from his hand with his thanks for the coffee.
- **Secrets:** the telescope (9); Los Lobos' piñata (the dash or a lob breaks it: tangerines; 17); the sports court (E
  at the ball: she picks it up and scores with a two-handed shot; 8). Tangerines: the piñata (2; 3 until 2026-12-12, one moved to deck 9's first balcony), Cagney's (1). (The old lady's two went to the ball pit and deck 8's aft table, the user, 2026-12-14.)

**Region 9: The bow.**

- **Covers:** deck 12 forward of Champs (31-82 m: the forward lobby, the chapel lobby and the chapel,
  the kids' pool, the Spinnaker and its balcony); the forward core's gold doors 12-11-10-9; the spa
  (deck 11, 29-74 m); the officers' cabins (deck 10, 40-74; deck 9, 23.6-74); **the bridge** (deck 10,
  25-40 m); deck 7's kids' clubs (21.4-74 m) through the forward lobby's gold door.
- **The way in:** **the wedding.** The party fills deck 12's forward lobby and the chapel lobby; the
  **wedding planner** (crew, a clipboard) stands at the rope on Champs' side of the lobby's door, the bride and
  groom with the guests behind its glass; her bubble shows a cake; nobody passes her (no bounce). The three-tier cake stands on its
  silver tray on Cagney's kitchen counter (deck 12, 168.7 m; on a side table until 2026-12-18) from the start, hers at any time (the user, 2026-12-17). **She balances it**:
  walking leans it back little by little, a step the way it leans rights it, standing rights it slowly; starts, stops, landings and the sun
  deck's gusts add to it; too far, and it goes over, its tiers apart off the tray (the pastry chef sighs; there is another). The way: the
  shuffleboard's disc, the sports court's balls, the sun deck (the old lady is gone), Champs, the lobby. The planner takes it, the couple
  cheer, the party walks into the Chapel, she last with the cake; the PRIVATE EVENT stand is shoved aside; the lobby clears.
  **In the Chapel, the ceremony** (she is free all through): the kiss, hearts, confetti; the bride throws her bouquet over her shoulder, the
  guests bat it on; a jump as it comes over her catches it, the 25th secret; missed, the old man tosses it back and the bride throws
  again, until she has it. It stands in a vase on cabin 8206's desk when she comes home with Bumbot. Then **the Officer's card** opens the
  gold doors: the forward core's lobbies on 11, 10 (the officers' corridor and the bridge's door at 40) and 9, and
  the kids' clubs' door on deck 7; the spa's "FULLY BOOKED" rope (its door at 74 m on deck 11) lifts at region 9.
- **Bumbot:** **on the bridge, near-catch 6** (remade 2026-11-25, `docs/near-catch-6-remake-log.md`, `src/world/bridge.js`).
  He washes on the console's aft end, the alarm station beside him (one big red button, a beacon); behind him, in front of the console, the security officer, who ran up here at the horn, frozen mid-creep with his net raised; under the ceiling at the forward end the escape hatch, shut. At the sight of them she is taken: she goes down on her heels, holds out a hand and calls him softly ("Pss-pss-pss", never her cry); he gets up and hops onto the station, over its button, toward her hand; the officer hurries after him on tiptoe and swings; Bumbot springs, and **the hoop comes down on the alarm's button**: it goes down, the beacon lights, the alarm. The hatch's lid drops and its ladder comes down; Bumbot, back on the console behind the officer, runs, leaps onto the ladder and climbs it into the hatch. The officer tugs his net free and goes over backward, the net over his own head; he sits so until the end. It is the one near-catch where he answers her: the ending is his coming to her when she stands still.
- **Hazards:** the sauna's steam puffing from its door every few seconds (a "fogged" scare, she fans
  herself); **the kids' clubs**: the pillow castle across Splash Academy (crawl through it), the knight and the king
  lobbing a pillow over it to each other (on her head: gag 26), two kids playing tag (into her: 27), and the ball
  pit in Entourage (a padded box she hops into and sinks to her waist and wades, slow, no scare; one tangerine among
  its balls); the Spinnaker and the officers' corridor are calm.
- **The book:** **the captain's, on the bridge's chart table** (a sea story, book 10).
- **Secrets:** **the bride's bouquet**, caught in the Chapel (26); the
  Spinnaker's piano (E: she plays a few notes; 10); the kids' pool's slide (she rides it; 11); the captain's cabin door
  (a name plate, the user's in-joke; nobody answers her knock; 12). Tangerines: the spa's reception (1), the
  Spinnaker's bar (2), Splash Academy's snack table (1).

**Region 10: Sunset.** The balcony forward of the spa (deck 11, 24-29.5 m) through the bridge's hatch;
the air; the mooring deck (deck 7, 0.5-21.4 m); the tip of the bow. The ending (§6.1.9). The mooring
deck's door into deck 7 opens from the mooring side after the catch, for the way home.
- **The two gulls across the glide:** each flies level to and fro; with her ahead of it and near
  its height it cries and darts straight at where her drift takes her (170 px/s, no homing: she can steer
  away or let the parasol go), then climbs back to its line. Flown into with no tangerine on her, **gag 22**:
  the parasol turns inside out, she looks up at it kicking her legs and drops out of the
  screen, softer than a closed parasol's fall, "Whoa-whoa-whoa!"; back on the balcony.
- **The mooring deck stays closed** (the user, 2026-11-18: "closed always"): like deck 11's open front, the
  ship's side under its railing and the plate sloping over its forward end are drawn whether she is on it or
  not (she is hidden behind the plate by deck 7's door); landing on it from the glide changes nothing.

#### 6.1.4 The stair cores, every flight

No flight is card-locked (the user, 2026-11-11). Routine blocks lift on the event named and stay open.
"Open" flights are open from the start.

| Flight | Forward core (74-82 m) | Midship core (102-110 m) | Aft core (194-202 m) | Atrium staircase (82-102 m) |
|---|---|---|---|---|
| 4-5 | Open | Open | Open | (floor on 5) |
| 5-6 | The security officer standing on it, gone at region 2 | The cleaner mopping its steps, lifts at region 3 | The dancers rehearsing on it, lift at region 3 | The photographer, lifts at region 3 (the double staircase, its only flight since 2026-12-11) |
| 6-7 | Open | Open | Open | (none: the two glass elevators, 6 to 10) |
| 7-8 | The florist's vases on its steps, lift at region 5 | The Art Gallery's auction boxes on its steps, lift at region 4 | The theatre's scenery paintings on its steps, lift at region 4 | (none) |
| 8-9 | Open (lobby doors gold) | Open | Open | (none) |
| 9-10 | Open (lobby doors gold) | Open | Open | (none) |
| 10-11 | Open | The stuck sofa, gone at region 6 | A fan sitting on the stairs, gone at region 6 (since 2026-12-15) | |
| 11-12 | The wedding: its flowers on the steps, bows on the rail; lifts at region 9 | Wet paint, lifts at the horn (since 2026-12-14) | The same fan, moved up a flight; gone at region 8 | |

The other vertical ways: the forward-cabins trunk (4-5, 50 m, free); the midships crew trunk (4-5-6,
125 m, blue: region 1's way on); the theatre's trunk (6 to 4, 240 m, one-way then
both ways); the Bliss/Magnum's trunk (6-7-9, 118 m, red, the way into region 4); the boat walkway's
ladder (blue gate on the promenade, free from above); the ladder past the drill (the promenade to the walkway at 208.7 m, folded up until she has come down it once from the walkway, then both ways; 2026-11-28); the laundry chute (9 to 4, green, down only);
the ventilation shaft from the linen room (9 to 8, one-way); the pool's hatch (11 to 10, one-way; the only way into deck 10's midships hallway, region 6); the sun cover (11 to 12 with
the socks, down any time); the bridge's hatch (10 to 11, after the alarm); the funnel's ladder and
stairway (12 to the top); the library's rolling ladder (to the top shelf). Elevators: free, each panel
lighting the decks she can reach.

#### 6.1.5 The cards

| Card | Colour | Who gives it | What it opens |
|---|---|---|---|
| Deck | Blue | The gangway officer, for his lunch (region 1) | The midships crew trunk (4-5-6) up into Bliss; the boat walkway's gate on the promenade |
| Entertainment | Red | The stage manager, for his pills (region 3) | The Bliss/Magnum's trunk up to deck 9; the stage door to the dressing room; the lighting booth on the theatre's balcony |
| Housekeeping | Green | The steward, for his round (region 4) | **The linen room's crew door** (so the shaft and region 5 need it); guest cabin doors, a steward's master key (the balcony cabin, the balcony guest's); the pantry on deck 5; the laundry chute and the laundry's door; the Garden Café's cold room |
| Officer's | Gold | Dropped by the rival at the horn (region 8) | Every reader: the officers' corridors on decks 9 and 10, the bridge's door, the kids' clubs' staff door |

Public doors are roped, not carded (2026-11-11): Magnum's door from deck 7's midship lobby ("CLOSED",
lifts at region 3) and the spa's door ("FULLY BOOKED", lifts at region 9).

#### 6.1.6 The people

**Decided (the user, 2026-11-13): everyone is drawn to her proportions**, about three and a half heads tall (a head
of 14 to 20 px on a figure about 60 px; hers is 17 of 59), checked by `tools/check_people.py --heads`. **Decided (the
user, 2026-11-26): a seated person sits in the room's own chair, as her husband sits at his table** (the chair
side-on, the back 1 to 2 px in front of its backrest, what is nearer us drawn again over them: `cover`).

Crew are friendly and never scare her; passengers and machinery are the obstacles. The people who give her an errand
or a thing are below; everyone else, where they are and what they do: `docs/population.md` §3 and
`tools/population.py`.

| Who | Where | Role | She brings | She gets |
|---|---|---|---|---|
| The gangway officer | Deck 4, the shell door | The first errand | Lunch (tray) | The Deck card |
| **The librarian** | The library, deck 6 | Her thread: the lost books | Each book, onto the trolley | The shelf filling; the nook at the end |
| The stage manager | The theatre's stage | Errand | His pills from his cabin on deck 4 (a load), or the Medical Center's strip of tablets (deck 3, in her pocket) | The Entertainment card |
| The steward | Deck 9's corridor | Errand; gone for good after it | A push at his trolley, past three doors | The Housekeeping card |
| **The honeymoon couple** | Deck 9's corridor, at their door | A one-press errand | Their picture taken | A book |
| **Her husband (the user)** | The Great Outdoors' entrance, by the ice cream machine; cabin 8206 at the end | The machine's keeper; the quiet moment | The mix's canister; a perfect cone | The machine never empty; a book |
| The kid with the water pistol | The pool deck | Hazard, then asleep (optional) | A perfect cone (melting tray) | No more squirts, the gulls off the pool deck |
| The old lady | The sun deck, deck 12 | Nobody passes her (an invisible wall, 2026-12-14); up and away as Bumbot leaps her lounger (the horn's scene) | A mojito (optional, tray) | Her book; her parasol after the horn (her book too, if she never had her mojito) |
| The engineer | Deck 12's technical door (he stays there) | Errand: the way up the funnel | His coffee from the station by the ice cream (hot; filled full there, 2026-12-06: E anywhere at the station, she crouches with a cup under an urn's tap and holds E, the meter grey, green, red as the ice cream's; let go in the green, a full cup; in the grey, a cup he refuses and is gone; in the red, or filled to the top, it overflows: her burnt gag, the cup broken, a little smoke off her hand, then her checkpoint) | His book, the ladder's chain unhooked |
| The balcony guest | Deck 10 aft, on his balcony | Errand | His door opened from inside | His balcony door; a book |
| The wedding planner | Deck 12's forward lobby | Errand | The cake from Cagney's (tray) | The lobby clears |
| **The rival security officer** | Regions 1 (on deck 5's forward stairs), 3, 4, 8, 9 | The comic rival: his blunders open the ship | | His card, at the horn |

#### 6.1.7 The hazards and obstacles

Every hazard has a tell, a response and a verb that tames it (§6.1.2). Each one, where it is, its scenarios, its gag,
its sounds and its checks: `docs/population.md` §2.9; how she takes a hit: `docs/plan-three-uses.md` §1.6; what the
cry and the lunge do to each: §3.2 and `docs/plan-three-uses.md` §2. The measure of the walks:
`tools/check_corridors.py`.

#### 6.1.8 Bumbot's beats

Each region has one, placed at the lock she cannot pass yet, so that he is literally the map. Six
near-catches, each with a different escape, four glimpses (the forward stairs, the glass elevator, a balcony rail,
the horn's bar), and the catch. Between them, the background glimpses of §4 (a tail round a corner, a shape past a
window) go on.

| Region | Where | What he is doing (his clip) | The beat | His escape |
|---|---|---|---|---|
| 1 | The Seven Seas' pass, on its counter | Eating the lunch (`eat`) | Near-catch 1: her cry, a pause, her dash; the fruit bowl off the counter's end | Along the counter behind her and out forward; a tail up the forward stairs |
| 2 | The atrium; the Library | Sitting in the glass car; asleep on the return trolley (`asleep`) | A glimpse up the glass elevator; near-catch 2: her tiptoe and her reach, his leap off the trolley | Through the rope stand, which goes over into the Library's aft door |
| 3 | The stage | Washing in the spotlight (`wash`) | Near-catch 3: the rival out of the wing, his net on the hanging lamp | Into the fly rope's loop (`rope`), and up with it as the lamp comes down under the rival |
| 4 | The linen room | Asleep on the bottle shelf (`asleep`) | Near-catch 4: off as the cart she pushes bumps his shelf, the cart's stack of pillows scattered by his spring | Into the shaft's mouth, its cover knocked off as his paws reach it; nothing of him in the shaft after |
| 5 | Deck 8's forward lobby | | A glimpse (planned; not built) | A tail up the stairs |
| 6 | The pool's edge | Fishing (`batting` over the rim) | Near-catch 5; the kid squirts him | Into the pool over her head, a paddle back to the rim, out, the wet shake, up onto the drain lever's grip, thrown across the hot tub |
| 7 | A balcony rail | Swiping at a gull (`batting`) | A glimpse | Off along the rails out of the picture |
| 8 | The horn's top bar, on the funnel's top | Sitting | Her pull at the horn's cord | Straight up, down onto the platform behind her, down the stairway, through the sun deck and by the kids' pool to the bow |
| 9 | The bridge's console | Washing; he comes to her call onto the alarm station | Near-catch 6; the officer's net comes down on the alarm's button | Up the hatch's ladder |
| 10 | The tip of the bow | Sitting, looking out | The catch: she stands still, he comes; she bends, he jumps into her arms | None |

#### 6.1.9 The ending (the end goal: catching Bumbot)

![The tip of the bow at sunset, a mock-up](docs/brainstorm/ending-bow-sunset.png)

1. **On the bridge** the rival's net hits the alarm; the emergency hatch in the ceiling releases (it
   stays shut until then, so she can't go early). Bumbot shoots up through it by the ladder at the bridge's
   forward end.
2. **Out on the balcony forward of the spa**, right above the bridge, the sun starts to set: sunset
   appears nowhere else in the game (§5.2). The camera slides forward and down at normal zoom to
   show him settling at the tip of the bow, then comes back to her. So she can't get lost: there is
   one way forward from the moment he escapes. The balcony is closed off from deck 12 by the tall glass windscreen
   along the front of the Spinnaker balcony; the hatch is the only way.
3. **She glides down on the parasol**, about four decks, to the mooring deck, **through gusts and past
   two gulls** that cross her path: the parasol's test. A miss (a gull flown into, the parasol closed too high, the
   sea past the tip) brings her back onto the balcony itself: a short loop. A short glide is caught by deck 8's
   forward terrace: not a miss.
4. **At the very tip of the bow** she stands in the wind, arms spread (the arms-wide pose stays in her
   sprites from the user's earlier bow view). All game she lunged and he ran. Bumbot is behind the
   mooring deck's railing, which obscures him (the user, 2026-11-25). Coming at him she drives him back along the deck, and cornered he darts past her; standing
   still within a few metres, he comes, and after three seconds the scene plays (arms wide, he comes to her feet, she
   bends, the same pose as every near-catch, and this time he jumps into her arms).
5. **The way home:** a fade, then she carries him from the mooring deck through its door into deck 7
   (it opens from the mooring side now), up through the ship she opened, back to cabin 8206, where
   **her husband is waiting** (he has left his table for the evening). The walk is hers to make, at her pace, with him
   on her arms (a state of her character: holding him, walking, standing).

As built (2026-11-14, step 10, and after; the reasons: `docs/progress-decisions.md`):

- The sunset is a second sky and sea faded over the day's, the sun half sunk ahead of the bow,
  and one warm light over the whole ship; from the balcony's scene until the day after the catch.
- With him in her arms: a calm walk, a lower jump, no hands for anything but doors and
  elevators, and nothing scares her. The kids' fort is put away for the night.
- **The way home is the only way (Decided 2026-12-03, the user: "a player isn't necessary aware that
  they're supposed to go to the cabin").** Off the mooring deck, deck 7 has no way up or down before the
  forward lobby (74 to 82 m), and deck 8's forward corridor holds only cabin 8206 and the terrace; so the
  lobby is closed on both decks, from the catch until she is home, and nothing else:
  1. deck 7, aft of the stairs up, in front of the lift and the aft door: the four wedding guests from the
     Chapel, waiting for the lift on their way to the reception (away from the Chapel that evening);
  2. deck 7, the stairs down: she just cannot go down them while she holds him, nothing placed there
     (the user: "Simplify");
  3. deck 8, aft of the stairs, in front of the lift and the aft door: the evening's art auction, a rope
     with its card ART AUCTION and a gallery cart of framed paintings;
  4. deck 8, the stairs up: gala-night portraits, the photographer at the flight's foot and the lady he
     photographs on its second step (three lower since 2026-12-12); she just cannot go up them.
  What stops her at 1 and 3 is a wall that holds only while she holds him; the wedding guests are in her way, so
  in full colour, in front of the lift's frame; the photographer and the lady, not in her way, at half their
  place's wash, as the party's birthday girl is all game. And at the tip of the bow, while she holds him (only
  then), the forward rail is a wall to the sky: she cannot hop over it into the sea.
- In the cabin her husband (still the stand-in) sits by the desk; she steps onto the bed, Bumbot
  curls up on it between them, she sits by him on the bed's edge, her near leg hanging over its side
  (her own clip, 2026-12-05, the user's); the win screen comes over the scene (§6.4).
- **The day after (an addition):** a key, a fade, and the game goes on at midday, Bumbot asleep
  on the bed for good, so everything left to find can still be found.
- The mooring deck can be reached from deck 8's forward terrace (a jump down) at any time: before
  the sunset there is nothing there and the only way off is over the rail, which puts her back
  on the terrace; after it, that is a way round the glide.

#### 6.1.10 The funnel's top (Decided)

A steel stairway up the funnel's sloped front (about 45 degrees, so the game's normal stairs work),
starting where the existing ladder from deck 12 comes up on the roof. Up there: Bumbot on the horn's bar, **the horn**
(her pull sends him off through three places she knows: §6.1.3, region 8; the engineer stays at his door) and
**the lookout telescope** (a look down at the Great Outdoors' soft-serve machine and her husband there, §6.1.11). From deck 12 she can't see the
top (about 640 px over the floor; the camera shows about 135 px over her): the climb is a discovery.

#### 6.1.11 Secrets, pictures and quirks

**The secrets (Decided, the user, 2026-12-05; `docs/plan-secrets.md`): twenty-five, and nothing else is one** (eighteen
until 2026-12-09, when the user made the laundry chute the nineteenth, 27, and the Art Gallery's cat portrait the
twentieth, 4; the towel animals, 28, the twenty-first, and the Medical
Center's bell, eye chart and scale, 29 to 31, all 2026-12-13; Guest Services' microphone, 32, 2026-12-14). A secret
chimes when it is completed (the first time only), is recorded, and is counted on the win screen ("Secrets found");
every one goes through the same code (`world.secretFound(id)`, the list `SECRETS` in `src/config.js`, their ids `sec_`).
Their refinements, each the user's note, are in `docs/plan-secrets.md`: **all twelve done 2026-12-06** (the Chapel's
ceremony as built, its own check left to plan-the-rest's row 94; what each changed state does afterwards is
`docs/after-states.md`, to be addressed next).

| # | Secret | Where | Completed when |
|---|---|---|---|
| 2 | Bliss's dance floor | Deck 6 | She has danced (standing still 1 s; with her husband once he is free) |
| 3 | The spotlight | Deck 6, on the stage aft of the trap door, in the spotlight (after near-catch 3) | She has bowed (standing still 1 s) |
| 4 | The cat's portrait | Deck 7, the Art Gallery, 140 m (Bumbot as a nobleman, on an easel) | She has looked at it (a second still in front of it, or ↑): her back to us, she scratches her head, then turns to us and shrugs (the user, 2026-12-09) |
| 5 | The sea cabin | Deck 10, 139.6 m | She has bounced on its bed |
| 8 | The sports court | Deck 12 | Her shot goes in |
| 9 | The telescope | The funnel's top | Her first look |
| 10 | The Spinnaker's piano | Deck 12 | She has played |
| 11 | The kids' pool's slide | Deck 12 | She has ridden it |
| 12 | The captain's door | Deck 9, 30 m | Nobody answers her knock |
| 14 | The giant chess set | Deck 11 | She has moved a pawn (it stays moved) |
| 15 | The hot tub | Deck 11 (after near-catch 5) | She is out of it again |
| 16 | The casino's jackpot | Deck 7 | It pays out (three tangerines) |
| 17 | Los Lobos' piñata | Deck 12 | It breaks (the dash or a lob: two tangerines) |
| 18 | The odd book | Deck 6, the Library | It opens the reading nook (only then) |
| 19 | The galley's crate | Deck 5, inside the galley | It breaks into splinters (the dash), or gives way under her (come down on): two tangerines, hers after a moment |
| 21 | The cat photo | Deck 6, the Photo Gallery, 158.8 m | She has looked at it (standing under it a second, or ↑ there): Bumbot in it yawns and strolls out of the picture; empty until her next respawn |
| 22 | The engraving | Deck 7, the lighting catwalk | E opens its close-up |
| 24 | Cabin 8206's shower | Deck 8 | Her shower is over |
| 26 | The bride's bouquet, caught | Deck 12, the Chapel (after the cake) | A jump as it comes over her (the user, 2026-12-17; watching the ceremony was the secret before). The bride throws it again until it is hers, on coming back and after the ending too; then in a vase in cabin 8206 |
| 27 | The laundry chute | Deck 9, the linen room's hatch, to the laundry on deck 4 | She pops up in the cart of towels with a towel on her head (the user, 2026-12-09: "After the descent, when she pops up with a towel on her head, the chime plays (only first time)") |
| 28 | The towel animals | Deck 10 aft, the linen cart, 241.05 m | The hand at the last cabin's door has taken her first one: the heart (the user, 2026-12-13: "Chime on the first use"). Each gives a tangerine, one animal until her next respawn |
| 29 | The nurse's bell | Deck 3, the Medical Center's desk | Nobody comes: she turns to us and shrugs (the user, 2026-12-13: "every usable item in the Medical Center a secret") |
| 30 | The eye chart | Deck 3, the Medical Center | She has looked at it, scratching her head, and turns to us and shrugs |
| 31 | The scale | Deck 3, the Medical Center | She has read it and stepped down |
| 32 | The ship's loudspeaker | Deck 5, the microphone at Guest Services' counter | She taps it, it squeals, everyone on the atrium's floor covers their ears (the view goes out to the whole of it) and looks at her; she turns to us and shrugs (the user, 2026-12-14) |

**The pictures** (the hidden extras of §6.4, the user's photos): seven (six until 2026-12-09), a framed picture E opens full screen, the
same every time, no chime (the user, 2026-12-05); counted on the win screen ("Pictures found"): the lifeboat, La
Cucina's wall, deck 8's first balcony (the easel), the reading nook, the Sushi Bar's wall (`pic_sushi`, 2026-12-06: the user's photo of
Bumbot eyeing crab sticks; it was the Chapel's, which the user took out: secret 26), and deck 7's forward plaque wall (`pic_plaque`, plan-the-rest row 90, 2026-12-05: the piece on the wall is the
frame; since 2026-12-06 the user's watercolour of a reader, small in a gold frame in the certificate's place), and her crew cabin's
picture over her bed (`pic_crewcabin`, the user, 2026-12-09: "This we're turning into a picture as well. Not a secret": the
small picture of Bumbot by the fruit bowl drawn into the room, pulsing by its frame; E opens the photo it came from,
blurred round him and the bowl and redrawn, his lost whiskers drawn back; `assets/source/photos/crewcabin/`). The lighting catwalk's engraving is no picture: secret 22.

**Not secrets** (the user, 2026-12-05): no chime, no record, never called secrets. They stay as moments of hers:
the occupied stall's knock (deck 12's restrooms), the ice
cream for herself (deck 11), the reading chairs and the reading nook's armchair (only the odd book's opening of the nook
is a secret), the shaft's grilles' looks down (the linen room to deck 8), the arms-wide pose at the bow's tip before he
comes. **The Four Seasons' ice swan** (deck 5) is a background piece only. **The restrooms' hand dryer** is not
interactable. The tangerines lying behind crates elsewhere (the Great Outdoors' service station) are tangerines, not
secrets; "the pantries' crates" were never built (deck 5's pantry has one tangerine).

**The things to find (Decided, the user, 2026-11-15; `docs/plan-three-uses.md` §4.1): twenty, of
four kinds** (Bumbot's eight, four more books, four of hers, four of her husband's). The HUD counts each kind found
from its first find. Region 1's first four: Bumbot's ball (his rattle ball; deck 4: three fetches for the dog on
a lead, and its owner hands it over), his ball of wool (deck 5, the knitting lady's basket), his
feather on a stick (his own toy from the user's photo; since 2026-12-09 on Entourage's air hockey table on deck 7, mirrored, its handle
along the top and its cord and feathers hanging off the forward end, in his car's place: the user's; the car is the prize of the Arcade's
claw machine, a mini game on its close-up, src/world/claw.js; it had been on deck 4's shelf at the top of a climb, taken from up there), and
her little flag of Ukraine (deck 5, among the port flags on the Shore excursions desk). Someone thrown
a tangerine eats it from the hand, bite by bite (`people.eat()`). Data: `KEEPS`, `ROLLERS`,
`DOGS`, `SKIMMERS`, `BREAKFASTS`, `CLIMB`, `KNITTER`, `DESK_FLAGS` and the `keep_*` lines of
`ITEMS` in `tools/population.py`.

#### 6.1.12 Art to make

The art list of the 2026-11-10 plan, all made or dropped since (kept in `docs/progress-decisions.md`); what is still to
make is in `docs/plan-the-rest.md`.

#### 6.1.13 How we proceed: the build order

The build order of 2026-11-11 is `docs/build-plan.md` (steps 0 to 12, all built); what is left: `docs/plan-the-rest.md`.

#### 6.1.14 Considered and dropped

The ideas dropped while planning (2026-11-10 and 11) are kept in `docs/progress-decisions.md`; those dropped since are
in each remake's log.

#### 6.1.15 Still open (the user's)

What waits for the user: `docs/plan-the-rest.md` §9.

### 6.2 What the code can already do

The blockout's mechanisms (kept in `docs/progress-decisions.md`): the locks are on since step 0 (CLAUDE.md); a part of
a deck hidden until she enters it (`LOCKED_PARTS`) is off: `docs/plan-the-rest.md` §9, U8.

### 6.3 Tangerines

**Decided (the user, 2026-11-15 and 2026-11-19): 56 placed on the ship; 57 since 2026-12-06**, when the casino's jackpot was
remade to pay three, not two. Each of these is hers once. **And one source without end (the user, 2026-12-13): the towel
animals** (deck 10 aft, §6.1.11, 28), a tangerine for each, one animal until her next respawn. "Load from last checkpoint" in the
pause screen is a respawn too, so she can fold, load and walk back as often as she likes: left so (the user: "Leave as it
is"), slow as it is. They are counted as found (`save.given`), and so the count on the win screen and, after the ending, on
the pause screen has no "of". The three painted in the bowl on her crew cabin's desk on deck 3
are real ones (`tan_3_bowl_*`), so all but the lunge is hers from the first minute; every D costs one (§3.2). No
carrying cap, and the game can be finished without them. **A tangerine lies on food service or in a fruit bowl** (a
tray, a trolley's plate, a bar, a bowl, a crate in a store, a balcony table), or where the story put it; never on bare
furniture, balanced on a thing, in the air or behind someone (`SEATS` in `tools/population.py`; each one:
`docs/population.md` §2.3). A run typically spends 25 to 30 of the about 42 a first player finds
(an estimate of 2026-11, before the towel animals).

### 6.4 The win screen

- **Win screen** content: **Decided** (the user, 2026-12-05): **no personal message**; the screen is its look below,
  the name and the table.
- **The win screen's look** (**Decided**, the user, 2026-12-05, from a mock-up in the game): the whole screen
  dimmed (86%); the game's name at the top in the welcome screen's own lettering and sun colours (БУМБУСІК in
  Ukrainian); no line under it; a table in the popups' lettering, each "n of N" / "n з N"
  (the tangerines a count alone since 2026-12-13, there being no end of them):
  tangerines, Bumbot's items, Bumbusik's items, her husband's items, pictures, the books given back at the Library
  ("Books returned", of 15), secrets (`WIN` in `src/config.js`, `winScreen` in `src/world/finale.js`); in Ukrainian
  each name the count's word first ("Мандаринок знайдено", "Речей Бумбусіка знайдено", "Книжок повернуто"); under it "Press E: the ship is still yours to explore" (X with the
  controller). The HUD stays as it is under the dim (the user). What counts as a secret: the twenty-five of §6.1.11
  (`SECRETS` in `src/config.js`). **The win screen is done** (the user, 2026-12-05).

---

## 7. Technical approach

### 7.1 What the game has

- **Systems, each described where it belongs:** a camera on both axes that stops following on a long fall (§5.6);
  a tile world of decks, walls, floors and openings with ladders, stairs, lifts, escape trunks and doors (§5.1, §6.1.4);
  locks and the cards that open them (§6.1.5); carrying (§6.1.2); breakables, gone for good to the lunge (§6.1.2);
  the cry and the lunge on tangerines (§3.2); Bumbot's beats and the catch (§4, §6.1.8, §6.1.9); checkpoints and
  scares (§5.5, §5.6); the sea and the far background (§5.2); keyboard and Xbox controller on the same actions (§3.1).
- **Screens:** the welcome screen, the start sequence and the intro (the user's `docs/intro.md`, built in
  `src/intro.js`), play, and the win screen (§6.4).
- **Hints** (Decided, the user, 2026-11-14, revised 2026-11-20): no progression hints, never a text or a sign
  saying where to go or what to do next; but every new mechanic is explained once, the first time it is hers, by
  a hint giving its keys or the controller's buttons, whichever she plays with (`hint.*` in `src/lang.js`). Labels,
  the ship's signs and plates and the people's pictogram bubbles are not hints. **A hint holds the game** (Decided,
  the user, 2026-12-06, "Hint popup refactor"): the screen is dimmed, the hint on the hints' brass plate in the middle
  of the screen, a smaller line at its bottom saying how to go on ("Esc to continue", "B to continue"), and only Esc
  or the controller's B closes it; she is held as in a close-up. It never comes in the middle of something: after a
  scene (near-catch 1's dash), a close-up or her first tangerine's flight to the HUD, a beat (0.6 s) later. The first
  plate, as the intro hands her over, has two lines: how to move and jump, and what E is for (no hint of its own at
  her door since then). The reading rows' two hints (choosing, giving back) stay over her as they were.
- **Two languages** (Decided, the user, 2026-11-14): English (the default) and Ukrainian; every word the game says
  is in `src/lang.js` in both; the ship's own signs and plates and her «Кісюнічка!!!» stay as they are. The welcome
  screen's LANGUAGE button switches it; `?lang=ua` for a session.
- **Sound:** effects only, all synthesised (`src/sfx.js`); the one music is Magnum's pianist's (2026-12-05). M mutes.
- **Save:** written at every checkpoint to the browser's localStorage (with it, where Guest Services' letters and her songs at the piano have got to, the user, 2026-12-18); off while the game is made (`DEV_FRESH` in
  `src/config.js`, set to false before the gift).

### 7.2 Stack

Phaser 4.2.1, vendored (`vendor/phaser.min.js`); plain JavaScript ES modules, no npm and no build step. The maps
(`maps/ship.json`, `maps/world.json`, Tiled JSON) are generated from `tools/ship_layout.py` and `tools/population.py`
by `python tools/build_ship_map.py`, never edited by hand. Run locally with `python tools/serve.py` (caching off).
Hosted as static files on GitHub Pages, every asset path relative; for now Pages serves the `placeholder` branch
(switched back to `main` at the release). How to run, test and build: `README.md` and `CLAUDE.md`.

### 7.3 Building order

The whole of it is built (`docs/build-plan.md`, steps 0 to 12); what is left is in `docs/plan-the-rest.md`.

### 7.4 Alternatives considered

Plain Canvas (we would write collision, camera, gamepad and loading ourselves), DOM/CSS (too many nodes for a whole
ship) and Godot (a heavier download): Phaser chosen.

---

## 8. Where the work stands

Not here. **What is left to build** is in `docs/plan-the-rest.md` (with `docs/fill-method.md` for part 11's fill);
the building sessions mark it. **Why each change was made** is in `docs/progress-decisions.md` (from 2026-11-13;
the checklist kept here until 2026-12-05 is at its top), the `docs/*-remake-log.md` files and
`docs/part-11-round-3-log.md`. **Design decisions** are recorded in their own section of this document, tagged
Decided / Proposed / Open / Later.

**On deck 10, what is above it is not shown at all** (Decided 2026-12-03, the user: "not show what's above deck 10
at all. Just for the deck 10"): solid dark over everything above its ceiling while she is on it; up the bridge's
hatch it lifts by her height on the ladder, gone before it can cover her (`DECK_VEIL` in `src/config.js`, the ship
scene's `updateDeckDim`).
