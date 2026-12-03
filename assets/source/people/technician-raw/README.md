# The cafe's technician (row 83; 2026-12-03)

Deck 6's Internet Cafe: Crew IT, white shirt, lanyard (the user's answers). He sits on his office chair the whole round
and rolls between his desk and the printer's.

**Candidates** (`create_character`, pro, 64 px, side view, the drill officer's style `3ed991ae-…`, 10 each), their
south/east/north/west in `tries/<try>/`; `compare.py` (`compare.png`, `heads.png`: her and the railman on one floor
line, the heads against the ruler): `a` `d67e8d52-0659-40c8-be2e-8ae0021cd990` (dark hair, glasses, blue lanyard),
`b` `57c0757f-ddfe-477f-b9fb-da68169b083f`, `c` `a2b34101-4985-4a71-8a4d-3f36d8dff771`. **The user's choice: a.**

**Seated** (`edit_image_pro_flash`, 5 each, into `seated/`; `sheet.png`): `s1` (seed 1) and `s2` (seed 2), the surfer's
approved sitting picture (`surfer_braids/stand.png`) with try a's east view as the reference ("a different person in
exactly the same sitting pose", jobs `1120928c-…`, `9508cc68-…`); `s3`, try a bent into her pose (`523ea49e-…`).
Shown in his chair in the game's picture (`docs/part-11-round-3/deck6/r83_seated.py`). **The user's choice: s1.**
About 45 generations so far.

**Clips** (`clips/`; each made with him in the game's own office chair, `compose.py`: the chair's middle at x 26, the
floor on row 60 of a 64 px canvas, him at the surfer's offsets; on green, `cut.py` takes it off; shown in his place by
`docs/part-11-round-3/deck6/r83_clips.py`). **APPROVED (2026-12-03): typing and the swivel.**
- His still: s1 with his forearms raised 2 px from the elbow onto the keyboard (`compose.raised`; the user: "His hands
  are inside his table"), the hand in the forearm's tone (`hand_tone.py`; "his typing part of the hand has a different
  tone"): `start-aft-v3.png`.
- **Typing** `type/` (4 frames, by rule, `type_by_rule.py`): the fingers 1 px down, back, up, back; nothing else moves
  ("his chair's legs have moving pixels"). The generated typings (`type-1` `b0161ac8-…`, `type-2` `8c4aa2bf-…`, `type-3`
  `76c768e0-…`) dipped his hands into the desk and moved the chair's legs: not used.
- **Hands on his knees** (`knees_pose.py`): his still with the arms of knees-1's last frame (PixMiniMax `8a186828-…`;
  knees-2 `cb399727-…`), `knees-aft.png`, and mirrored about the chair's column with the aft base, `knees-fwd.png`.
- **The swivel** `turn-8/` (13 frames, PixMiniMax `20f81fa1-…`, from the typing still to `knees-fwd.png`, both pinned):
  he turns through his back to us, his hands at the keys while over the desk and down to his knees behind the chair (the
  user: turned toward us, "he lowers the hands through the table"). `turn_fix.py`: the base frame 0's in every frame,
  his hands lifted 1 px out of the desk's edge in frames 1 to 3; `hand_tone.py`; its last frame `knees-fwd.png` exactly
  (`still.py --end`). At the printer it plays backwards. Tries not used: `turn-1`/`-2` (`b9455b77-…`, `5a56ca30-…`, the
  chair redrawn as leather), `turn-3`/`-4` (`55cf4de2-…`, `d33c0f13-…`), `turn-5` (`0a46244a-…`, hands at the keys),
  `turn-6`/`-7` (`7da80f61-…`, `b13f57d7-…`, through facing us: hands through the desk), `turn-9` (`b9546c62-…`).
About 76 generations so far.
- **The push-roll** `clips/push/` (9 frames, APPROVED 2026-12-03; PixMiniMax `b3cc39da-…` from `knees-fwd.png`, push-2
  `a4eac059-…` broken): his feet planted, he pushes off; the generator rolled the chair aft in the picture (0 to 22 px),
  so `push_fix.py` sets each frame back on the chair (canvas 80 wide, chair middle x 42) and the game moves him by its
  `DX` [0, 3, 9, 15, 18, 21, ...] during the push (25 a second), then frame 6 held as he glides back first at 2.6 m/s,
  easing to a stop; frames 5 to 0 as his feet come down. Shown: `docs/part-11-round-3/deck6/r83_roll.py`.
- **The round APPROVED (2026-12-03)** (`docs/part-11-round-3/deck6/r83_round.py`, `r83-round.gif`): typing; the swivel;
  the push and glide back first at **3 m/s** (the user: "Make him roll a little faster"; 2.6 before) to the printer's
  spot; his feet down; **the swivel with his hands on his knees** `clips/turnk-1/` (PixMiniMax `8333a055-…`, from
  `knees-fwd.png` to `knees-aft.png`, through his back to us; `turn_fix.py --base`, `hand_tone.py`, the end exact);
  **a moment there** (the user: "Let him just sit there for a moment, and then roll back"; no printing); the push
  mirrored `clips/push-aft/` and the glide back first to 18 px past his spot (his knees clear of his desk); his feet
  down; **his hands up to the keys** `clips/lift/` (the lowering backwards, his still's arms only); the glide in;
  typing. Typing: the fingers 1 px down and back only ("lowering his fingers by 1px at their max typing height").
  **At the printer's desk the whole desk is drawn again over him** (the user: "His entire sprite is obscured by the
  table, whenever the table is visible"), from his swivel to face it until his legs are out from under it; at his own
  desk `cafe-desk-under` as over the surfer. Rolling, he is drawn over the other stations.
- **The thump at the printer** `clips/thump/` (row 84, APPROVED 2026-12-03): his pose at the printer (`knees-aft.png`)
  on a green set 96 x 64 with the printer's desk (magenta) and the printer (blue) as flat shapes (`thump/set.py`);
  PixMiniMax, 12 frames pinned back to the start: `thump-1` `b996af11-92a4-45e7-b553-0d3edd9e9623` (its fist in the paper
  tray), **`thump-2` `9f64db07-80eb-4879-bad0-3139d022019c`**; `thump/thump_fix.py` (the shapes and leftovers out, from
  the seat down frame 0's, the end exact) into `thump/frames/`; `thump/preview.py`. 2 generations. About 78 in all.
