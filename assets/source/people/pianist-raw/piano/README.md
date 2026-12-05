# Magnum's pianist at his piano (deck 7, 2026-12-05)

The user: "generate a nice side looking piano player with their piano. Remove the piano prop", then, of the first tries
("Two pianos on three of the pictures. Some of the pianos are angled"): "Don't reuse anything. Generate a normally
looking pianist with the piano, from the side, playing". One picture of the man and his grand piano together, made at
the game's size (96 x 64), and one clip of his hands.

## The still: `create_image_pro_flash`, 96 x 64 (the user's choice: "E" = small-a)

| Try | Job | Seed |
|---|---|---|
| small-a (**chosen**, `still.png`) | cbd8ae3e-c259-4f08-9b04-da7692faa0f1 | 3 |
| small-b | b0bd7bdf-982a-477c-b2f3-a3cd08110a93 | |
| small-c | 67c95503-131f-4327-9b2d-3da3b1d87c16 | |
| small-d | 8cdf32e6-824b-4f46-8c27-effa9b438092 | |

Turned down before it: edits of the old pianist and the old piano (`edit-a/b`: e3904b27-c973-4bbb-a99e-0b91a64ee426,
917c76f2-6b36-4e2a-ab3a-7fbcbb7329b5), new ones over the place (`new-a/b`: 39d22b42-5afc-433b-a412-a3fabd3a9ecb,
77e22814-ea27-44b3-90e1-f48e123e826b), redraws of a flat rough (`rough.py`, `redraw-a/b`:
d682ca3d-83c1-48f0-995f-ed52c307ca10, 58307f45-9aef-49bc-91a1-e6a97393f417), and four from text at 140 x 84, a third too
big next to her (`text-a..d`: 951f6dac-119b-463f-b8b5-23419bdfae79, eae8d7e4-3ee3-4919-be60-e9c68b537e11,
7d7e6243-09c5-4237-b79f-5e75802b2363, 4299641b-cec1-4aab-b8dc-ccd3b656bfe9). `her-style.png` was the style upload.

## His playing: `animate_image_pixminimax` from `still.png` (`fetch.py` downloads into `raw/`)

| Try | Job | Seed |
|---|---|---|
| play-a | 4e5eba62-9db2-4230-99c2-3b9595c7b8da | 3 |
| play-b (**used**) | 21861a9e-a0d8-42e2-831d-02fe4a6282ce | 17 |

`clean.py`: the generator shifts colours over the whole picture, so each frame is the still everywhere plus play-b's
strong changes (summed RGB over 60) inside his arms' box `BOX`; into `clean/0..7.png`.

`tools/build_pianist.py` washes them 20% toward the wall (the user's "Y", then "L" with Magnum's props at 8%) into
`assets/ship/pianist.png` + `pianist.json`. About 82 generations in all.
