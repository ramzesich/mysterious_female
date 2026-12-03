# The rail couple made again (row 82; 2026-12-03, approved)

Deck 6's couple at the atrium's rail (`haz_couple_6`) and, before the lunch, deck 5's two strollers (`haz_stroll_5`): cast
names `atriumwoman` and `railman`. The user: "We need to regenerate this pair, all their sprites. Right now they look
disproportional. Let me see the candidates". About 58 generations.

**Candidates** (`create_character`, pro, 64 px, side view, 10 each; the women in the cabin maid's style
`4677d8f1-…`, the men in the drill officer's `3ed991ae-…`), their rotations in `<try>/`:
`woman-a` `c4317982-aea0-4c69-be9b-101e0885b59b`, `woman-b` `5d9ebe23-fa73-45d7-bc95-8c12a4a2e619`,
`man-a` `29528a17-230e-4ab9-8f56-dd0d8c020196`, `man-b` `8ff1bc9d-8a21-4b5b-8fdc-c1010fec0fec`; `compare.py`
(`compare.png`: her, the old two and the tries on one floor line). **The user's choice, as circled:** woman-b's side view,
woman-a's front view ("I mean exactly what I circled"), man-b whole. Her back view is woman-b's.

**Clips:** the walk, skeleton-v3 `walking`, east (3 each; `woman-b/char/`, `man-b/char/`, the character's ZIP);
the holding pose (`edit_image_pro_flash`, seed 1, 5 each: `hold/woman-b-1.png` `a5001169-…`, `hold/man-b-1.png`
`fae3c33a-…`); the bite, PixMiniMax from the pose pinned to it (8 frames, 1 each: `hold/clip-woman-b/` `ee7b4c37-…`,
`hold/clip-man-b/` `a8e0a7ec-…`), the generator's crumbs (specks under 6 px) taken out by `clean_gifs.py` into
`hold/clip-*-clean/`; all ids in `hold/jobs.txt`. Review sheets: `clips_sheet.py`, `clean_gifs.py`.

**Into the game:** `assets/source/people/atriumwoman/` and `railman/` (stand, front, back, walk 0..5, bite 0..7), both in
`BY_HAND` (tools/fetch_people.py: her front is another try's). He keeps his own colours (`own_colours`: on the palette his
brown hair went orange in places, the user); she stays on the palette ("keep her as on your gifs"). The tangerine in the
hand (`FISTS` in src/world/people.js): the trace (`fists.py`) fell on her arm and their foreheads, so it was set on a grid
(`grid-*.png`, `fists_by_hand.py`), then "On both of them, all frames: move the tangerine 1 px out (right) and 1 px up".
His old `BITE_OFF` lift is gone with his old hand. Their walk's planted foot: 4.7 px a frame (`slide` on deck 5).

**The first pair** (`7a2ebdab-…`, `0c8faf8c-…`) is kept in `old/`.
