# The honeymooners' picture (deck 9, the user's walk of 2026-12-13, finding 1)

"A proper photographing animation should be generated here. Bumbusik photographs them, they thank her, give her the book and
go inside the room. Everything has to look and work well and smooth." The choices and the beats: `docs/part-11-round-3-log.md`,
deck 9. All on the game's own frames (`base.py`, `stills.py`), 96 x 80 (one figure, its middle on column 48, feet on row 76) or
112 x 80 (the couple, column 0 at world x 6912). 80 generations.

| What | File | Job | Notes |
|---|---|---|---|
| The picture's pose | `pose-kiss` (UR), `pose-hug` (**US**), `pose-carry` (UT) | `20c77967-713f-45c3-a3ff-2e6e32941eb6`, `04e841e0-559d-4b20-85d6-1fb4fd8570ab`, `63727a98-03d1-4c39-80fe-a4f87cec5ccb` | edit_image_pro_flash, 5 each |
| Carried in | `carry-wrap` (**UU**), `carry-front` (UV), `carry-back` (UU from behind) | `9bc9a5ee-25b8-43d7-9301-b58cad884d2f`, `eb226630-ea20-4e07-9d8f-6c09f569754a`, `1a61acae-e807-48bf-9b97-109049bdba7e` | 5 each |
| The bride with their camera, holding it out | `bride-cam`, `bride-offer` (arm too high), `bride-offer-2` | `bf6125d0-eccf-4130-96a8-804adea4ee45`, `0b924ce6-0e99-4b9e-b11d-bc9e0aac4f92`, `1867d349-c925-475e-9435-87ae3d63759c` | 5 each |
| The groom's book | `groom-book` | `a41effff-758b-4ce7-8ce5-d2092526e112` | 5; the book the game's own |
| Bumbusik with the camera | `her-hold`, `her-eye` | `fbef3379-d9e4-42f5-bdf0-921dd7baaf01`, `09e42b25-f1b5-4f7b-922f-ff9614e2b452` | 5 each |
| Their door wide open | `door-wide` | `568d52ef-7578-46e6-b906-1e3ec5502c16` | 5; cleaned by `door.py` (`door-open`), its ajar twin `door-ajar` |
| One camera, the hands level, empty hands | `cam`, `*-empty`, `her-reach`, `her-hold-2`, `groom-reach`, `groom-cam`, `groom-panel` | | by rule, `stills2.py`, `ends.py` (the book a magenta panel) |
| The clips (PixMiniMax, pinned to those poses) | `clips/` p1 (to the hug), p2 (held), p3 (he steps up), p4 (camera away, the book; her thanks), p5 (she jumps up), p6 (to the door), p7 (in, she waves), b0 (the bride waits), g0 (the groom waits), b1 (offers), h1 (reach), h2 (to her eye), h3 (gives it back) | `ec09cd88-bc0d-4ef5-9880-15fd590f4e6f`, `98c5f44b-7b73-4310-a8a6-f6d95c38e98f`, `6c7b623d-4f67-4ba4-9807-b50ee85ea0d9`, `bda6ac2a-fddb-4a90-bcda-6e299edb8a46`, `fc64212f-782b-44ef-9c5e-a8e69423d4ba`, `a506d8fb-d331-4954-85d6-b46c941c2142`, `a2313911-9a20-48b2-9772-0a48ea245d0e`, `6884c0e9-aef1-4681-bf5a-2583db313798`, `d755a069-ff34-46e3-abbf-093381c268f9`, `0803bced-9e9f-4f9c-907c-afb305c6ac9e`, `c08d3b58-091f-48fc-8c66-62f673c617fd`, `b552971f-5413-4d4b-8258-4552b8dca2c5`, `11a876a2-157e-4c26-bf35-5c74f1bb29df` | 14 in all; h3's frames 5 to 8 (a stray hand) unused |
| The door's swing | `clips/door`, `door-swing-*` | `b8662a94-d0e6-441d-93eb-72811c096886` | 1; cleaned by `door_swing.py` |

Built into the game by `tools/build_honeymoon.py`.
