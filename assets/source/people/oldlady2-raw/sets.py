"""The clips' first and last pictures: her stills on a set of one colour (green; blue where the green mojito is in it), the lounger a darker flat shape of
it, so that the motion lies on it and she comes out by colour. sets/<name>.png; the small ones 96 x 72, the getting up 132 x 96 (its 96 px at x 18)."""
from pathlib import Path
from PIL import Image
from poses import glass, book
from rough import bed, LX, W, HT
from still import clean
from place import cut
H = Path(__file__).resolve().parent
SETS = {"g": ((0, 255, 0, 255), (0, 190, 0, 255)), "b": ((0, 60, 255, 255), (0, 20, 190, 255))}
TRAY = (60, 26)                  # the mojito on Bumbusik's tray, its top left corner (her hand reaches it)


def stage(colour, *pics, size=(W, HT), at=(0, 0)):
    a, d = SETS[colour]
    im = Image.new("RGBA", size, a)
    flat = Image.new("RGBA", bed.size, d); flat.putalpha(bed.getchannel("A").point(lambda v: 255 if v > 99 else 0))
    im.alpha_composite(flat, (at[0] + LX, at[1] + HT - bed.height))
    for p, x, y in pics: im.alpha_composite(p, (at[0] + x, at[1] + y))
    return im


S = lambda n: Image.open(H / "stills" / f"{n}.png").convert("RGBA")
if __name__ == "__main__":
    for t, n in (("hold1", "hold"), ("give1", "give"), ("doze1", "doze")):
        clean(cut(Image.open(H / "tries" / f"{t}.png")), tone=False).save(H / "stills" / f"{n}.png")
    (H / "sets").mkdir(exist_ok=True)
    stage("g", (S("read"), 0, 0)).save(H / "sets/read.png")
    stage("b", (S("read"), 0, 0), (glass(), *TRAY)).save(H / "sets/offered.png")
    stage("b", (S("hold"), 0, 0)).save(H / "sets/hold.png")
    stage("g", (S("give"), 0, 0)).save(H / "sets/give.png")
    stage("g", (S("doze"), 0, 0)).save(H / "sets/doze.png")
    Z = 5; names = ["read", "offered", "hold", "give", "doze"]
    s = Image.new("RGB", (len(names) * (W * Z + 4), HT * Z))
    for i, n in enumerate(names): s.paste(Image.open(H / f"sets/{n}.png").convert("RGB").resize((W * Z, HT * Z), 0), (i * (W * Z + 4), 0))
    s.save(H / "tries/sets.png")
