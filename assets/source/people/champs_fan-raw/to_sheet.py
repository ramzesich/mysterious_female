"""Her pictures into assets/source/people/champs_fan as the people's build reads them (80 px wide, feet on one row): back.png and stand.png at the screen, front.png
the cheer, her clips. Run clips.py first; tools/build_people.py and tools/build_heads.py after. (The leap's frames stand on the floor there, each one's rise is
`FAN.rise` in src/config.js: with it a frame would be taller than the sheet's cell.)"""
import shutil
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent; OUT = H.parent / "champs_fan"; X = 9
shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir()
def cut(f):
    im = Image.open(f).convert("RGBA")
    while im.getbbox()[2] > X + 80:     # (her arm pointing right a px longer than the cell: a column of the sleeve left out)
        n = Image.new("RGBA", im.size); n.paste(im.crop((0, 0, 66, im.height)), (0, 0)); n.paste(im.crop((67, 0, im.width, im.height)), (66, 0)); im = n; print("a sleeve's column out of", f.parent.name, f.name)
    return im.crop((X, 0, X + 80, 112))
cut(H / "clean/watch/00.png").save(OUT / "stand.png"); cut(H / "clean/watch/00.png").save(OUT / "back.png"); cut(H / "clean/cheer/00.png").save(OUT / "front.png")
for d in sorted((H / "clean").iterdir()):
    (OUT / d.name).mkdir()
    for k, f in enumerate(sorted(d.glob("*.png"))): cut(f).save(OUT / d.name / f"{k}.png")
    print(d.name, k + 1)
