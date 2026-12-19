"""The ship's people (GAME_DESIGN.md §6.1.6, docs/population.md §7): each one's PixelLab character
and the clips the game uses. `python tools/fetch_people.py` downloads their frames into
assets/source/people/<name>/ (the standing pose `stand.png`, the figure turned to us `front.png` and away `back.png`, each animation's east frames
`<animation>/<i>.png`); `python tools/build_people.py` packs them into assets/sprites/people-<n>.png (one grid in parts).

All are PixelLab v3 characters at 64 px, side view (two generations each): that came out at her
height and nearest her look (2026-11-13; a "standard" one was 71 px tall and realistic). Clips are
made with animate_character, east only: a template clip, or skeleton-v3 with one of its moves
(walk, eat, talk, sit_seat...) and poses on top.

**Proportions (the user, 2026-11-13): everyone is drawn to her standard,** a head (hair in, hats
and buns out) of 14 to 20 px on a figure about 60 px tall: hers is 17 of 59. v3 from text does not
keep to it whatever the description says ("realistic proportions, small head" still came out with
a 24 px head): twenty-four of the first hundred came out chibi or near it and were redrawn. **What keeps it:
mode="pro" with style_character_id** = a figure that has it (the drill's officer
3ed991ae-cf74-4ce1-a636-8549344290a6 for men, the cabin maid 4677d8f1-5586-41e1-b13e-53d9bdd49ffc
for women), size 64, view "side": ten generations each, a strict side view. Check a new figure
with `python tools/check_people.py` before placing it. The first characters of those, kept on
PixelLab: rival 68ef5f08, porter 3ad54560, lady 45a8f48c, stagemanager 0c00142e, steward f2cc7401, groom 0c16e385, queue_d 4ae6c188, sleeper 071b5059, curlers 2ad7be74, teppan_chef_b 0ed63716, champs_b 81fa22b4, photographer 89836c72, fan_a 91c28911, fan_b 23af878f, runner c63d9718, cleaner 47c5aa91, dj d1ef2972, fan_c 25aa68a6, receptionist b0851098, librarian 10f3bef9, queue_b ec3c837c, teppan_chef_a 9190cb8c, lobos_waiter 64db2435, champs_a 5f10becb.
**A second round (the user, 2026-11-25): nine more** that the first review passed or that came after it
(the tourist, the Windjammer's barmaid, the model ship's guest, the casino's cowboy, the spa guest behind the
"Do Not Disturb" door, deck 8 aft's door guest, the two steppers, deck 10's officer), redrawn the same way. The
model ship's guest lost his captain's cap and blazer ("looks like a captain to me"); deck 8 aft's door guest is
an elderly lady woken up in her nightgown (she was a lady in a sun hat and a beach dress, "out of place"). Their
first characters, kept on PixelLab: tourist 5d966249, barmaid a0121f2c, modelguest d15bae3f, cowboy 9aa4a55c, spaguest d816e0d8, swing_sunhat 657f90b7, stepper_a b360c69a, stepper_b 6be4ce88, officer_10 3c827584.

A template clip (breathing-idle, walking) redraws the figure and can shrink it by half a head: for a
figure that is seen both standing and in the clip, make it with mode="skeleton-v3" and the same
template_animation_id (three generations), which keeps its size (the photographer's "idle2").

name: (character id, {clip: frames per second}, options). A clip is an animation of that name on
the character; "stand" is its standing pose. Options: "flip": the sprite was drawn facing west;
"scale": shrunk by that much (a seated figure that came out as tall as the standing ones); "cut":
{name: (clip, [frames])} a loop made of some of a clip's frames.
"""

