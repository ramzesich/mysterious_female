# The two at deck 7's plaques walking and eating (row 89, 2026-12-05)

The plan's row 89: "The two who stand at the plaques (`amb_couple_7_her`, `amb_couple_7_him`) each walk a wall and stop
at a plaque with their back to us, out of her way; walking, they bounce her; each eats a tangerine." The woman's raw
files are here, the man's in `../plaqueman-raw/` (the same names); `fetch.py` downloads both, `build.py` builds both.

| Who | Clip | Tool | Job | Used |
|---|---|---|---|---|
| woman | walk | `animate_image_pixminimax` from `stand.png` | 7bf21f45-7a9a-420b-a2ac-a51649ebc599 | yes |
| woman | hold-1 | `edit_image_pro_flash` (a tangerine in her fist) | cb476683-4eb4-4e5f-8842-7f3e451cca0e | yes |
| woman | hold-2 | | 32bf3c21-e326-4215-92eb-6484bc39b03b | |
| woman | bite-a | `animate_image_pixminimax` hold to hold | 3eb50e2d-4cce-4f15-8c23-0f3c40ae0739 | yes |
| woman | bite-b | | 5cab63e3-ae52-4f74-81ed-8770f082626b | |
| man | walk | `animate_image_pixminimax` from `stand.png` | bb655d53-867e-40d0-b1a7-1d686af4a0d5 | yes |
| man | hold-1 | `edit_image_pro_flash` | f03290cc-1416-4eb5-ad32-bd1df40b267c | yes |
| man | hold-2 | | 2345cb80-0e50-4424-92ea-08befebf3ea8 | |
| man | bite-a | `animate_image_pixminimax` hold to hold | f8be9bb0-217b-4963-8290-f4736acefe45 | yes |
| man | bite-b | | f556633a-04d0-44f9-a143-89953de83e56 | |

`build.py`: each frame cleaned to `stand.png` where it differs by less than 60 summed RGB, into
`../plaquewoman/walk/`, `bite/` and `../plaqueman/walk/`, `bite/` (0..7); the fist traced in each bite frame into
`fists.json` (`FISTS` in `src/world/people.js`, the bite at frame 3, the hand down at 6: `BITE_AT`), `eat-check.png`
the tangerine laid at each. `tries.png`, `bites.png`: the tries side by side. 26 generations in all.
