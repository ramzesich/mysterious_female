# Her listening at the choir door (deck 8 forward, 35.3 m; the user, 2026-12-09)

`her-listen` in her sheet (`tools/build_sprites.py`, `listen`): four frames, the last held while she listens
(`src/world/choir.js`). Made by `cut.py`: PixMiniMax try F's frames 5, 6, 7, then the user's own pose.

| What | Where | PixelLab |
|---|---|---|
| **The held pose, the user's** (pose 4 below with its glass taken out, then touched up by the user in Paint, 9 px round her hands; magenta empty): **never written by a tool** | `poses2/4-noglass-by-hand.png` | the edit taking the glass out: `f9f68fb2-92a4-47e6-9ad8-adea457f2147`, 5 |
| The way into it: from her stand (`stand-84.png`, her built stand) to the user's pose, pinned; frames 1 to 4 her stand (4 shuffles her feet), 5 to 7 used | `try-f/` | PixMiniMax `77eed72f-873e-49d6-98a4-ffda9cb192c7`, 1 |
| Unused: the same, other wording (a jump from frame 0 to 1, knees bent) | `try-e/` | PixMiniMax `c7a546ca-b1ce-4e40-9565-fa0a2d7f4acd`, 1 |
| Four end poses shown as stills (1 leaning in, peering; 2 on tiptoe, palm on the door; 3 head tilted, face turned to us; 4 leaning in, hands up at her face, **with a drinking glass the user had not asked for**: "What glass. I didn't ask for any glass. Remove the glass and keep the rest") | `poses2/1..4.png`, `4-pal.png` (4 on her colours) | edits `a01d8d15-…`, `0dcbc8f5-…`, `d4431d9b-…`, `ae3e6314-…`, 5 each |
| Unused, kept as the fallback ("she's just holding her neck. It could still work"): her character by poses, the hand at her ear | `../listen-ear-4/`, `poses.json` (the first try's poses) | skeleton-v3, group `d2384f09-ba1c-47b9-9c6c-ef133bd909d1`, 3 |
| Unused: her character by poses, three more (a hand behind her head and knees bent; at her jaw; hidden behind her hair) | `../listen-ear/`, `../listen-ear-2/`, `../listen-ear-3/` | groups `87f7b5f8-…`, `e7ebe756-…`, `6a631de0-…`, 3 each |
| Unused ("The clip is very bad"): PixMiniMax toward an edited end with her hand cupped behind her ear (its skirt and hair colours mended by `fix_end.py`, `cut.py` there) and two unpinned tries | `unused/` | edits `1641f7f2-…`, `0bcc3a55-…` (5 each); PixMiniMax `c4b88089-…`, `da750bd1-…`, `a78c966c-…`, `9b266ebf-…` (1 each) |

Checked frame by frame at the door in the game's own picture: her feet on her floor row, her height and face, no glass,
her sheet's colours (`palettize` with her remap, `blouse_grey`). Her head in it is found by rule (`tools/build_heads.py`).
