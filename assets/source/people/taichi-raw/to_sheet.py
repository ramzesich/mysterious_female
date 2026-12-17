"""The three's pictures into assets/source/people/taichi_teacher, taichi_man, taichi_woman as the people's build reads them (80 px canvases, feet on row 75):
stand.png the pose, back.png at the rail, their clips. Run clips.py first; tools/build_people.py and tools/build_heads.py after."""
import shutil
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent
WHO = {"12AB": "taichi_teacher", "12AC": "taichi_man", "12AD": "taichi_woman"}
# (The step: the slow takes, all arriving together; the teacher's last three from the quicker one, where her front's buttons do not come and go.)
STEP = {"12AB": [("slow", i) for i in (1, 2, 3, 4)] + [("step", i) for i in (4, 5, 6)], "12AC": [("slow", i) for i in range(1, 9)], "12AD": [("slow", i) for i in range(1, 10)]}
cut = lambda f: Image.open(f).convert("RGBA").crop((4, 0, 84, 80))
for l, who in WHO.items():
    out = H.parent / who; shutil.rmtree(out, ignore_errors=True); out.mkdir()
    cut(H / f"pose-{l}.png").save(out / "stand.png"); cut(H / f"rail-{l}.png").save(out / "back.png")
    clips = {"arms": [("arms", i) for i in range(13)], "step": STEP[l], "hold": [("hold", i) for i in range(9)]}
    if l == "12AC": clips["wobble"] = [("wobble", i) for i in range(17)]
    for c, fr in clips.items():
        (out / c).mkdir()
        for k, (src, i) in enumerate(fr): cut(H / "clean" / f"{l}-{src}" / f"{i:02d}.png").save(out / c / f"{k}.png")
    print(who, {c: len(f) for c, f in clips.items()})
