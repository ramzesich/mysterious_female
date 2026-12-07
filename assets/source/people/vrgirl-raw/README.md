# The Arcade's girl boxing in a VR headset (deck 7's play-test, 7; GD, HK, HP; the user, 2026-12-07): built by tools/build_vrgirl.py, approved

One picture (HP), every clip PixMiniMax from it on a 112 x 96 canvas, her feet on row 93 (`inputs/guard.png`); at 0.68 in the game, as the
other kids, in her own colours.

| File | What | PixelLab |
|---|---|---|
| `tries/girl-b.png` | **HP**, `create_image_pro_flash` 64 x 64 styled on `splash_runner` | `87d074f4-5187-410e-a43d-90a4b10bfd95` |
| `tries/girl-c.png` | HQ, not picked | `7f36d9f4-a5cc-4650-8077-8ba2bb605e12` |
| `tries/girl-a.png` | not shown | `1b93560e-f6fd-4499-bf40-0fdad0c272b7` |
| `clips/walk-a` | her walk, fists up: its planted foot goes back 37 px a round (`VRGIRL.step` in src/config.js) | `60091e95-abe2-4615-894d-f8eb5be521f1` |
| `clips/swing-a` | two punches ahead, the third round behind her | `31ec30ae-0889-4de3-940a-77fa311ad9fa` |
| `clips/puff-a` | bent over, panting (its loose dots out: `whole`) | `de5f5185-b989-4417-995e-f9964ddf7857` |
| `clips/win-a` | jumping for joy | `374ecd93-e2c1-4934-8bd4-a7bb2964ec33` |
| `tries/hold-a.png`, `clips/bite-a` | her hand held out, her headset up, and eating (`FISTS` in src/world/people.js, set on a grid) | `f325cb2f-8d0e-4af0-9343-2e243f7b01d8`, `fec76029-06b3-4dac-b3a1-ef90c140c3c0` |
| `clips/guard-a` | bouncing in her guard: moved along on it she slid ("Why is she sliding?"); not used | `0d459c22-8c92-4623-8736-febb19ace99f` |
| `clips/punch-a`, `march-a`, `hop-a` | not used | `eeb6311d-0c71-4b54-9fc6-c430f41fb9d7`, `1be96a83-bae7-4568-92ff-5385801cb833`, `27c4e648-3904-4d95-b8e4-c52ac0b23e25` |

32 generations. `fetch1.py` downloads single pictures, `strip.py` lays clips on one sheet.
