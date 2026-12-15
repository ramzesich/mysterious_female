# The Seven Seas redecorated (deck 5, 202 to 250.7 m; the user, 2026-12-15)

Taupe cloth walls in white mouldings, white columns on mahogany feet, honey travertine, a window under gold swags at every table and the lit glass
of the waves in the middle. From the user's photo of the stair hall at its door (`view_to_seven_seas_restaurant_from_an_inner_balcony`) and a
public gallery of the room itself (cruisedeckplans.com, r=3754: the gold swags, the navy carpet with cream waves, the lit case of menus); no
picture of either was sent anywhere: the look is in the roughs and the words. Built by `tools/build_sevenseas.py`, washed 12% toward (196, 178, 156).

`roughs.py`: the three flat roughs shown (5K, 5L, 5M; its inputs, the room as it was and its furniture lifted out of the game, are not kept).
`base.py`: the glass and the panel drawn by rule onto the generated bay's own wall, for the second round.

PixelLab, 45 generations, all `edit_image_pro_flash`, 9 each:

| File in `tries/` | What | Job |
|---|---|---|
| `bay-s3.png` (of `in_bay.png`) | The window, its swags, the column, the cloth, the stone, the ceiling (used) | a531b7db-fc84-4cf6-a2b9-ea68f8158b43 |
| `bay-s11.png` | The other try | 442ef682-835c-43d7-93db-9bebce433641 |
| `glass-s11.png` (of `in_glass.png`) | The lit glass of the waves in its frame (used) | acc1046c-00c0-4466-9a77-13004d6e53c1 |
| `glass-s3.png` | The other try: its lead lines broke into dots | 9d8386ea-57f5-41fd-9380-740893011019 |
| `panel-s3.png` (of `in_panel.png`) | The case of menus (used); its panel's mouldings are drawn by rule in the build | ae60903e-c26c-4b3b-9172-28178ca044d9 |
