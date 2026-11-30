"""46's push cut out: each frame of the PixMiniMax clip (push-raw/1..12; 0 is the set itself) less the set without him
(the valve on the green, as make.py lays it), so only he is left, with his wrench; specks under 4 px dropped. Frame 12
is pinned to the start, so the loop is 0..11. -> ../push/<n>.png (96 x 96, the set's own places)."""
from pathlib import Path
from PIL import Image
H = Path(__file__).parent
ROOT = H.parents[5]
GREEN = (40, 190, 80)
piece = Image.open(ROOT / "assets/source/things/tries/deck4/pipe/piece.png").convert("RGBA")
foot, cx = 90, 34
bare = Image.new("RGBA", (96, 96), GREEN + (255,))
bare.alpha_composite(piece.crop((0, piece.height - (foot + 1), piece.width, piece.height)), (cx + 10, 0))
bp = bare.load()
out = H.parent / "push"
out.mkdir(exist_ok=True)
for i in range(12):
    f = Image.open(H.parent / f"push-raw/{i}.png").convert("RGBA")
    fp = f.load()
    o = Image.new("RGBA", f.size)
    op = o.load()
    for y in range(96):
        for x in range(96):
            c = fp[x, y]
            green = abs(c[0] - GREEN[0]) + abs(c[1] - GREEN[1]) + abs(c[2] - GREEN[2]) < 60
            same = sum(abs(a - b) for a, b in zip(c[:3], bp[x, y][:3])) < 40
            # (the lever, x 51 to 62 along rows 40 to 51 of the set: the generator redrew it from frame 3 on; the world
            # draws its own, so nothing of it is his; his wrench's jaw stops at x 50)
            lever = 51 <= x <= 62 and 40 <= y <= 51
            if not green and not same and not lever:
                op[x, y] = c[:3] + (255,)
    # specks: drop pixels with no neighbour
    q = o.copy().load()
    for y in range(96):
        for x in range(96):
            if q[x, y][3] and sum(1 for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx or dy) and 0 <= x + dx < 96 and 0 <= y + dy < 96 and q[x + dx, y + dy][3]) < 2:
                op[x, y] = (0, 0, 0, 0)
    o.save(out / f"{i}.png")
print(out)
