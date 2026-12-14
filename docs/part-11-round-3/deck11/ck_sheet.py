"""The cocktail's errand as it plays now, on two labelled sheets: the way (ck-errand.png), what does not hold up (ck-faults.png)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D = Path(__file__).resolve().parent
P = D / "cocktail"
F = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 15)
def im(n): return Image.open(P / f"{n}.png").convert("RGB")
def sheet(out, cells, cols, w, h):
    rows = -(-len(cells) // cols)
    s = Image.new("RGB", (cols * (w + 6) - 6, rows * (h + 30)), (20, 20, 28))
    d = ImageDraw.Draw(s)
    for i, (label, pic) in enumerate(cells):
        x, y = i % cols * (w + 6), i // cols * (h + 30)
        d.text((x + 4, y + 3), label, font=F, fill=(255, 235, 140))
        s.paste(pic, (x, y + 26))
    s.save(D / out)
sheet("ck-errand.png", [(a, im(n)) for a, n in (
    ("1. Deck 12: the old lady lies across the walk and wishes", "a2-wish"),
    ("2. The quick way down: let go over the second pool", "b1-drop-2"),
    ("3. Topsiders' bar, deck 11, before she takes the drink", "c0-before"),
    ("4. E at the bar: the drink on a tray", "c4-carrying"),
    ("5. Aft past the buffet's queue, which turns aside", "d2-buffet"),
    ("6. Up the aft stairs (or the aft lift)", "d3-aft-stairs"),
    ("7. Teppanyaki's two flames: wait for each", "flame-left"),
    ("8. The court, between the balls", "d6-court"),
    ("9. Back at her: E", "d8-back-at-her"),
    ("10. She drinks; a heart; she dozes; two tangerines", "e12"))], 2, 480, 270)
def z(n, box, k):
    p = im(n).crop(box)
    return p.resize((p.width * k, p.height * k), 0)
sheet("ck-faults.png", [
    ("A. The wish is a tall green mojito, the drink an orange cocktail", z("e00", (150, 55, 246, 170), 5)),
    ("B. At the bar: the barman's head behind the awning; the glass in the air", z("c0-before", (365, 70, 461, 185), 5)),
    ("C. She drinks: the glass flies and tips by itself, her hands on the book", z("e04", (150, 55, 246, 170), 5)),
    ("D. After: the glass hangs by the parasol; the tangerines just appear", z("e-dozing", (98, 55, 220, 170), 5).crop((0, 0, 610, 575)).crop((130, 0, 610, 575))),
], 2, 480, 575)
