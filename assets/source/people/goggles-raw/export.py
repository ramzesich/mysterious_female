"""Row 66's two kids in swim goggles: their approved pictures and clips (2026-12-12) into assets/source/people/goggles_arm/
and goggles_sno/, every one on one 96 x 80 canvas, the side views pasted at 16, 16 (pad/). The run is one of the people
build's clips off the floor (its height kept, on the stand's feet): each run frame is set here so that its lowest row is the
stand's, as the clip was approved. Jobs: raw/jobs.txt; the user's own files (never written): tries/snoD-north-by-hand.png,
raw/sno-scoop2-by-hand.png (magenta empty).

    python assets/source/people/goggles-raw/export.py"""
from pathlib import Path
import shutil
from PIL import Image

R = Path(__file__).resolve().parent
KIDS = {"goggles_arm": dict(stand="pad/arm-east.png", back="tries/armB-north.png", run="raw/arm-run3",
                            startle="raw/arm-startle1-clean", scoop="raw/arm-scoop2"),
        "goggles_sno": dict(stand="pad/sno-east.png", back="tries/snoD-north-by-hand.png", run="raw/sno-run4-mend",
                            startle="raw/sno-startle1-clean", scoop="raw/sno-scoop2-hand")}
CLIPS = {"run": range(8), "startle": range(9), "scoop": range(9)}


def opened(path):
    """A picture with magenta (#FF00FF) as empty (a Paint file) or transparency, on the 96 x 80 canvas."""
    im = Image.open(path).convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][:3] == (255, 0, 255):
                px[x, y] = (0, 0, 0, 0)
    if im.size != (96, 80):
        c = Image.new("RGBA", (96, 80))
        c.alpha_composite(im, (16, 16))
        im = c
    return im


def lowest(im):
    return im.getbbox()[3] - 1


for kid, src in KIDS.items():
    O = R.parent / kid
    if O.exists():
        shutil.rmtree(O)
    O.mkdir()
    stand = opened(R / src["stand"])
    stand.save(O / "stand.png")
    opened(R / src["back"]).save(O / "back.png")
    for clip, frames in CLIPS.items():
        (O / clip).mkdir()
        for k, i in enumerate(frames):
            im = opened(R / src[clip] / f"{i}.png")
            if clip == "run":
                dy = lowest(stand) - lowest(im)
                c = Image.new("RGBA", im.size)
                c.alpha_composite(im, (0, dy))
                im = c
            im.save(O / clip / f"{k}.png")
    print(kid, sorted(p.name for p in O.iterdir()))
