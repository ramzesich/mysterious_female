# Deck 7's casino made again (150 to 172 m; the user, 2026-12-19)

From the still people's roulette (plan 7n, place 5): "The tables and the chairs are implemented poorly. Let's do everything properly", then "Let's also remake the walls/background here". After the ship's own Sun Club
(a public gallery, cruisedeckplans.com, r=3746; the photos are in `reference/casino-7/`, not in the repository, and none was sent anywhere: the look is in the roughs and the words). **7T** of two looks of the
tables (7S, honey wood and burgundy leather), **7U** of two of the walls (7V, the casino as it is today, navy and blue glass), "Make it less loaded with detail in the background. Also, check carefully the tiling
and how the items are placed on the walls": **7W**, approved, in play "Approved". About 45 cents with the two people.

- `roughs.py`: the tables and their chairs flat, strict side view, at their real sizes (`send-roulette.png`, `send-blackjack.png`). `furniture.py` cuts the painted ones into `assets/source/ship/cs-<name>/`; the top of
  the roulette's wheel is left out: it turns, the people's picture has it (`assets/source/people/roulette-raw/`).
- `walls.py`: the walls' roughs, and **the layout** (`PIL`, `PANES`): each bay's middle is the middle of what stands in it (the machines 149, the roulette 395, the card table 595, the aft machines 806, the cash
  machine 990, px from 150 m), a whole number of panes of glass a bay. A piece moved in `tools/build_ship_map.py` is moved here. `send-wall.png` is the second bay as it was sent.
- `tools/build_casino.py` builds the whole wall from that one painted bay: one pillar six times, one pane, one frame a bay, one colour a row; the signs' words by rule. Washed 20%.
- `place.py`, `walls.py` run alone: the previews, over pictures of the casino from the game (in TEMP).

| File in `tries/` | Used | Job (`edit_image_pro_flash`, seed 3) |
|---|---|---|
| `roulette-ivory.png` | 7T | a2b6cb0a-16bc-4dcd-86fb-5b205c59d13a |
| `blackjack-ivory.png` | 7T | fbc66b18-3c1f-4ddb-a62b-4d7fc39ea039 |
| `roulette-wood.png`, `blackjack-wood.png` | no (7S) | 80a4d8ec-8104-45bf-a400-6483d1e39e0f, 649111db-97b0-4b76-86c0-8fe43d68ff9e |
| `wall-s3.png` | 7W | 02e1628a-581e-4d7c-a05e-7b635992c71a |
