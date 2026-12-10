# Deck 8's flamingo dad (row 62, `flamingo`)

The user, 2026-12-10 (`docs/part-11-round-3-log.md`, row 62): a pool dad (MC) with a classic pink pool flamingo (LZ), at his
door the ring slips while he pats his trunks for his card (MF, as the ring round his waist became), her dash: the ring bobs
and he hugs it, glancing after her (MI), a tangerine rolls by, her bounce off the ring about 1 m (LW). About 80 generations.

**The towel is on his right shoulder in every view.** A man facing right shows us his right side, so it is on his near
shoulder in `east` and his far one in `west`: his west is a picture of its own, never east mirrored, and every side clip is
made for each way (`-r`, `-l`).

| Picture | Job | How |
|---|---|---|
| `tries/a-*`, `tries/b-*` | characters `4dd151a7-e2d5-402a-a59c-332628eef6ad` (A), `411be9d9-92ab-45b3-8256-b8554a5fc751` (B) | `create_character` pro, the men's style `3ed991ae`, 64 px, side; **"a east" approved** |
| `tries/r-*` | character `a956f5c6-4257-486e-ab39-d2ba03ffe12f` | pro rotate of `a-east` (the flamingo kept in profile: not used but as edit sources) |
| `north.png` (= `tries/n-edit1.png`) | `ff763a8c-e56b-4089-b319-f76643c3f706` | `edit_image_pro_flash` of `r-north`: the neck hidden behind his back, seed 1 (seed 2 `f1582b26-…` not used) |
| `north-east.png` (= `tries/ne-edit2.png`) | `9cfd617d-e4e4-4322-a3c1-b02df6e378a2` | edit of `r-north-east`: the ring turned with him, seed 2 (seed 1 `1a4965b9-…`) |
| `north-west.png` | `tries/nw-edit2` `9d257342-…`, `tries/nw-fix1` `2220f6e6-…`, `tries/nw-towel2` `26c2efd3-2944-42e6-9e00-c1ba2e7afac4` | the same turn, the ring's left part added, the towel moved to his right shoulder; then `ring_left.py`: the ring's left part is north-east's mirrored, a hole filled pink |
| `east-west-by-hand.png` | **the user's Paint file: never write it** | left half east (`a-east`, one pixel mended), right half west (`tries/w-turn2`, `2f2d399b-19e9-4c6b-ae06-e43edf0acc43`: an edit of east "turned round", the towel on his far shoulder; the user drew its front end down his chest). Magenta empty |
| `clips/stride-l-5` | `e1a88489-2d5c-43f8-8472-5731620b1d77` | **his walk facing left**: PixMiniMax from a stride (`clips/walk-l-64` 5, `16ae297b-…`) pinned to itself, seed 5: the legs alternate (far, then near), the planted foot sliding back ~4 px a frame |
| `clips/walk-r` | made here, `compose_right.py` | **his walk facing right**: east from the waist up, moved as the left walk moves its ring; under the ring and his near forearm the left walk mirrored ("All the rest look bad" of four generated ones: `walk-r-61` `9a29d11d-…`, `walk-r-62` `759812e4-…`, `stride-r-5` `5b1e4b16-…`, `stride-r-71` `d2df6156-…`; the one leg led in `walk-*`) |
| `clips/pocket-r-121`, `clips/pocket-l-121` | `63f47d97-53ec-413b-bc9b-e6a7f4ca3167`, `315742c5-812d-42b4-8227-e21c53815251` | **at his door, used**: PixMiniMax from `north-east` / `north-west` pinned to it, 16 frames: his visible hand into his side pocket, a look down at it, the fumble (the user: "It is unclear that he is fumbling for keys. Let's try to use the half-turned versions at the door"; "121"; 122 `91587654-…`, `0c05a30f-…` not used) |
| `clips/fumble-81` | `0c8d5c4c-1c8e-41be-acda-1de5eb861d36` | at his door from behind, approved then replaced by the pocket fumble: PixMiniMax from `north` pinned to it, 16 frames: the ring slides down, he pats his trunks, hauls it up (seed 82 `50fce58b-…` not used) |
| `clips/hug-r-91`, `clips/hug-l-91` | `16d11fac-0526-4b2c-ab56-219f02a7196a`, `f30165ef-7129-484b-a9af-10fd30b9af91` | **her dash from behind**: the ring bobs, he hugs it, looks ahead (92: `2909748f-…`, `e1267d74-…` not used) |
| `clips/back-r-93`, `clips/back-l-93` | `244a0c08-624c-4155-b910-f7736e28e843`, `508f06c6-098a-4334-8138-775dd890d7fc` | **her dash from ahead**: he hugs it and glances back over his shoulder (94: `8dc35ed4-…`, `82c5ef94-…` not used) |
| `clips/ring-r-111`, `clips/ring-l-111` | `6884600b-52ce-40d1-b33f-39334f2960b7`, `8b6971d2-7037-4b31-a785-66b554555524` | **her bounce off him**: only the ring bobs (112: `df21706e-…`, `bfe1bb49-…`, too slight) |

Her bounce off the ring is hers: `../../her-mishaps/flamingo-bounce/README.md`. All clips 64 px, 8 frames unless said, 0 the
input, the last pinned to it (the loop's 8 is 0).
