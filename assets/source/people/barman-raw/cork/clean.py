"""The barman's cork clips cleaned (row 88; the user, 2026-12-05: "There's no need for him to smile, his usual face is
fine"; "He has vitiligo on some frames"): in every frame whose head stands as in his idle (start.png, his own frame),
else as in his bottle pose (hold-a.png), found by the head's outline (shifted at most 2 px), the head's pixels above the
collar are that picture's own. Then the vitiligo: the generator's lightest skin (faba8d and the like) goes to the
palette's pale pink (fdcbb0), where his own lightest skin (f9b487) goes to fca790; every skin pixel outside a head put
back that the palette would make pale pink is set to his own f9b487. Last, every colour that is in neither of his two
pictures goes to the nearest one that is (the generator's shirt went whiter and greener in away-a 4 to 7, a flicker). raw/<clip>/NN.png into clean/<clip>/NN.png; what was replaced is printed.

    python assets/source/people/barman-raw/cork/clean.py
"""
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "tools"))
from palettize import palettize  # noqa: E402

HERE = Path(__file__).parent
CLIPS = ["fetch-a", "shake-a", "pop-b", "away-a"]
HEAD = (22, 2, 45, 21)          # x0 y0 x1 y1: his head down to the beard's foot, clear of the bottle's tip (x >= 46)
REFS = [Image.open(HERE / n).convert("RGBA") for n in ("start.png", "hold-a.png")]   # (his idle first; his bottle pose)
NAMES = ("start", "hold-a")
OWN = (0xf9, 0xb4, 0x87)


OWN_COLOURS = sorted({p[:3] for r in REFS for p in r.get_flattened_data() if p[3] > 128} - {(0xfa, 0xba, 0x8d)})


@lru_cache(maxsize=None)
def nearest(c):
    return min(OWN_COLOURS, key=lambda o: sum((o[i] - c[i]) ** 2 for i in range(3)))


@lru_cache(maxsize=None)
def pale(c):
    """A colour the palette makes its pale pink (fdcbb0)."""
    one = Image.new("RGBA", (1, 1), c[:3] + (255,))
    return palettize(one).getpixel((0, 0))[:3] == (0xfd, 0xcb, 0xb0)


def outline(ref, im, dx, dy):
    """How many px of the head's silhouette differ from the reference's at a shift (alpha only: the generator redraws
    the hair's greys when the face changes, so they are no test of where the head stands)."""
    a, b = ref.load(), im.load()
    return sum(1 for y in range(HEAD[1], HEAD[3]) for x in range(HEAD[0], HEAD[2])
               if (a[x, y][3] > 128) != ((b[x + dx, y + dy][3] if 0 <= x + dx < 64 and 0 <= y + dy < 64 else 0) > 128))


def face_diff(ref, im, dx, dy):
    a, b = ref.load(), im.load()
    return sum(1 for y in range(12, HEAD[3]) for x in range(HEAD[0], HEAD[2])
               if a[x, y][3] > 128 and sum(abs(a[x, y][i] - b[x + dx, y + dy][i]) for i in range(3)) > 60)


for clip in CLIPS:
    out = HERE / "clean" / clip
    out.mkdir(parents=True, exist_ok=True)
    for f in sorted((HERE / "raw" / clip).glob("*.png")):
        im = Image.open(f).convert("RGBA")
        for k, ref in enumerate(REFS):
            bad, dx, dy = min((outline(ref, im, dx, dy), dx, dy) for dx in range(-2, 3) for dy in range(-2, 3))
            if bad <= 8:
                break
        note = f"outline {bad} at {dx},{dy} against {NAMES[k]}"
        kept = set()
        if bad <= 8:
            fd = face_diff(ref, im, dx, dy)
            note += f", face {fd} px differ"
            if True:
                px, r = im.load(), ref.load()
                for y in range(HEAD[1], HEAD[3]):
                    for x in range(HEAD[0], HEAD[2]):
                        if r[x, y][3] > 128:
                            px[x + dx, y + dy] = r[x, y]
                            kept.add((x + dx, y + dy))
                note += ": replaced"
        else:
            note += ": turned, left"
        px = im.load()
        n = 0
        for y in range(64):
            for x in range(64):
                if (x, y) not in kept and px[x, y][3] > 128 and pale(tuple(px[x, y][:3])):
                    px[x, y] = OWN + (255,)
                    n += 1
        note += f"; {n} pale skin px to his own"
        m = 0
        for y in range(64):
            for x in range(64):
                c = px[x, y]
                if c[3] > 128 and c[:3] not in OWN_COLOURS:
                    px[x, y] = nearest(c[:3]) + (255,)
                    m += 1
        note += f"; {m} px to his own colours"
        im.save(out / f.name)
        print(clip, f.stem, note)

# The cork: the bottle's gold head in pop-b's frame 4, the last before the pop (frame 5 has the neck open), cut from the
# cleaned frame into the things' sources (`thing:champagne-cork`, tools/build_things.py puts it on the palette as the
# people's build puts the clip). The game flies it from the neck's mouth there (src/world/cork.js).
CORK_BOX = (47, 17, 53, 20)
cork = Image.open(HERE / "clean/pop-b/04.png").convert("RGBA").crop(CORK_BOX)
cork.save(HERE.parents[2] / "things/champagne-cork.png")
print("cork", cork.size, cork.getbbox())
