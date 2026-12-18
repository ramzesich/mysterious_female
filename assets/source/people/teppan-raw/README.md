# Teppanyaki's six (the user, 2026-12-18), in the style of Cagney's couple

Left grill: a girl with pigtails kneeling on her chair (`eat`, `cheer` at every flame), her dad (`eat`, `lean`). Right grill: two friends, he snaps at the shrimp and misses (`hold`, `snap`), she catches every one (`hold`, `catch`). The two chefs of before made again (`chop`, `flourish`; `hold`, `flip`, `flourish`),
12 px up behind their counters in the game. Her dash: nothing; a tangerine rolls by. In the game `../teppan_girl/`, `_dad/`, `_lanky/`, `_strong/`, `_him/`, `_her/`, in their own colours.

**Their size:** generated with seated adults 62 to 67 px tall ("the background people are too big"); `clips.py`'s `SCALE` brings every frame down (0.74 the girl, 0.8 the guests, 0.86 the chefs) by each pixel's commonest colour, so nothing blurs: adults 50 to 54 px in their chairs, as Cagney's couple (52).

| File in `tries/` | Used | Job |
|---|---|---|
| `left-s3`, `left-s11`, `right-s3`, `right-s11` (of `rough.png`) | no | 676824dd, a3733e9a, 5f336fe7, 11f73d3a |
| `crisp-left-s11`, `crisp-right-s11` (of `rough2-*.png`) | the poses | f2df08de-53c9-4974-8f96-99d3841d794f, cd59d9ff-4a65-439e-a818-1cd1fe13bac0 |
| `crisp-right-s3` | no | da40364c |
| `paint-left-s3`, `paint-right-s3` (`method="reference"`, `../cagneys-raw/pair.png`) | **the stills** | 8944c6a7-e111-4f66-a236-7ac74cc0dbae, 65e5a2bf-0bc0-4cc0-9275-b47554c92d9b |
| `cheer/`, `girl/` | her `cheer`, `eat` | 45b6ac1e-7003-4553-91d3-ce0a82255027, d84f93a1-67fb-4280-aaf8-ab5c684b9752 |
| `dad/`, `lean/` | his `eat`, `lean` | 9e9e1c66-a924-42cd-8dd3-b89dc8da4c41, 981f8238-6a35-49d2-9315-dc4d5f264369 |
| `snap/` | his `hold`, `snap` | 8005894d-a070-4264-99a6-46bfa178afb0 |
| `catch/` | her `hold`, `catch` | 9066eb98-911f-44e5-ab4a-d5b336224936 |
| `chop/`, `flourm/` | his | 4ea8045e-cebc-4ef7-bc10-2562e58a8595, 46c54105-c30f-4c00-8099-c8ce8eeaa25c |
| `flip/`, `flourw/` | hers | 5857c804-ef6c-421b-9215-7b9c70854322, e2c805bb-4e70-4463-bc52-4e0f24b1bd94 |

Every clip is PixMiniMax from its still (`set-*.png`). After a change: `still.py`, `clips.py` (it prints where the shrimp leaves her spatula, for `TOSS` in `src/world/topdeck.js`), then `tools/build_people.py`, `tools/build_ship_map.py`, `tools/build_heads.py`.
