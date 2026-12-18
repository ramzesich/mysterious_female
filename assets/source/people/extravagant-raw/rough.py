"""Le Bistro's extravagant lady (the user, 2026-12-18: "Sit another person at the other table, left chair. She is an extravagant lady, with
the animation of sipping wine"): the rough PixelLab redraws, her table and both its chairs as the couple's are, the right one empty. On
green, 88 x 88: rough.png"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parents[3]; sys.path[:0] = [str(R / "tools"), str(HERE.parent / "anniversary-raw")]
from PIL import Image, ImageDraw
import importlib.util
spec = importlib.util.spec_from_file_location("pair", HERE.parent / "anniversary-raw" / "rough.py"); pair = importlib.util.module_from_spec(spec); spec.loader.exec_module(pair)
from build_restaurants import place
chair, table = place(0); F = pair.FLOOR
c = Image.new("RGBA", (88, 88), pair.GREEN)
for im, at in (pair.seat(chair, 172 - 3), pair.seat(chair, 240 - 62, True)): c.alpha_composite(im, at)
her = pair.person("cagneys_pearl"); c.alpha_composite(her, (12, F - her.height)); c.alpha_composite(table, (206 - 33 - pair.LEFT, F - 40))
d = ImageDraw.Draw(c)
for x in (36, 48): d.rectangle((x - 2, 50, x + 3, 59), fill=pair.GREEN)                  # (the laid glasses: hers is in her hand)
d.rectangle((34, 60, 52, 60), fill=(246, 242, 234, 255))
c.save(HERE / "rough.png"); c.resize((880, 880), 0).save(sys.argv[1])
