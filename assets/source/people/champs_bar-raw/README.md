# Champs Bar's two guests and its bartender (the user, 2026-12-18)

"We need to regenerate the two persons sitting at the bar, they look small and bad. And we need to put a new bartender behind the bar" cleaning glasses. The same two as before (`../champs_c`, `../champs_d`, which the
build had shrunk to 0.8), at full size; a big bald man with a ginger beard. In the game: `beside` in `src/world/fan.js`, `FAN.bar`; `champs_man`, `champs_woman`, `champs_tender`, in their own colours. 32 cents of credits.

| Picture | PixelLab job | How |
|---|---|---|
| `tries/man-1.png` (used), `man-2` | `3eeb1f45-e5c4-47a9-b5e4-001c534ebcd7`, `f8e1d258-407d-49be-ac19-55e97ef8eb29` | edits of the old one at full size: an open face, a chrome stool |
| `tries/woman-1.png` (used), `woman-2` | `76d6e991-842a-434e-8fcc-81793288fbd2`, `015760a1-5144-42a6-b78c-1bca654b5a23` | the same |
| `man.png`, `woman.png` | | **the stools in strict profile** (`stools.py`; the user: "The bar stools have to be in profile, not at an angle"), by rule in the generated ones' tones |
| `tries/tender-*.png` | character `22b1367e-fdb0-4c85-b0a5-fc56c2c081ce` | pro, 64 px, side, the men's style (`3ed991ae`) |
| `tender.png` | `936d5edb-be9c-4e5f-94e1-9413b1825caa` (`tries/glass-3`) | an edit of his front view with the mug and the cloth; `glass-1`, `-2`, `-4` (`6b5bec24`, `2b9ee0e8`, `c3f92098`): the glass lost on his apron |
| `man-cheer`, `man-eat` | `8cf9a3b0-977f-4baf-8af7-5b9712f39861`, `85c4c20e-de20-4554-b15e-0176f799bff0` | PixMiniMax on green, 16 frames, from and to the still |
| `woman-raise`, `woman-sip` | `c4072f36-5a3e-443c-b99e-e7a21d615733`, `9823ca9b-eed9-4c4a-b95f-28e5894b2f67` | the same; played up and back by the same frames (on the way down the glass was empty) |
| `tender-rub`, `tender-look` | `6830e4b6-98dc-4d75-975b-7e5d128cef31`, `f2abe8de-2502-4a18-8050-a72199f2a992` | the same; the beer the generator poured into the lifted mug taken out by rule |

After a change: `stools.py`, `clips.py`, `to_sheet.py`, then `tools/build_people.py`, `tools/build_heads.py`.
