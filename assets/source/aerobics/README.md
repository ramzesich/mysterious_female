# The aerobics studio and its elastic band (deck 11, 65 to 74 m; the user, 2026-12-17)

"Aerobics is too white. Let's: a) redecorate a bit, b) come up with some unique obstacle here." The user's: **11EF**, an elastic band across her way, pulled by the step class's
man (**A**); **11EJ**, big windows on the sea over honey-coloured wood, the mats and the stepping woman further forward.

- `roughs.py`: the flat roughs at the game's size (`tries/in_bay`, `in_shelf`, `in_man`), no generations. `get.sh`, `getclip.sh`: a job's picture, a clip's frames; `strip.py`: clips laid out.
- `tools/build_aerobics.py`: the room's back (one window of `bay-s11` four times, its panelling carried along, its plaster evened, the bars' rungs by rule) to `assets/ship/aerobics/`.
- `clean.py`: the man's clips to `clips/` (the tug's red streaks and the headband's tails out); `people.py`: those to `assets/source/people/bandman/`, hers to
  `assets/source/her-mishaps/band-strain/`. `sets.py`: her clip's first and last pictures. The shelf: `assets/source/ship/gym-shelf/`.
- After any of them: `tools/build_sprites.py`, `build_balconies.py`, `build_people.py`, `build_aerobics.py`, `build_ship_art.py`, `build_ship_map.py`, `build_heads.py`.
- Played by `src/world/band.js` (`BAND`, `GAGS.band` in the config; his fists and her waist frame by frame, set on a ruled grid). The band is drawn there.

45 generations, and 1.2 for her heads. Not used: `bay-s3`, `strain-1`.

| Try | Job | |
|---|---|---|
| `bay-s3`, `bay-s11` | 07dae8e2-b73d-43f7-a90e-c3b239b386d0, 49d35efb-1d45-4b8f-aa79-33e4d09ede58 | `edit_image_pro_flash` of `in_bay`, 9 each |
| `shelf-s3` | f647e927-6154-4661-b882-5106d63a01b4 | of `in_shelf`, 5 |
| `man-high-1`, `man-low-1`, `man-hold-1` | d9517d81-251c-4524-8715-865b398cf3ec, 5eb410d5-13d5-439b-a217-bbaa1b71ddbc, ff750a0b-2bdd-43d8-a52c-dc773d1f5db0 | of `in_man`, 5 each |
| `lift-1` | c82eef13-6849-4b9a-b702-3e285217ef58 | PixMiniMax, low to high, 1 |
| `tug-1` | 53a33458-69db-4a63-af7c-838ceb663a17 | high to high, 1 |
| `eat-1` | 4a4aa9eb-69f0-4411-ad7a-04fef989268a | the open hand to itself, 1 |
| `strain-1`, `strain-2` | 7f45a823-6de6-4d49-80d6-2e9cbf869140, 7c805e34-cb81-43e8-be06-a0a33359b87f | her run's frame toward the bounce's first, 2 each |
