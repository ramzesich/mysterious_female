# The sky's clouds: PixelLab's tries (2026-11-20)

All `create_image_pro`, transparent, 10 generations a job; each folder holds a job's candidates
(`0.png` on). `tools/build_sky.py` builds the game's sky from the chosen ones.

| Folder | Job | Canvas | What was asked | Kept? |
|---|---|---|---|---|
| `big-pal` | `55e4edf9-42b3-4a58-80cb-111e7c5e4e44` | 160x96 | a large cumulus, on eleven sky and cloud colours of Resurrect 64 | No: peach and violet, a sunset's (perhaps for the sunset) |
| `big` | `a1f3c012-44f8-4f1a-8e5f-74ceb61a3697` | 160x96 | a large cumulus, many tones | No: in mock-ups A to C; "too heavy" (dark flat bases) |
| `mid` | `45c3887d-6127-4591-8c00-249f07d4d97b` | 112x56 | a small cumulus | No: outlined, flat |
| `small` | `50589191-3d93-4a83-a0f2-facbc4401ef3` | 64x36 | a small distant cumulus | No: outlined |
| `big-s` | `5ba357f4-ee25-410b-b2c8-59a4820ba3dd` | 160x96 | a towering cumulus, in the style of `big/3` | No: every one cut off at the canvas's right edge |
| `mid-s` | `ccefbff9-9a3e-46b0-8e01-0f6730fefe06` | 96x52 | a medium cumulus, in the style of `big/1` | No: in mock-ups A to C; dark bases |
| `small-s` | `d159a672-3831-43cd-8754-31d5e4bd4843` | 64x36 | a small cumulus, in the style of `big/1` | No: dark bases |
| `big-soft` | `8d200e1e-3f6d-42f7-9854-813c066910bf` | 160x96 | a large soft cumulus, pale shade, frayed underside, no dark base | **Yes** (mock-up B3, the user's choice: 0, 2, 3) |
| `mid-soft` | `072be46b-e383-46ca-a8fb-6a306fa0c5ca` | 96x52 | the same, medium | **Yes** (0, 4, 8) |
| `small-soft` | `ac3713d5-c0ee-4319-836f-bedc28f2c00b` | 64x36 | the same, small and far | **Yes** (12, 20 round the sun; fourteen in the far strip) |
| `between-soft` | `a8191003-b540-4cf0-8a76-4ea7858cb12b` | 128x68 | a soft cumulus of middling size, in the style of `big-soft/2` | **Yes** (2 in place of `big-soft/3`, "make this cloud smaller"; 0 over the ship) |
| `wide-soft` | `b0457ad2-a224-4fdf-ac89-abde78f13cd9` | 128x56 | the same, wide and low | **Yes** (0, 3 over the ship) |

`big-soft/3` was placed first and replaced; mid-soft 3, 5, 7 and small-soft 5, 9 are placed too (7 over the
sun's right side, the rest over the ship).

## The sunset's (2026-11-20)

`create_image_pro` with `big-soft/2` as the style image for its outline, detail and shading only (not
its colours): clouds lit by a low sun from below and from the left, gold and coral under, lavender on
top. Built with `smooth_edges` in `tools/build_sky.py` (the user: "too prominent or too torn-away
edges"): the generator's darker outer ring and loose bits taken out.

| Folder | Job | Canvas | What was asked | Kept? |
|---|---|---|---|---|
| `dusk-mid` | `efa7fd20-d1e6-400a-8962-391ced38ca0d` | 96x52 | a soft cumulus at sunset | **Yes** (0, 1, 6) |
| `dusk-small` | `9d384e38-5efa-4c95-9e43-67d12ca53970` | 64x36 | the same, small and far | **Yes** (0, 3, 4, 12, 20 by the sun; twelve in the far strip) |
| `dusk-wide` | `5684ed30-949b-45de-8869-a8e34bc0d653` | 128x56 | the same, wide and low | No: in the first mock-up; "a bit smaller, they are too prominent" |
| `dusk-smallmid` | `506f4b64-1744-4f60-b74d-df4fc4bceaa0` | 80x44 | the same, between small and medium | No: dark outlines, odd shapes (a crescent, scattered bits) |

## Cleaned by the user (2026-12-15)

`big-soft/2`, `between-soft/2`, `between-soft/0`, `mid-soft/3`, `mid-soft/5` and `between-soft/1` are drawn from the user's own sheet, `../clouds-by-hand.png`
(1, 3, 4, 11, 12, 37 on it), not from these; never written by a tool.
