"""Deck 4's fill (part 11's third round, step 3b; the preview approved 2026-11-30): the approved tries put into the cast's
folders, `assets/source/people/<name>/` (`stand.png`, `back.png`, `front.png`, a folder a clip), for
`tools/build_people.py`. Each made by hand (`BY_HAND` in `tools/fetch_people.py`): their clips are PixMiniMax jobs or
mended frames, not the characters' own animations. Run from anywhere:
    python assets/source/people/tries-deck4/cast_deck4.py
The kids' throws are cut as Splash Academy's were (`splash_king-raw/throw2/cut.py`): before the hands take it the
pillow is the start picture's to the px; from the frame it leaves the hands every piece but the figure is taken out
(the game's pillow flies on from there); the last frame is their stand."""
import shutil
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
PEOPLE = HERE.parent


def put(name, stand, back=None, front=None, clips=None):
    out = PEOPLE / name
    out.mkdir(exist_ok=True)
    for src, dst in ((stand, "stand.png"), (back, "back.png"), (front, "front.png")):
        if src and Path(src).resolve() != (out / dst).resolve():
            shutil.copy(src, out / dst)
    for clip, frames in (clips or {}).items():
        d = out / clip
        if d.exists():
            shutil.rmtree(d)
        d.mkdir()
        for i, f in enumerate(frames):
            shutil.copy(f, d / f"{i}.png")
    print(name, sorted(p.name for p in out.iterdir()))


def seq(folder, idx):
    return [HERE / folder / f"{i}.png" for i in idx]


# 42: the tourist is the cast's own (`amb_lost`'s figure): two clips added, his walk with the map and his map held out.
put("tourist", PEOPLE / "tourist/stand.png", PEOPLE / "tourist/back.png", PEOPLE / "tourist/front.png",
    {"walk-map": seq("tourist/walk-map", range(6)), "show": seq("tourist/show", range(9))})
# 45: the towel steward, his walk mended (frames 3 to 5 from 0 to 2).
put("towel_steward", HERE / "towel_steward/east.png", HERE / "towel_steward/north.png", HERE / "towel_steward/south.png",
    {"walk": seq("towel_steward/walk-mended", range(6))})
# 49: the minibar stewardess.
put("minibar", HERE / "minibar/east.png", HERE / "minibar/north.png", HERE / "minibar/south.png",
    {"walk": seq("minibar/walk", range(6))})
# 46: the electrician, only ever seen from behind: his back is his stand; his work at the board, his flinch.
put("electrician", HERE / "electrician/back-1.png", None, None,
    {"work": seq("electrician/work-raw", range(8)), "flinch": seq("electrician/flinch-raw", range(9))})
# 47: the housekeeper with her heap; her back at a door; her run (run-d, two even steps).
put("housekeeper", HERE / "housekeeper/try-2.png", HERE / "housekeeper/back-1.png", None,
    {"run": seq("housekeeper/run-d", range(8))})


def components(im):
    px = im.load(); w, h = im.size; seen = set(); out = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] and (x, y) not in seen:
                st = [(x, y)]; seen.add((x, y)); comp = []
                while st:
                    a, b = st.pop(); comp.append((a, b))
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            q = (a + dx, b + dy)
                            if 0 <= q[0] < w and 0 <= q[1] < h and q not in seen and px[q][3]:
                                seen.add(q); st.append(q)
                out.append(comp)
    return sorted(out, key=len, reverse=True)


# 44: the two kids, their throws cut. Release: the first frame the game's pillow flies (the preview's, measured by
# hand: the boy's frame 10 is the generator's smear of it over his head).
RELEASE = {"pj_boy": 11, "pj_girl": 12}
for name in ("pj_boy", "pj_girl"):
    raw = HERE / name / "throw-raw"
    n = len(list(raw.glob("*.png")))
    frames = [Image.open(raw / f"{i}.png").convert("RGBA") for i in range(n)]
    start = Image.open(HERE / name / "throw-set/start.png").convert("RGBA")
    stand = Image.open(HERE / name / "throw-set/end.png").convert("RGBA")
    W, H = start.size
    sp, ep = start.load(), stand.load()
    pil = [(x, y) for y in range(H) for x in range(W) if sp[x, y][3] and not ep[x, y][3]]
    box = (min(p[0] for p in pil), min(p[1] for p in pil), max(p[0] for p in pil) + 1, max(p[1] for p in pil) + 1)
    pillow = start.crop(box)
    out = PEOPLE / name
    clips = {}
    tmp = HERE / name / "throw-cut"
    tmp.mkdir(exist_ok=True)
    for i, f in enumerate(frames):
        f = f.copy()
        fp = f.load()
        comps = components(f)
        if i < 3:                                  # lying: the world's pillow to the px
            for y in range(box[1] - 1, min(H, box[3] + 1)):
                for x in range(box[0] - 1, min(W, box[2] + 1)):
                    fp[x, y] = (0, 0, 0, 0)
            for c in comps[1:]:
                for q in c:
                    fp[q] = (0, 0, 0, 0)
            f.alpha_composite(pillow, box[:2])
        elif i >= RELEASE[name]:                   # flown: only the figure
            for c in comps[1:]:
                for q in c:
                    fp[q] = (0, 0, 0, 0)
        f.save(tmp / f"{i}.png")
    stand.save(tmp / f"{n}.png")
    put(name, HERE / name / "east.png", HERE / name / "north.png", HERE / name / "south.png",
        {"throw": seq(f"{name}/throw-cut", range(n + 1)), "duck": seq(f"{name}/duck", range(len(list((HERE / name / "duck").glob("*.png"))))),
         "cheer": seq(f"{name}/cheer", range(len(list((HERE / name / "cheer").glob("*.png")))))})
    print(name, "pillow box", box, "frames", n + 1)
