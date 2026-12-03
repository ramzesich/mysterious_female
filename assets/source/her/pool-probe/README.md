# Her probe of a pool's water without the Gdańsk winter swimmers' badge (2026-12-03)

The user: "giving her the option to swim when having this badge. Without it, she probes the water with her leg and
goes: Brrrr". Played by the ship scene's `coldProbe` (`PROBE` in src/config.js), ending in her existing `shiver`.

| File | What | Job | Generations |
|---|---|---|---|
| `set.png` | deck 11's first pool's forward rim from the game (its floor, rim tiles and water from the floor line down), green above, 128 px | made here | |
| `start.png`, `end.png`, `place.json` | her stand (her built sheet's frame 0) on the set 8 px short of the water, her cell at (48, 16); and her `shiver`'s first frame at the same place | made here | |
| `tries/probe-s27-0..16.png` | `animate_image_pixminimax`, 16 frames, start to end pinned, no background taken out: "she lifts her front foot and stretches that leg forward and down until the tips of her toes touch the water's surface ..., jerks the leg back ..., hugs her arms across her chest". **Used**, frames 0 to 15 | `7918ca7a-13c4-49a6-a7c0-2385be04ec6e` | 2 |
| `tries/probe-s11-*.png` | the same, seed 11: the toe hovered over the rim tiles; not used | `28502a4f-883f-4999-af61-76f40825db3b` | 2 |
| `cut.py` | her cut out of each frame (green out above the floor; under it what differs from the set in the toe's box; the largest piece), set down by the user's word, to `probe/` | | |

Checked frame by frame: frame 0 is her stand to the pixel; her planted foot holds its place; the generator's splash
specks at the toe left out (the game draws its own ring); frame 15 goes on into the shiver's own pixels. The user's
corrections: frames 13 to 15 and her shiver after it down a px each ("When she stands on her toes"; "These two
frames"). 4 generations.
