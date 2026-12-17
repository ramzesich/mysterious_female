# Deck 12's birdwatcher (12AA; the user, 2026-12-17)

An old gentleman under the pool's real gull on the sun deck. In the game: `src/world/birdwatcher.js`, `BIRD` in the config, `haz_bird_12`. In his own colours. 30 generations.

| Picture | PixelLab job | How | Used |
|---|---|---|---|
| `tries/12AA-*.png` | character `766404f3-e82a-4c1a-8886-be175746ca17` | pro, 64 px, side, the men's style (`3ed991ae`) | his look (the green book in his hand, seen only from the west, left out) |
| `up.png` | `441e8690-d638-49c2-9a94-6d903476a915` | edit of `12AA-east`: the binoculars up | as generated. **Its binoculars are the right size: I drew bigger ones by hand, the user: "You chose wrongly without even asking me"** |
| `rail.png` | `c332d82c-33ad-419e-af61-2807e9564efc` | edit of `12AA-north`: his back to us, the binoculars up | the rail |
| `offer.png` | `f8000029-6006-413d-92ee-69a5f612029a` | edit of `12AA-east`: an open palm up to the sky | the tangerine |
| `raw/walk-b` | `b358829b-d994-4a04-bd10-c7f4dfa8c7da` | PixMiniMax, 12 frames, two steps | his legs; from the belt up `up.png` in every frame (`walk.py`) |
| `raw/walk-a` | `11851bb8-338d-484c-b898-e8fe230c0e5f` | 8 frames, pinned | no |
| `raw/level` | `39d6819a-67cf-41a8-845e-4e5a945e62ba` | the binoculars down from the sky, leaning forward | her dash |
| `raw/offer` | `8d72bbaf-05ee-44d7-a70d-07a2ffafe0a2` | `up` to `offer` | frames 0 to 3, 5 to 8 |
| `raw/joy` | `47a5ea9c-9611-400e-96d8-ba49a9c8eb3f` | `offer` to `up`, two happy bounces | the binoculars came twice as wide: the chest pair's own pixels in their place (`clips.py`; the user's B, `tries/joy-sizes.png`) |

After a change: `walk.py`, `clips.py`, `to_sheet.py`, then `tools/build_people.py`, `tools/build_heads.py`. `fetch.py` downloads a clip.
