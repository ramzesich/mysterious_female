"""Magnum's waiter's serve (row 32): try D's frames 0 to 4 (the glass taken, brought down in front of him, out of sight)
and its end, 8 (his hand back at his side), into serve/0.png to 5.png. The user, 2026-12-07: "When he takes a glass off
his tray, the glass's leg is still left on the tray" (the pinned end picture had only its cup taken out): in the two
frames with the glass gone (4 and 8) the tray where it stood (x 13 to 19, rows 13 to 17) is try B's own, which the
generator drew bare, at the same place to the px. And the tray's end picture, back-one-glass.png, the same.

    python assets/source/people/magnums-raw/waiter/serve.py"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
BOX = (13, 13, 20, 18)


def main():
    bare = Image.open(HERE / "clips/serve-b/8.png").convert("RGBA").crop(BOX)
    out = HERE / "serve"
    out.mkdir(exist_ok=True)
    for k, i in enumerate((0, 1, 2, 3, 4, 8)):
        f = Image.open(HERE / f"clips/serve-d/{i}.png").convert("RGBA")
        if i >= 4:
            f.paste(bare, BOX[:2])
        f.save(out / f"{k}.png")
    one = Image.open(HERE / "back-one-glass.png").convert("RGBA")
    one.paste(bare, BOX[:2])
    one.save(HERE / "back-one-glass.png")
    s = Image.new("RGB", (6 * 64 * 4, 64 * 4), (88, 56, 40))
    for k in range(6):
        b = Image.open(out / f"{k}.png").resize((256, 256), Image.NEAREST)
        s.paste(b, (k * 256, 0), b)
    s.save(HERE.parents[4] / "docs/part-11-round-3/deck7/r32-serve.png")


if __name__ == "__main__":
    main()
