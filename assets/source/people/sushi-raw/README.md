# The Sushi Bar's three (deck 12; the user, 2026-12-18)

"The sushi chef and the two eaters have to be redone. They have to get proper animation loops. Also, don't break the chef's tangerine and handout sequences." **Three new people**, by the user's answers: an old master; a beginner (a big
tourist whose sushi slips from his chopsticks) and an expert (a slim woman in black beside a tower of plates). Her dash: nothing. A tangerine rolls by the two diners; the chef's trade as it was. About 60 cents.
In the game `../sushi_master/` (10 px up behind the case, facing east in the sheet, what the counter hides a plain block), `../sushi_tourist/`, `../sushi_expert/`, each with their own stool and plates; in their own colours, washed 12% by the game, the master too (`wash_by`, 12BL).

| File in `tries/` | Used | Job |
|---|---|---|
| `three-s3.png` (of `rough.png`; `edit_image_pro_flash`) | the figures, a tenth too big: shrunk into `rough2.png` | 9cac0c5f-1267-4ee0-adb9-b1c293de97ad |
| `three-s11.png`, `three-s27.png` | no | 7b6c4e7e-d9c0-498e-8814-07953d60aa0a, 81269296-cbb7-447f-967e-9da5174abb7a |
| `crisp-s3.png` (of `rough2.png`) | the master, the expert | 1112a99b-6a37-4077-b229-94b0cca9f861 |
| `crisp-s11.png` | the tourist | 678c1b4f-b3e4-4fc7-93aa-8d56535aa909 |
| `end-palm.png`, `end-catch.png` (edits of `set-chef.png`) | the trade's two end poses (`ends.py`) | 0a2cde49-2c34-4b44-b596-a16a35afcaf8, 202a672c-b41b-4631-82d9-e2ece941b9b4 |
| `press/` (PixMiniMax, pinned to its start) | his `press` | 7d5e923f-42c3-4606-bb4e-6dc1ae701561 |
| `palm/`, `catch/` (to the end poses) | his `set`, `take`, `give`; `catch` | db05bbaa-36b5-4177-872a-ebc9ed0462bd, 0317c77e-e8f8-406e-b058-6c220676c991 |
| `man/`, `lady/` (pinned) | `slip`, `eat`; her `eat` | 6958e198-55d2-4340-85b1-6a2cc2876145, 4eb04bb0-93ff-4a8a-bcce-b0100a21130d |

`still.py`: the still, by hand where the generator failed (his burger a piece of sushi, both pairs of chopsticks: she seemed to play a flute). `clips.py`: the clips, the piece that slips laid by rule, the flamingo on his palm; it prints the trade's
measures for `SUSHI` in `src/world/topdeck.js`. After a change: `still.py`, `ends.py`, `clips.py`, then `tools/build_people.py`, `tools/build_ship_map.py`, `tools/build_heads.py`. The old chef's trade: `../sushi-chef-trade/`.

**Their style** (2026-12-18, one style for the ship's people): every frame goes through `tools/house_style.py` in `clips.py` (`styled`): the game's palette, plum outlines for the black ones; the flamingo keeps its colours.
