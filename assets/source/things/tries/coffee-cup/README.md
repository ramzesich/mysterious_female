# The coffee's cup on its saucer (the Great Outdoors' station; 2026-12-06)

The user: "Let's generate a proper coffee cup on a proper cup carrier, with the steam animation (can be added in code,
also)"; an open cup on a saucer (their b), its level not a meter. `create_image_pro_flash` at the cup's size, 5 generations
each; `in_hands.py` puts a try in her hands in the running game (`in-hands-*.png`).

| File | Canvas | Style | PixelLab job | |
|---|---|---|---|---|
| `t1-24-s1.png` | 24 x 16 | the tea's teapot (`style-teapot.png`) | `9f8147a9-e28f-4c4a-80da-b49c98b3578f` | |
| `t2-24-s2.png` | 24 x 16 | the teapot | `004405e3-5bda-4eaf-9c41-1ac979c377c1` | |
| `t3-32-s1.png` | 32 x 24 | the teapot | `a963629f-77c7-4f0b-90f7-88c10dcb2ace` | |
| `t4-32-s2.png` | 32 x 24 | the teapot | `0c91fe5c-c8b0-4884-968f-eb980da4df48` | |
| `t5-24-s3.png` | 24 x 16 | try 1 | `2ec2b376-9fbc-45ed-8f23-4575b4ff0f85` | |
| `t6-24-s4.png` | 24 x 16 | try 1 | `859f24ac-cabb-463c-b0d7-1e68c510b242` | **the user's choice** |
| `t7-32-s3.png` | 32 x 16 | try 3 (`style-t3.png`) | `aa5cb48f-a6e5-4223-aec2-e2025055aff4` | |
| `t8-32-s4.png` | 32 x 16 | try 3 | `993f9e19-1172-4195-95b4-23695c4b0339` | |

In all, 40 generations. The user: "Try 6, but why two trays? Let's remove the grey one": `no_tray.py` takes its grey
tray out pixel for pixel (`t6-saucer.png`, 15 x 9), approved. Then the user's own Paint edit, 4 px at the saucer's right
end: `assets/source/things/coffee-cup-by-hand.png` (magenta empty), **never written by a tool**, read by
`tools/build_things.py` as `coffee-saucer` (`BY_HAND`).
