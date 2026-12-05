# The Spinnaker's piano and her playing (deck 12)

The secrets' refinement 10 (the user, 2026-12-05: "We need to regenerate the piano itself. It has to be shown more from
the side. And her animation must fit: she plays by hitting the keys. No need for the keys' animation, but the placing and
the overall look should fit"; she stands at the keys, deck 12 only).

## The place

- `spot-bare.png`, `spot-her.png`, `spot-old.png`: the running game's own picture of the spot (renderer snapshot at game
  px, the camera's view at x 2773): her and the old piano hidden; her standing at the keys (x 3025, facing aft); the old
  piano.
- `rough.py`: the first round's flat rough by rule in that picture (`rough.png`, `set.png`).
- `make_start.py`: the 128 x 128 box (`BOX`, the floor on its row 112, her middle on its column 22), the chosen piano
  trimmed (`piano.png`, a column of nothing on its right for an even width) set with its keys' end 8 px in front of her
  middle (`set-piano.png`), its green copy and the start picture with her in her own colours (`start-green.png`).
- `cut.py`: her frames cut off the green by colour (as the slide's). `mend.py`: stray skin on her sleeve (patches of 6 px
  or fewer among the blouse's pixels) and the pink on her arms (the user: "Clear the pinkish pixels she gets at her arms
  right under the sleeve") put right, in frames 1 to 15 only.

## The jobs (PixelLab)

| What | Tool | Job | Chosen |
|---|---|---|---|
| Round 1, p1 to p3: redraws of the rough in the room (`tries/p1..p3.png`) | `edit_image_pro_flash`, seeds 11, 22, 33 | c8ef4e35-a595-4df0-b779-aaabe0a96a01, bb931f3c-fec9-45eb-b3ca-b5e33b85c762, 68562486-7554-40fe-8025-23eb94fb0639 | none (the user: "I don't like any of those") |
| Round 2, s1: black, sheet music (`tries2/s1.png`, `piano-try.png`) | `create_image_pro_flash` 96 x 64, Magnum's piano (`assets/source/people/pianist-raw/piano/still.png`) as the style, seed 5 | 62abcfe4-0c16-4290-a0a9-6266ef379c59 | **yes** |
| Round 2, s2, s3: black | the same, seeds 12, 27 | f36c03ea-cca1-4b7e-a1ab-1618caf76bca, 9164d183-178f-4ba8-a5fd-967e30c8703d | |
| Round 2, s4: white | the same, seed 40, the style's colours off | 168b2f77-a383-45ec-a199-5d51628c845b | |
| Her playing, k1 (`raw/k1/`, 16 frames + the start) | `animate_image_pixminimax`, `start-green.png` to itself, seed 7 | 6fb96717-dd62-4bb2-88f0-acf9a0df6df0 | **yes** |
| Her playing, k2 (`raw/k2/`) | the same, seed 19 | fee44aa0-61c3-4a68-9d48-79793304822b | (three broken frames, and no way back to her stand) |

k1's prompt: "Standing at the piano's keys, she raises both forearms and rests her hands on the keys in front of her,
then plays: her hands strike down onto the keys and lift, one hand then the other, several times, her fingers pressing,
her head nodding a little to the music; her feet stay planted and her body stays upright and facing right. Then she
lowers her hands back to her sides. The piano and the green background stay still." 42 generations in all (18, 20, 4).

## In the game

- The piano: `PIECES["grand-piano"]`'s `picture` in `tools/build_ship_art.py`, in its own colours (`OWN`), placed by
  `tools/build_ship_map.py` with its keys' end 8 px in front of where she plays (`BOW["piano"]`), washed 20% at rest.
- Her clip: `tools/build_piano_play.py` into `assets/ship/piano/play.png` + `play.json`, played by `piano()` in
  `src/world/bow.js` where it was made: her raise and lowering at 8 frames a second, and while her hands are at the keys
  (frames 2 to 14) one frame a note, each note on its strike (`PIANO_BEAT`, 330 ms; the user: "this doesn't match the
  music").

`tries/` and `tries2/` hold the pictures shown to the user.
