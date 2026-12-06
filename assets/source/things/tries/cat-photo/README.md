# The Photo Gallery's cat photo (deck 6, 158.8 m, `sec_cat_photo`; the secrets' refinement 21, 2026-12-06)

The user's design: one photo in the gallery has Bumbot on it, sitting. She stands under it a second, or presses ↑
there: she looks at it, her back to us; he yawns and lazily walks away to the right, out of the picture; the chime;
she turns to us and shrugs. The photo is empty until her next respawn or a reload. Built by `tools/build_cat_photo.py`
into `assets/ship/cat-photo.png` + `.json`, played by `src/world/catphoto.js`.

## The photo

The approved mock (`rough.png`: the size A of two, the photo's own 26 x 25) redrawn; the gallery's sunset photo
(`style-sunset.png`, full colour) gives the frame and mat, pixel for pixel. `make.py` writes from try 2: `inside.png`
(20 x 19), `empty.png` (its row bands, the deck without him), `cat.png`, `photo.png` (framed) and the first clips' sets.

| File | What | PixelLab | Gens | |
|---|---|---|---|---|
| `try1-fresh.png` | a fresh try, the sunset photo as style | `ccec8aaf-64b3-4237-bf13-25e9ee674e7e` | 5 | |
| `try2-redraw.png` | the mock redrawn (edit) | `3cdebedc-bc89-4f1d-921b-b33e6e899810` | 5 | **approved** |

## His round: turned down first

Made at the photo's size; the user: "all of them are really bad" (at 13 px his face and his yawn have no room).

| Folder / file | What | PixelLab | Gens |
|---|---|---|---|
| `raw-yawn-s11/`, `raw-yawn-s27/` | PixMiniMax on `set-yawn.png`, pinned back to it | `b9875246-17a3-4320-ab13-c44c5cdfc5c6`, `8d80c186-04bc-495c-aa4e-06c1af4fcab9` | 2 |
| `raw-leave-s11/`, `raw-leave-s27/` | PixMiniMax, `set-leave.png` to `leave-end.png` | `fe2861da-a1f4-4029-b725-91be8363a306`, `d63c3699-2765-4ffa-9baf-49744eed972b` | 2 |
| `keys/sit-s11.png`, `sit-s27.png` | his face redrawn (edit by reference, his game still) | `50b178e9-84ec-487b-92b5-418c73008d9a`, `94117d8a-73c8-41b2-bb5c-1064597ee489` | 10 |
| `keys/yawn-s11.png`, `yawn-s27.png` | the yawn's key pose (edit) | `840fd9be-749d-4e6d-a7e0-e3c60b06227a`, `7bd207bd-1a16-47af-82aa-31fe838fd9d2` | 10 |
| `keys/stand-s11.png`, `stand-s27.png` | standing (edit) | `e46f3a3a-f997-4245-8058-da1651b38e26`, `ba7ed932-91fe-44c5-b6ae-3c4ac4024a7d` | 10 |

`preview.py` composed those over the gallery's shot (`spot.png`).

## His round: his own game art, shrunk (approved)

The user: "What if we generate a larger animated picture, but then shrink it ourselves, frame by frame?" `shrink/test.py`
(a free test on his approved still and walk), `shrink/walk_gif.py`, then `shrink/round.py`: the whole round in the
game's full view, two ways of shrinking; the user's choice, "Majority" (each pixel the commonest colour of those it
covers). His sitting pose (`clips/sat`), the yawn below, his `stand-up` and his `walk`, each frame cut from one fixed
box on their shared 64 px canvas (floor row 56), 2.4 to 1.

| Folder | What | PixelLab | Gens | |
|---|---|---|---|---|
| `shrink/raw-yawn-s11/` | his yawn at his game size, PixMiniMax from `clips/sat/0.png`, pinned back to it, 12 frames | `44d7d7d0-050a-4996-9ff0-0a78ad13d621` | 2 | **used** |
| `shrink/raw-yawn-s27/` | the same, seed 27 (its tail moves) | `f30f8458-ec55-49ff-acaa-e9a70f19b674` | 2 | |

In all, 48 generations.

In the game it is washed at its place's level (`tools/wash_levels.py`: 20% there, as its neighbours; the previews had
35%).
