"""His pictures into assets/source/people/birdwatcher/ as the people's build reads them (72 px canvases, feet on row 67): stand.png his binoculars up, back.png at the
rail, his clips. Run walk.py and clips.py first, tools/build_people.py and tools/build_heads.py after."""
import shutil
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent; OUT = H.parent / "birdwatcher"
shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir()
for src, name in (("up.png", "stand"), ("rail.png", "back")):
    o = Image.new("RGBA", (72, 72), (0, 0, 0, 0)); o.alpha_composite(Image.open(H / src).convert("RGBA"), (4, 6)); o.save(OUT / f"{name}.png")
for clip in ("walk", "level", "offer", "joy"):
    (OUT / clip).mkdir()
    for i, f in enumerate(sorted((H / "clean" / clip).glob("*.png"))): shutil.copy(f, OUT / clip / f"{i}.png")
