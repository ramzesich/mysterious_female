# Magnum's sitters and waiter (row 32 made over, 2026-12-06 and 07; built, approved)

The user, in place of the footstool: "Add people sitting (in portrait) on those chairs by the round tables. Two people
on the right one, one person of the left one. A waiter will serve cocktails between these two tables. The waiter is a
bouncer, tangerine rolls past him. When he is serving (his back to the screen), he is passable". Then: his gag, "he
bounces her and his tray flies off on top of her head, the glasses shatter on the floor" (below).

## The sitters (EZ, FD, FK)

Each inpainted into the approved chair (`assets/source/ship/magnums-group/tries/chair-b.png`) at the game's size:
`inputs/<name>-source.png` (the chair on a 64 x 64 canvas, its bottom row the floor), the mask a rectangle x 18 to 45,
y 4 to 63 (inside the arms), and a 192 x 144 context of Magnum's with the new furniture and her standing (for scale),
the source at (64, 72). `inpaint_image_pro_flash`, 5 each. Outside the mask the chair is its own pixels exactly. The
mirrored chair for the husband (the aft table's aft chair).

| File | Who | PixelLab |
|---|---|---|
| `tries/gentleman-a.png` | **chosen**: older gentleman, black dinner jacket, white moustache, a whisky tumbler in his lap (FH), the forward table's forward chair (FD) | `db456abf-3828-465e-b312-225067480d5b` |
| `tries/gentleman-b.png` | | `c15fd2d3-36e7-4725-aead-a4cb9c94a406` |
| `tries/wife-a.png` | **chosen**: red evening gown, dark updo, champagne flute raised (FK), the aft table's forward chair | `67cae431-cba7-4a90-ae7b-a67c4d07b1f5` |
| `tries/wife-b.png` | | `db88b752-2a2f-4fbf-9d9b-4be8655fd8f7` |
| `tries/husband-a.png` | **chosen**: white dinner jacket, short brown hair, a cocktail at his chest (FK), the aft table's aft chair | `8c15acc0-5f0a-4dc6-a0d5-191be192c92a` |
| `tries/husband-b.png` | | `26b556ff-18dd-4876-9017-822df0e05bc5` |
| `tries/*-a-head1.png`, `*-a-head2.png` | **not used**: bigger heads, which the user had not asked for ("I already chose the original version, A") | `43dc5264-…`, `34f1ba7a-…`, `c358d4eb-…`, `7eb55a5a-…` |

Their heads are about 11 (the gentleman), 16 (the wife) and 13 px (the husband): the user's choice as they are.

**The sip loops** (approved): PixMiniMax from each chosen picture pinned back to it, 8 frames, 1 each; `sip/cut.py` sets
every px outside the sitter's area back to the chair's own (the generator had shifted its colours) into
`sip/<name>/0.png` (the picture) to `7.png`. Gentleman `d9e8d877-013f-4050-a430-51ac2a353abe`, wife
`25439c5a-d004-4d53-9697-438fbe2d92dd`, husband `55ba5408-41b5-4c4c-a367-031faa8d6db2`. Played at 6 frames a second, then
4 to 6 s on the picture, each on a clock of their own (`docs/part-11-round-3/deck7/r32_sip_gif.py`).

## The waiter (EU, EY, FN; approved)

A pro character, the officer's style (`3ed991ae-…`), 64 px, side view, 10 generations: **`a6a87604-ffda-48dd-aba5-22de97dd9e23`**,
"Magnum's waiter": young, slicked-back black hair, white shirt, burgundy waistcoat with a brass badge, burgundy bow tie,
black trousers, a small tray of two cocktails on his raised palm. `waiter/` has his eight rotations (`east.png`,
`south.png`, `north.png` ...). His side view as generated carried the tray behind his head:

| File | What | PixelLab |
|---|---|---|
| `waiter/side-a.png` | edit, the tray in front; the old one still behind his head | `e7d4aaa8-cdfa-4c4c-a26e-981927056a1f` |
| `waiter/side-b.png` | **edit B**: the forearm raised in front at shoulder height, the tray on the palm | `581babf9-e85c-4c00-87cc-5bce3e02b117` |
| `waiter/back-b.png` | **his back view**: `north.png` edited with side B as the reference, its glasses the red and the green | `746ca98a-85f9-4e7b-87a9-e24742666194` |
| `waiter/side.png` | **his side view**: side B with the back view's two glasses copied onto its tray (the user: "Just copy the glasses from the back view to his tray on the side view"), `waiter/glasses.py` | |
| `waiter/back-one-glass.png` | the back view with the green glass taken off the tray (the serve's pinned end) | |

The front view is not used (a `QUEUES` walker shows his back at his stops, at her cry and to a load; the front is only
for those who chat facing us).

**His clips** (approved: walk A; serve D's first half and its end, `serve.py`), PixMiniMax, 8 frames, 1 each, in `waiter/clips/<name>/0..8.png` (0 the input):

| Clip | What | PixelLab |
|---|---|---|
| `walk-a` | from `side.png` pinned back to it: an even stride of two steps (used in the preview) | `13f01f5e-7ca0-4fc4-a6af-562dcbd4d03f` |
| `walk-b` | the same: a lunge in its middle frames | `ac627f81-e56c-4245-ac02-15299d4c6e2f` |
| `serve-a`, `serve-b` | from `back-b.png`, unpinned: the glass set down out at his right side under his knee | `6be316b3-…`, `337774af-…` |
| `serve-c`, `serve-d` | pinned to `back-one-glass.png`: the same, the glass at his right side low; **D's frames 0 to 4** (the glass taken and brought in front of him, out of sight) then its end used in the preview | `c1e4f0be-7779-4fb9-876b-3a16fe9f2534`, `2e3f12fc-d10b-495d-93a6-c7acdecb1798` |

## The gag (2026-12-07)

| File | What | PixelLab |
|---|---|---|
| `waiter/side-empty-by-hand.png` | **the user's own Paint edit**: him with his hand empty, magenta #FF00FF empty. Never written by a tool (`side-empty.png` is a cut copy, the clips' input) | |
| `waiter/clips/scratch-a` | his head scratched, the wrong arm | `dc54a559-4838-46e6-acea-1d1d547c5e94` (2) |
| `waiter/clips/scratch-b` | **chosen**: the hand that held the tray, 16 frames | `e38629a0-0170-4f2c-b1c8-f4e63a641e3e` (2) |
| `smash/try-a` | **chosen**: the red glass smashing, from `smash/start-red.png` (`smash/inputs.py`); cut by `smash/cut.py` into `red/`, `green/` | `5a4bcfeb-d6ff-49e2-96ee-db66bb8c1707` (1) |
| `smash/try-b` | | `7f8ce9bd-4a14-4c85-985a-bf0f028ad401` (1) |

Built by `waiter/serve.py`, `waiter/cut.py` (into `assets/source/people/cocktailwaiter/`), `tools/build_people.py`,
`tools/build_heads.py`, `tools/build_magnums.py`. 110 generations for row 32.
