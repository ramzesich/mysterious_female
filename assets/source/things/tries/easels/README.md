# Deck 7's three easels (the user's play-test, item 5, 2026-12-07)

The user: "the painting's easel is hanging in the air with its back leg. There are three such paintings on deck 7. Let's fix
and make three different versions." The sheet's easel (`src-64.png`, `easel-painting`) has its middle post 3 px short of the
floor; `fixed-64.png` is it run down to the floor, the source of every edit (`edit_image_pro_flash`, seed 7, 5 generations
each, 20 in all). `python fetch1.py <name> <job>` downloads one into `tries/`.

| Try | Job id | Used |
|---|---|---|
| `captain` | `4506039a-1706-4fab-99aa-09d317347ef3` | the Art Gallery's forward end, 132.4 m (`easel-captain`, washed 20%) |
| `whale` | `34df1203-82b7-4629-beda-e83e52df4c43` | by the auction's crates, 104.6 m (`easel-whale`, washed 12%) |
| `sunset` | `22061708-04de-4673-b513-ce8f8804764e` | the Art Gallery's aft end, 147.4 m (`easel-sunset`, washed 20%) |
| `fjord` | `c7ee8ccb-88b5-4931-8074-bd79cc429cdb` | no |

The captain and the whale stood the other way round in the first preview ("Swap these two"). Copied to
`assets/source/ship/easel-<name>/frame_0.png`, built by `tools/build_ship_art.py` in their own colours (`OWN`). The wash of the
auction's easel and crates: "Give these props a bit of a background wash" (GY, 12%, of 12 and 20).
