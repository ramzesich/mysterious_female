# The sleepwalker (rows 85 and 86; 2026-12-03)

Deck 6's cabin corridor: a middle-aged bald man in his pyjamas, sleepwalking, wrapped in the ship's white duvet; his
cabin is the door ajar at 60.9 m. The user's plan and every answer: `docs/part-11-round-3-log.md`, the section "85 and
86: the sleepwalker, the user's plan".

**First tries** (`create_character`, pro, 64 px, side view, the drill officer's style `3ed991ae-…`, 10 each; their
views in `tries/<try>/`; `compare.py`, `compare.png`, `heads.png`):
`a` `3478ad8e-c048-4415-a75b-cf37c66cc9ed` (hood, light-blue pyjamas), `b` `e50afe10-8c07-4935-aca3-240133d58643`
(bald head bare, plaid pyjamas), `c` `26b8556f-c72e-439d-9c78-27c41dc5a671` (hood, maroon dots). All 61 px: "And are
those unhoppable? I'm not convinced, visually" (`hop_check.py`, `hop-check.png`: her feet at the top of her jump, 65 px,
over his head).

**The duvet piled on his head** (the user's choice of two ways): each try edited (`edit_image_pro_flash`, 96 px canvas,
5 each, `heap/in-<try>.png` -> `heap/<try>-1.png`: a `c989c261-c3f6-4663-b6fa-82e07a201552`, b
`ebf03b73-4ffe-4064-9524-02317503b825`, c `90b56174-43f6-47db-a55a-471f35f0ae90`; `heap/heap-check.png`), 85 to 90 px.
The user: "I like the green pyjamas guy. But this thing on his head looks weird. Let's try to generate him from scratch".

**Made afresh** (pro, 96 px canvas, try b's style, 15 each; `fresh_check.py`, `fresh-check.png`):
**`h1` `7fb5b976-51ca-4c01-b111-ea16b9b79657`: THE USER'S CHOICE** (the duvet pulled over his head like a hood with a
soft peak, falling to its end dragging on the floor; 70 px tall from the side); `h2`
`78036f37-8738-4849-a322-575beaefa489` (a lumpy pile, 69 px). About 75 generations so far.

**Clips** (`clips/raw/<clip>/`, PixMiniMax on transparency from his h1 side view, 96 px canvas; sheets `clips/*-raw.png`,
shown in place by `docs/part-11-round-3/deck6/r86_walk.py`, `r86_turn.py`, `r86_wake.py`, `r86_home.py`). **He stands 2
px lower than his frames** (the user: "Move him 1px lower", then "1 more px down").
- **The sleepwalk** `walk-1` `afc25c5d-ba62-4e91-9ca7-c96342b28be2` (APPROVED; `walk-2` `8dc6120f-…` near the same): a
  loop of one shuffling step; its planted foot slides 2 px a frame, so he moves 2 px a frame at 14.4 a second (0.6 m/s).
- **The turn** `turn-1` `53e8e3ba-7a42-401d-bc73-029470768a13` (APPROVED; `turn-2` `bfd902f7-…`): from the walk's first
  pose to it mirrored, through facing us.
- **Standing aside** `clips/aside/aside-1.png` (`edit_image_pro_flash` of his front view, `79066cc1-73d1-4e65-a471-72bbd8170f82`;
  `aside-2` `3d38b046-…` looked asleep): facing us, drowsy, arms down.
- **The wake** `wake-1` `e1e846cf-7bc5-4bf1-8ba7-698fbcab02cf` (APPROVED; `wake-2` `65150c46-…`): from the walk's first pose
  to `aside-1`: a start (a little hop), a yawn, turned to us. **The doze** `doze-1` `f11f1c1b-c301-42cd-ad0c-434995729301`
  (APPROVED; `doze-2` `22be4307-…`): from `aside-1` back to the walk's first pose.
- **His walk home** `home-1` `da787a19-00ca-4187-bdd2-e8fc7afb1613` (APPROVED; `home-2` `76fbe0c8-…` had specks), from the
  wake's frame 8 (`clips/awake/yawn-start.png`): awake, yawning, two steps a loop. The awake side poses edited from his
  walk (`clips/awake/side-1.png` `3b8c95f1-…`, `side-2` `d538559b-…`) lost his belly: not used.
About 100 generations so far.

**Bed clips** (in his cabin, `assets/source/ship/redeco/sleeper6/`; `clips/bed/`):
- The lying pose, `edit_image_pro_flash` of `bed/set.py`'s green set (the bed a flat magenta shape), 6 each:
  `lying-1` `7e8d6056-…`, `lying-2` `bff12a33-…` (on his back: stretched him and the bed 30 px past its end), `lying-3`
  `2181c574-4b32-443e-9afd-d3362362309d` (**used**: curled on his side, he fits the bed), `lying-4` `72a487fe-…`.
- On green (not used: his plaid went grey, green rims): `lie-1` `3e51fc46-…`, `lie-2` `648300e1-…`, `up-1` `cc3a3062-…`,
  `up-2` `334833f4-…`.
- On the cabin's own picture (`bed/roomset.py`: `room.png`, `r-start.png`, `r-lying.png`, `r-up-end.png`), cut by
  `bed/roomcut.py` into `rlie-<n>/`, getting up mended by `bed/upfix.py` into `rup-<n>-fix/`: `rlie-1`
  `da3b3e83-b957-4857-8de8-5f152e1aee7e` (**the user's: try 1**; a grey leftover line about frame 3 to clean), `rlie-2`
  `e5e4a287-…`, `rup-1` `3bca469e-9c27-44ac-8d22-edbb404444cd` (**try 1**), `rup-2` `303d78ac-…`.
- In the game he stands as in the corridor: his lowest row 1 px under the floor line; the bed clips lowered 3 px where
  his feet are on the floor, eased to 0 on the bed (`drop` in `docs/part-11-round-3/deck6/r86_cabin.py`).
About 170 generations for him and his cabin so far.
