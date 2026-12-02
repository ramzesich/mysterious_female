"""The reader's gust made again (2026-12-02, the user: "No, the newspaper animation doesn't work. It still gets cut, it
changes shapes, filling. Do this carefully, frame by frame"): the old clip turned his grey sheet, seen from behind, into a
white front page with headlines and back. Two new clips pinned to his still at both ends, "the top edge and the top corner
of the newspaper he holds flutter and bend back a little ...; it stays the same grey newspaper seen from the back" (PixMiniMax
8 frames, seed 3 `clips/reader-flutter-3/`, job 522443cd-c683-4841-9bc0-ad92f0279aa4, used; seed 41
`clips/reader-flutter-41/`, job 85740ef3-94f6-4169-9101-c376ca88573d). Each frame is his still (`reader-chair.png`) but the
newspaper's box, taken from the frame: his hands, face, body and the chair never move (the generator shimmered the chair's
stripes). Into clips-clean/reader-flutter/.    python flutter_fix.py"""
from pathlib import Path

import numpy as np
from PIL import Image

BOX = (34, 8, 68, 45)            # the newspaper in his 80 px canvas (x0, y0, x1, y1)
S = np.array(Image.open("reader-chair.png").convert("RGBA")).astype(int)
out = Path("clips-clean/reader-flutter")
out.mkdir(parents=True, exist_ok=True)
for i in range(9):
    F = np.array(Image.open(f"clips/reader-flutter-3/{i}.png").convert("RGBA")).astype(int)
    O = S.copy()
    x0, y0, x1, y1 = BOX
    O[y0:y1, x0:x1] = F[y0:y1, x0:x1]
    Image.fromarray(O.astype(np.uint8), "RGBA").save(out / f"{i}.png")
print("ok")
