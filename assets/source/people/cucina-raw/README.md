# La Cucina's two diners, made again (deck 5; the user, 2026-12-18)

Of the still background people (a sheet of them, `docs/progress-decisions.md`): "The NPC's that we're redoing, have to be redone properly. If needed, from scratch"; the stills **5ZK** "Yes", the loops "Approve". The same two people as
before (`../cucina_lilac`, `../cucina_mustard`, shrunk to 0.8 by the build), painted in the style of Cagney's couple, 8 px taller, in their own colours; La Cucina has no wash. 8 cents.
In the game `../cucina_lady/`, `../cucina_man/` (`amb_cucina_her`, `amb_cucina_him`), each on a round of their own (14.6 s and 9.9 s), in front of their table. Neither her cry nor a tangerine reaches them.

| File in `tries/` | Used | Job |
|---|---|---|
| `pair-s3.png` (`edit_image_pro_flash`, `method="reference"`, the style `../cagneys-raw/pair.png`) | 5ZK; on flat green `pair.png` | a2df4aad-b79a-4488-9ec1-f914c683f5ca |
| `pair-s11.png` | no (the green stained) | e96c20e6-14c2-4601-9a3b-a249fc64fd64 |
| `chin-s5/` (PixMiniMax, 24 frames, back to its start) | her loop, but 8 and 12 to 14 (a blot for an eye, an open mouth) | 43ca8347-9b5d-4be5-bc1f-efc446cc7b50 |
| `drum-s5/` (8) | his fingers | c08f8a7f-6154-4f67-8249-41b83abaed55 |
| `lean-s5/` (16) | his look for the waiter | b4fafca5-1049-4133-a347-cc3d77325610 |

- `rough.py`: the rough: the game's own table and chairs on green (`set.png`), the two as they were at 0.92 (`rough.png`). One picture of both at one table: they match, and one edit does.
- `cut.py`: a figure off the green and the furniture (what differs from `set.png`), the green's olive off the edges.
- `clips.py`: `CLIPS`, `CYCLE`: each frame the still's own pixels but for what truly moves. After a change: `clips.py`, `tools/build_people.py`, `tools/build_heads.py`, `tools/build_ship_map.py`; its numbers a second are in `tools/cast.py` too.
- `place1.py`, `gif1.py`: the previews over a picture of the room (from the game, in TEMP); `strip.py` a clip's raw frames on one sheet.
