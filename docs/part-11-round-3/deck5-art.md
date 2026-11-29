# Deck 5's art: the jobs (part 11's third round, step 2)

PixelLab, 2026-11-29. Balance before: 7,861.6 (`get_balance`). The men's style character is
`3ed991ae-cf74-4ce1-a636-8549344290a6` (the drill's officer; my first call mistyped it as `ce74` and was refused, at no cost), the women's
`4677d8f1-5586-41e1-b13e-53d9bdd49ffc` (the cabin maid), the kids' `59b5cce6-5f2e-45c3-8334-7b2f1eec96c4` (the pool's kid).

## People (pro characters, 64 px, side view, 10 generations each)

| For | Character id | Asked for |
|---|---|---|
| 19, the line, A | `b2f13022-7815-472f-8c52-4a9bcc1a38bc` | a slim woman in her forties, straw sun hat with a blue ribbon, pale yellow sundress, a tote bag, a folded brochure in her hand (women's style) |
| 19, the line, B | `49dc1a1c-ca8f-4fb2-9644-088eca645cb9` | a stout man in his fifties, grey moustache, white bucket hat, orange polo shirt, beige shorts, binoculars round his neck (men's style) |
| 19, the line, C | `7bb38918-97be-42d1-b0a6-8e22c2e7003f` | a young woman, dark ponytail, navy and white striped top, white capri trousers, a small camera on a strap (women's style) |
| 20, the boy | `28472c07-7e5f-45f6-aa1e-e77a258dfe88` | a boy of ten, blue cap worn backwards, green hooded sweatshirt, grey shorts, a small black remote control in both hands (kids' style; to be scaled 0.72 as the kids are) |

## Things and the waiter (`create_image_pro_flash`, 5 generations each; style pictures cut from the game's own atlas)

| For | Job id | Canvas | Asked for | Style picture |
|---|---|---|---|---|
| 26, the bag, look A | `3e4555a9-ffeb-4977-bbc7-2dabba5914cb` | 32 x 32 | a navy soft carry-on lying flat, tan handle, a luggage tag | the service cart |
| 26, the bag, look B | `735053af-8467-417a-a555-d5f4e1b84b4b` | 32 x 32 | a tan leather weekend holdall, two handles, brass buckles | the service cart |
| 27, the wine, look A | `843a3361-4eec-4510-9fb1-dae24e2ca992` | 32 x 32 | two closed pine wine crates on a low dolly, a grape stamp, flat top | the wine barrel |
| 27, the wine, look B | `2811a2e8-3687-47ea-b93e-8394e296dfdf` | 32 x 48 | a red hand truck upright with two wine crates, its handle rising behind | the wine barrel |
| 20, the car | `a433bc1c-3405-4129-90d9-85b2749921b1` | 20 x 16 | a tiny red remote-control buggy, side view, an antenna | none |
| 21, La Cucina's waiter at his trolley | `76b1c7fe-08ad-43b6-9d03-0f632da3f491` | 64 x 64 | a waiter (slicked hair, thin moustache, waistcoat, red bow tie, long apron) at a serving trolley with a hollowed half wheel of parmesan, a copper pan in his hand, facing right | the Seven Seas' waiter's stand |

Raw results are saved to `assets/source/` once chosen; the tries in `assets/source/things/tries/deck5/` and the people's
`-raw` folders.

## Clips (2026-11-29, after the user's "Approved"; 19 generations)

| For | Job or group | How | Asked for |
|---|---|---|---|
| 21, the waiter's flourish | job `9308f8f0-6dcc-4902-9915-89ab9dc397af` | `animate_image_pixminimax`, 8 frames, from `cucina-waiter-a.png` back to it (1 generation) | "He lifts the pan a little, tilts it forward and gives it two quick shakes with his wrist, then lowers it back to where it was. His feet do not move and the trolley stays perfectly still." |
| 19, A's idle | group `9436ea35-14c6-4eb9-8e19-0eea8048ca85` | `animate_character`, `breathing-idle` in skeleton-v3, east (3) | |
| 19, B's idle | group `61428e77-9703-4ed3-a3a0-af82c0a8bf75` | the same (3) | |
| 19, C's idle | group `48d73aeb-af11-4686-8878-c088a7ad8ef0` | the same (3) | |
| 20, the boy's idle | group `ad4d80cb-545a-4916-8a08-36c37ddf9d0d` | the same (3) | |
| N1, her walk (`atriumwoman`, `7a2ebdab-d174-463f-8636-6f915cfe60e8`) | group `adb259dd-5c0b-4c76-9257-bb50849ecca6` | `walking` in skeleton-v3, east (3) | |
| N1, his walk (`railman`, `0c8faf8c-a4f6-4920-8785-658c177af315`) | group `bcf9e36b-bcdf-4ab7-a51a-207d84f7c377` | the same (3) | |