CAST = {
    # Region 1.
    "officer": ("4d3e6422-a934-40e0-a47d-e841378610ae", {}, {}),
    # Region 1's decks filled (docs/plan-three-uses.md §4.2, step 4, 2026-11-16): the dog on a lead
    # on deck 4 (PixelLab pro flash, the dog template; shrunk to a small dog beside her), the lady
    # knitting in her open cabin on deck 5 (seated in her clip), the paper round's steward on deck 5.
    # (The dog and its owner made again together, 2026-11-17, the user: "the lady and the dog are
    # loosely connected": one picture of the two, PixelLab pro in the cabin maid's style,
    # dddf2b55-1eaa-44ca-a309-48a637f7ecf6, cut apart by hand. The dog's side view redrawn standing
    # and made a character by Pro rotate; its walk and its sit are PixMiniMax clips of that picture
    # (the sit toward the approved sitting dog), its run the dog template in skeleton-v3: so
    # **don't fetch the dog or the owner with fetch_people.py**, their frames are kept by hand. The
    # first dog, 0e7afef8, and every try: assets/source/people/dogowner-raw/README.md.)
    "dog": ("be63988d-bf91-4122-a1da-eecd4fa4b65b", {"walk": 10, "run": 14, "sit": 8}, {}),
    # (Her together clips with the dog, 2026-11-17: the lead wound round her legs, tied, unwound;
    # the tennis ball tossed.)
    # (The ball in her toss is his rattle ball since 2026-12-02, drawn over her hand, in its own colours as the
    # world's picture is: on the palette its red went orange.)
    "dogowner": ("dddf2b55-1eaa-44ca-a309-48a637f7ecf6", {"wind": 10, "tied": 6, "unwind": 10, "toss": 8},
                 {"own": {"toss": ["2c0702", "350901", "4f1f12", "94180b", "a1160b", "af5500", "b75700", "bc170a", "c5180b",
                                   "c66b00", "df8900", "e28e00", "ef2418", "f6a600", "f8aa00", "faad00", "fb4330", "fdd114"]}}),
    "knitter": ("eb35357d-18aa-421d-b6d9-80dedffa4446", {"knit": 4}, {}),
    # (His skim's first three frames, a finger licked, lost the stack from under his arm: the flick
    # is its last five.)
    # The breakfast round on deck 5 (the user, 2026-11-16): her hands empty, the tray a picture of its
    # own carried in them (`carry`, both hands forward), her walk back empty-handed; wheeling her
    # trolley, her hands on its handle (`push`, 2026-11-17: v3 with the game's own trolley in the
    # picture, then taken out, `assets/source/people/roomservice-push-start/`; at 6 a second her
    # feet keep pace with her 0.8 m/s).
    "roomservice": ("73e8022b-ee91-4675-a256-57090a635979", {"walk": 8, "carry": 8, "push": 6}, {}),
    # (The second paper round, deck 5 where the forward cabins meet the stair hall: the user, 2026-11-16.)
    "paperwoman": ("af3c4fce-746e-4c24-9058-e257d237e716", {"walk": 8, "flick": 10, "bite": 6},
                   {"cut": {"flick": ("skim", [0, 1, 2, 3, 4, 5])}}),
    "paperboy": ("9682e0a2-dfb9-4142-ba02-344f936a875d", {"walk": 8, "flick": 10, "bite": 6},
                 {"cut": {"flick": ("skim", [3, 4, 5, 5, 6, 7])}}),
    # (On the bridge, region 9: "swing" is the net brought down, cut from "swat"; a first try,
    # "lunge", ran with the net over his shoulder.)
    "rival": ("c76f8ffa-277f-405f-ae3b-0268a53e2fb4", {"trip": 12, "peek": 5, "swing": 10, "charge": 16, "upstairs": 4, "search": 8},
              # (`upstairs`: his head back, looking up the stairs he stands on; down a moment, and up again. `search`, the sun deck: on his
              # hands and knees, a look along the floor and to us, his head up to listen; a round of 8.5 s. `peek`'s frame 4 is where the horn finds him.)
              {"cut": {"swing": ("swat", [2, 3, 4, 5, 7, 8]),
                       "upstairs": ("gaze", [0, 1, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 6, 6, 5, 5, 4, 4, 5, 5, 6, 6, 7, 7, 6, 6, 5, 5, 4, 4, 3, 2, 1, 0, 0]),
                       "search": ("floor", [0] * 7 + [1, 2, 3, 4, 5] + [6] * 6 + [7, 8, 9] + [10] * 8 + [11, 12, 13, 14, 15] + [0] * 9
                                  + [16, 17, 18, 19] + [20] * 14 + [21, 22, 23] + [0] * 4)}}),
    # (His `bite`: a tangerine to his mouth, a bite, the hand down, chewing: src/world/people.js `eat`.)
    # (`tip`: his hand from the cart's handle to his cap's brim, a nod, and back: 8c, she sat on his
    # bags; v3 from his pushing frame, 2026-11-17.)
    "porter": ("00c30095-76c1-4898-a423-34f740532970", {"bite": 6, "tip": 8}, {}),
    "waiter": ("3423e6b8-f2d5-423f-86ee-b9c77809194c", {}, {}),
    # (Deck 4's 42, 2026-11-30: his walk with the map and his map held out added by hand, `tries-deck4/cast_deck4.py`.)
    "tourist": ("05cf58ce-22b8-4652-acbf-33d8882082c7", {"walk-map": 8, "show": 8, "bite": 6}, {}),
    "robe": ("9d68ff5f-80b7-4187-86a9-7cd9eff01bed", {}, {}),
    "stewardess": ("29866bd3-ce11-4319-8e99-7d6de7ffaef8", {}, {}),
    "receptionist": ("8adf75c5-2558-4a05-aa70-b0f9749f1348", {}, {}),
    "photographer": ("5e90962a-b76e-453f-a096-265ee177de4f", {"idle": 4}, {"cut": {"idle": ("idle2", [0, 1, 2, 3])}}),
    "gentleman": ("4a0085ce-78f1-476c-8863-3f3fc461190f", {}, {}),
    "lady": ("e321871f-7108-427e-bd99-c4e260ed9428", {}, {}),
    "cleaner": ("efe40b7d-0352-4356-bf82-dc77f19def4d", {"bite": 6}, {}),
    "agent": ("4f239177-54ca-4b07-b1e6-7d9475c8d35b", {"walk": 8, "bite": 6}, {}),
    "maitre": ("8336eefc-5d4f-452c-b70d-d3ca545505c8", {"bite": 6}, {}),
    "chef": ("6ca50f05-0ef1-4094-af3c-9ec00846cd36", {}, {}),
    "folder": ("fe49270a-7cd3-4f5d-84ee-3e47316bc16f", {}, {}),
    # Diners, seated on the restaurants' own chairs, shrunk like every seated figure: PixelLab draws a seated one as
    # tall as a standing one.
    # (2026-11-26, the user: "Fix all of them ... add more variety to people": the diners sat in chairs of their own
    # drawn over the restaurants' chairs. Each is now a new person in the approved one's pose with no chair
    # (edit_image_pro_flash of the old still, "a different person in exactly the same sitting pose ... remove the
    # chair"; the edit's image id stands for the character), sitting on the game's own chair. Kept by hand:
    # fetch_people.py's `BY_HAND`. The old ones' characters, kept on PixelLab: diner_red 6dc96ff4, diner_suit 126b575d,
    # diner_teal f2700aec, diner_linen 89dfbeac, surfer 33bd2921, cagneys_her c3fb03be, cagneys_him cbf3d679,
    # sushi_a ab3f381b, sushi_b e0b56bbe.)
    # (La Cucina's two made again with a loop each, the user, 2026-12-18: cucina-raw/README.md, its CLIPS and CYCLE are these numbers; the
    # old two, `cucina_lilac` f33e61b3 and `cucina_mustard` 9736d722, kept in their folders, the source of the new ones' rough.)
    "cucina_lady": ("", {"hold": 0.25, "up": 8, "rest": 0.4, "lift": 7, "gaze": 0.28, "sigh": 4, "down": 8}, {"canvas": True, "own_colours": True}),
    "cucina_man": ("", {"hold": 0.4, "drum": 10, "lean": 8, "look": 0.5, "back": 7}, {"canvas": True, "own_colours": True}),
    # (The Seven Seas' aft two, made again with loops, the user, 2026-12-19, 5ZO, plan 7n; assets/source/people/seasaft-raw/clips.py: the lady in the plumed hat for the one in navy, whose
    # folder `seas_navy` is kept, and the man in white, `seas_white` before.)
    "seas_hat": ("", {"hold": 0.2, "sip": 8}, {"canvas": True, "own_colours": True}),
    "seas_white2": ("", {"hold": 0.4, "lift": 8, "read": 0.7, "lower": 8, "reach": 8, "tie": 5, "rest": 8, "up": 7, "hope": 0.45, "back": 6}, {"canvas": True, "own_colours": True}),
    # (The waiter's two diners at tables 2 and 4, the user, 2026-11-28: edits of the two above, "a different person in
    # exactly the same sitting pose"; assets/source/people/waiter-raw/diners/.)
    # (The forward room's two, made again with loops, the user, 2026-12-19, 5ZM, plan 7n; assets/source/people/seas-raw/clips.py: the lady in the turban for the one in green,
    # whose folder `seas_green` is kept, and the man in burgundy, `seas_burgundy` before.)
    "seas_turban": ("", {"hold": 0.2, "sip": 8}, {"canvas": True, "own_colours": True}),
    "seas_burgundy2": ("", {"hold": 0.35, "drowse": 4, "sleep": 0.8, "start": 10, "settle": 5}, {"canvas": True, "own_colours": True}),
    # Region 2.
    "librarian": ("c7f368e7-11e5-4d3b-b5dd-112c8f71a53a", {"shelve": 7, "idle": 4, "shush": 6, "flinch": 12}, {}),
    "jogger": ("26773aee-c797-4c20-950d-47db78465fda", {"run": 12, "sorry": 10, "scratch": 5},
               # (9b, 9c: "sorry", his far arm up to scratch the back of his head, then "scratch" back and forth;
               # made in assets/source/her-mishaps/batch-4a/starts/jog9/sorry/, 2026-11-19.)
               {"cut": {"scratch": ("sorry", [4, 5, 6, 5])}}),
    # (In his own colours since deck 7's play-test, 4: on the palette his boots went olive, his cap purple; his clips by
    # tools/build_fitter.py, assets/source/people/fitter-raw/README.md.)
    "fitter": ("e0de11f2-246a-40cc-b9e6-3f374eb03d66", {"walk": 11, "stomp": 12, "scratch": 8, "bite": 6}, {"own_colours": True}),
    "dj": ("68e66eb2-4d14-48c8-9acc-37bb6d1001aa", {"bob": 9}, {}),
    "barmaid": ("ac7f59fe-d0ee-4962-86ae-89b4b025b051", {}, {}),
    # (Deck 6's fill, 1: in her way since 2026-12-01, the user: "Obstacle"; his `bite`, people-rules B,
    # assets/source/people/tries-deck6/.)
    "studio": ("c8b8807b-8583-4513-9db2-c3066f6d172e", {"bite": 6}, {}),
    # (Drawn leaning back on a rail of her own, a life ring behind her: for an open deck, where the
    # rail is behind the people. Not placed yet.)
    "railwoman": ("123c4f2e-bcb8-4651-a3b7-0c4910048c62", {}, {}),
    # On the Internet Cafe's own office chair at its middle terminal (the diners' note above). (A first surfer,
    # 2c479d41-d01d-46ea-90c3-36cb855461c8, came out a grey figure with a monitor in the air.)
    # (Her round since 2026-12-18, the user: "the girl has to have an animation loop": she types, nodding to her headphones, and every 8 s laughs at
    # the screen: assets/source/people/surfer_braids-raw/cut.py, its `ROUND`; at the game's size, no longer shrunk here.)
    "surfer_braids": ("cb667334-c2c7-58a5-b78f-3f60f37e3d51", {"round": 8}, {"cut": {"round": ("online", [0, 3, 4, 7, 9, 10, 13, 0, 0, 3, 4, 7, 8, 10, 12, 0, 1, 2, 5, 6, 9, 10, 13, 0, 0, 3, 5, 6, 9, 10, 12, 0, 0, 3, 4, 7, 9, 10, 13, 0, 0, 3, 4, 7, 8, 10, 12, 0, 1, 2, 5, 6, 9, 10, 13, 0, 0, 3, 5, 6, 9, 10, 12, 0, 0, 0, 14, 14, 15, 16, 17, 16, 17, 16, 17, 16, 17, 16, 17, 16, 17, 16, 17, 18, 0, 0])}}),
    # (The deck 6 rail couple, deck 5's strollers before the lunch, made again on 2026-12-03, the user: "We need to
    # regenerate this pair, all their sprites. Right now they look disproportional"; their circled choice: her side view
    # of one try, her front of the other, him whole. Sources: assets/source/people/couple6-remake/ (its README); the
    # first pair, 7a2ebdab-d174-463f-8636-6f915cfe60e8 and 0c8faf8c-a4f6-4920-8785-658c177af315, kept in its `old/`.)
    "atriumwoman": ("5d9ebe23-fa73-45d7-bc95-8c12a4a2e619", {"walk": 8, "bite": 6}, {}),
    # (His own colours: on the palette his brown hair went orange in places, the user, 2026-12-03.)
    "railman": ("8ff1bc9d-8a21-4b5b-8fdc-c1010fec0fec", {"walk": 8, "bite": 6}, {"own_colours": True}),
    # Part 11's third round, deck 5 (plan-the-rest §7f; docs/part-11-round-3/deck5-art.md, 2026-11-29). The three at
    # Shore excursions' desk (19): pro characters in the cast's style, 64 px, side view. The boy with the remote
    # control (20): in the pool kid's style, shrunk as the kids are.
    "line_a": ("b2f13022-7815-472f-8c52-4a9bcc1a38bc", {"idle": 4, "walk": 8, "bite": 6}, {}),
    "line_b": ("49dc1a1c-ca8f-4fb2-9644-088eca645cb9", {"idle": 4, "walk": 8, "bite": 6}, {}),
    "line_c": ("7bb38918-97be-42d1-b0a6-8e22c2e7003f", {"idle": 4, "walk": 8, "bite": 6}, {}),
    "rc_boy": ("28472c07-7e5f-45f6-aa1e-e77a258dfe88", {"idle": 4}, {"scale": 0.72}),
    # Restaurant Reservations (part 11's third round, 35): the husband who paces with his phone at his ear, his wife at
    # the desk, the clerk behind it (the generator drew him a lectern: cut out of his pictures by hand, `BY_HAND`).
    "res_pacer": ("fbc74ef3-b4ee-481b-a278-b91014b747ae", {"walk": 8, "bite": 6}, {}),
    "res_wife": ("da4792f5-ed14-4951-8cb6-13b3a81d230f", {}, {}),
    "res_clerk": ("07b42d6c-ff19-487a-b687-e75125f493f0", {}, {}),
    # La Cucina's waiter at his cheese trolley (21): one picture of the two and a PixMiniMax clip of it, by hand
    # (`BY_HAND`; assets/source/people/cucina_waiter-raw/README.md). No character.
    "cucina_waiter": ("", {"flourish": 10}, {}),
    # (`stretch` after her bed-making, in a loop: the user, 2026-11-20; as generated: `maid-raw/`.)
    "maid": ("4677d8f1-5586-41e1-b13e-53d9bdd49ffc", {"make": 6, "stretch": 8}, {}),
    "modelguest": ("a921be9c-4988-4405-8daa-71727ff85fe2", {"bite": 6}, {}),     # (deck 6's fill, 2: as the studio's)
    # A couple reading the ports' plaques on deck 7, their backs to us.
    # (Row 89, 2026-12-05: each walks a plaque wall and eats a tangerine; their walk and bite made from `stand.png`:
    # assets/source/people/plaquewoman-raw/README.md.)
    "plaquewoman": ("da2e0888-a560-4557-9f72-ad92e4f5e772", {"walk": 7, "bite": 6}, {}),
    "plaqueman": ("e41a23e9-edd4-4784-8de8-33b29d2de61e", {"walk": 7, "bite": 6}, {}),
    # Region 3.
    # (The stage manager's "flap" is his second, "flap2": the first, from poses, hardly moved the arms
    # that hold his clipboard.)
    # ("applaud", cut from "clap": he and the planner clap her home, step 10: src/world/finale.js.
    # Each claps against the clipboard in the other hand.)
    "stagemanager": ("e6153c00-599b-41a5-8c3a-4d3f562b1ad1", {"sneeze": 9, "flap": 10, "idle": 4, "applaud": 9, "notice": 12},
                     {"cut": {"flap": ("flap2", [1, 2, 3, 4, 5, 6]), "applaud": ("clap", [3, 4, 5, 6, 7, 6, 5, 4])}}),
    # (The two dancers made again, 2026-11-24, near-catch 3 remade: the user chose her of three pairs, in her show
    # costume, and turned down his in a white tailcoat, "looks like a waiter"; he is the Latin dancer of three more.
    # `dance`: a salsa basic; `startle`: a hop back; the old pair were 24692747-5dde-4578-9a6e-c3ac1adc9df8 and
    # b14c307c-c551-4381-85e9-74b5610b95cd. The tries: assets/source/stage/dancers/.)
    "dancer_her": ("9baa6f8b-6aa3-40a8-907d-4d3daf0c6313", {"dance": 9, "idle": 4, "startle": 12}, {}),
    "dancer_him": ("319870d1-ce90-41d9-b074-5c8039a85f04", {"dance": 9, "idle": 4, "startle": 12}, {}),
    # (The roulette's two, one picture: the croupier, `croupier` before (her character 935328d2-d98f-44de-889a-bf04e9e86b6d), and the old lady, `roulettelady` before, their folders kept; the user, 2026-12-19, plan 7n; assets/source/people/roulette-raw/clips.py.)
    "roulette_pair": ("", {"hold": 0.7, "bet": 8, "spin": 8, "turn": 10, "slow": 6, "stop": 8, "lose": 7, "sad": 0.7, "up": 6}, {"canvas": True, "own_colours": True}),
    # (The angry poker player since 2026-12-07, row 50: his clips PixMiniMax from his own stills, assets/source/people/cowboy-raw/;
    # in his own colours, the user: on the palette his hat went mint. Set from one clock by src/world/cards.js.)
    "cowboy": ("a381231b-4fde-43e6-b9fd-f90f6a6b51f0", {"boil": 12, "slam": 14, "turn": 14, "low": 12, "high": 12, "sigh": 8}, {"own_colours": True}),
    # (Magnum's barman's champagne, row 88, the user, 2026-12-05: his cork's four clips, PixMiniMax from his own idle frame and
    # an edit of it with the bottle, cleaned by assets/source/people/barman-raw/cork/clean.py; set from one clock by
    # src/world/cork.js, so these speeds are only the sheet's.)
    "barman": ("ac5b9c77-3083-4b2b-9615-e7a3a98dc860", {"idle": 4, "cork-fetch": 12, "cork-shake": 10, "cork-pop": 12, "cork-away": 10}, {}),
    # (The perfume tester since 2026-12-06, row 23: her bottle in every clip, assets/source/people/shopper-raw/spray/cut.py;
    # set from one clock by src/world/perfume.js, so the sprays' and the tap's speeds are only the sheet's.)
    "shopper": ("21e8d182-fdfa-41ac-ba94-f7f0ef3df251", {"idle": 4, "spray-jet": 8, "tap": 8}, {}),
    "teen": ("f761c927-d14c-4e1a-b0a8-ed090f28ae99", {}, {}),
    # Seated, each on a seat of their own (they take a built seat's place), shrunk to the others' size.
    # ("pianist", f3cc44c3-8f12-4e1f-95af-3e95eb44c59f: Magnum's old pianist, gone 2026-12-05 for one picture of him at his
    # piano, tools/build_pianist.py.)
    "casinolady": ("1e62b76d-ee89-41aa-adba-a443c7b5d23f", {}, {"scale": 0.8}),
    # (The theatre's audience, 2026-11-19, the user: all in the one seat, the empty seats', and lightly washed as the
    # theatre's pieces: their pictures are at the game's size now, `assets/source/people/audience-seated/`; their
    # PixelLab ones in their own chairs kept as `stand-own-chair.png`.)
    "aud_gent": ("7a1005bb-985f-4463-87e0-a07a75b1da48", {}, {"wash": 0.12}),
    "aud_lady": ("5b1a8280-b981-4f70-9520-fece33d9532b", {}, {"wash": 0.12}),
    "aud_popcorn": ("5839b55a-2580-4cfc-866c-da9207cb2a8e", {"tip": 10}, {"wash": 0.12}),
    # (Deck 6's 12, the second popcorn guest, a woman: an edit of his picture, her tip as his; tools/build_popcorn.py.)
    "aud_popcorn2": ("", {"tip": 10}, {"wash": 0.12}),
    "aud_girl": ("f88758dd-1a25-4b42-91db-96898f49701e", {}, {"wash": 0.12}),
    "aud_granny": ("93caa538-db58-45db-98df-eb42a7277afa", {}, {"wash": 0.12}),
    # Region 4 (Housekeeping): deck 9's corridor, the atrium walks, the laundry.
    "steward": ("88741662-8a90-437a-bca4-c996663761ff", {"idle": 4, "tug": 6, "tugwalk": 8, "walk": 9, "thanks": 8, "toss": 8, "wheel": 14}, {}),
    "bride": ("70b0bc20-aef9-46aa-bd9d-35f56c4c0008", {"idle": 4, "kiss": 7, "camera": 6}, {"own": {"camera": "all"}}),
    "groom": ("146b63d6-6f03-4675-9b0a-5d79914315ba", {"idle": 4, "kiss": 7, "wait": 6}, {"own": {"wait": "all"}}),
    "spaguest": ("1f5e5ce8-8dc1-4a1a-8d25-12a80ecab7a1", {"shriek": 10}, {}),
    # The kid with the water gun (the pool's, region 6; deck 9's swinging door; deck 6's sticker door, row 87). Made
    # again 2026-12-05 (the user: "I don't like the kid's look ... The water gun has to be hold horizontally"): try B, a
    # pro character in the Splash Academy king's style, his clips PixMiniMax from his east view, kept by hand (`BY_HAND`
    # in tools/fetch_people.py); `assets/source/people/kid2-raw/README.md`. The old one (`59b5cce6`) in `old-kid/` there.
    "kid": ("aadbd9aa-8895-4efb-bdde-f5c9ea240ff7", {"idle": 4, "walk": 8, "squirt": 11, "eat": 7},
            {"scale": 0.76, "canvas": True}),
    # (The same kid asleep in the pool deck's low chair, at the game's size: assets/source/people/kid2-raw/nap/; 11KC, the user, 2026-12-18. `down`: into
    # it from its foot, awake a moment, his head sinking; `asleep`: a breath every 2.8 s.)
    "kid_nap": ("", {"down": 10, "asleep": 4},
                {"cut": {"down": ("sit", [0, 1, 2, 3, 4, 5, 6, 7] + [8] * 14 + [12] * 4 + [13] * 2 + [14]),
                         "asleep": ("sleep", [0, 0, 0, 0, 1, 2, 3, 3, 3, 2, 1])}}),
    "bedmaker": ("76a0ee8f-2daf-428c-8a0f-c83445dfbd73", {"make": 4}, {}),     # (8 read frantic: the user, 2026-11-20)
    # (Deck 10's man photographing the dome, made an obstacle 2026-12-13, the user: 10AE he leans back and shuffles backwards
    # with his camera up at it, 10AJ the long lens. Edits and PixMiniMax clips of the old character's picture, kept by hand:
    # assets/source/people/domeman-raw/README.md, setup.py writes his folder. In his own colours, as the other new figures:
    # on the palette his brown jacket went red in patches. Set from one clock by src/world/domeman.js.)
    "domeman": ("7a956cd3-6357-4fa6-a319-020144870524", {"shuffle": 10, "lower": 10, "offer": 10, "walk": 10, "topple": 11, "bite": 6}, {"own_colours": True}),
    # (Her bags set down, a look, her hand in the red bag: assets/source/people/bagslady-raw/look/clips.py, 2026-12-09.)
    "bagslady": ("1528b5cf-4225-4d4b-85f8-e6f67ed664df", {"walk": 8, "bagsdown": 10, "bagslook": 6, "bagssearch": 8}, {}),
    "planman": ("3bccf530-3e86-4a11-b6de-c7a049b9572c", {}, {}),
    # The security officer waiting for his uniform in the laundry (after the stage's flour).
    "rival_towel": ("1f2d9528-cb0b-4cd0-9fdd-ae8665ef179e", {}, {"scale": 0.8}),
    # Region 5 (deck 8 forward): the party at the cabin with the balloons.
    "partygirl": ("805b5b9e-f9ba-4091-be45-4b4fb9619843", {"dance": 9}, {"scale": 0.75}),
    # Region 6 (Lido, deck 11). The buffet queue's six, each carrying a tray of their own; the fans
    # on the aft stairs.
    "queue_a": ("7f5590e5-ce63-4740-a8fa-b5b0ddb79795", {"walk": 6, "reach": 7}, {}),
    "queue_b": ("84bf7071-becd-4d3a-8f93-686affe25c02", {"walk": 6, "reach": 7}, {}),
    "queue_c": ("25221bc8-5291-46c9-b1fe-a3ef2dfd5ba9", {"walk": 6, "reach": 7}, {}),
    # (Part 11, §7f, 11: three of them in the Photo Gallery a day earlier, their plates edited out, a walk each by
    # PixMiniMax from that: by hand, `BY_HAND` in tools/fetch_people.py; assets/source/people/gallery_*-raw/README.md.)
    "gallery_a": ("7f5590e5-ce63-4740-a8fa-b5b0ddb79795", {"walk": 7, "bite": 6}, {}),
    "gallery_b": ("84bf7071-becd-4d3a-8f93-686affe25c02", {"walk": 7, "bite": 6}, {}),
    "queue_d": ("709fc84f-77bc-4693-bb48-4a1de35ba6e5", {"walk": 6, "reach": 7}, {}),
    "queue_e": ("7d1f88c4-005b-4752-aad5-c86958b996bb", {"walk": 6, "reach": 7}, {}),
    "gallery_e": ("7d1f88c4-005b-4752-aad5-c86958b996bb", {"walk": 7, "bite": 6}, {}),   # (§7f 11, as gallery_a above)
    "queue_f": ("096244bc-9c59-49bc-8d8d-e0d0483d5c60", {"walk": 6, "reach": 7}, {}),
    # Her husband, at the first table of the Great Outdoors: his own character from his photo, in his pyjamas with the
    # bear (the user's), one row of his forehead out (`assets/source/hud/husband/short/`), seated in the patio chair
    # (skeleton-v3 clips made by hand: `assets/source/people/husband-raw/`; `far` his far leg, drawn behind the table).
    # (The stand-in, the linen-shirted diner, kept in `husband-raw/standin/`.)
    # (`run`: running-8-frames on his character, skeleton-v3, for the couple's dance at Bliss, 2026-12-02.)
    "husband": ("5b85cf25-df58-47e2-b592-affd32aff145", {"idle": 4, "wave": 6, "laugh": 8, "give": 6, "eat": 5, "embrace": 8, "run": 14, "bowl-fill": 5, "bowl-eat": 8, "bowl-walk": 8}, {"own_colours": True}),
    "fan_a": ("dc207d50-0515-4a17-b85e-03130517536d", {"cheer": 9, "waiting": 10}, {"cut": {"waiting": ("wait", [0] * 14 + [1, 2, 3, 4] + [5] * 4 + [6] * 10 + [10, 11] + [0] * 2)}}),
    "fan_b": ("76e60a27-a813-4456-8d85-e7830eb21730", {"cheer": 9, "waiting": 10, "watch": 9}, {"cut": {"watch": ("behind", [0] * 14 + [1, 2, 3, 3, 2, 1, 2, 3, 3, 3, 2, 1]), "waiting": ("wait", [0] * 12 + [1, 2, 3] + [4] * 9 + [6, 7, 8, 9, 10, 11] + [0] * 7)}}),
    # (The Sports Bar's waitress, 2026-12-15: her folder is written from barwaitress-raw/clips, its README has the jobs; her frames are set from one clock,
    # src/world/barwaitress.js.)
    "barwaitress": ("b789d32e-f6a2-444a-aa57-1bd0bc81d732", {"walk": 12, "walkmugs": 12, "look": 11, "lookmugs": 11, "wobble": 11, "kick": 11, "kickmugs": 11, "counter": 9}, {}),
    "fan_c": ("beeb5d2c-2cc0-4145-98d0-b570504269aa", {"cheer": 7}, {}),
    # The painter (no longer on the ship, 2026-12-14: src/world/carpenter.js); the gym's two; Topsiders' barman; guests at the Great
    # Outdoors' far tables, each seated on a wicker chair of their own.
    "painter": ("65140f65-b4ef-4826-9b38-f214bafbcbf6", {"paint": 7}, {}),
    "runner": ("134f92ce-a8aa-42a8-9a03-ec6539e27d08", {"run": 12}, {}),
    "lifter": ("f0fd3504-2ccd-4982-91a9-55e0f6ba4863", {"curl": 7}, {}),
    "barman_top": ("9dca3658-e553-4840-8dc1-16f2be45f8e6", {"shake": 8}, {}),
    # (Made again, 2026-12-15, plan-the-rest row 71: an old lady with a tablet who gets up to stretch; her folder is written from reader11-raw/ by its
    # to_sheet.py, its README has the jobs; her frames are set from one list, src/world/reader11.js. The first was the character 5f4c8274-b10f-4549-9073-245277a981a5.)
    "go_reader": (None, {}, {"own_colours": True}),
    "go_her": ("33919b16-1c1c-42a3-a788-b3f0cc837078", {}, {"scale": 0.8}),
    "go_him": ("cc92f5ad-c324-47c6-84da-97466fcd2f18", {}, {"scale": 0.8}),
    # Deck 10's hallway under the pool: who is behind its two "Do Not Disturb" doors, and who throws
    # the swinging one open.
    # (First tries of the two behind the doors, 977c3e8e-4a5b-4e97-b41b-3b09a4917960 and
    # 0be059cb-aed5-4750-aa55-acc699881d77, came with a doorway drawn into the sprite: their
    # descriptions said "in the cabin doorway".)
    "sleeper": ("99d9d8bf-34fc-4265-86b5-1f5f6a176657", {"shriek": 10}, {}),
    "curlers": ("08f18b17-7aeb-4779-b22f-038849dff7d3", {"shriek": 10}, {}),
    "hurry": ("c17f28af-31b2-4a7b-8094-b0dfde83b7ff", {"idle": 4}, {}),
    # Region 7 (Outside). Behind the hallways' "Do Not Disturb" doors (decks 8 and 10), none dressed
    # for visitors; behind the doors that fly open; the steward on his rounds on deck 8; the guest
    # locked out on his balcony on deck 10; the boat drill's two on the walkway.
    "dnd_shaver": ("7f18618a-5d9e-461e-92fd-8062aa687486", {"shriek": 10}, {}),
    "dnd_facemask": ("396c998d-0109-453e-81fe-b7b5a8f438c6", {"shriek": 10}, {}),
    "dnd_boxers": ("d20a96a6-3001-461c-bf8c-b15a994e4480", {"shriek": 10}, {}),
    "dnd_toothbrush": ("6f8bcf6b-b35d-4157-a071-c10ce0985344", {"shriek": 10}, {}),
    # Part 11 (plan-the-rest §7f, 9): behind deck 10's officers' corridor's "Do Not Disturb" door (45.6 m), the night
    # watch asleep after his watch, in striped pyjamas, his sleep mask pushed up (pro, the drill officer's style).
    "dnd_nightwatch": ("ede8b997-087f-4a4b-a538-93bc41be7388", {"shriek": 10}, {}),   # (his first try, all in pyjamas, read as deck 10's sleeper again: 14bce0ef-a55e-4e28-bf4c-6cea0b88bacb, dnd_nightwatch-raw/first/)
    "swing_hawaiian": ("528d7ec8-5ea6-4b74-955c-28036873ee2c", {"idle": 4}, {}),
    "swing_sunhat": ("6c095fb3-7011-47af-81b7-6264d43e6a12", {"idle": 4}, {}),
    "swing_ring": ("659ad453-9baa-4b17-9fd1-6e9fbbfad3f8", {"idle": 4}, {"scale": 0.8}),
    "swing_suit": ("c7651c6c-5c1d-46ed-9efa-74678b21a45b", {"idle": 4}, {}),
    # The steward on his rounds, made again (the user, 2026-12-11: "generate the steward and their cart from scratch",
    # NM; his old character a36e1cc2-cfb0-4200-abee-a448648fd052): his `push` and `carry` cut out of PixMiniMax loops
    # made with the game's own cart and towel stack in their start pictures (assets/source/people/rounds-raw/cut.py),
    # his `walk` his character's skeleton-v3 walk. At 9 a second the planted foot of `push` and `carry` (4.4 px a frame)
    # keeps pace with his 0.83 m/s. (His carry is drawn 1 px lower by the game, `Rounds` in src/world/movers.js: the user,
    # "Move his carry ground level 1px down"; a cell has no row under the floor's for it.)
    "steward_rounds": ("4d7b9542-ec1f-41ba-8bb5-445bb71f885e", {"push": 9, "carry": 9, "walk": 8}, {}),
    # (Made again 2026-12-14, the Refinement session's 10BD: assets/source/people/balcony_guest-raw/README.md; setup.py writes his clips.)
    "balcony_guest": ("6771ef05-487c-4392-bafa-95fa964dc005", {"idle": 4, "wave": 8, "walk": 12, "thanks": 7, "grip": 10, "tug": 10, "turn": 10, "rap": 10}, {"own_colours": True}),
    "drill_winch": ("a9ac5ab7-cc28-4b90-94c8-a922be66a20d", {"crank": 8}, {}),
    "drill_officer": ("3ed991ae-cf74-4ce1-a636-8549344290a6", {"idle": 4}, {}),
    # Region 8 (deck 12 from Champs aft, the funnel). The old lady sits with her knees drawn up (the
    # game draws her sunbed under her); the diners are drawn seated on chairs of their own.
    "oldlady": ("78fa84ea-9f20-4f85-81f5-5043cd294920", {"read": 4, "glare": 9, "doze": 4, "bolt": 11, "dozing": 2, "fleeing": 9},
                {"scale": 0.8, "cut": {"dozing": ("doze", [6, 7, 8, 7]), "fleeing": ("bolt", [7, 8])}}),
    "engineer": ("819d8399-a91f-48d5-a2b1-47dfd0691eff", {"idle": 4, "walk": 8, "take": 10, "sip": 8, "back": 10, "give": 10, "give-back": 10, "point": 9, "wave": 8, "climb": 9, "read": 4, "reading": 3},
                 {"own": {c: ["f9f9fb", "fefefe", "bdc7d7", "a8b3ca", "b3bdd0", "97a2bb", "737c9d", "151542"] for c in ("take", "sip", "back")}, "cut": {"reading": ("read", [4, 5, 6, 7, 8, 7, 6, 5])}}),
    # (Teppanyaki's first chefs, teppan_chef_a 64b21a54, teppan_chef_b 2598efbb, and its four stills, teppan_1 5b40cf7b, teppan_2 d53dac58, teppan_3 4e0eae20, teppan_4 42920244: the six below since 2026-12-18.)
    # (The Sushi Bar's first chef, sushi_chef 1114fd50, and his trade: `sushi-chef-trade/`; `sushi_master` below since 2026-12-18.)
    "lobos_waiter": ("0d3e8eeb-65c4-42e6-8367-ee902890f063", {"shake": 9}, {}),
    "shuffle_a": ("6f8f13f9-7b6d-41de-950f-a548cd4f1449", {"push": 6}, {}),
    "shuffle_b": ("a52e43f1-5bb8-437c-856e-c650ccfc8a5b", {"idle": 4}, {}),
    "champs_a": ("0f1e2f4d-b920-48a0-af67-78c769d69054", {}, {}),
    # (champs_b, the fan before the screen: `champs_fan` below since 2026-12-18, her clips made from its pictures.)
    # (champs_c and champs_d, the two seated at the counter, shrunk to 0.8: `champs_man` and `champs_woman` below since 2026-12-18.)
    # (Cagney's two in its booths: the diners' note above. The Sushi Bar's two stills, sushi_teal b184b9dd and sushi_green 9ea2e599, went 2026-12-18.)
    "bistro_her": ("566ef581-e206-4bc1-a9e5-918e67ac899d", {}, {"scale": 0.8}),
    "bistro_him": ("5c3df12a-4623-482f-adeb-053a4ba12f6c", {}, {"scale": 0.8}),
    # Region 9 (The bow). The wedding party in deck 12's forward lobbies: the planner, the couple,
    # four guests; Cagney's pastry chef; the Spinnaker's barman; the kids' pool's two; the spa's
    # receptionist, masseuse, stylist and step class; the officers of decks 9 and 10; the kids'
    # club's counsellor. (Loops are cut from the frames before a clip turns the figure to face us
    # or drops what it holds; the planner's "fret" and a guest's "laugh" did both and were dropped.)
    # (Six came out with heads of 21 to 25 px from text and were made again
    # with mode="pro": the first ones, kept on PixelLab: wed_groom 8e25f1ec, wed_guest_a b5c89fa2, wed_guest_c 08532590, pastrychef 69bb0340, barman_sp e01475fd, counsellor b3ee4e51.)
    "planner": ("cc307b42-5ec9-4c95-a846-76882b67ab75", {"idle": 4, "walk": 8, "applaud": 9},
                {"cut": {"applaud": ("clap", [3, 4, 5, 6, 7, 6, 5, 4])}}),
    "wed_bride": ("ab0e8199-c60d-402d-a5d4-186f33bc3793", {"idle": 4, "walk": 7, "kiss": 7}, {}),
    "wed_groom": ("cd8f0a2b-e837-48aa-8c6a-f613ddc8befe", {"fuss": 7, "walk": 8, "kiss": 7}, {"cut": {"fuss": ("fidget", [0, 1, 2, 3, 2, 1])}}),
    "wed_guest_a": ("d311befd-5e0e-4d64-b63a-a9d8dd7c8ea0", {"sip": 6, "walk": 8}, {}),
    "wed_guest_b": ("7875101f-fbc8-4a40-8a53-b0987fc26e98", {"walk": 8}, {}),
    "wed_guest_c": ("3560d751-4dd5-441e-b6ac-fe17c9251393", {"walk": 8}, {}),
    "wed_guest_d": ("9d99e1c2-7611-4536-bb0b-0ea545ee1635", {"walk": 8}, {}),
    "pastrychef": ("4bdd435f-84cb-4f3a-bd36-2106d0b693be", {"idle": 4, "sigh": 7}, {}),
    "barman_sp": ("8a4fd600-d655-4810-bced-3fcc89f29d61", {"shine": 7}, {"cut": {"shine": ("polish", [0, 1, 2, 3, 4, 5, 6, 7, 8, 6, 4, 2])}}),
    "spa_reception": ("d45cc830-9766-4229-a74f-c950873b6e0f", {"bow": 8}, {}),
    # The spa's massage (the user, 2026-11-22; the old masseuse, 2fefa59f, "huge", left out): the masseur, pro in the
    # drill officer's style, and his clips made on his own skeleton (`masseur-raw/README.md`): his walk round the table,
    # his stretch at its ends (5 a second, the hands up held 0.6 s each), his massage from behind the table facing us and
    # in front of it his back to us (each cut into its bow, its kneading and its straightening), his toss of the gun.
    "masseur": ("ca46c265-17de-497c-89e4-806181e735c9",
                {"walk": 8, "stretch-slow": 5, "mf-bow": 5, "mf-knead": 5, "mf-rise": 5, "mb-bow": 5, "mb-knead": 5,
                 "mb-rise": 5, "toss": 8},
                {"cut": {"stretch-slow": ("stretch", [0, 1, 2, 3, 3, 3, 4, 4, 4, 5, 6, 7]),
                         "mf-bow": ("massage-front", [0, 1]), "mf-knead": ("massage-front", [2, 3, 4, 5]),
                         "mf-rise": ("massage-front", [6, 7]),
                         "mb-bow": ("massage-back", [0, 1]), "mb-knead": ("massage-back", [2, 3, 4, 5]),
                         "mb-rise": ("massage-back", [6, 7])}}),
    # And his guest, in a towel wrap (pro in the cabin maid's style): lying face down on the table (`up`'s first frame),
    # getting up off it (made with the table, the table taken out: tools/untable.py), walking off.
    "massage_guest": ("26e8b77a-c87c-4c84-904c-9e7d9765fe42", {"walk": 12, "up": 7, "lie": 7, "sit": 6, "sit-up": 6},
                      # (walk: 42 px/s, MASSAGE.guestWalk. Back onto the table: her getting up backwards; up from the
                      # sauna's bench: her sitting down backwards.)
                      {"cut": {"lie": ("up", list(range(16, -1, -1))), "sit-up": ("sit", list(range(7, -1, -1)))}}),
    "stylist": ("42d60ae5-b735-40b6-b118-5cb62efa8577", {"work": 6}, {"cut": {"work": ("snip", [0, 1, 2, 3, 2, 1])}}),
    # (Their step onto the board and down, 2026-11-26: they marched on the spot beside boards drawn in code, the user.
    # `board`: PixMiniMax from each one's first `step` frame with the board in front of them, pinned to it as its end
    # (4aa0baa6, cf0173dc, 1 generation each); the generator's board taken out of every frame and the one board (a
    # flat thing, drawn by rule: `stepper_a-raw/board.png`) put back under them, the raw frames in `<name>-raw/board-tries/`.)
    "stepper_a": ("77a7afbd-e6ed-4c77-93e5-61db1b687298", {"board": 8}, {}),
    "stepper_b": ("b5d5016f-e273-4c20-b11f-264ec4534ce1", {"board": 8}, {}),
    # (Her state "Tape measure C", 16285f8d-4fd1-4486-b41d-63347a1a8657, since part 11's deck 9, item 7: by hand,
    # assets/source/people/officer_9-raw/; her round sets every frame from its clock.)
    "officer_9": ("62e25632-167d-4c88-b585-04d3e606dd4e", {"walk": 14, "bend": 10, "tapeback": 10}, {}),
    # (Deck 10's officer who tosses his cap, 10AT, the user, 2026-12-13: the same man, his clips made from his own picture:
    # assets/source/people/officer_10-raw/README.md, setup.py writes his folder. In his own colours: on the palette his skin went grey and red.)
    "officer_10": ("38a6dad3-4a22-46ef-902d-b6acc1a11204", {"walk": 11, "bite": 6}, {"own_colours": True}),
    "counsellor": ("2a5a0882-b53f-4069-af2a-92b877c3305a", {"cheer": 9}, {"cut": {"cheer": ("clap", [3, 4, 5, 6, 7, 8, 7, 6, 5, 4])}}),
    # (Made again 2026-12-19, the user: "Give this kid a proper animation. He's just jumping there endlessly, without a break": his old character 7638cecb; `poolkid-raw/`.)
    "poolkid_a": ("", {"rest": 8, "wait": 8, "dip": 9, "joy": 10}, {"own_colours": True}),
    "poolkid_b": ("8c73e72a-ca99-49ed-861f-12b4314638de", {"hop": 9}, {"scale": 0.66, "cut": {"hop": ("bounce", [3, 4, 5, 6, 7, 8])}}),
    # Splash Academy's kids (plan-the-rest §7f, the user, 2026-11-27: the toddlers and the counsellor out, "1 and 2"):
    # the pillow siege's king (aft of the castle) and knight (forward of it), and the two playing tag between the doorway
    # and the king; pro characters in the pool kid's style, ages 6 to 9 (`assets/source/people/splash_*-raw/README.md`).
    # (Their `throw` from the pillow lying at their toes back to their stand, PixMiniMax, cut by
    # `splash_king-raw/throw2/cut.py`; the v3 throw that ended mid-lunge kept in `<name>-raw/first-throw/`. One scale for
    # the two, so that the pillow they throw to each other is one size.)
    # (`lower`: the pillow at their toes brought down to the floor in the frames it lies there, 1 px the king's, 2 the knight's:
    # frame: (from column, from row, px); the user, 2026-12-07.)
    "splash_king": ("bca491aa-ae9e-404b-8756-b3b4adf17d88", {"throw": 10, "duck": 10, "cheer": 10}, {"scale": 0.68, "canvas": True,
                    "lower": {"throw": {0: (47, 66, 1), 1: (47, 66, 1), 2: (47, 70, 1), 3: (50, 72, 1, 1)}}}),
    "splash_knight": ("3b9cc743-4249-432d-964c-90ded062d9c6", {"throw": 10, "duck": 10, "cheer": 10}, {"scale": 0.68, "canvas": True,
                      "lower": {"throw": {0: (47, 69, 2), 1: (47, 69, 2), 2: (47, 69, 2), 3: (48, 70, 2), 4: (49, 70, 2)}}}),
    "splash_chaser": ("422068f9-c163-4304-8776-cb8e8b4984ce", {"run": 12, "freeze": 8}, {"scale": 0.64, "canvas": True}),
    # Deck 4's fill (part 11's third round, step 3b; the preview approved 2026-11-30): by hand from the approved tries
    # (`assets/source/people/tries-deck4/`, `cast_deck4.py`; their characters and jobs in docs/part-11-round-3-log.md).
    # 45 the towel steward (ee95ae4b), 49 the minibar stewardess (0183c554): their walks; 44 the two kids in their
    # pyjamas (7b7e7932, 85ca15ad), at the siege's scale; 46 the electrician (an edit of the plumber 4173ea0d), seen only
    # from behind, washed 20% (the user: "Him and the board are a little bit washed"); 47 the housekeeper (an edit of the
    # cabin maid), her run (`run-d`, 6 px a frame by her planted foot).
    "towel_steward": ("", {"walk": 8}, {}),
    "minibar": ("", {"walk": 8}, {}),
    "pj_boy": ("", {"throw": 10, "duck": 10, "cheer": 10}, {"scale": 0.72, "canvas": True}),
    "pj_girl": ("", {"throw": 10, "duck": 10, "cheer": 10}, {"scale": 0.72, "canvas": True}),
    "electrician": ("", {"work": 8, "flinch": 10}, {"wash": 0.2}),
    # Deck 6's Windjammer (part 11's third round, step 5; the user's guitarist, 2026-12-01: "Middle-aged bald man, playing
    # hard blues solos on his guitar. In front of a middle-aged audience, sitting in their armchairs or a sofa"): him, his
    # riff (`play`, his idle) and his lean back into the solo (`solo`, the tell), PixMiniMax from his stand; his audience,
    # edits of the theatre's chairless sitters (assets/source/people/tries-deck6/README.md has the jobs).
    "guitarist": ("2a246b7d-5762-4f22-afec-51cc9540665c", {"play": 7, "solo": 6}, {}),
    # (The same four with a loop each, in their own colours, the user, 2026-12-19, 6G, plan 7n; assets/source/people/windjammer-raw/clips.py. Their old folders, `wj_guest` and so on, are kept: the stills.)
    "wj_guest2": ("", {"hold": 1, "sway": 2.5, "sip": 7}, {"canvas": True, "own_colours": True}),
    "wj_burgundy2": ("", {"hold": 0.8, "pat": 4.5}, {"canvas": True, "own_colours": True}),
    "wj_wine2": ("", {"hold": 0.6, "sway": 4, "sip": 7}, {"canvas": True, "own_colours": True}),
    "wj_beer2": ("", {"hold": 0.8, "tap": 9, "swig": 7}, {"canvas": True, "own_colours": True}),
    "housekeeper": ("", {"run": 14}, {}),
    # Deck 6's fill (part 11's third round, step 5; the preview approved 2026-12-02): by hand from the approved tries
    # (assets/source/people/tries-deck6/cast_deck6.py; their characters and jobs in its README). 59 the library
    # assistant (her walk at 0.5 m/s, her shelving at the bookcase, her back to us); N3 the usher (her walk, her torch on a
    # row); 77 the two power walkers (10 a second, 0.9 m/s, by their planted foot); 60 the cleaner with her feather duster
    # (dusting, the shake that sends the cloud); 75 the deckhand with his hose (`hosing`: the user, "even slower, and
    # reduce the moving amplitude": 3 a second, only the frames whose nozzle stays within 2 px); 76 the reader in his
    # deck chair, the top of his paper fluttering in the gust.
    "assistant": ("", {"walk": 8, "shelve": 3.3}, {}),
    "usher": ("", {"walk": 8, "torch": 3.3}, {}),
    # 91, the Stardust balcony's popsicle seller (2026-12-05, the user's "X" look with popsicles, try B of two:
    # assets/source/people/seller-raw/README.md): his walk (a full cycle) and his stop, the popsicle held out to
    # the guest, by hand as the usher's.
    "seller": ("", {"walk": 10, "hand": 3.3}, {}),
    # Row 32, Magnum's cocktail waiter (2026-12-06: PixelLab a6a87604-ffda-48dd-aba5-22de97dd9e23, assets/source/people/
    # magnums-raw/waiter/cut.py), by hand, in his own colours: his walk, his serve at a table, his head scratched as his
    # tray flies off (set from one clock by src/world/cocktails.js, so that speed is only the sheet's).
    "cocktailwaiter": ("", {"walk": 8, "serve": 8, "scratch": 10}, {"own_colours": True}),
    # Deck 7's forward lobby's florist (2026-12-07: PixelLab 0b693ef2, assets/source/people/florist-raw/README.md), by
    # tools/build_florist.py, in her own colours (`fuss`, `gasp`: set from a clock by src/world/florist.js).
    "florist": ("", {"walk": 10, "fuss": 9, "gasp": 10}, {"own_colours": True}),
    "walkher": ("", {"walk": 10, "bite": 6}, {}),
    "walkhim": ("", {"walk": 10, "bite": 6}, {}),
    "duster": ("", {"dust": 8, "shake": 6}, {}),
    "deckhand": ("", {"hose": 8, "hosing": 3}, {"cut": {"hosing": ("hose", [1, 0, 7, 0])}}),
    "reader6": ("", {"flutter": 8}, {}),
    "splash_runner": ("46e5e7a8-ce29-4f92-823b-ff7bfb953977", {"run": 12, "freeze": 8}, {"scale": 0.72, "canvas": True}),
    # Deck 8 forward's conga line (row 52, the user, 2026-12-09: JM, JR, one height 0.74, in their own colours): three party
    # guests by hand from their characters and edits (assets/source/people/conga-raw/README.md; export.py writes their
    # folders); `conga` each one's step and kick (PixMiniMax, pinned), set from one clock by src/world/conga.js.
    "conga_bowtie": ("", {"conga": 8}, {"scale": 0.74, "canvas": True, "own_colours": True}),
    "conga_yellow": ("", {"conga": 8}, {"scale": 0.74, "canvas": True, "own_colours": True}),
    "conga_dungarees": ("", {"conga": 8}, {"scale": 0.74, "canvas": True, "own_colours": True}),
    # 81, the Photo Studio's Viking (deck 6's forward part, 2026-12-02; approved): by hand from his character
    # 3fe3b534-8798-47fc-b715-781c1343469e and its edits and PixMiniMax clips (assets/source/people/viking-raw/, its
    # README; export.py writes his folder). His own colours (on the palette his skin went pink, his cape mauve). Each way
    # he faces has its own clips (`-w` facing forward): never mirrored, the axe and the shield in the same hands (the
    # user: "His walk cannot be simply mirrored"). His frames are set from one clock by src/world/viking.js.
    "viking": ("", {"walk": 8, "walk-w": 5}, {"own_colours": True}),
    # Deck 6's Internet Cafe's technician (row 83, the user, 2026-12-03: Crew IT, white shirt, lanyard; seated in his
    # rolling chair, his round between his desk and the printer's): try a seated (s1) in the cafe's own office chair, his
    # clips by PixMiniMax and by rule (assets/source/people/technician-raw/README.md), one canvas 80 x 64, the chair's
    # middle at x 42; in his own colours as approved. His frames are set from one clock by src/world/tech.js.
    "technician": ("", {}, {"own_colours": True}),
    # Deck 6's sleepwalker (rows 85 and 86, the user, 2026-12-03 to 05): a middle-aged bald man in green plaid pyjamas, the
    # ship's white duvet over his head like a hood, its end dragging (h1); his clips by PixMiniMax from it
    # (assets/source/people/sleepwalker-raw/README.md), each on an 80 px window of its 96 px canvas (`clips/win.json`), set on
    # the floor as generated (OFF_THE_FLOOR); in his own colours. His frames are set from one clock by src/world/sleeper.js.
    "sleepwalker": ("", {}, {"own_colours": True}),
    # The Arcade's girl boxing in a VR headset (deck 7's play-test, 7; HK, HP, the user, 2026-12-07): tools/build_vrgirl.py,
    # assets/source/people/vrgirl-raw/README.md; at 0.68 as the other kids, in her own colours. Her frames are set from one clock by
    # src/world/vrgirl.js.
    "vrgirl": ("", {"bite": 6}, {"own_colours": True}),
    # Deck 11's man with the elastic band (the user, 2026-12-17: 11EF, A: the step class's man, `stepper_b`, his poses edits of him, his clips PixMiniMax from
    # them; assets/source/aerobics/README.md, people.py). In his own colours; his frames are set from one clock by src/world/band.js.
    "bandman": ("", {"bite": 6}, {"own_colours": True}),
    # Deck 8's steward polishing the corridor's handrail on his knees (the user, 2026-12-10: KL, LL): the cabin steward's own
    # picture with a new face, his kneel and holding pose edits of it, his clips PixMiniMax from them
    # (assets/source/people/polisher-raw/README.md, setup.py). In his own colours (on the palette his hair went olive). His frames are set from one clock by
    # src/world/polisher.js.
    "polisher": ("", {"polish": 8, "shuffle": 8, "start": 12, "bite": 6}, {"own_colours": True}),
    # Deck 8's older gent filming the atrium from the gallery's railing (the user, 2026-12-10: KO, LI, B): a pro character in the
    # men's style (21298837), his tablet pose an edit of his front, his clips PixMiniMax from it
    # (assets/source/people/filmer-raw/README.md). Facing us, never turned; in his own colours (his face and hair went
    # grey-blue on the palette); his frames set by src/world/filmer.js.
    # Deck 12's birdwatcher (12AA, the user, 2026-12-17; assets/source/people/birdwatcher-raw/README.md), in his own colours; his frames set by
    # src/world/birdwatcher.js.
    "birdwatcher": ("", {"walk": 13, "level": 14, "offer": 12, "joy": 11}, {"own_colours": True}),
    # Deck 12's tai chi class (12AB, 12AC, 12AD, the user, 2026-12-17; assets/source/people/taichi-raw/README.md), in their own colours; their frames set by
    # src/world/taichi.js.
    "taichi_teacher": ("", {"arms": 4, "step": 8, "hold": 4}, {"own_colours": True}),
    "taichi_man": ("", {"arms": 4, "step": 9, "hold": 4, "wobble": 11}, {"own_colours": True}),
    "taichi_woman": ("", {"arms": 4, "step": 10, "hold": 4}, {"own_colours": True}),
    # Champs' fan with the foam finger (56, the user, 2026-12-18; assets/source/people/champs_fan-raw/README.md), in her own colours; her frames set by src/world/fan.js.
    "champs_fan": ("", {"watch": 5, "leap": 14, "cheer": 14, "turn": 14, "pointl": 14, "pointr": 14, "batl": 15, "batr": 15}, {"own_colours": True}),
    # The bar's two guests and its bartender (the user, 2026-12-18; assets/source/people/champs_bar-raw/README.md), in their own colours; their frames set by src/world/fan.js.
    "champs_man": ("", {"eat": 7, "cheer": 8}, {"own_colours": True}),
    "champs_woman": ("", {"sip": 8, "raise": 10}, {"own_colours": True}),
    "champs_tender": ("", {"rub": 8, "look": 7}, {"own_colours": True}),
    "filmer": ("", {"film": 6, "step-r": 8, "step-l": 8, "look-r": 8, "look-l": 8}, {"own_colours": True}),
    # Deck 8's flamingo dad (row 62, the user, 2026-12-10; assets/source/people/flamingo-raw/README.md, setup.py): his towel on
    # his right shoulder in every view, so every side clip is made for each way and never mirrored (`-l`: facing left; his
    # `stand-l`, `turn`, `turn-l` one-frame stills). In his own colours (the flamingo's pinks). Set from one clock by
    # src/world/flamingo.js.
    "flamingo": ("", {"walk": 8, "walk-l": 8, "pocket": 8, "pocket-l": 8, "hug": 10, "hug-l": 10, "glance": 10, "glance-l": 10, "ring": 12, "ring-l": 12}, {"own_colours": True}),
    # Deck 10's guest of 10230 (row 65, the Refinement session; the user, 2026-12-12, every picture and clip approved one by
    # one: 10L to 10O): in the ship's white dressing gown, pacing with his watch while he waits for his tea, and at his door
    # he takes it from her. Character `58ee353e-24ae-42b3-b95e-8fabc98d4654`, pro in the men's style; his clips by hand
    # (assets/source/people/guest10230-raw/README.md, setup.py writes his folder). His watch is on his left wrist, so his side
    # clips are made for each way (`-l`) but his bite, which is mirrored. In his own colours, as the other new figures. Set
    # from one clock by src/world/guest.js.
    "guest10230": ("", {"walk": 8, "walk-l": 8, "watch": 10, "watch-l": 10, "glance": 10, "glance-l": 10, "bite": 6, "take": 10, "take-l": 10}, {"own_colours": True}),
    # Row 63, the kid in a towel cape on patrol in deck 9's aft hallway (the user, 2026-12-11: the ship's towel cape, about 7,
    # his dash a spin into a hero pose, a tangerine eaten): character `954c80c5-fdb6-476e-a948-1f7ae66cd35a`, pro in the
    # Splash king's style; his edits and PixMiniMax clips by hand (assets/source/people/capekid-raw/, jobs.txt; export.py
    # writes his folder), every one on one 96 x 80 canvas, shrunk by it. `listen` his stop at a door, his back to us; `spin`
    # his answer to her dash, its last frame held (src/world/capekid.js).
    "capekid": ("", {"walk": 8, "listen": 4, "bite": 6, "spin": 12}, {"scale": 0.68, "canvas": True}),
    # Row 66, the two brothers in swim goggles shuttling between their family's two cabins on deck 10 aft (the Refinement
    # session; the user, 2026-12-12, 10P to 10S, every picture and clip approved): the little one with orange armbands (about 5,
    # `f3ab4a14-9bca-4748-8902-eb68ef717bda`, the Splash king's style) and the older one with a snorkel (about 10,
    # `bd6d7780-b102-477f-9ec9-42736dba05e0`, the drill officer's style; his back view and five scoop frames the user's own
    # Paint edits). PixMiniMax clips (assets/source/people/goggles-raw/, README.md, raw/jobs.txt; export.py writes both
    # folders), on one 96 x 80 canvas, shrunk by it. `run` paced by its planted foot (4 and 6.4 px a frame at these sizes),
    # `startle` his answer to her dash (1 px lower, `GOGGLES.startleDy`), `scoop` a tangerine taken up on the run. Set from
    # one clock by src/world/goggles.js.
    "goggles_arm": ("", {"run": 16, "startle": 10, "scoop": 16}, {"scale": 0.58, "canvas": True}),
    "goggles_sno": ("", {"run": 13, "startle": 10, "scoop": 13}, {"scale": 0.8, "canvas": True}),
    # Deck 10's girl at hide-and-seek (the Refinement session, the user, 2026-12-13: 10AO): character
    # `b80bcfa8-a62f-4035-9ae8-107e77bbc0d3`, pro in the armbands kid's style, shrunk once to her size in the game (40 px) and her
    # poses and clips made at it, by hand (assets/source/people/hidegirl-raw/README.md, setup.py writes her folder). In her own
    # colours. Set from one clock by src/world/hidegirl.js.
    "hidegirl": ("", {"sneak": 12, "peek": 10, "start": 11, "look": 10}, {"own_colours": True}),
    # Row 73, the holiday granny on her red mobility scooter in deck 9's atrium gallery (the user, 2026-12-12: OS; OK her dash a
    # brake with a jolt, her hat held down; OP a tangerine eaten): character `1f214333-2752-4ed3-a609-d3cf7d1b6bd2`, pro in the
    # cabin maid's style; her edit and PixMiniMax clips by hand (assets/source/people/scooter-raw/, tries/jobs.txt; export.py
    # writes her folder), on one 96 x 80 canvas, shrunk by it to 0.9 (seated on a scooter's seat, with her hat: 54 px).
    # `walk` her drive (only the wheels move); `brake` her answer to her dash (src/world/scooter.js). Her west is her east
    # mirrored; at her lap's ends she flips round (no turning clip: the user, "The turn doesn't look good").
    "scooter": ("", {"walk": 8, "bite": 6, "brake": 10}, {"scale": 0.9, "canvas": True}),
    # Item 6 on deck 9, the golfer in the midship stairs' lobby (the user, 2026-12-12: OU, PO; assets/source/people/golfer-raw/):
    # his putt, up to carrying the putter (`up`, backwards to address), his walk, his bend for the ball, his dash's juggle.
    "golfer": ("", {"walk": 10, "putt": 10, "up": 8, "pick": 10, "juggle": 10}, {}),
    # Item 8 on deck 9, P (the user, 2026-12-12): the officer in dress whites and his wife in a royal blue gown waltzing in the
    # officers' corridor (RZ; TJ, TL, TO, TR, TY), one picture of the two on a 96 x 72 canvas, in their own colours as
    # approved (assets/source/people/waltz-raw/, its README; export.py writes their folder). `waltz` a whole turn, set by the
    # px they glide; `dip` into the kneeling dip (back up reversed); `miss` their missed step (her dash, her hit); `bite` the
    # shared tangerine (her bite at 4, his at 12). src/world/waltz.js.
    "waltz": ("", {"waltz": 10, "dip": 10, "miss": 10, "bite": 10}, {"own_colours": True}),
    # And the two cadets throwing paper planes from their doorways (SA; UA and UC, their throws UD and UG, the plane UI):
    # edits of the short-sleeved officer (assets/source/people/cadets-raw/, its README; export.py). `throw` from the pocket
    # round to the pocket; their stand is the pocket frame. src/world/planes.js.
    "cadet_m": ("", {"throw": 10}, {"own_colours": True}),
    "cadet_f": ("", {"throw": 10}, {"own_colours": True}),
    # Bliss redecorated (the user, 2026-12-15): the old couple at the twist, one picture of the two on an 84 x 72 canvas
    # (assets/source/people/twist-raw/): `twist` standing, `down` their way down (backwards up), `low` the twist low;
    # src/world/twist.js. The lady with the martini on the sofa (bliss_lady-raw/): `sip`, `nod` her foot to the music;
    # src/world/bliss.js. Both folders are written by tools/build_bliss.py.
    "twist": ("", {"twist": 10, "down": 13, "low": 8}, {"own_colours": True}),
    "bliss_lady": ("", {"sip": 8, "nod": 11}, {"own_colours": True}),
    # The Spinnaker's two guests (spin_lady-raw/, the user, 2026-12-15), their frames set by src/world/spinnaker.js.
    "spin_lady": ("", {"page": 10, "look": 9}, {"own_colours": True}),
    "spin_man": ("", {"sip": 9}, {"own_colours": True}),
    # Le Bistro's couple on their anniversary (the user, 2026-12-18), one picture of the two with their table and chairs
    # (anniversary-raw/clips.py): `hold` five seconds hand in hand, `kiss` he kisses her hand.
    "anniversary": ("", {"hold": 0.2, "kiss": 7.5}, {"own_colours": True}),
    # Its extravagant lady at the other table (12AP; extravagant-raw/clips.py), with the table and both its chairs: `hold` her glass held up, `sip`.
    # (Two more of her kind wait there for a place of their own: a turban and a plumed hat.) Its violinist (12AL; violinist-raw/clips.py), her
    # frames set by src/world/violinist.js: `walk` gliding as she plays, `play` from behind, `note` the bow slips, `bat` its flick.
    # (Cagney's couple at dinner, each with their seat, he with the table: the user, 2026-12-18, 12BC; assets/source/people/cagneys-raw/.)
    "cagneys_lady": ("", {"hold": 0.45, "swirl": 7, "sip": 8}, {"canvas": True, "own_colours": True}),
    "cagneys_gent": ("", {"hold": 1.4, "cut": 8, "bite": 8}, {"canvas": True, "own_colours": True}),
    # (The Sushi Bar's three, the user, 2026-12-18; sushi-raw/clips.py. The old master behind its case, what it hides a plain block: `press` he squints at his piece and presses
    # it again, `set` he nods, puts it away and comes up with a new one; his trade for Bumbot's flamingo, `SUSHI` in src/world/topdeck.js. The tourist with his stool and plate: `slip`, `eat`. The expert with hers and her tower of plates.)
    "sushi_master": ("", {"press": 10, "set": 10, "take": 14, "take-back": 14, "give": 12, "give-back": 14, "catch": 22, "catch-back": 14}, {"canvas": True, "own_colours": True}),
    "sushi_tourist": ("", {"slip": 10, "eat": 10}, {"canvas": True, "own_colours": True}),
    "sushi_expert": ("", {"eat": 10}, {"canvas": True, "own_colours": True}),
    # (Teppanyaki's six, the user, 2026-12-18; teppan-raw/clips.py: the two chefs behind their counters, their four guests with their chairs and plates.)
    "teppan_him": ("", {"chop": 9, "flourish": 10}, {"canvas": True, "own_colours": True}), "teppan_her": ("", {"hold": 8, "flip": 12, "flourish": 10}, {"canvas": True, "own_colours": True}),
    "teppan_girl": ("", {"eat": 8, "cheer": 11}, {"canvas": True, "own_colours": True}), "teppan_dad": ("", {"eat": 8, "lean": 11}, {"canvas": True, "own_colours": True}),
    "teppan_lanky": ("", {"hold": 6, "snap": 10}, {"canvas": True, "own_colours": True}), "teppan_strong": ("", {"hold": 5, "catch": 10}, {"canvas": True, "own_colours": True}),
    "beehive": ("", {"hold": 0.2, "sip": 8}, {"canvas": True, "own_colours": True}),
    "violinist": ("", {"walk": 9, "play": 8, "note": 12, "bat": 15}, {"canvas": True, "own_colours": True}),
}
