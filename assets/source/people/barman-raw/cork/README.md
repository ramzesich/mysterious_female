# Magnum's barman's champagne cork (row 88, 2026-12-05)

From his own idle frame (`start.png` = `barman/idle/0.png`), the bottle drawn in with him (a person with a thing is
generated together):

- `hold-a.png`, `edit_image_pro_flash` job `7641e7e7-ee26-4549-a625-5a1c9b48dd97`, seed 11 (chosen: the bottle up, his
  thumbs on the cork); `hold-b.png`, job `12fb0124-ae59-4ff6-8ad8-86ffe9b08ee2`, seed 29.
- `pop-a.png`, job `760c91e1-f19b-4c0d-bd43-97fafcccbf00`, seed 7; `pop-b.png`, job
  `3913e3b0-c00e-4e81-8bc8-ca2253eff1fa`, seed 41 (chosen: the pop clip's end).

The clips, `animate_image_pixminimax` (8 frames, 1 generation each), pinned first to last, seeds 3 and 17 (`fetch.py`
downloads them into `raw/<clip>/00..08.png`):

| clip | from, to | chosen | other |
|---|---|---|---|
| fetch | start, hold-a | `14496504-9912-4a2c-8ba5-3ff4f6f403ec` (a) | `f852ad97-ca13-4a39-81eb-57390e204243` (b) |
| shake | hold-a, hold-a | `e1d667d7-5256-49a8-9760-9bdb28aa337e` (a) | `2177c894-5188-4995-9f5d-b02b49f21d3f` (b) |
| pop | hold-a, pop-b | `77e67823-70bb-41dc-a335-b927dfc01cda` (b) | `f434544b-9279-4135-85d6-7f9545fcaec4` (a) |
| away | pop-b, start | `4dd81ebf-0047-4f12-a526-59d863d03b02` (a) | `b6feb758-57ef-4d22-bf51-ee6d1e81e1ad` (b) |

`clean.py` (the user, "no need for him to smile", "vitiligo on some frames"): each frame's head put back from
`start.png` (else `hold-a.png`) where its outline differs by 8 px or less, pale skin that the palette would turn pink
set to his own skin, every colour snapped to his own pictures' colours; into `clean/<clip>/`. Frames 01 to 08 of the
chosen four are `../../barman/cork-fetch|cork-shake|cork-pop|cork-away/0..7.png`. It also cuts the cork (the bottle's
gold head in `clean/pop-b/04.png`, box 47,17 to 53,20) into `assets/source/things/champagne-cork.png`, so the world's cork
and the clip's are one picture. About 30 generations in all.
