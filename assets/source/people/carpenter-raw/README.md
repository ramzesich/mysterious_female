# The carpenter on the midship stairs, deck 11 to 12 (11AI, 2026-12-14)

In place of the painter who stood before the lift's doors (the user: "another guy who will stand on the stairs and block them ... he would need to
fix something on the wall there"). Built by `tools/build_carpenter.py` from `man/` and `opening.png`; the panel is cut from the redecorated hall's
own wall since 2026-12-17 (`panel-rough.png`, the old coral wall's, is kept, no longer used). 51 generations.

| What | Job / id |
|---|---|
| The man, pro, in the cast's style (the drill's officer) | character 509384cc-54bd-40e7-8fb7-8177655e0e7d (10), `rotations/` |
| The opening in the wall, the game's own wall round it (`opening-rough.png`, `rough.py`) | e47d7297-39b1-4086-a0b4-dcf97869e157 (5), its inside (16, 8, 48, 56) used |
| His poses beside the panel: pressing, pleased, catching | 612a5aa8-301b-4d86-905a-de1c05195c5d, 2d609ca6-e44c-4438-89f7-8150afd1b654, 914711e0-a184-4cc0-be6f-792f40f408d6 (5 each) |
| The same on the flight's own steps, one foot a step higher (`steps.py`) | fd73135d-d3ad-4f24-8855-dd6b41a8b6be, fa112954-5674-44e4-8085-f030db6996f7, bc7385ce-8b06-4d0e-a6da-5d355c873889 (5 each) |

| Clip (PixMiniMax, 96 px, pinned from pose to pose on green with the steps: `pins.py`) | Job (1 each) |
|---|---|
| `slip1` (taken), `slip2` (the panel swung the wrong way first) | e660397b-188b-41b5-a3c8-d059f98c73fc, 4dcc49b8-bda4-44d1-a160-47ad5e49821d |
| `push1` (taken), `push2` (a hand off the panel) | e7d2bc24-13a4-4bea-abd3-03a9e1e4326e, 38fdf849-ae06-4b89-9f08-d8aaa3102736 |
| `proud1`, `nod1` | 1caa6c76-7e94-40b7-b477-3ee0e5b5d47c, 5267eb2e-b6a2-4915-8422-5da775323400 |

`cut.py` takes the man alone out of `gen/` into `man/` (the green, the steps and the generated panel off; what his outline encloses is his). The panel is
one picture turned by the builder at each moment's angle: the generator changed its wood from frame to frame, and swung it up as it slipped.
