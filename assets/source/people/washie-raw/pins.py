"""The clips' first pictures, 96 px on green, feet on row 89: Washie from `rotations/`, her from the built sheet (assets/sprites/her.png)."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
GREEN, FOOT = (0, 177, 64, 255), 90
sheet = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
her = lambda i: sheet.crop((i % 48 * 84, i // 48 * 84, i % 48 * 84 + 84, i // 48 * 84 + 84))


def pin(im, name):
    g = Image.new("RGBA", (96, 96), GREEN)
    g.alpha_composite(im, (48 - im.width // 2, FOOT - im.getbbox()[3]))
    g.convert("RGB").save(HERE / "pins" / f"{name}.png")


if __name__ == "__main__":
    for v in ("east", "south", "south-east"):
        pin(Image.open(HERE / "rotations" / f"{v}.png").convert("RGBA"), f"he-{v}")
    pin(her(0), "her-east")
    pin(her(36), "her-south")
