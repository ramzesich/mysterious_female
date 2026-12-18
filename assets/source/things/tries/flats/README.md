# The theatre's scenery flats by deck 7's aft flight (deck 7's play-test, 8, 2026-12-09)

The user: "these two paintings have to be generated and look good" (they had been drawn in code). Two tries each,
`create_image_pro_flash`, 5 generations each (20 in all); `python fetch.py <name> <job>` downloads one. `mend.py` fills the holes
the generator cut in the palms' white sky and writes the two chosen, washed 20%, to `assets/source/things/flat-palm.png` and
`flat-sun.png` (then `tools/build_things.py`).

| Try | Job | |
|---|---|---|
| `palm-1` | `3b0479ed-9794-4a59-b59e-b0dcbc4626cb` | **used** (`flat-palm`) |
| `palm-2` | `5ed3c8f7-4745-430c-ae4b-01f071859d34` | |
| `sun-1` | `e909d5f5-5e5a-435c-b018-ecad9ff4d78a` | |
| `sun-2` | `978b359a-a230-4020-acac-12ed16ab8478` | **used** (`flat-sun`) |

**Since 2026-12-18 both are 22 px wide** (26 and 34 as generated), by whole columns left out in `mend.py` (`OUT`), no pixel changed: they stand on the
steps of deck 7's aft flight (the stairs' blockers, 7), and a step gives 11 px.
