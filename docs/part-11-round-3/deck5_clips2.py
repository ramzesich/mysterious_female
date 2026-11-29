"""Deck 5's second clips (the four browsers' walks, the fix round), each over its own spot in the running game's picture (part 11's third round): a GIF of each at the
game's pace, and one sheet of every frame with its measures. Run from the repo's root:
    python docs/part-11-round-3/deck5_clips.py
Into docs/part-11-round-3/clips/."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import exact_x  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "clips"
OUT.mkdir(exist_ok=True)
P = ROOT / "assets/source/people"
S = "window.__ship"
K = 3
# (name, the frames' folder, its metre, facing forward?, scale, ms a frame, the stretch shown)
# (Each at the pace the game plays it: the speed it moves at over 4.5 px of its planted foot's slide a frame.)
CLIPS = [
    ("agent-walk", P / "agent/walk", 113.0, False, 1, 190, (110.5, 116.0)),
    ("line-a-walk", P / "line_a/walk", 116.0, False, 1, 200, (113.5, 119.0)),
    ("line-b-walk", P / "line_b/walk", 118.8, True, 1, 180, (116.5, 122.0)),
    ("line-c-walk", P / "line_c/walk", 121.8, False, 1, 210, (119.5, 125.0)),
    ("her-walk", P / "atriumwoman/walk", 94.0, False, 1, 190, (91.5, 97.0)),
    ("his-walk", P / "railman/walk", 96.6, True, 1, 210, (94.0, 99.5)),
]


def frames(folder, flip, scale):
    out = []
    for f in sorted(folder.glob("*.png"), key=lambda q: int(q.stem)):
        im = Image.open(f).convert("RGBA")
        if scale != 1:
            im = im.resize((round(im.width * scale), round(im.height * scale)), Image.NEAREST)
        out.append(im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im)
    return out


b = pt.Browser(stepped=True)
try:
    b.open("?reset&play", start=None)
    b.wait(1.0)
    b.eval(f"{S}.player.setAlpha(0)")
    b.eval(f"{S}.worldLayer.list.filter(o => o.frame && /^wine-barrel/.test(String(o.frame.name)) && Math.abs(o.x - {exact_x(157.65)}) < 30).forEach(o => o.setVisible(false))")
    rows = []
    for name, folder, m, flip, scale, ms, (m0, m1) in CLIPS:
        bare = walk.panorama(b, 5, m0, m1)
        fs = frames(folder, flip, scale)
        shots, notes = [], []
        for i, im in enumerate(fs):
            box = im.getbbox()
            # (Each frame on the floor by its own lowest row, as the people's build sets them; its middle at its metre.)
            x = round((m - m0) * 48 - im.width / 2)
            y = walk.TOP - box[3]
            shot = bare.copy()
            shot.paste(im, (x, y), im)
            shots.append(shot.resize((shot.width * K, shot.height * K), Image.NEAREST))
            notes.append(f"{i}: {box[2] - box[0]}x{box[3] - box[1]} low {box[3]}")
        shots[0].save(OUT / f"{name}.gif", save_all=True, append_images=shots[1:], duration=ms, loop=0, disposal=2)
        rows.append((name, fs, notes))
        print(OUT / f"{name}.gif", len(fs), "frames;", "; ".join(notes))
    # One sheet: every frame of every clip, enlarged, on one floor line, its size under it.
    W = max(sum(f.width + 6 for f in fs) for _, fs, _ in rows) * 4 + 140
    sheet = Image.new("RGB", (W, len(rows) * (70 * 4 + 22)), (222, 226, 228))
    d = ImageDraw.Draw(sheet)
    for r, (name, fs, notes) in enumerate(rows):
        fy = r * (70 * 4 + 22) + 66 * 4
        d.line((0, fy, W, fy), fill=(60, 80, 120), width=1)
        d.text((4, fy - 60 * 4), name, fill=(0, 0, 0))
        x = 130
        for im, note in zip(fs, notes):
            box = im.getbbox()
            big = im.crop((0, 0, im.width, box[3])).resize((im.width * 4, box[3] * 4), Image.NEAREST)
            sheet.paste(big, (x, fy - big.height), big)
            d.text((x + 40, fy + 4), note.split(": ")[1].split(" low")[0], fill=(0, 0, 0))
            x += big.width + 24
    sheet.save(OUT / "deck5-walks-sheet.png")
    print(OUT / "deck5-walks-sheet.png", sheet.size)
finally:
    b.close()
