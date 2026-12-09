"""Her conga step's second half (step-2), generated with the near leg kicking again: the legs' two skin tones swapped
below the skirt in its frames 1 to 7, so that the far leg kicks (the user, 2026-12-09: "She moves the same leg
forward"). Frames 0 and 8 are her lean, kept."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).parent
LIGHT, DARK = (250, 196, 166), (244, 129, 120)
SWAP = {LIGHT: DARK, DARK: LIGHT, (246, 182, 156): (244, 129, 120), (247, 159, 142): (247, 159, 142)}
for i in range(9):
    f = Image.open(HERE / "step-2" / f"{i:02d}.png").convert("RGBA")
    if 1 <= i <= 7:
        px = f.load()
        # below the skirt: the rows from the hem down (the skirt's navy ends there)
        for y in range(66, 84):
            for x in range(f.width):
                r, g, b, a = px[x, y]
                if a and (r, g, b) in SWAP:
                    px[x, y] = SWAP[(r, g, b)] + (a,)
    f.save(HERE / "step-2-swapped" / f"{i:02d}.png")
