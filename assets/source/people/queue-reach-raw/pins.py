"""The buffet's six passengers from behind as the game shows them (the built sheet's `back` frames), 88 px on green, feet on row 83: pins/queue_*.png, the
pictures their reach at a stall starts from and ends on."""
import json
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
P = json.load(open(ROOT / "assets/sprites/people.json", encoding="utf8"))


def frame(i):
    r, c = divmod(i, P["cols"])
    sh = Image.open(ROOT / "assets/sprites" / P["sheets"][r // P["rows"]]).convert("RGBA")
    r %= P["rows"]
    return sh.crop((c * 80, r * 80, c * 80 + 80, r * 80 + 80))


if __name__ == "__main__":
    for k in "abcdef":
        im = frame(P["people"][f"queue_{k}"]["back"])
        g = Image.new("RGBA", (88, 88), (0, 177, 64, 255))
        g.alpha_composite(im, (4, 84 - im.getbbox()[3]))
        g.convert("RGB").save(HERE / "pins" / f"queue_{k}.png")
