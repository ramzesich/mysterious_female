"""The spa's reception as the user chose it (11DX with the old painting, 11EA; 2026-12-15): the tries off their canvases, their near blacks the ship's ink,
each into assets/source/ship/<piece>/frame_0.png in its own colours: `spa-counter`, `spa-towel-cabinet` (its orchid off), `spa-drinks`, `bamboo-box`.
    python assets/source/ship/spa-reception/planter.py; python assets/source/ship/spa-reception/make.py; python tools/build_ship_art.py"""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent; INK = (46, 34, 47, 255)
for name, src, top in (("spa-counter", "desk-1", 0), ("spa-towel-cabinet", "towels-1", 27), ("spa-drinks", "drinks-4", 0), ("bamboo-box", "planter-sage", 0)):
    im = Image.open(HERE / f"tries/{src}.png").convert("RGBA"); im = im.crop((0, top, im.width, im.height)); im = im.crop(im.getbbox()); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            px[x, y] = (0, 0, 0, 0) if a < 128 else INK if max(r, g, b) < 62 else (r, g, b, 255)
    d = HERE.parent / name; d.mkdir(exist_ok=True); im.save(d / "frame_0.png"); print(name, im.size)
