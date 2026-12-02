# The Photo Studio's Viking (deck 6, row 81; 2026-12-02, approved)

The user's answers: "Costume over crew uniform"; he poses "At both ends" of his walk; "Battle cry"; a tangerine: "Hacks at
it with his axe, the tangerine gets cut halfway through, stuck on the axe; the Viking examines the tangerine, while we may
pass", then "maybe he doesn't hack at it mid flight, but just suddenly catches it with the axe's blade"; on the rough,
"When she bounces (from the front, where his shield is), he simultaneously raises his shield"; "Swap his shield and axe
between hands"; "His walk cannot be simply mirrored ... The axe and the shield have to stay in the correct hands always.
Same goes for the gags, and basically, all his animations". PixelLab, about 106 generations.

**His character** (pro, 64 px, side view, style the drill's officer `3ed991ae-…`, 10): `3fe3b534-8798-47fc-b715-781c1343469e`,
its rotations in `char/`. **The swap** (`edit_image_pro_flash`, 5 each): `east-swap.png` `afd824b4-…` (moved the things,
not the hands: not used), `east-swap2.png` `71200927-b06b-4cb2-85ec-72693b109fe7` (**his side view**: the shield on his
near arm). `south-swap.png`: the front view mirrored (free). On 96 px canvases (16 px round, feet on row 94): `stand96.png`
(facing aft), `front96.png`, `west-stand96.png` (**facing forward: his first side view mirrored**, the shield on his far
arm, the axe in his near hand; `west96.png` is the swap mirrored, wrong hands, not used).

**Poses** (`poses/`, edits, 5 each): `cry` `75cc2622-…`, `guard` `fea2d2a8-…`, `chop` `b17a69cc-…`, `look` `3efedff4-…`,
`hack` `414e1457-…` (not used: the catch replaced the hack), `look-w` `ba068733-…` and `chop-w` `76173094-…` (lost the
shield: not used), `guard-w` `98567660-…`, `look-w2` `b2f2e599-…`, `chop-w2` `978fbda2-…`.

**Clips** (`animate_image_pixminimax`, `clips/<clip>/0..N`, 0 the input; 4 or 8 frames, 1 each), facing aft, then forward:
`walk` `6c896b9e-2f5a-4560-a7e2-5fe22355b9ae` (seed 5, from his stride pinned to itself: two steps, the standing foot
sliding back 4.25 px a frame; the stride is `walk-w5` 2, `166d9175-…`; earlier walks from the stand, `walk-a1`
`72916d2a-…`, `walk-w11`, `walk-w23`, `walk-w5`, `stride-s17`, `stride-s29`: one leg led, or stopped twice a loop), `start`
`711d800c-…`, `stop` `26d5822c-…`, `turn-e` `f5217916-…`, `cry` `07f5063e-…` (front), `guard-a` `4e0796a7-…`, `guard-b`
`f0410ee6-…` (from the walk's frames 0 and 4), `catch-a` `35cdce51-…`, `catch-b` `da795bc2-…`, `chop` `85df7d99-…`, `lift`
`2b5af6b8-…`, `lower` `9b9a2069-…`; `walk-w` `9c9f8427-…` (seed 5 from `wwalk0` 4, `7890b537-…`; 6.5 px a frame), `start-w`
`b125bfba-…`, `stop-w` `282d4c49-…`, `turn-w` `3f96d07b-…`, `guard-wa` `1f2d7675-…`, `guard-wb` `6ef0da0d-…`, `catch-wa`
`d5c6659d-…`, `catch-wb` `eae745ee-…`, `chop-w` `bb31a2b1-…`, `lift-w` `dd75cd47-…`, `lower-w` `40eef2ed-…`. Not used:
`guard` `0f5c54ca-…` (from the stand), `catch-b-old` `7ddf6893-…`, `turn-w-a` `2afc0a22-…` and `turn-w-mirrored`
`9adc6e20-…` (from the mirrored stand), `wstride-ws17`, `wstride-ws29`.

**The way in:** `clean.py` (loose specks under 6 px) to `clips-clean/`, `dangle.py` (the 1 px hangs under his boots: the
user, "one or two pixels dangling vertically from his boot. Cut them out"), `export.py` into `../viking/` (the cry's
highest frame left out: 82 px tall, the people's cells are 80), `blades.py` into `assets/sprites/viking-blades.json` (the
fruit's place on his blade, frame by frame). Then `tools/build_people.py` (his own colours: on the palette his skin went
pink, his cape mauve) and `tools/build_heads.py`. Played by `src/world/viking.js`. Previews and recordings:
`docs/part-11-round-3/deck6/r81_*.py`.
