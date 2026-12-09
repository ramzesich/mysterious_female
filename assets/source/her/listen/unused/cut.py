"""Her listen at the choir's door (deck 8, 39.3 m; the user, 2026-12-09): PixMiniMax try C (job a78c966c, from her stand
`stand-84.png` to the edited end `end-1-fixed.png`, job 1641f7f2 mended by `fix_end.py`) -> `clip/0..7.png` (its frame 0, her
stand, left out). Where the generator gave her hair the mauve of the edit (more #45293f than #2e222f in her head's rows), the
two are swapped back, so that her hair is her own dark with its mauve shading."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).parent
D, M = (0x2e, 0x22, 0x2f), (0x45, 0x29, 0x3f)
(HERE / "clip").mkdir(exist_ok=True)
for i in range(1, 9):
    im = Image.open(HERE / f"try-c/{i}.png").convert("RGBA"); px = im.load()
    head = [px[x, y][:3] for x in range(84) for y in range(24, 50) if px[x, y][3] > 128]
    swap = head.count(M) > head.count(D)
    for y in range(84):
        for x in range(84):
            r, g, b, a = px[x, y]
            if a < 128: px[x, y] = (0, 0, 0, 0); continue
            c = (r, g, b)
            if swap: c = D if c == M else M if c == D else c
            px[x, y] = c + (255,)
    im.save(HERE / f"clip/{i - 1}.png")
    print(i - 1, "swapped" if swap else "", im.getbbox())
