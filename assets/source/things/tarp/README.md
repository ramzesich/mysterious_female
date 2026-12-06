# The boat walkway's tarp (row 78 made over: BW, the user, 2026-12-06)

Deck chairs stacked under an olive-khaki canvas tarp (the user's CE) lashed with rope, in the walkway's empty bay
(its forward end at 138.6 m), one corner loose: at rest it lies crumpled on the deck; a gust lifts it, it flaps out
forward at her head's height, and settles again (the user: "make the loose end lay on the ground. Now it looks like a
snake going out and back in. The flap animation itself is fine"). Canvas 256 x 80, the floor its bottom row, the stack
from x 100 on; every frame is CJ's own stack (`try2.png`) with the corner forward of x 103 from its clip (`frames.py`),
mended by rule (`mend.py`). Approved 2026-12-06.

| File | What | Job id | Generations |
|---|---|---|---|
| `rough.py`, `rough.png` | the flat rough | | |
| `try1.png` | CI, redrawn (`edit_image_pro_flash`, seed 7) | 6f81305d-7cd5-4e1d-a273-242c7d27d006 | 9 |
| `try2.png` | **CJ, used** (seed 21) | 910f97eb-00f0-401b-a64c-2bff167f8661 | 9 |
| `rough_states.py` | the corner lifting and out, roughed on CJ | | |
| `tell1.png` | the corner lifting (not used) | 42c556aa-46fe-4b98-b3cd-eba2db827546 | 9 |
| `gust1.png` | **the corner out, used** (the flutter's pinned frame) | e8d66e12-8887-463f-b20b-bf3e4944ed7f | 9 |
| `gust2.png` | the corner out (not used) | b5fbc20c-7250-4479-99d5-9c1b138150c7 | 9 |
| `clips/rise` | hanging to out (the first round, not used) | c7b021d8-e527-4a5e-9a9c-894fb5161795 | 1 |
| `clips/flutter` | **out, flapping, a loop, used** | a44d2a19-221c-42d2-a284-56b13af7573d | 1 |
| `clips/fall` | out to hanging (not used) | 610e3223-4e76-45d8-9fa8-5eacd4646990 | 1 |
| `rough_lying.py` | the corner lying on the deck, roughed on CJ | | |
| `lying1.png` | lying (not used) | 9793ad2f-f45c-4d52-ac95-9b97c077ed5e | 9 |
| `lying2.png` | **lying, used** (as long as the flap out) | d9ff020f-cf60-4f26-96a3-503f08347b59 | 9 |
| `clips/lift-a` | lying to out (not used) | b2f0c144-430b-45db-934d-668ad558375e | 1 |
| `clips/lift-b` | **lying to out, used** | 1801fbeb-bff9-4130-b1bd-5b3355a9f4a3 | 1 |
| `clips/settle-a` | out to lying (not used) | 5b90764b-3eb1-410a-b6e1-fbd0ea4f5563 | 1 |
| `clips/settle-b` | **out to lying, used** | bf9c8b8a-f9aa-4188-ac76-647cc8ca191d | 1 |

The round (`docs/part-11-round-3/deck7/r78_tarp_loop.py`, 10 frames a second): lying 2 s (`lift-b-0`), lift-b 2-8,
flutter 1-8 twice, settle-b 1-5. 70 generations.

## The wrap (CB, the user's, 2026-12-06), `gag/`

On a green copy of the bay (`gag/start.py`: the stack with no corner, `set.png`; her own run frame from her built sheet,
her front at the flap's reach, the world's flutter-1 at her face; canvas 256 x 96, the tarp's canvas at (64, 16)). Cut
by `gag/cut.py`, the frayed rope rejoined by `gag/mend.py`; built by `tools/build_tarp.py`. 10 generations.

| Clip | What | Job id | |
|---|---|---|---|
| `wrap-a` | run phase 4: the wrap and her blind stagger, unpinned | 0cf5689d-97ea-4e89-84fb-6d60a9ed1026 | **used**; its last frame ends the other three |
| `wrap-b` | the same | cea5e17b-2616-482e-bb55-5bd518c6a39a | its green drifted to brown |
| `off-a` | the pull-off to her stand and the lying corner (`end-stand.png`) | 61a640e9-a359-4e86-be25-469650972dbb | the canvas ballooned |
| `off-b` | the same | ab6bb06e-3708-48de-b23b-8f83429b8ef5 | **used** for all four |
| `wrap0-a`, `wrap0-b` | run phase 0, pinned to wrap-a's last | 00960b09-bff2-4785-a9ed-2803168f9b01, c85cf1f5-7084-4c26-8063-c3f3306c155f | **b used** |
| `wrap2-a`, `wrap2-b` | run phase 2 | 5404a785-47af-4373-8a19-ba3089aae547, 84347f89-abc3-4bba-8df3-fffa582d0922 | **b used** |
| `wrap6-a`, `wrap6-b` | run phase 6 | 2fb13c90-1251-4d18-83b3-03463b24d225, e57f6270-f362-4a8f-b93d-50dde16a6177 | **a used** |

`board-bare.png`: the stack with no corner (flutter-1 forward of x 100 cleared), shown while the corner is on her.
