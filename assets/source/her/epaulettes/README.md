# Her epaulettes and the stray pink pixels (the user, 2026-12-07)

Her uniform's epaulettes came out of the palette as pink and gold specks on her shoulders, different in every clip, with lone pink
pixels in her hair beside them. They are navy now (`484a77`) on every sheet of hers, and the specks are gone. From the front they
slope along her shoulders' lines, 2 px thick (the user's "6"); in profile, 3 px on the top of the near shoulder; none from behind,
lying down, or with an arm in the way.

These files are pixel edits on the BUILT sheets, by clip and frame: `[x, y, the colour it was, the colour it is]`, x and y in the
frame's own cell. `scenes.json` has the pictures of one scene each, by the picture's own pixels. `tools/epaulettes.py` applies them
(every builder of hers calls it as it saves; applied twice, they change nothing).

**A clip made again** is named by the build: "NOT FOUND, place again". Take its frames out of the file, look at the new ones enlarged,
and write its edits anew: where the old speck is on the shoulder, or 3 px flat on the shoulder's top between the frames that have one.
**A new clip of hers** needs its edits too. Afterwards run `tools/build_balconies.py` (her sheet in the grip socks).
