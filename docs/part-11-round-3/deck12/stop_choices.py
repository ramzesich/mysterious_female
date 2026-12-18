"""The violinist's stop at the lady's table, moved toward the table's middle: stop-choices.png (px from the table's middle, labelled)."""
import bistro_round as B
from bistro_round import *
shots = []
for name, x in (("as shown before", 10312), ("12AQ  10 px left", 10302), ("12AR  16 px left", 10296), ("12AS  22 px left, the table's middle", 10290)):
    B.A = x; shots.append((name, B.moment(3.2).crop((X(10240), Y(330), X(10350), Y(424))).resize((110 * 6, 94 * 6), 0)))
o = Image.new("RGB", (2 * 666, 2 * 592), "white"); d = ImageDraw.Draw(o)
for i, (n, im) in enumerate(shots): d.text((i % 2 * 666 + 6, i // 2 * 592 + 3), n, "black", F); o.paste(im, (i % 2 * 666, i // 2 * 592 + 26))
o.save(OUT / "stop-choices.png")
