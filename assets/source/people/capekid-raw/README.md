# Row 63's kid in a towel cape (deck 9 aft; the user, 2026-12-11), approved

A boy of about 7 playing superhero: the ship's white bath towel knotted at his neck as a cape, blue goggles pushed up, a navy
T-shirt, orange shorts. Of two pro characters (64 px, side view, `style_character_id` the Splash king's, `bca491aa`; 10
generations each) the user took **A**, `954c80c5-fdb6-476e-a948-1f7ae66cd35a` (`tries/A-*.png`; B
`ba269104-c47c-4392-a1c6-71488c5ff852`, not taken). Every picture and clip on one 96 x 80 canvas, his feet on row 78
(`pad/`: his views pasted at 16, 16); built at 0.68 by that canvas (`tools/cast.py`), in palette colours.

| File | What |
|---|---|
| `raw/listen-pose3.png` | his back to us, his head tilted, a hand cupped behind his ear (`edit_image_pro_flash`; `listen-pose.png`, both hands up, read as waving; `listen-pose2.png` not taken) |
| `raw/hero-pose.png`, `raw/hold-pose.png` | facing us, fists on hips; side-on, a hand held out at the waist, palm up (edits) |
| `raw/walk1/` | his walk (PixMiniMax, pinned to his stand; `walk2` not taken): its planted foot 2 px a frame at 0.68 |
| `raw/listen1/` | at a door: he leans in and eases back (pinned to the pose; `listen2` not taken) |
| `raw/bite1/` | the bite, from the holding pose back to it (people-rules B; `bite2` not taken) |
| `raw/spin2/`, `raw/spin2-clean/` | her dash: spun round, his towel flaring, into the hero pose (pinned to it; `spin1` drew blue rings); its motion arcs taken out by `clean_spin3.py` (their colours and length, his ankles from the rows above, `ankles.py`), then the largest connected part |

Every job's id: `raw/jobs.txt` (the spin's cleaning scripts beside it). `export.py` writes `assets/source/people/capekid/` (`stand` his side view, `front`, `back` the
listening pose; `walk`, `listen`, `bite`, `spin`). 53 generations in all.
