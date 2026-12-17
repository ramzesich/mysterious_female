# The stair and lift halls redecorated (three on each of decks 4 to 12; the user, 2026-12-17)

Taupe cloth panels with strips of smoked mirror between them, a row of framed pictures, a wooden handrail and a light cove by the stairs; coral
veneer, steel doors in a champagne frame by the lift; open steps of dark navy carpet with a cream side. From the user's photos of the ship:
`stairs_aft (1)`, `(2)` (the aft stairs) and `deck_8_elevators` (the forward ones: its board says "FORWARD 8 LOBBY"). No photo was sent anywhere: the
look is in the roughs and the words. Built by `tools/build_halls.py`.

**The real stairs, as studied:** forward and aft are one design; only the pictures differ, another set on every landing (forward, under deck 8: teal and
orange brushwork on cream; aft: smoky grey squares, tall ones with rays of light, veined amber). The mahogany of `deck_6_elevators_on_the_left` is the
corridor outside the hall, the marble of the public gallery deck 5's "Panoramic Lobby". No photo is known to show the midship stairs: their pictures are
made up in the same spirit. On NCL's plan the forward stairs run decks 3 to 11, the midship ones 5 to 12, the aft ones 3 to 12 (the game's: 4 to 12 all).

`roughs/`: the flat roughs shown (`roughH1.py`: HA the photos, HB taupe all through, HC mahogany and marble; `roughH2.py`: HD to HG, their mixes;
`roughH3.py`: HA1 to HA4, the stairs set off from the wall, HA3 the user's) and the generator's inputs (`inputs.py`, `cars.py`). The shots of the game they are laid
over are not kept.

PixelLab, 60 generations, all `edit_image_pro_flash`, seed 3 but for the second cars, each `tries/<name>-s3.png` made of `tries/in_<name>.png`:

| File | What | Job |
|---|---|---|
| `wall` | The stairs' side, bare (its cloth came darker and greyer than the rough: brought back by rule) | 599ff8da-9167-4b98-9472-ef49360943bc |
| `lift` | The lift's side (its veneer came redder: brought back) | 3b50a19c-e9c8-4a88-a76e-878a59e21b92 |
| `flight` | A flight with its rail, on green (no longer used since 2026-12-17: its steps no two alike, "garbled"; the flight is by rule now, in this one's wood and brass) | 573607d1-6a09-449b-ac97-9c0dcffe44f6 |
| `art_forward` | 48 pictures: brushwork on cream, tall teal washes | 52b3f282-4936-46d5-96b8-68e6386f6403 |
| `art_midship` | 48: sea-glass green, tall fog, faded terracotta | 63c64b2f-1ab6-4872-8733-8484f295d11d |
| `art_aft` | 48: smoky grey, tall rays of light, veined amber | 01d3eea0-1c19-48a3-a5e1-de67ff0794db |
| `cars` | The lift's inside, three versions (LA coral and a mirror, LB brushed bronze, LC burl wood in cream): LB, its bronze halved in the builder (the user's LB3) | cccc8277-d2fb-416f-a9a3-e51ab58bc6a8 |
| `cars-s11` | The second try (not used) | c99d8386-1284-4c5a-befc-e51a9c5e99d4 |

The sheets' frames wander by a pixel and are nicked: only the paintings are used, each in a clean frame drawn by the builder.
