"""The trainer's legs, four lengths in the gym beside her: gym-legs.png."""
from gym_pieces import *
A_ = []
for n, t in ((0, "before: legs 18 px, 60 in all"), (3, "11ER: 3 px longer"), (5, "11ES: 5 px longer"), (7, "11ET: 7 px longer")):
    o = scene(False); u = Image.open(SRC / f"tall-{n}.png"); u = u.crop(u.getbbox()); at(o, u, X0 + CX, -1); put(o, she("stand"), CX - 46); c = o.crop((CX - 74, 22, CX + 56, 146)).resize((650, 620), 0); d = ImageDraw.Draw(c); d.rectangle((0, 0, d.textlength(t, font=F) + 16, 32), fill="white"); d.text((8, 4), t, fill="black", font=F); A_.append(c)
out = Image.new("RGB", (1310, 1250), "white"); [out.paste(c, (k % 2 * 660, k // 2 * 630)) for k, c in enumerate(A_)]; out.save(H / "gym-legs.png")
