"""His hand in the forearm's tone (row 83, the user, 2026-12-03: "his typing part of the hand has a different tone from
the rest of it"): in the rows of his hands (25 to 39, at the keys and on his knees), the generator's dusty mauve (#966c6c) becomes the forearm's skin
(#fca790) and its dark red (#6e2727) the forearm's shade (#9e4539), the swivel's oranges (#e6904e, #cd683d) the skin; only where his hands are (facing aft x 34 on,
facing forward x 18 and less: the face's shades above are kept).

    python hand_tone.py <png or clip folder> ...     (from this folder; in place)
"""
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
MAP = {(0x96, 0x6c, 0x6c): (0xfc, 0xa7, 0x90), (0x6e, 0x27, 0x27): (0x9e, 0x45, 0x39),
       # (the swivel's frames: its oranges on the hands too)
       (0xe6, 0x90, 0x4e): (0xfc, 0xa7, 0x90), (0xcd, 0x68, 0x3d): (0xfc, 0xa7, 0x90)}


def toned(im):
    im = im.convert("RGBA")
    px = im.load()
    for y in range(25, 40):
        for x in list(range(34, 64)) + list(range(0, 19)):
            c = px[x, y]
            if c[3] and c[:3] in MAP:
                px[x, y] = MAP[c[:3]] + (255,)
    return im


if __name__ == "__main__":
    for a in sys.argv[1:]:
        p = HERE / a
        for f in ([p] if p.is_file() else sorted(p.glob("*.png"))):
            toned(Image.open(f)).save(f)
            print(f.relative_to(HERE))
