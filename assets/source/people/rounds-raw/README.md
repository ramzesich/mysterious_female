# The steward on his rounds, made again (deck 8 midships, `haz_steward_rounds`; the user, 2026-12-11)

The user's design, one question at a time: a housekeeping cabin steward on the breakfast round's pattern
(`Breakfast` in `src/world/movers.js`): he wheels his cart door to door (167.6, 171.6, 175.6 m), takes the towel stack
off its top and carries it to the door, where the hand pulls it in (`world.handPulls`). The cart is low and hopped;
run into, the towels drop softly and she bounces (10f), he goes back for fresh ones; a tangerine onto the next stack
(spent); the cry stops him a while, the dash spins him round.

## Approved

- **The steward, NM**: pro character `4d7b9542-ec1f-41ba-8bb5-445bb71f885e` ("Rounds steward (burgundy) A", the drill
  officer's style `3ed991ae-...`, 64 px, side): white shirt, sleeves rolled, burgundy waistcoat, gold badge, black
  trousers. (NN, `d7969b62-eead-432d-bb9b-377e9b69472f`, the other try.) `tries/steward-a/`, `tries/steward-b/`.
- **The cart, NZ** (`cart.png`, 33 x 33): the user chose NQ (`tries/cart-3.png`, map object
  `371aa148-9749-4943-b0a4-37673c2ee72a`) "but the top shelf should be empty", then "bigger": NQ with its top shelf
  cleared (`cart-empty.png`) as the style of `create_image_pro_flash` 36 x 36, seed 2 (job
  `1271b3c4-c4f1-4ca8-b664-45cbb760fb98`; seed 1 `151c57ad-...` the other, `tries/cart3/`).
- **The towel stack, NZ + OG** (`stack.png`, 23 x 23): the towels inpainted onto the cart's empty top shelf
  (`inpaint_image_pro_flash` of `inpaint2-src-4.png`, seed 1, job `00185018-82fc-4dbb-b7a7-259a7624768e`); its own swan
  replaced (the user: an orange beak and black eyes "make no sense"; "Take the approved swan and shrink it") by the
  game's approved `towel-swan` shrunk to 15 x 14 (its body by its colours, its 1 px outline drawn again round the new
  shape: OD), the outline lightened to the towels' blue-grey `9babb2` (OG). On the cart its bottom row is on the top
  shelf, 9 px in from the cart's left edge (the cart's row 5).

Tries: `tries/` (carts 1-4 map objects `fbeb9d84-...`, `39fbe92c-...`, `371aa148-...`, `12d5404b-...`; `cart2/` three
more, `d9679f03-...`, `680779cb-...`, `0342cae6-...`; the towels `dd8b7be7-...`, `959447a1-...`; `stack/` the stacks
inpainted on NQ, `e3ff7e19-...`, `a2ebd075-...`, `acbdacfd-...`; `cart3/` 1-2 `image_to_pixelart` of NQ enlarged,
`9381ff4a-...`, `b420d999-...`).

## His clips (approved 2026-12-11)

- `walk`: his character's skeleton-v3 `walking-8-frames`, east (`char/walk/`, 3 generations).
- `push`: `push-start/start-raw.png` (his stand beside the game's cart, his middle at 36 of 96, the cart's left edge at 49),
  `edit_image_pro_flash` into the grip (seed 1, job `26767254-b1bd-46be-aba4-9a7b3c2b0c75`: `edit-1.png`; seed 2 `b44c97cf-...`
  the other), then PixMiniMax pinned from it back to it, 8 frames (seed 1, `a7d87384-974e-4c4a-ba3a-146a35514995`: `pmm-1/`; seed
  2 `e7877155-...`). His hands on the same px in all 8 frames; the planted foot 4.4 px a frame.
- `carry`: `carry-start/start-raw.png` (the stack at his waist), edited (seed 2, `e64f344d-94d1-4c70-9616-388376353aac`:
  `edit-2.png`; seed 1 `e6016e17-...`), PixMiniMax pinned (seed 1, `cc35b539-d66f-4731-8e50-abc54e3b67b7`: `pmm-1/`; seed 2
  `2b5e0f50-...`, its steps uneven). The stack bobs a px with his step (`STACK_HANDS` in src/world/movers.js). A first try, v3 text
  `17f0419a-...` (`char/carry/`), swung its arms.
- `cut.py` cuts both into `built/`, copied to `../steward_rounds/`; `preview.py` composed them over the game's hallway, `record.py`
  records his round from the running game.
