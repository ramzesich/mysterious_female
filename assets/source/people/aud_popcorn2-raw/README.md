# The second popcorn guest (deck 6, 233.2 m; 2026-12-02)

The user, of the flight case at 233.5 m (deck 6's 30): "Maybe replace with the spilling popcorn. Keep it for some other
location"; asked, "a" (a second guest who spills her tub) and "A woman". In the aisle seat at 233.2 m, her tub tipped now
and then as the man's at 226.54 m (`../aud_popcorn-raw/tip/`): the chips' slip, scenario 1. Not built yet: the preview
(`docs/part-11-round-3/deck6/p-12-popcorn2.gif`) waits for the user.

| File | What | PixelLab |
|---|---|---|
| `try1.png` | `edit_image_pro_flash` of `../aud_popcorn/stand.png`: "a different person in exactly the same sitting pose ... a middle-aged woman with shoulder-length brown hair, a green cardigan over a cream blouse and dark trousers, holding the same striped popcorn tub": **used** | `0162a06b-a95d-4a30-ab1d-9c413f391338` (5) |
| `try2.png` | The same, short curly auburn hair, a navy blouse, a grey skirt (unused) | `efaab6d0-8c59-4d4f-8dab-452ff0e9cc35` (5) |
| `seat_out.py` | try 1 taken out of the edit's seat into `nochair.png` (the seat's leftover red only by its saturated red: a first rule took holes out of her red-brown hair), set into the game's one seat as the audience are: `stand.png` | |
| `tip/start.png` | `stand.png` at (4, 8) on the man's green ground and floor strip | |
| `tip/s7/` | PixMiniMax, 16 frames, seed 7: the tub tips, the popcorn pours out, she rights it; made from her picture while it had holes in her hair, her whole body redrawn each frame ("'running' pixels all over her", the user) and leant forward (unused) | `81680356-d82c-4401-adfe-d8e87d57ff07` (2) |
| `tip/sr23/` | Made again from her mended picture, "only her arms move ... her head, hair, body, legs and the seat stay completely still", seed 23, then steadied by `steady.py`: "No, it doesn't look good" (frozen, her arms stretched to a smeared tub; unused) | `86e9683b-18b6-499a-96e1-7959bb652c22` (2) |
| `tip/sr7/` | The same, seed 7: its ground shifts shade (unused) | `1bedc3dd-bfe8-4adb-a612-7a1bc43d63fa` (2) |
| `tip/steady.py` | Each cut frame her still but where she moves, colours put on her own: `tip/steady/` (unused, see above) | |
| `tip/end.png` | Her start with the man's approved heap lying (`../../aud_popcorn-raw/tip/cut/floor-16.png`): the pinned end | |
| `tip/spa23/` | "Let's regenerate properly": one clip pinned at both ends (`start.png` to `end.png`), "her hands slip and the tub tips forward ..., she flinches a little and quickly sets the tub upright", seed 23: **used**, all 17 frames as cut (`python cut.py pa23`, kept as `tip/cut-pa23/`); her legs differ from her still by 6 px at most, her head only by her small lean | `61418c79-8329-4d48-91d1-6abba8b7d566` (2) |
| `tip/fix_pixels.py` | The user's pixels ("All frames: a grey pixel in her hair"; "Frame 16: a reddish pixel on the bottom of her foot"): the light pixel on her hair's back outline repainted dark in every frame, the stray red kernel under her shoe out of frame 16's lying layer. `frames-8x/` are her frames enlarged for the user | |
| `tip/spa1/` | The same, seed 1 (unused) | `fe8aa373-1aa3-40b3-91ae-565cbac46098` (2) |
| `tip/s1/` | The same, seed 1: her hair went green (unused) | `0bd8c908-a13e-4d0a-84c1-4c0835151889` (2) |
| `tip/cut.py` | As the man's, the ground taken out by its hue: `python cut.py pa23` into `tip/cut/` (kept as `tip/cut-pa23/`) | |
