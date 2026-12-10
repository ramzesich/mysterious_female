# Deck 8's steward polishing the handrail (`polisher`)

The user, 2026-12-10: KL (a steward polishing the corridor's handrail), KP (he works his way along it), KR (a tangerine:
he eats it), KU (her dash: a start), KX (the cabin stewards' uniform, a new face), LL (face B, young, brown hair), LM (only
the rail between two doors: crossing a doorway his raised cloth read as cleaning the door). 29 generations.

| Picture | Job | How | Used |
|---|---|---|---|
| `face-a.png` | `8f1a9cdd-a3e8-41f7-8479-de18f2d6d966` | `edit_image_pro_flash` of `../steward/stand.png`, seed 11, grey hair and moustache | no |
| `face-b.png` = `stand.png` | `f913d158-9ff0-4b91-b28e-d7252512b1b9` | the same, seed 12, young, brown hair | yes (LL) |
| `kneel-a.png` = `kneel.png` | `afa254d8-e87b-4670-99b4-f3e9cd88475b` | edit of `stand.png`: kneeling, cloth forward at chest height, seed 21 | yes: his hand at the rail's 31 to 33 px |
| `kneel-b.png` | `09d841c8-3244-4099-a836-f4588c008b20` | the same, seed 22 | no: his hand 3 to 9 px under the rail |
| `hold.png` | `274121c5-d3b3-40c5-abf9-62f2948886ae` | edit of `kneel.png`: the holding pose (people rules 5), seed 44 | his `bite`'s first frame |
| `clips/polish` | `1dc71389-0a1b-4541-9e76-ba872771f87c` | PixMiniMax, `kneel` to `kneel`, 8 frames, seed 41 | frames 0 to 7 |
| `clips/shuffle` | `9bebfbf6-5078-46e2-8f13-a042206bfbdd` | `kneel` to `kneel-fwd10` (10 px on), seed 42 | frames 1 to 8 |
| `clips/start` | `1020c04a-39ad-46ce-a7d8-17757674f907` | `kneel` to `kneel`, a flinch, seed 43 | frames 1 to 8 |
| `clips/bite` | `b04b5c95-6006-4a83-bfa8-4bbc8adde97f` | `hold` to `hold` (people rules 6), seed 45 | frames 0 to 7 |

`setup.py` lays them into `../polisher/` and traces his eating hand (`FISTS`, frames 4 and 6 set on the skin map,
`fists-check.png`). In his own colours (`tools/cast.py`). His mover: `src/world/polisher.js`.
