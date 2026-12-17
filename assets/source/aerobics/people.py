"""The man with the band into `assets/source/people/bandman/`: his clips (`clean.py`'s `clips/`) 8 px along so that his middle is their canvas's, his stand
(`tries/in_man`, the step class's man alone), his front and back that man's own. And her strain against the band into `assets/source/her-mishaps/band-strain/`."""
import shutil
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent; R = H.parents[2]; OUT = R / "assets/source/people/bandman"


def over(im): o = Image.new("RGBA", im.size); o.paste(im, (8, 0)); return o


OUT.mkdir(exist_ok=True)
over(Image.open(H / "tries/in_man.png").convert("RGBA")).save(OUT / "stand.png")
for n in ("front", "back"): shutil.copy(R / f"assets/source/people/stepper_b/{n}.png", OUT / f"{n}.png")
for clip in ("pull", "tug", "bite"):
    (OUT / clip).mkdir(exist_ok=True)
    for p in (H / "clips" / clip).glob("*.png"): over(Image.open(p)).save(OUT / clip / p.name)
her = R / "assets/source/her-mishaps/band-strain"; her.mkdir(exist_ok=True)
for i in range(12): shutil.copy(H / f"tries/strain-2/{i}.png", her / f"{i}.png")
