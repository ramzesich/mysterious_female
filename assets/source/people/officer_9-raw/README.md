# Deck 9's officer measuring the officers' corridor (part 11's deck 9, item 7, 2026-12-12)

The round's log (`docs/part-11-round-3-log.md`, deck 9's (7)) has every choice and correction. In the game:
`src/world/officer.js` (`Measurer`), `MEASURER` in `src/config.js`, `haz_officer_9` in `tools/population.py`.

## Her character

"Officer deck 9", `62e25632-167d-4c88-b585-04d3e606dd4e` (64 px, side view). Her state **"Tape measure C"**,
`16285f8d-4fd1-4486-b41d-63347a1a8657` (`tape-state/Tape_measure_C/`): the yellow tape measure in her right (near) hand,
the brown clipboard hanging from her left (far) hand behind her leg. States A `17dd6e22-802c-4006-bcb9-6f86898d4d18` and
B `83a90a41-cbce-4a95-9325-5967bfbba3c0` were the same, not used. Her old pictures (standing with the clipboard in both
hands, her old walk): `before-tape/`.

## Her clips (animations of state C, east)

| In `officer_9/` | From | How |
|---|---|---|
| `walk` (8) | `tape-walk-3` (group `6c9090c7-4d42-4117-a92f-6d9fcc2ce519`): the website's standard walk, pixminimax | its 88 px canvas set in 96 at (8, 4), her head and shoulders on her standing picture's (`tape-held/walk3/`); paced by the px walked, 3.25 a frame |
| `stand` | `tape-hook` frame 0 (her state's rest), mended | `tape-held/hook.py`: the state's own small case cleared, the 5 x 5 case in her fist |
| `bend` (4) | `tape-hook` frames 0 to 3 (group `05ce28d9-90b6-49ab-b458-7f1003f3dd94`, skeleton-v3 by poses) | `tape-held/hook.py`: the grey strip the generator drew from her hand taken out (frames 2, 3), the case in her fist |
| `tapeback` (8) | `tape-back` (group `e3abf9ee-612b-4397-b76b-d8980e79f833`, skeleton-v3 by poses): her bent backward walk, the user's "bottom row" | `tape-held/hold.py`: the case in her fist at one height (the tape level), her lifted heel's stray row in frames 6 and 7 taken up; played in its own order, each frame moving her as her planted shoe goes (`backStep`) |
| `front`, `back` | the state's south and north rotations | as they are |

The case is drawn by rule (5 x 5, the state's own case colours: two yellows, its dark side band, her outline), in her
near fist, her fingers drawn over its back column. The tape is the game's (`drawTape`): 2 px, a lit edge over a darker
one, a tick every 3 px from its end, a long one every 12; a steel tab 2 x 4 on the door frame's face.

## Not used (kept for the record)

Edits of her standing picture with a tape measure (`tape/hold-*.png`, 5 each): `27e5541c-9792-4a55-a448-cd323bfd1180`,
`47598e46-c91a-43c9-9bfc-1af928d741bd`, `84f2ef60-b09f-4604-a4d0-d498adf2d216`, `af9c8675-6a03-42af-b99f-53b054abae70`
(RA chosen, then "What are these supposed to represent?"), `aa302218-9231-466d-bfb5-8d73c18b1c2a`,
`ca3bff0e-5d4b-4d65-975d-50b3bffb33be` (no clipboard: "Where is her board?"), `b92ec6a0-20bf-49a2-91f7-d3aeb65207c9` (RK),
`9a6c84cc-688f-4e9a-b15c-ba1e39d234e7`; PixMiniMax clips from RK (`tape/ready-*`, `tape/walk-*`): `69e6646b-...`,
`07b93957-...`, `463dea0a-...`, `988b3a43-...`, `1d3df841-...`; bent edits `96f95c18-...`, `1c6b9526-...` (the two things
in the wrong hands); their clips `d7d3a15c-...`, `9808f3d7-...`, `bb1241dc-...`, `a8e8f894-...` ("Don't animate. Generate
her animations, but properly"); state C's `tape-back-2`, `tape-walk` (the case lost), `tape-walk-2` (hands pinned: "her
walk looks funny"), `tape-walk-4`.

**About 106 generations** in all (edits 50, PixMiniMax 9, the three states 30, skeleton clips 15, the walks 2).
