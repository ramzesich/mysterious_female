# The Windjammer's four listeners, each with a loop (deck 6, 139 to 146 m; the user, 2026-12-19)

Place 4 of the still people (`docs/plan-the-rest.md` §7n): the guitarist's audience, **not drawn again**: they were at their full size already and in her proportions; only the palette dulled them, so they are in their own
colours now (6G "Yes"), a stray light pixel taken out of two. The loops "Yes", in play "Yes". In the game `../wj_burgundy2/`, `../wj_guest2/`, `../wj_beer2/`, `../wj_wine2/` (`amb_wj_burgundy`, `amb_wj_guest`,
`amb_wj_beer`, `amb_wj_wine`), on rounds of 7.7, 11.0, 6.8 and 11.7 s, washed 20% as the bar. Neither her cry nor a tangerine reaches them. The old folders (`../wj_burgundy/` and so on) are kept. 15 cents.

All PixMiniMax (`animate_image_pixminimax`), from `<who>.png` back to it, 16 frames (the foot's 8):

| Folder in `tries/` | Used | Job |
|---|---|---|
| `tap-s5/` | 7A pats his knee, nods (8, 5, the still) | e5372315-303b-441a-aa5c-ae6f33fac12e |
| `sway-s21/` | 7B sways (1, 15, 14; its middle is a wild toss of her hair) | 2ad7dcf0-994e-42b6-9206-99c9b8bed005 |
| `sip-s21/` | 7B sips | be2a25a9-1f1c-44b8-a8ce-c3b049db722f |
| `swig-s21/` (the flat sofa) | 7C's swig | f3fef28b-8b5e-4b59-97bf-5854a09dca14 |
| `dream-s21/` (the flat sofa) | 7D sways, her eyes closed | 6eaf02f8-a3c5-43e7-8fce-a0c05f449cdc |
| `wine-s21/` (the flat sofa) | 7D sips | 8dec5803-097c-442f-abc4-3e70fefb6ebd |
| `sway-s5/`, `sip-s5/` | no (she hardly moves; her dress opens at the waist) | 05b6f7b5-d284-479f-a917-b9dfd661c07e, 8870f48f-0819-4804-abf8-f6944853ec70 |
| `foot-s5/`, `foot-s21/` | no (his whole leg goes forward): his toe is lifted by rule from his own shoe, `cut.py` `toe` | 06262520-adfc-42b7-bb73-6a3636d73523, b5fe8cc0-3029-4389-b44f-9af0c75b4b70 |
| `swig-s5/`, `dream-s5/`, `wine-s5/` | no (specks; the sofa's teal in her sleeves) | ea33dbc4-03cb-49e8-9ef9-8a0355f69aec, 1e0dc42b-bfb5-4fc9-b862-e88070391351, 81d50cdf-c9c1-4b90-b9c7-60cc155ad340 |

- `seats.py`: `stills/`, the clips' first frames; `cut.py`: `cell(who, clip, i)`, the still's own pixels but for what moves; `clips.py`: `CLIPS`, `CYCLE`, into the four folders, as drawn (facing right; the game turns all but the
  man in burgundy). After a change: `clips.py`, `tools/build_people.py`, `tools/build_heads.py`, `tools/build_ship_map.py`; its numbers a second are in `tools/cast.py` too.
- `place.py`, `gif.py`, `strip.py`: the previews over a picture of the room (from the game, in TEMP); `fetch.py` a clip's raw frames.
- **Learned:** with seed 5 the ground of some frames came back red or orange, with seed 21 never; furniture behind someone who moves goes to the generator as one flat colour.
