# 10F: the bedmaker's sheet (deck 10 midships, the Refinement session, 2026-12-12)

Deck 10's fill (`docs/part-11-round-3-log.md`, "Deck 10 (the Refinement session)"): in place of rows 25 and 64 (the
bedmaker's darting vacuum and a rack of linen, deck 9's scene again), the user's choice of three, **10F**: the bedmaker
stands in her open doorway (163.6 m; the cabin being made up is taken out, 10K) and shakes a fresh sheet out along the
corridor, over and over. All art approved by the user in the chat, piece by piece; 51 generations.

Everything is made on a flat green set (`rough.py`: green above row 100, a darker floor band from it) and cut out of it
(`cut.py`: the green, the floor band, the green fringe taken back to grey). The loop's canvas is 192 x 112, her cell's
middle (the doorway's) at column 160, her feet on row 99; the gag's is 256 x 112 with the loop laid at column 64.
Placed 2 px under the people's own floor line (the rough's 1 and 1 more: the user).

| Piece | Job | Used |
|---|---|---|
| Start picture (her stand turned forward, a bundle drawn flat, redrawn in place: `edit_image_pro_flash`) | `eb541c58-f565-464f-b239-c01d3d79a324` (seed 3) | yes, `tries/start-s3.png` |
| the same, seed 11 | `4e69bdec-9e7a-44c6-b41e-fc001a92e2c2` | no |
| **The shake loop** (PixMiniMax, 24 frames pinned to its start: fling, arch, fall, flat, gather, bundle) | `e94511f7-de7b-4a50-8a2a-d7143d871a71` (seed 5) | **yes**: `tries/loop-s5/`, cut to `clips/shake/` |
| the same, seed 21 (a wave more than an arch) | `96106260-bb1b-4890-8f34-97b324262605` | no |
| The gag's start, her as a lump under the flat sheet (`gag/gag_rough.py`, redrawn) | `4de2b084-bb16-4c49-bdca-9cf958232e1b` | yes, the lump only (`gag/pins.py`) |
| The gag's end, the heap by her dizzy sit (redrawn) | `7a9b288a-8e65-402a-8158-0c12559c315e` | as the pinned end only (the gag is cut before it) |
| The gag at place 136 (PixMiniMax, 24 frames, start to end) | `8d48c5a0-405a-4aa6-83da-0e4c266df24c` (seed 19) | **yes**, frames 0 to 16 |
| the same, seed 7 (she let go for no reason; a grey crescent) | `b9f06afa-c93b-47cf-a90b-6ff916a107fd` | no |
| The drape at 136 (the sheet falling over her, loop frame 12 to the lump, 8 frames) | `fff6e41b-c856-40ed-bc17-f18094b3a4b6` (seed 7) | **yes** |
| the same, seed 19 (white specks, a skin spot) | `d043619c-ddbc-4b52-b94d-7ad2bacbbe2c` | no |
| Drape at 108 / 164 | `23f005c2-653b-453f-8ef4-2851770801fa` / `ec9d1a34-0382-42f9-9fe5-2705adad0fcd` | **yes** |
| Gag at 108 / 164 | `991e4007-c9ca-4194-96eb-ada0d97a3215` / `dd2deddd-8913-48af-baf6-19c463be8d4a` | **yes**, to frames 17 / 15 |
| Drape and gag at 190 | `edec0695-f75d-4436-933f-84a32ddb280e`, `8837bb91-22d4-4c30-a727-7fa519271441` | **no: place dropped** (the user: "Look at it carefully"; 0.8 m from the doorway the sheet is still in her hands and cut through Bumbusik's head) |
| Startle holding the flat sheet's end (the dash, first version) | `fed57633-4be3-4a67-9b97-0469af44eebc` (s3), `aa830a56-4d53-4935-a6a7-bb2554a0e322` (s13) | no: the user, "the blanket should be folded in her hands" |
| **Startle with the bundle** (8 frames pinned to the loop's frame 0) | `fe709364-106a-4bd4-bd0f-837466373e16` (seed 3) | **yes**, its one large piece kept (`cut.py`'s `startle()`): `clips/startle/` |
| the same, seed 23 (turned her back to us) | `fa23feb0-5c26-4b54-abdc-784bfc8a8a6d` | no |

**The pieces as approved:**

- **The loop** (`clips/shake/0-23`): bundle 0 to 2, fling 3 to 6, arch 7 to 11, fall 12 to 14, flat 15 to 18, gather 19 to
  21, bundle 22, 23; 120 ms a frame (about 2.9 s a round).
- **The catch** only as the sheet starts to fall (loop frame 12), she under it between its tip and 1 m from the doorway
  (nearer, she passes in front of the held end): the drape (`gag/clips/drape-<P>/1-7`, from loop 12 with her own standing
  frame at `P`) then the gag (`gag/clips/gag-<P>/0-<last>`): the ghost drags the sheet out of the bedmaker's hands and
  wobbles; its last frame held, then her checkpoint (the user: "Make her respawn at the end of the sheet-wearing phase").
  Three places, her middle at gag columns 108, 136, 164 (161.2, 161.8, 162.3 m), each with the frame the bedmaker has let
  go by and the last frame (`PLACES` in `gag/gag_cut.py`); she is eased to the nearest, at most 14 px. From the let-go
  frame the bedmaker is her own standing frame; of the clip only the ghost and the sheet it drags.
- **With a load** (the tea): about 6 m before the doorway she gathers the sheet in at double pace (mid-fling the loop
  backwards, else forward through its gathering), holds the bundle (frame 0) until Bumbusik is past, then shakes again.
  With a load the sheet is behind her and never catches her.
- **The dash:** the sheet gathered at four times the pace the moment she dashes, the startle with the bundle as she passes,
  then the loop.
- **A tangerine** (agreed, no art): it lands in the sheet, she bundles it up and turns into the cabin (her own back frame)
  to toss it in.

Scripts: `rough.py` (the start's rough), `cut.py` (the loop), `preview.py` (the loop over the doorway); `gag/gag_rough.py`
(the gag's and the drape's roughs), `gag/pins.py` (the redraws kept only where new), `gag/places.py` (the other places,
the lump and heap moved along), `gag/gag_cut.py` (drapes and gags cut, despecked, the bedmaker laid back), `gag/preview.py`.
