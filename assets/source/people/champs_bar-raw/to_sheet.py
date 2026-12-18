"""The three's pictures into assets/source/people/champs_man, champs_woman, champs_tender as the people's build reads them (80 x 84, feet on row 83). Run stools.py and
clips.py first; tools/build_people.py and tools/build_heads.py after."""
import shutil
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent
cut = lambda f: Image.open(f).convert("RGBA").crop((4, 4, 84, 88))
for who, clips in (("man", ("eat", "cheer")), ("woman", ("sip", "raise")), ("tender", ("rub", "look"))):
    out = H.parent / f"champs_{who}"; shutil.rmtree(out, ignore_errors=True); out.mkdir(); cut(H / f"{who}.png").save(out / "stand.png")
    for c in clips:
        (out / c).mkdir(); L = sorted((H / "clean" / f"{who}-{c}").glob("*.png"))
        for k, f in enumerate(L): cut(f).save(out / c / f"{k}.png")
        print(who, c, len(L))
