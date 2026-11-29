# La Cucina's waiter at his cheese trolley (part 11's third round, 21; 2026-11-29)

One picture of the two (the user's standing rule: a person with a thing is generated together): `create_image_pro_flash`,
64 x 64, job `76b1c7fe-08ad-43b6-9d03-0f632da3f491`, the Seven Seas' waiter's stand as its style
(`assets/source/things/tries/deck5/cucina-waiter-a.png`). He faces right (aft, toward the lady's table); the pan is
12 px right of the picture's middle and 40 px up.

**His flourish:** `animate_image_pixminimax`, 8 frames, from that picture back to it, job
`9308f8f0-6dcc-4902-9915-89ab9dc397af` (1 generation): "He lifts the pan a little, tilts it forward and gives it two
quick shakes with his wrist, then lowers it back to where it was. His feet do not move and the trolley stays perfectly
still." `flourish/0.png` is the input, 1 to 8 the generated frames.

**Checked frame by frame:** the generated frames are redrawn a shade off the input (about 40 px of the trolley by up to
14 levels), and agree among themselves (the trolley within 5 px, his feet within 2). So **the game uses the generated
frames only**: `../cucina_waiter/flourish/` is frames 1 to 8, and his standing picture `../cucina_waiter/stand.png` is
frame 8, the clip's own last, so that the still and the clip are one picture.
