# The kid at the kids' pool (deck 12, 58.5 m; the user, 2026-12-19: "Give this kid a proper animation. He's just jumping there endlessly, without a break"; approved)

The same boy made again at his size in the game (37 px; his old 64 px character 7638cecb was shrunk to it and blurred), in the house style. `rough.py` (`rough.png`, `ref.png`), `still.py` (`set.png`), `clips.py` into `../poolkid_a/`: `rest`, `wait`, `dip`, `joy`, in his own colours; in turn with rests between (`cycle` in
`tools/population.py`); a plop as his toes go in (`CLIP_SOUNDS`). 25 cents.

| `tries/` | Used | Job |
|---|---|---|
| `still-s11.png` (of `rough.png`; `method="reference"`, `ref.png`, the girl at Teppanyaki) | yes | d4085e61-b285-49d4-a64d-82cca07b3f41 |
| `still-s3.png` | no | 1f6c4211-188d-4918-bb9b-76c43803bcc1 |
| `dip/` (24 frames, PixMiniMax, pinned to `set.png`, seed 21) | yes | 02f94e68-20c2-4edf-a3e3-38604aa23da0 |
| `joy/` (16) | yes | 980a7b25-aca6-4700-bf99-8ba099c6bde3 |
| `wait/` (12) | yes | 9c4091c3-2ebb-4a3a-8030-68b1c0237ae9 |

After a change: `clips.py`, `tools/build_people.py`, `tools/build_ship_map.py`, `tools/build_heads.py`.
