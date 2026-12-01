# Deck 6's people: the tries (part 11's third round, step 5, 2026-12-01)

PixelLab, 2026-12-01. Balance before: 7,348. Styles: women `4677d8f1-5586-41e1-b13e-53d9bdd49ffc` (the cabin maid), men
`3ed991ae-cf74-4ce1-a636-8549344290a6` (the drill's officer). Everyone is built by `docs/people-rules.md`. Previewed by
`docs/part-11-round-3/deck6_preview.py` (into `docs/part-11-round-3/deck6/`). Nothing here is in the game yet.

## New people (pro, 64 px, side view, 10 each; `chars/<who>/` is each one's download)

| For | Who | Character id |
|---|---|---|
| 60 | the cleaner with a feather duster | `500563d0-5769-4206-8384-2d2a460f5fff` |
| 59 | the library assistant with three books | `1fe31273-893a-44d4-9974-894f1b5ce695` |
| 75 | the deckhand with his hose | `3faa0b1a-e16c-4a71-98cc-ed821ed5b7e8` |
| 77 | the power walker, her (pink) | `b5d26b44-2369-4c8b-948c-1fc3737c9d9c` |
| 77 | the power walker, him (teal) | `1729f82f-bf1b-4aea-abfd-1c32813c18cc` |
| N3 | the usher with a torch (the cast's `stewardess` read as cabin crew, not an usher) | `633f5521-1dbe-489a-9f51-fdc072c4042e` |

Their skeleton-v3 `walking` (3 each, groups `d65c9126`, `c7901a02`, `3dc46414`, `b1a2bb1d`) half turned to us in frame 3:
not used; the walks are PixMiniMax, below.

## Edits (`edit_image_pro_flash`, 5 each)

| File | Job | What |
|---|---|---|
| `hold-studio.png` | `f3d045f7-2802-45a5-8669-57a0da936bd3` | 1, the photographer's holding pose (the approved eaters' wording) |
| `hold-modelguest.png` | `57097579-2e9c-489c-b77a-2ecdf65846c1` | 2, the model ship's guest's |
| `hold-gallery_a.png`, `_b`, `_e` | `28063a5c-…`, `f3cadb08-…`, `212cff29-…` | 33's three |
| `back-gallery_a.png`, `_b`, `_e` | `c6b17c3b-…`, `425bb124-…`, `e1f1a0f5-…` | 33's back views, at a photo |
| `hold-walkher.png`, `hold-walkhim.png` | `98ea1e04-…`, `c0e4a49f-…` | 77's, standing with feet together |
| `reader.png` | `d2a33e73-9c6e-4ab8-a0f8-e7f068a13a7a` | 76, from `aud_gent`'s chairless seat: a man in a panama with a newspaper |
| `wjguest.png` | `50c5232c-d819-4605-ab8c-15e72686a7af` | N2's guest (the user: "Seat a guest"), from `aud_lady`'s: a woman in coral with a cocktail |
| `tray-barmaid.png` | `cb09052c-bbca-4ec1-9630-10f387b4fda9` | N2, the barmaid's tray on her raised hand |
| `barmaid-back-tray.png` | `4a9036f2-f321-4630-9c59-b258a04997f9` | N2, her back with the tray (at a table) |

## Clips (`animate_image_pixminimax`, `clips/<clip>/0..N`, 0 the input; cleaned of loose specks by `clean.py` into `clips-clean/`)

| Clip | Job | Frames, cost |
|---|---|---|
| `bite-studio`, `bite-modelguest`, `bite-gallery_a`, `_b`, `_e` | `b5aa2760-…`, `a5a638e5-…`, `e0910811-…`, `643544ff-…`, `9218bb92-…` | 8 pinned, 1 each |
| `bite-walkher`, `bite-walkhim` | `f52d95c4-…`, `a4185646-…` | 8 pinned, 1 each |
| `barmaid-traywalk` | `f91211eb-c647-43bb-9681-233419a9daf0` | 8 pinned, 1 |
| `cleaner-dust`, `cleaner-shake` (the tell and the shake-out) | `2d2118fc-…`, `e641dbba-…` | 8, 1; 12, 2 |
| `assistant-shelve` | `ebe25027-81d1-4ab0-b7b3-d0d5cf187ac5` | 8, 1 |
| `deckhand-hose` | `c2d08ef7-1fb8-41bb-bce9-41f56ea7771f` | 8, 1 |
| `usher-torch` | `41e5467d-edaa-41a6-ae3c-860d90490262` | 8, 1 |
| `reader-gust` | `e7f81de8-d387-42c1-828f-e7307d18e486` | 8, 1 |
| `walk-walkher`, `walk-walkhim`, `walk-assistant`, `walk-usher` | `931f9fec-…`, `deab9e9d-…`, `826b9e86-…`, `92ea6f21-…` | 8 pinned, 1 each |
| `sneeze` (hers: three sneezes, then down; its last frames jump) | `3be20b66-15d2-4571-8f55-c17f6af1b7e3` | 16, 1 (`assets/source/her-mishaps/sneeze/start.png` and `end.png`: her sheet's stand and `dazed-sit-plain`'s loop frame) |
| `sneeze-sit` (from `sneeze` 13 down to the sit) | `2941c7ce-70b9-482d-b195-e41fa1151d21` | 8, 1 |

The hands traced in every bite frame (`eat.py`, as `tries-eat/trace2.py`, the search bounded to in front of the body
from the chin's line to the waist): `fists.json`; checked beside the approved `railman` on one sheet.

## Things (`create_image_pro_flash`, 5 each; `assets/source/things/tries/deck6/`)

`basket.png` (`23507e12-…`, rolls standing like bottles: not used), `basket2.png` (`c69f1785-…`, 28), `stool.png`
(`e954e6a9-…`, dark walnut lost on the Library's wall: not used), `stool2.png` (`b8776308-…`, 22), `books.png`
(`922e24d2-…`, 29), `cymbal.png` (`57e24459-…`, 61), `case.png` (`98426358-…`, 30), `binoculars.png` (`45dba0d7-…`),
`binocular-view.png` (`3be3aa81-…`, 6: the close-up through them), `deckchair.png` (`b3c7762e-…`, 76).
