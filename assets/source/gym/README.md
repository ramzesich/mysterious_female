# The gym and the man with the barbell (deck 11, 82 to 102 m; the user, 2026-12-17)

"Let's make him an obstacle too. And, I would also redecorate a little bit." The user's: **11EK**, a barbell he lifts over his head across her way; **11EQ**, the room after their
own photo of the real gym (`reference/photos/gym.heic`, never committed, never sent out); **11ET**, his legs 7 px longer.

- `roughs.py`: the room, the silver weight machine and the man with the bar up, flat at the game's size (`tries/in_*`), no generations. `legs.py`: his legs longer by rows of his own
  (`tall-0`, `-3`, `-5`, `-7`). `poses.py`: the roughs of the bar down, held in one hand, and her hanging. `sets.py`: the clips' first and last pictures, the bar green, its plates magenta.
- `get.sh`, `getclip.sh`: a job's picture, a clip's frames; `look.py`, `strip.py`: laid side by side.
- `clean.py`: every clip to `clips/`: the green and magenta barbell out, the one clean barbell back behind his fists, its height over the floor in each frame (`bar.json`); hers with the
  bar between her fists, one picture more for a height between two of them (`lower`), **her seat on the floor's row** (`seated`). Then hers are copied to `assets/source/her-mishaps/barbell/`
  (`up`, `kick`, `sit`), the machine is `assets/source/ship/gym-stack/`.
- `tools/build_gym.py`: the room's back and his sheet to `assets/ship/gym/`. After any of them: `tools/build_gym.py`, `build_sprites.py`, `build_balconies.py`, `build_ship_art.py`,
  `build_ship_map.py`; then `tools/check_sits.py`.
- Played by `src/world/barbell.js` (`BARBELL`, `GAGS.barbell` in the config). The kick's widest frames (3 to 5) and the lift's last are not used. The man with the dumbbells as he was (`lifter`)
  is still in the people sheet, in no place.

53 generations.

| Try | Job | |
|---|---|---|
| `bay-s3` | 6b5abd87-0235-4f64-9238-858fc2e9873e | `edit_image_pro_flash` of `in_bay`, 9 |
| `mirror-s3` | 3a7b6064-acab-4854-833c-1ab56c8d5ad6 | of `in_mirror`, 9 |
| `stack-s3` | 120363ce-1c70-4173-9bb1-2fe0d9b2137c | of `in_stack`, 5 |
| `up-s3`, `down-s3`, `one-s3` | 77479b03-801d-4407-b7b7-7cab6e4f5c2e, 9238b8b4-741c-4fe6-9316-0a7f0e4f9b6a, cbece2f9-8947-494c-a89d-46618ae4abb6 | of `in_up`, `in_down`, `in_one`, 6 each |
| `hang-s3` | b7f9f312-5ca9-4f31-ad96-b71bb1ac9bb7 | of `in_hang`, 5 |
| `lift-1`, `strain-1` | 9a4fadbb-89aa-4343-a002-222b07f038df, 6d46e4d4-96f3-43fb-a152-218c16b71a9f | PixMiniMax, down to up; up to up, 1 each |
| `shift-1`, `eat-1` | 0fa3ec4a-02ff-48d1-b8b8-05557e3550a0, 6eead2c0-0a1c-4f26-b33f-2e8fff02857e | up to one hand; that to itself, 1 each |
| `raise-1`, `kick-1`, `sit-1` | 55e33201-0014-4dff-baf4-b2b9730ab5fd, 0bee8bd3-c648-4da7-bbf9-85ca345cafc0, f352ba99-3b70-4fcf-84a1-3d4f15854186 | hers: her front view to hanging; hanging to itself; let go to her dazed sit, 1 each |
