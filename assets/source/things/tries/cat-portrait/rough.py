"""The gallery's cat portrait: the flat rough every try is edited from (`rough.png`, 64 x 64): the captain's easel's legs, a bigger gold frame and
Bumbot's own face (the HUD's) on a plain ground."""
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
R = HERE.parents[4]
im = Image.new("RGBA", (64, 64))
d = ImageDraw.Draw(im)
cap = Image.open(R / "assets/source/things/tries/easels/tries/captain.png").convert("RGBA")
legs = cap.crop((0, 42, 64, 63))
im.paste(legs, (0, 42))
d.rectangle((30, 1, 33, 8), fill="#c98b4e", outline="#2e1f1a")
d.rectangle((14, 5, 49, 46), fill="#e0a92e", outline="#2e1f1a")
d.rectangle((17, 8, 46, 43), fill="#7a1f2b", outline="#4a2a16")
d.polygon([(22, 43), (26, 31), (37, 31), (42, 43)], fill="#141014")
face = Image.open(R / "assets/source/hud/face-bumbot.png").convert("RGBA")
face = face.crop(face.getbbox())
im.alpha_composite(face, (32 - face.width // 2, 13))
im.save(HERE / "rough.png")
im.resize((640, 640), 0).save(R / "docs/part-11-round-3/deck7/pt6-rough.png")
