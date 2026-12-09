# The lady with the bags: her bags set down, a look, her hand in the bag (the user, 2026-12-09)

Deck 8's atrium (`haz_bagslady_8`): a tangerine bounces off her into her red bag; she sets the bags down, looks into
them, searches the red one, picks them up and walks on (`BAGS` in `src/config.js`, `bagging` in `src/world/hazards.js`).
All on a 96 x 64 work canvas, her stand padded 8 px on the left (`stand-96.png`).

| File | What |
|---|---|
| `end-1.png`, `end-2.png`, `end-3.png` | End poses, `edit_image_pro_flash` of `stand-96.png` (5 generations each; jobs `a1ae3345`, `6b3a736f`, `76a44b7e`, seeds 11, 29, 47). The user took 2 |
| `end-2-clean.png` | 2 mended by `clean_end.py`: the bags' colours ("clean the bags' colors"), the glasses' lens as her stand's, a speck past her chest taken out |
| `raw/down-a`, `raw/down-b` | The bags down, PixMiniMax stand-96 to end-2-clean, 8 frames (jobs `bae4dbb3`, `bee416d9`, seeds 5, 23). **b** is used |
| `raw/look-a`, `raw/look-b`, `raw/look-c`, `raw/look-d` | Looks pinned end to end (jobs `bc504580`, `8854e25e`, `a392e84c`, `386e6e87`): all four lift her head and show an older face with clear reading glasses, unlike her stand ("Her face changes from a young lady wearing sunglasses to an old lady"); none used |
| `clip/look-*.png` | The look used: `look_rule.py`, the end pose's head nodding 1 px by rule (the user's KH: her sunglasses face) |
| `raw/search-a`, `raw/search-b` | Her hand into the red bag and out (the user: "She should also reach with her hand inside her bag and search there"), pinned end to end (jobs `40618bac`, `42b86401`, seeds 13, 57). **a** is used |
| `clips.py` | The three clips into `../../bagslady/` (`bagsdown`, `bagslook`, `bagssearch`), on her stand's 64 px canvas, every frame set by her back heel (the end pose stands 5 px further back) |
| `../mend_stand.py` | Her `stand.png`'s chest: a grey speck (two px) set to the blouse's coral (the user, 2026-12-09) |

Run `clips.py`, then `tools/build_people.py` and `tools/build_heads.py`. Spent: 23 generations.
