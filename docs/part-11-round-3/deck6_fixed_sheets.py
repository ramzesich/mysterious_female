"""Deck 6's preview after the user's 18 points (2026-12-02), each point's fix as a picture for the user ("You didn't show me
the fixed versions at all. Give me the gifs, screenshots from the game"): the statics cropped from the game's own pictures
of the deck with the change laid in, and four frames of each clip from its GIF, labelled by the point's number.
Into docs/part-11-round-3/deck6/fixed-inside.png, fixed-clips-inside.png, fixed-promenade.png.
    python docs/part-11-round-3/deck6_fixed_sheets.py   (after deck6_preview.py)"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageSequence

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deck6_preview as V  # noqa: E402

OUT = V.OUT


def label(im, text):
    lab = Image.new("RGB", (im.width, 16), (0, 0, 0))
    ImageDraw.Draw(lab).text((4, 2), text, fill=(255, 230, 0))
    t = Image.new("RGB", (im.width, im.height + 16))
    t.paste(lab, (0, 0))
    t.paste(im.convert("RGB"), (0, 16))
    return t


def stack(tiles, name, scale=2):
    W = max(t.width for t in tiles)
    out = Image.new("RGB", (W, sum(t.height + 4 for t in tiles)), (255, 0, 255))
    y = 0
    for t in tiles:
        out.paste(t, (0, y))
        y += t.height + 4
    out = out.resize((out.width * scale, out.height * scale), Image.NEAREST)
    out.save(OUT / name)
    print(OUT / name)


def frames(name, k, x0, x1, top=150):
    """k frames of a preview GIF (2x), cropped to game px x0..x1 of its 480 px screen, `top` rows above the floor."""
    fr = [f.convert("RGB") for f in ImageSequence.Iterator(Image.open(OUT / f"p-{name}.gif"))]
    H = fr[0].height
    pick = [fr[int(i * (len(fr) - 1) / (k - 1))] for i in range(k)]
    crops = [f.crop((x0 * 2, H - (top + 22) * 2, x1 * 2, H - 18 * 2)).resize((x1 - x0, top + 4)) for f in pick]
    r = Image.new("RGB", (sum(c.width + 3 for c in crops), crops[0].height), (255, 0, 255))
    x = 0
    for c in crops:
        r.paste(c, (x, 0))
        x += c.width + 3
    return r


def main():
    ins = V.strip("deck6-inside-strip.png")
    V.statics_inside(ins)

    def at(a, b, m0=117, img=ins, up=80):
        return img.crop((int(V.px(a, m0)), V.FLOOR - up, int(V.px(b, m0)), V.FLOOR + 4))

    stack([label(at(124.8, 132.0), "1. the basket between the dress stand and the counter; all the shop's pieces 0.26 m apart"),
           label(at(169.0, 180.2), "3. bookcases, the moved armchairs, the pile, bookcases: even gaps (the stool rolls in front of the first bookcases)"),
           label(at(219.5, 236.0), "11. the soda cup in the aisle (the cymbal's place); 12. the second popcorn guest's seat at 233.2 m")],
          "fixed-inside.png")
    stack([label(frames("22-stool", 4, 140, 340), "2. the stool on the suitcases' law: fastest in the middle, stopping at each end, tilting"),
           label(frames("59-assistant", 4, 150, 330), "4. the assistant from one half of the bookcase to the other, shelving at each"),
           label(frames("60-dust-sneeze", 4, 150, 330), "5. the duster: placed by her canvas, only her arm and the duster move"),
           label(frames("33-gallery", 3, 60, 420), "6. the gallery: no duplicates (the built three hidden under the new)"),
           label(frames("33-eaters", 3, 60, 420), "7. the gallery's three eating, placed by their canvas"),
           label(frames("1-studio-eats", 4, 200, 280), "8. the photographer eating"),
           label(frames("2-modelguest-eats", 4, 200, 280), "9. the model ship's guest eating"),
           label(frames("n3-usher", 4, 120, 360), "10. the usher: no torch beam"),
           label(frames("11-cup", 4, 140, 340), "11. the cup rolling on the suitcases' law"),
           label(frames("12-popcorn2", 4, 160, 360), "12. the second popcorn guest (approved)")],
          "fixed-clips-inside.png")
    pr = V.strip("prom6-strip.png")
    bare, rail = pr.copy(), V.rail_front()
    V.statics_prom(pr)
    V.front(pr, bare, rail)
    stack([label(at(99.6, 103.2, 98, pr, 60), "13. the binoculars on the window bay's sill, 1 px lower"),
           label(frames("75-deckhand", 3, 120, 420, 90), "14. the deckhand behind the rail, the water between the posts, his hose to the tap"),
           label(frames("76-newspaper", 4, 100, 400, 90), "15. the reader in his chair only (no copy), the gust made again, behind the rail"),
           label(frames("77-walkers", 3, 60, 420, 90), "16. the walkers behind the rail"),
           label(frames("77-eaters", 3, 120, 360, 90), "17. the walkers eating, behind the rail")],
          "fixed-promenade.png")


if __name__ == "__main__":
    main()
