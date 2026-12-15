# The couple and the sun hat (deck 11, the Great Outdoors' last table, 241 m), 2026-12-15

He sleeps; she sets her sun hat on his head, sits down laughing, freezes as his head comes up, takes it back. Drawn new from scratch in the terrace's own patio chairs (the user:
"Regenerate them properly from scratch"); chosen **11DH** (`gen/sit-3.png`). Built by `tools/build_hat_pair.py` into `assets/ship/hatpair/`, played by `src/world/hatpair.js`.

| File | What |
|---|---|
| `two.py` | The rough: the husband's approved sit in both chairs on green (`rough.png`, `bare.png`, `bare-arm.png`) |
| `cut_still.py`, `seat.py` | The tries off the green and the furniture (`still/her-N.png`, `him-N.png`), then 3 px down onto the seats (`-sat`) |
| `sets.py` | The clips' set, 144 x 104: the chairs flat magenta, the table flat yellow (`set-flat.png`); `starts/` each next clip's first frame |
| `fetch.py` | Every clip's job, and their download to `gen/` |
| `cut.py` | A clip's frames off the set (`clips/`) and her chair's place in each (`chair.json`) |
| `scene.py` | The round on one clock, in three layers, with the mends by rule (her hands, his far hand out, the specks) |

| What | Job |
|---|---|
| `gen/sit-1.png` (11DF), `sit-2.png` (11DG), `sit-3.png` (**11DH**): `edit_image_pro_flash` of the rough, seeds 1 to 3, 6 generations each | 28071011-b8c6-485f-b7d7-fb196689964e, ce2ee273-1987-4929-9188-5ca54847bc10, e95775da-17c5-45a8-bded-3636afaecc6d |
| `give-1` (used: the hat off, up, across, on; backwards the way back); `give-3`, `-5`, `-7` not used | in `fetch.py` (PixMiniMax, 1 each) |
| `down-8` (used to its frame 5: she sits down); `down-1` to `-6` not used. Its laugh had the far hand over her near cheek | in `fetch.py` (1 each) |
| `laugh-4` (used: the near hand at her mouth); `laugh-1` to `-3` not used | in `fetch.py` (1 each) |
| `slip-3` (used: his head up and down again, her frozen look); `slip-1`, `-2`, `-4` not used | in `fetch.py` (1 each) |
| `calm-1` (used: his breathing, all the time); `calm-2` not used | in `fetch.py` (1 each) |
