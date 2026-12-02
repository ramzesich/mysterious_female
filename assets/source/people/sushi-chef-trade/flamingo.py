"""Run from the repo: python assets/source/people/sushi-chef-trade/flamingo.py

The sushi chef's `give` with Bumbot's flamingo on his hand (7, in the tin of sardines' place since 2026-12-02): from the
frames as they were with the tin (`give-tin/4..7.png`), the tin taken out (its own colours, as one piece) and the world's
flamingo (`sardine-tin`: the user's edit of its close-up shrunk by majority to 16 px) set where the tin sat, its bottom
on the tin's bottom row and its middle on the tin's. Mirrored in these east-facing frames: he gives facing west, so the
game shows it the way the world's picture faces. Writes `../sushi_chef/give/4..7.png`; prints the tin's measures for
`SUSHI.tin` in src/world/topdeck.js and the colours to keep off the palette (`own` in tools/cast.py)."""
import sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageOps
sys.path.insert(0, "tools")
from build_things import majority_shrink
HERE = Path(__file__).parent
TIN = {"131d2f", "cbd6e6", "879bb1", "6f869a", "4a6079", "273649", "f1f6fb", "b5cce8"}
u = Image.open("assets/source/closeups/sardines-by-hand.png").convert("RGBA")
u.putdata([(0, 0, 0, 0) if p[:3] == (255, 0, 255) else p for p in u.get_flattened_data()]); u = u.crop(u.getbbox())
H = 16
bird = ImageOps.mirror(majority_shrink(u, round(u.width * H / u.height), H))
# (Since the user's word, 2026-12-02, he holds it as it sits on his case, its legs hanging down (`sardine-case`, built by
# `assets/source/closeups/tries/flamingo/case.py`): laid where the standing one was, whose body has the same columns and
# the same lowest row, so the body stays where the user placed it and only the legs differ.)
held = ImageOps.mirror(Image.open("assets/source/things/sardine-case.png").convert("RGBA"))
colours = sorted({"%02x%02x%02x" % p[:3] for p in held.get_flattened_data() if p[3]})
# (Frame 4's a px lower on his rising hand; in 5 to 7, on his outstretched hand, his hand redrawn with fingers (the tin had
# hidden its flat end: `hand-try-1.png`, edit_image_pro_flash of frame 7, the user's choice of two, its 22 x 12 px box at
# HAND laid in, shifted with the tin) and the flamingo 5 px further out on it and a px lower: the user, 2026-12-02.)
LOWER = {4: 1}
OUT_ON_HAND = (5, 1)
HAND = (54, 30, 76, 42)
TRY = Image.open(HERE / "hand-try-1.png").convert("RGBA")
for i in range(4, 8):
    im = Image.open(HERE / "give-tin" / f"{i}.png").convert("RGBA"); a = np.array(im)
    m = np.array([[a[y, x, 3] > 0 and "%02x%02x%02x" % tuple(a[y, x, :3]) in TIN for x in range(a.shape[1])]
                  for y in range(a.shape[0])]).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    k = 1 + int(np.argmax(st[1:, 4])); x, y, w, h = st[k][:4]
    a[lab == k] = 0
    out = Image.fromarray(a)
    left, bottom = x + w // 2 - bird.width // 2, y + h - 1
    if i >= 5:
        dx = x - 59             # (frame 7's tin stood at 59; frame 5's arm is the same a px over)
        for yy in range(HAND[1], HAND[3]):
            for xx in range(HAND[0], HAND[2]):
                out.putpixel((xx + dx, yy), TRY.getpixel((xx, yy)))
        left, bottom = left + OUT_ON_HAND[0], bottom + OUT_ON_HAND[1]
    out.alpha_composite(held, (left, bottom + 1 - H + LOWER.get(i, 0)))
    out.save(HERE.parent / "sushi_chef" / "give" / f"{i}.png")
    print(i, "tin", (x, y, w, h), "flamingo left", left, "bottom row", bottom)
print("left (from his middle, col 44):", left - 44, "w:", held.width, "top row (frame 7):", bottom + 1 - H)
print("own:", colours)
