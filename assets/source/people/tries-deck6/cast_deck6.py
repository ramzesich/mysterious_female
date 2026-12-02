"""Deck 6's fill (part 11's third round, step 5; the preview approved 2026-12-02, the user's 18 points): the approved tries
put into the cast's folders, `assets/source/people/<name>/` (`stand.png`, `back.png`, `front.png`, a folder a clip), for
`tools/build_people.py`, as deck 4's were (`../tries-deck4/cast_deck4.py`). The clips are the cleaned PixMiniMax frames
(`clips-clean/<clip>/`, `clean.py`), their pinned end (the last, the first again) left out. Run from anywhere:
    python assets/source/people/tries-deck6/cast_deck6.py
"""
import shutil
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
PEOPLE = HERE.parent
CLIPS = HERE / "clips-clean"


def frames(clip, keep_end=False):
    fr = sorted((CLIPS / clip).glob("*.png"), key=lambda p: int(p.stem))
    return fr if keep_end else fr[:-1]


def put(name, stand=None, back=None, front=None, clips=None):
    out = PEOPLE / name
    out.mkdir(exist_ok=True)
    for src, dst in ((stand, "stand.png"), (back, "back.png"), (front, "front.png")):
        if src and Path(src).resolve() != (out / dst).resolve():
            shutil.copy(src, out / dst)
    size = Image.open(out / "stand.png").size
    for clip, fr in (clips or {}).items():
        d = out / clip
        if d.exists():
            shutil.rmtree(d)
        d.mkdir()
        for i, f in enumerate(fr):
            assert Image.open(f).size == size, (name, clip, Image.open(f).size, size)
            shutil.copy(f, d / f"{i}.png")
    print(name, sorted(p.name for p in out.iterdir()))


def rot(who, view):
    return HERE / "chars" / who / "Idle/rotations" / f"{view}.png"


# 1, 2: the photographer and the model ship's guest, standing in her way, each with an eating clip (people-rules B).
put("studio", clips={"bite": frames("bite-studio")})
put("modelguest", clips={"bite": frames("bite-modelguest")})
# 33: the gallery's three, a back view each (at a photo) and an eating clip.
for g in ("gallery_a", "gallery_b", "gallery_e"):
    put(g, back=HERE / f"back-{g}.png", clips={"bite": frames(f"bite-{g}")})
# 59: the library assistant: her walk, her shelving at the bookcase (her back to us).
put("assistant", rot("assistant", "east"), rot("assistant", "north"), rot("assistant", "south"),
    {"walk": frames("walk-assistant"), "shelve": frames("assistant-shelve")})
# N3: the usher: her walk (made again, `walk-usher2`), her torch on a row.
put("usher", rot("usher", "east"), rot("usher", "north"), rot("usher", "south"),
    {"walk": frames("walk-usher2"), "torch": frames("usher-torch")})
# 77: the two power walkers: their walks, their eating clips.
for w in ("walkher", "walkhim"):
    put(w, rot(w, "east"), rot(w, "north"), rot(w, "south"), {"walk": frames(f"walk-{w}"), "bite": frames(f"bite-{w}")})
# 60: the cleaner with her feather duster: dusting (her idle) and shaking it out (the tell and the cloud).
put("duster", rot("cleaner", "east"), rot("cleaner", "north"), rot("cleaner", "south"),
    {"dust": frames("cleaner-dust"), "shake": frames("cleaner-shake")})
# 75: the deckhand with his hose (`deckhand-hose`; played 3 a second, frames 1, 0, 7, 0: the user, "even slower, and
# reduce the moving amplitude").
put("deckhand", rot("deckhand", "east"), rot("deckhand", "north"), rot("deckhand", "south"),
    {"hose": frames("deckhand-hose")})
# 76: the reader in his deck chair (one picture, 80 px), the flutter of his paper's top (pinned at both ends, played
# straight through: `flutter_fix.py`).
put("reader6", HERE / "reader-chair.png", clips={"flutter": frames("reader-flutter")})

# 12: the second popcorn guest (`../aud_popcorn2-raw/`): her sitting picture in the one seat; her clip `tip` is cut into
# her folder by tools/build_popcorn.py, as the man's.
put("aud_popcorn2", PEOPLE / "aud_popcorn2-raw/stand.png")
