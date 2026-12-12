"""10F: the shake loop over the game's own picture of her doorway (deck 10, 163.6 m), at the game's px: a GIF and a
sheet of its frames, for the user. The picture is the renderer's snapshot, halved (camera centred on 162.5 m, 60 px
over deck 10's floor), shot by %TEMP%/.../deck10/shot_spot_a.py.

    python assets/source/people/bedmaker-raw/sheet/preview.py <snapshot.png> <out dir> [ms a frame]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
X = lambda m: int(240 + 48 * (m - 162.5))
FLOOR = 195                                   # deck 10's floor on that snapshot
CELL_LEFT, CELL_TOP = X(163.6) - 40, FLOOR - 80 + 2     # her cell: the doorway's middle; 2 px under the people's own (the rough's 1, and 1 more: the user)
OX, OY = CELL_LEFT - 120, CELL_TOP - 20                  # the clip's canvas: cell x 0 at its column 120, row 0 at its row 20

if __name__ == "__main__":
    bg = Image.open(sys.argv[1]).convert("RGBA")
    out = Path(sys.argv[2])
    ms = int(sys.argv[3]) if len(sys.argv) > 3 else 120
    frames = []
    for i in range(24):
        im = bg.copy()
        im.alpha_composite(Image.open(HERE / "clips" / "shake" / f"{i}.png"), (OX, OY))
        frames.append(im.crop((X(157.6), 60, X(165.2), 210)).convert("RGB"))
    big = [f.resize((f.width * 3, f.height * 3), Image.NEAREST) for f in frames]
    pal = big[9].quantize(colors=255)
    big[0].quantize(palette=pal).save(out / "10F-shake.gif", save_all=True,
                                      append_images=[b.quantize(palette=pal) for b in big[1:]], duration=ms, loop=0)
    w, h = frames[0].size
    sheet = Image.new("RGB", (w * 6 + 10, h * 4 + 6))
    dr = ImageDraw.Draw(sheet)
    for i, f in enumerate(frames):
        x, y = (i % 6) * (w + 2), (i // 6) * (h + 2)
        sheet.paste(f, (x, y))
        dr.text((x + 3, y + 3), str(i), fill=(200, 0, 0))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(out / "10F-shake-frames.png")
    print("wrote", out / "10F-shake.gif")
