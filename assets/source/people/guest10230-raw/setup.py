"""The guest of 10230's approved pictures into his people folder `../guest10230/` (deck 10, row 65; the user, 2026-12-12,
every picture and clip approved one by one: README.md), laid out as tools/build_people.py reads them. Stills: his stand
(east), his back (north: turned from a load), his front (south); one-frame clip: `stand-l` (west). Clips: a PixMiniMax
job's frame 0 is its input and its last frame the pinned end: a loop takes 0 to 7, a clip from and back to a still 1 to
the end. His walks are skeleton-v3's on a 96 px canvas, cut to 64 round its middle as his stand is.

    python guest10230-raw/setup.py      (from assets/source/people)
"""
import shutil
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
T = HERE / "tries"
DST = HERE.parent / "guest10230"
# clip: (raw clip folder, file name pattern, frames)
CLIPS = {"walk": ("walk-r", "frame_{:03d}.png", range(0, 8)), "walk-l": ("walk-l", "frame_{:03d}.png", range(0, 8)),
         # (At each end of his stretch his watch: the second try facing right, the first mended facing left, tries/mend_tap.py.)
         "watch": ("watch-r2", "frame_{:03d}.png", range(1, 17)), "watch-l": ("watch-l-fix", "frame_{:03d}.png", range(1, 17)),
         # (Her dash past behind him: his look back after her; facing left mended, tries/mend_back.py.)
         "glance": ("back-r", "frame_{:03d}.png", range(1, 13)), "glance-l": ("back-l-fix", "frame_{:03d}.png", range(1, 13)),
         # (A tangerine: the eaters' way, docs/people-rules.md B, 0 the pose to 7.)
         "bite": ("hold/clip-1", "{}.png", range(0, 8)),
         # (The tea at his door: from where her hands hold it to his chest, the game's own tray and pot laid in,
         # tries/take/lay_load.py; its last frame his hold.)
         "take": ("take/clip-1-load", "{}.png", range(0, 9)),
         # (Facing left, she on his forward side: the user, 2026-12-12, "make her pass the tea from the right" or the left;
         # tries/take/lay_load_l.py.)
         "take-l": ("take/clip-l-1-load", "{}.png", range(0, 9))}


def pic(path):
    im = Image.open(path).convert("RGBA")
    if im.size == (96, 96):
        im = im.crop((16, 16, 80, 80))
    return im


def main():
    if DST.exists():
        shutil.rmtree(DST)
    DST.mkdir()
    pic(T / "a-east.png").save(DST / "stand.png")
    pic(T / "a-north.png").save(DST / "back.png")
    pic(T / "a-south.png").save(DST / "front.png")
    (DST / "stand-l").mkdir()
    pic(T / "a-west.png").save(DST / "stand-l" / "0.png")
    for clip, (src, name, picks) in CLIPS.items():
        (DST / clip).mkdir()
        for i, k in enumerate(picks):
            pic(T / src / name.format(k)).save(DST / clip / f"{i}.png")
    print("wrote", DST)


if __name__ == "__main__":
    main()
