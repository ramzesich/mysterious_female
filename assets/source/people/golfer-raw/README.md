# Deck 9's golfer in the midship stairs' lobby (part 11's deck 9, item 6; the user, 2026-12-12), approved

In place of the man with the deck plan: "Let's think what we can place there instead of him. Something more unique and
interesting." OU, the classic golfer; of two pro characters (64 px, side view, `style_character_id` the drill officer's,
`3ed991ae`; 10 generations each) the user took **PO**, B, `00b11dcd-3fcf-4da4-8bd1-02b208f4ca9f` (yellow polo, tartan cap
and trousers, a white moustache; A `e8b579d1-ad54-4f2e-bfdc-39b97db75a43`, pink polo, not taken). Every picture and clip on
one 96 x 80 canvas (`pad/`: his views pasted at 16, 16), his feet on row 77; at full size (61 px), on the palette. His west
differs from his east mirrored by 402 px: the game flips his east. In the game he stands 1 px lower than his sheet ("Move
him 1px down on all of his views"), as do his ball and, 1 px lower again, his cup ("Move the cup 1px down").

| File | What |
|---|---|
| `rot/` | his four views (B) |
| `raw/putt1..4/` | the putt, PixMiniMax pinned to his stand; every try turned him toward us in the backswing (frames 2-5): putt4 taken, played 0, 1, 1, 6-12 |
| `clean_putt.py`, `raw/putt4-clean/` | putt4 with a stray dark blob (frame 6, "a puck") taken out |
| `raw/carry-pose1.png` | the putter in one hand (an edit of his stand) |
| `raw/trans1..2/` | address to carrying: trans1 taken (trans2 lost the putter in a frame) |
| `raw/walk1..4/`, `mend_walk.py`, `raw/walk3-mend/` | the walk pinned to the carrying pose; every try dropped the putter in a frame or two: walk3 taken, its frame 2's putter drawn back by rule from his fist |
| `raw/pick1..2/` | the bend for the ball at his toes: pick1 taken |
| `raw/juggle1..2/` | her dash (PD): startled, the putter up, fumbled, caught: juggle1 taken |
| `cup/` | the paper cup: `cup1`, `cup2` (its look), `cup2` cut down by rows ("looks terrible and squashed", dropped), `cup3..5` generated at size: **cup4** taken |
| `ball.py`, `ball.png` | the ball by rule, a stepped circle 7 px (PP; the 6 px one was "not round") |
| `build_golf.py` | the ball and the cup into `assets/ship/golf/` (the cup as its mouth and its body, cut at its blue band) |
| `export.py` | his approved pictures and clips into `assets/source/people/golfer/` |

Every job's id: `tries/jobs.txt`. 62 generations in all. The previews and probes: `docs/part-11-round-3/deck9/r6_*.py`.
