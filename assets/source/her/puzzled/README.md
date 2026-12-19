# Her puzzled look into a cup or a cone she has not filled (deck 11; the user, 2026-12-19: "let her just look quizzically into the empty (or half-full) cone/cup, and ditch it"; approved)

`sets.py`: her carry's stand with the game's own cup or cone, on green (`set-cup.png`, `set-cone.png`); `clips.py`: the raw frames with the generator's thing taken out into `cup/`, `cone/`, and where the game's own stands in each (`PUZZLED` in `src/config.js`), so that the cone is filled as far as she filled it.
Played by `looksPuzzled` (`src/world/lido.js`), for the coffee too. 19 cents with the tries.

| `tries/` | Used | Job |
|---|---|---|
| `cup/` (16 frames, PixMiniMax, pinned to its start, seed 21) | yes | 26044a28-4250-460c-a1f1-846635e03007 |
| `cone2/` (seed 11, "baffled", eyes wide) | yes | 48f4b5c1-6d24-4ab7-a25b-46e90fb5fdad |
| `cone/` (seed 21: too calm) | no | ac97fe06-5bba-4ded-a5a9-7035e9e2508e |

After a change: `clips.py`, `tools/build_sprites.py`, `tools/build_balconies.py`, `tools/build_heads.py`.
