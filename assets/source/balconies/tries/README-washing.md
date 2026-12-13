# The washing lines' laundry

The approved line (`washing-1.png`, `create_map_object` `ba46b768`) and its laundry changed for each line (the user,
2026-12-10: "Let's at least make each line having different laundry"; "All of them, except 6"). Each an
`inpaint_image_pro_flash` of `washing-1.png` (112 x 64), mask x 12 y 16 w 86 h 28 (the line and under it, between the
poles), `no_background`, 6 generations each, 36 in all:

| Try | Job | Seed | Laundry | Built as |
|---|---|---|---|---|
| v1 | `1e7fe27a-449a-4eb5-ae25-95bf21c5405c` | 1 | two white bath towels, grey socks | `washing-2.png` |
| v2 | `8d59c584-4298-4fe6-b268-690dada69a69` | 2 | a child's yellow tee, red shorts, a blue and white striped beach towel | `washing-3.png` |
| v3 | `0585f2c0-37fd-42d7-ad5d-173f7429e472` | 3 | a navy swimsuit, a white blouse, a green beach towel | `washing-4.png` |
| v4 | `07f173fe-99e8-4432-808a-62303b97b7f8` | 4 | a big orange beach towel, two white pillowcases | `washing-5.png` |
| v5 | `7f0d0aa0-f5de-42b8-89ce-7569808f88ae` | 5 | blue jeans, a pink summer dress | `washing-6.png` |
| v6 | `2caf5c3e-63df-416a-9f40-6914d867fa70` | 6 | a red bikini, a white tee, a purple hand towel | not used |

`clean_washing.py` clears the pole the generator thickened (its ochre in the columns next to each pole, under the line)
and puts the line's own pixels back beside the poles: `washing-v<n>.png` to `washing-v<n>-clean.png`. Then
`tools/build_balconies.py` cuts each by the approved picture's box into `assets/ship/balconies/washing-<n+1>.png`.
Which line has which: `LINES` in `tools/population.py`.

Deck 10's line at 99.4 m (10AR, the user, 2026-12-13), the same way, 6 generations each:

| Try | Job | Seed | Laundry | Built as |
|---|---|---|---|---|
| v7 | `cbd934f3-fda4-4ed6-85dc-e91d23d81ac3` | 7 | a coral swimsuit, turquoise shorts, a straw hat, a teal and white towel (its white cut out with the background) | not used |
| v8 | `848e730e-cc2a-4713-b36e-4565549ae40b` | 8 | a family's beach day: a child's coral swimsuit and navy shorts, a straw hat with a red ribbon, a teal and yellow towel | `washing-7.png` |

v8 came without the line itself: `clean_washing.py` puts its grey back along its row.
