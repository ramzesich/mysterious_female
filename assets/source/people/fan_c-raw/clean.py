"""The fan sitting on the aft stairs (10BH): his frames for the stairs' 8 px steps, into `clips/`: two rows out of his shins, so that
his bottom is one step over his feet, as the game's steps are."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
for clip in ("cheer-1", "drink-1"):
    D = HERE / "clips" / clip.split("-")[0]; D.mkdir(parents=True, exist_ok=True)
    for i in range(12):
        im = Image.open(HERE / "tries" / clip / f"{i}.png").convert("RGBA")
        out = Image.new("RGBA", im.size)
        out.alpha_composite(im.crop((0, 0, 96, 70)), (0, 2)); out.alpha_composite(im.crop((0, 72, 96, 96)), (0, 72))
        out.save(D / f"{i}.png")
