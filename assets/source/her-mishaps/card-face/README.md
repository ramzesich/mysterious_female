# The card on her face (36; row 50, 2026-12-07)

`start.png`, `end.png` (`inputs.py`): her built standing frame and her plain dazed sit, the card a flat magenta panel over her
face, on 96 x 96, her feet on row 90. PixMiniMax from the one to the other, 2 generations each: `a/` (16 frames, a step forward
and back, `fbacc147-f1be-477e-96ea-bd4cc76c9878`, not used), **`b/`** (20 frames, groping on the spot,
`7b850e68-18ef-41ff-a8ee-fc500e672e6a`). `cut.py` takes the panel out (`done-*/`) and records its middle (`card.json`): the game
draws its own card there (`tools/build_cards.py`, src/world/cards.js). Built as `card-grope` by `tools/build_sprites.py`.
