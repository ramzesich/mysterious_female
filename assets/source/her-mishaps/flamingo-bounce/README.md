# Her bounce off the flamingo dad's ring (row 62, LW: about 1 m back)

PixMiniMax, 128 x 140, 12 frames, from `starts/start.png` (8d's `cart-bounce/0.png`: her walking into someone) to
`starts/end-50.png` (its last frame, sat, set 50 px further back), 1 generation each:

| Clip | Job | Used |
|---|---|---|
| `raw-103` | `575cd38f-a15b-49fb-bd98-9eeb740dfa0f` | **walking or running into him**: from her step that meets the ring |
| `raw-104` | `65da4249-7f9d-4d76-b97c-372d569f5da8` | **jumping into him**: from frame 3, she meets the ring in the air (the user, 2026-12-10: "104: when bounce is in the jumping-in state. 103: when running into") |
| `raw-101`, `raw-102` | `9c6ed93e-…`, `5676c2a1-…` | not used: "something soft and springy" in the description drew a cushion in frames 2 to 5 |

Her standing feet on her own floor row, as her sprite stands (the user moved her 2 px lower than my first previews: "Move her
1px down", then "1 more px down"). His ring bobs as she is thrown
(`../../people/flamingo-raw/clips/ring-*-111`).

**In the game** (`cut.py` into `walk/`, `jump/`, the gags sheet's `flamingo-walk`, `flamingo-jump`; src/world/flamingo.js `ride`): walked
into, from 103's frame 5 (pressed into the ring, 60 ms) and thrown the next; jumped into, from 104's frame 4, at once from where she is in
the air, her height eased away frame by frame to the landing (the user: "when caught in mid-jump, she slides down, and then bounces back"); the
clip set on her own place, not snapped to the ring; the throw's first two frames 130 and 115 ms, the rest 91 ("slow down (a little bit) the
initial speed up"; an eased glide along the path "looks like she's hovering", taken back). Her epaulettes where she stands or sits, from her
own sprite's (3 px on her near shoulder: `assets/source/her/epaulettes/gags.json`); her heads estimated (`assets/source/popups/heads/`).
