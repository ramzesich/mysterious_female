# The eaters' clips (2026-11-30, the user's approval)

Who takes a tangerine and eats it, as the porter does (the user, 2026-11-30: "The walkers on deck 5 don't react to thrown
tangerines. They should pick it up and eat it"): deck 5's two strollers (`atriumwoman`, `railman`), the pacer
(`res_pacer`), the three at Shore excursions' posters (`line_a`, `line_b`, `line_c`) and its agent (`agent`), the cleaner
(`cleaner`), the maitre d' at the Seven Seas (`maitre`); deck 4's tourist (`tourist`).

**The approved way, after a first round turned down** ("No, it doesn't work. Check carefully, how the currently approved
eaters look, frame by frame"): as the porter's and the paper rounds' `bite`,
1. a holding pose: the standing picture edited (`edit_image_pro_flash`, 5 generations) into one hand held out at waist
   height, palm up, empty, what the other hand holds kept (the phone, the leaflet at the hip, the mop, the map under the
   arm, the napkin over the forearm, the brochure at the side): `hold/<who>-<n>.png`, the chosen ones listed below;
2. a clip from that pose back to it (`animate_image_pixminimax`, first and last frame the pose, 8 frames, 1 generation):
   0 the pose, 1 and 2 the hand rising, 3 and 4 at the mouth (the bite at 3), 5 coming down (the bitten picture), 6 and
   7 the pose: `hold/clip-<who>/0..8.png` (8 is the pinned end, left out); into `assets/source/people/<who>/bite/` on the
   standing picture's 64 px canvas;
3. the hand traced in every frame (`trace2.py`: the skin, the cleaner's glove, not where the standing picture has it, its
   lump's end up and forward) and checked on a grid (`overlay2.py`), the frames where the trace fell on a face or a hat
   set by hand: `hold/fists.json`; in the game's terms (px ahead of the middle, over the feet) `hold/fists-game.json`,
   `FISTS` in `src/world/people.js`;
4. the tangerine over the hand (`FRUIT_OVER`), the bitten pictures moved as the user asked (`BITE_OFF`), the bite and the
   hand coming down at 3 and 5 (`BITE_AT`); the preview on each one's spot from the game's snapshot (`preview.py`,
   `preview-<who>.gif`).

**Chosen:** poses `atriumwoman-1`, `railman-1`, `res_pacer-1`, `line_a-1`, `line_b-1`, `line_c-2`, `cleaner-2`, `tourist-1`,
`maitre-1`, `agent-2`; clips `hold/clips.txt`.

**PixelLab jobs:** the first round (turned down; from the standing pose, a reach each round): `jobs.txt`, `jobs-b.txt`
(the minibar stewardess's, the towel steward's and the housekeeper's unused: those three turn their backs or were left
as they were); the poses `hold/jobs.txt`; the clips `hold/clips.txt`. In all 104 generations.
