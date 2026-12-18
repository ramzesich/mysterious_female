"""Le Bistro and Los Lobos (deck 12, 202 to 208 and 208 to 214 m), redecorated after the real ones (the user, 2026-12-18: 12AK of
two looks): Le Bistro's pale panels, smoked mirror, globe lamps and teal curtains on the live sea; Los Lobos' dark boards, tiled
bar, mustard booth, wire-basket lamps and beaded bull's skull.

From the generated pieces in `assets/source/restaurants/tries/` (its README has the jobs) into `assets/ship/bistro/` and
`assets/ship/lobos/`: each room's whole back as one picture, `room.png`, 288 x 128, its panes empty (the live sea shows through),
and its json (`src/world/roompicture.js`). The names and the pictures' ends are by rule; the floors are the map's tiles.

    python tools/build_restaurants.py"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from build_atrium import washed

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "restaurants"
OUT = ROOT / "assets" / "ship"
sys.path.insert(0, str(SRC))
import roughs                                                                       # noqa: E402

W, H, CUT = roughs.W, roughs.H, roughs.CUT
WASH = 0.20                         # deck 12's
GLASS = np.array((143, 204, 242))


def tried(name):
    return np.array(Image.open(SRC / "tries" / f"{name}.png").convert("RGB"))


def widened(g, left, right, lights):
    """The generated 256 px in the room's 288: `left`, `right`: how far in the columns come from that go on past its ends;
    `lights`: the ceiling's own repeat, its rows."""
    a = np.zeros((H, W, 3), np.uint8)
    a[:, CUT:CUT + 256] = g
    for x in range(CUT):
        a[:, x] = g[:, left(x - CUT)]
        a[:, CUT + 256 + x] = g[:, right(256 + x)]
    step, rows = lights
    a[:rows, :CUT] = a[:rows, step:step + CUT]
    a[:rows, CUT + 256:] = a[:rows, CUT + 256 - step:W - step]
    return a


def bistro(bare=True):
    g = tried("bistro-s11")
    g[91:100, 74] = g[91:100, 73]                                   # (the lamp's green on the chair's back)
    g[88:H, 116:129] = g[88:H, 69:82][:, ::-1]                      # the aft chair: the forward one turned (its leg splayed)
    g[112:H, 129:132] = g[112:H, 132:133]
    g[H - 1] = g[H - 2]                                             # (its feet on the floor)
    a = widened(g, lambda x: 2, lambda x: 254, (34, 14))
    if bare:                                                        # (the laid table is in its lady's picture, `amb_bistro_lady`: the dado carried on)
        a[91:, 84:140], a[91:, 140:146], a[88:91, 80:146] = a[91:, 24:80].copy(), a[91:, 60:66].copy(), a[88:91, 114:115].copy()
    a[:14, :CUT], a[:14, CUT + 256:] = g[:14, 1:CUT + 1][:, ::-1], g[:14, 255 - CUT:255][:, ::-1]
    for x in range(CUT):                                            # (the aft lamp's light dies away along the wall)
        k = (x + 1) / CUT
        a[14:, CUT + 256 + x] = (g[14:, 254] * (1 - k) + g[14:, 2] * k).round()
    im = Image.fromarray(a)
    roughs.plate(im, 9, 20)
    return im


def lobos():
    g, o = tried("lobos-s11"), tried("lobos-s3")
    g[18:50, 219:256] = g[50:82, 219:256][::-1]                           # (its skull, the jaw in pieces, off the boards)
    a = widened(g, lambda x: x + 22, lambda x: x - 22, (72, 12))
    g = a[:, CUT:CUT + 256]
    g[12:121, 92:131] = o[12:121, 92:131]                           # the plain panel, with no glow from nowhere
    g[123:H, 92:131] = g[122:123, 92:131]                           # (grey dashes on its skirting)
    g[25:75, 145:207] = GLASS
    g[75:77, 198:210] = g[75:77, 190:191]
    g[57:75, 174:178] = ((104, 72, 54), (74, 50, 42), (58, 40, 36), (46, 32, 30))      # the window's own post, under the lamp
    g[11:42, 172:179] = np.where(near(o[11:42, 172:179], GLASS, 40)[..., None], GLASS, o[11:42, 172:179])
    lamp = o[42:57, 162:189]
    g[42:57, 162:189] = np.where(near(lamp, GLASS, 40)[..., None], GLASS, lamp)
    rough = np.array(roughs.lobos("b", False).crop((CUT, 0, CUT + 256, H)))            # the skull, by its shape in the sketch
    shape = np.zeros((H, 256), bool)
    box = rough[18:50, 219:256]
    shape[18:50, 219:256] = near(box, (70, 90, 160), 60) | near(box, (54, 44, 46), 12) | (box.max(2) > 200)
    grown = shape.copy()
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        grown |= np.roll(shape, (dy, dx), (0, 1))
    c = o.astype(int)
    grown &= shape | (c[..., 2] >= c[..., 0] - 6)                   # (its edge: no brown of the boards)
    g[grown] = o[grown]
    im = Image.fromarray(a)
    roughs.name(im, 8, 22, ("LOS", "LOBOS"))
    return im


def near(a, c, d):
    return np.abs(a.astype(int) - np.array(c)).sum(-1) < d


def finished(im, wash, sill):
    """Washed, its panes emptied. `sill`: the window's foot. Returns the picture and the panes' box."""
    flat = np.array(im)
    glass = near(flat, GLASS, 46)
    glass[:14] = glass[sill:] = False
    glass[:, :150] = glass[:, 237:] = False
    a = np.array(washed(im.convert("RGBA"), wash))
    a[glass] = 0
    ys, xs = np.where(glass)
    return Image.fromarray(a), [[int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)]]


def rooms(wash=WASH):
    return {"bistro": finished(bistro(), wash, 95), "lobos": finished(lobos(), wash, 76)}


def place(wash=WASH):
    """The couple's chairs and their table, cut from the laid one: the chair (its back forward) and the table, each on its own (what the couple's
    picture was made on: `assets/source/people/anniversary-raw/rough.py`)."""
    g = np.array(bistro(False))[88:, CUT + 66:CUT + 132].astype(int)     # (its left edge: 66 of the generated picture)
    r_, g_, b_ = g[..., 0], g[..., 1], g[..., 2]
    dark, teal = g.max(2) < 62, (b_ > r_ + 24) & (g_ > r_ + 18)
    chair = (dark | teal)
    chair[:2] = False
    chair[:, :3] = chair[:, 17:] = False
    table = np.zeros_like(chair)
    table[16:35, 17:49] = True                                      # the cloth
    top = g[:16, 17:50]
    table[:16, 17:50] = (top.min(2) > 206) | ((top[..., 0] > top[..., 2] + 40))
    table[:7, :] = False
    table[35:, 22:46] = (r_ > b_ + 24)[35:, 22:46] | dark[35:, 22:46] & (np.arange(22, 46) > 30) & (np.arange(22, 46) < 40)
    # (By rule: the seat's front, hidden behind the laid table's cloth, with its leg; the plates' and glasses' feet on the cloth.)
    black, pale, shade = (33, 32, 38), (226, 224, 216), (168, 168, 166)
    g[22:28, 16:20], chair[22:28, 16:20] = g[22:28, 12:13], True
    for y0, y1, x0, x1, c, m in ((23, 40, 3, 4, black, chair), (28, 40, 5, 6, black, chair), (28, 40, 17, 19, black, chair),
                                 (14, 15, 21, 27, shade, table), (15, 16, 22, 26, shade, table), (14, 15, 40, 46, shade, table), (15, 16, 41, 45, shade, table),
                                 (11, 16, 27, 28, pale, table), (11, 16, 38, 39, pale, table), (7, 11, 37, 40, pale, table), (7, 11, 26, 29, pale, table)):
        g[y0:y1, x0:x1], m[y0:y1, x0:x1] = c, True
    out = []
    for m in (chair, table):
        a = np.zeros((*m.shape, 4), np.uint8)
        a[m] = np.dstack((g, np.full(m.shape, 255)))[m]
        im = Image.fromarray(a)
        out.append(washed(im, wash) if wash else im)
    return out


if __name__ == "__main__":
    for name, (im, panes) in rooms().items():
        (OUT / name).mkdir(parents=True, exist_ok=True)
        im.save(OUT / name / "room.png")
        (OUT / name / f"{name}.json").write_text(json.dumps({"width": W, "height": H, "wash": WASH, "panes": panes}, separators=(",", ":")) + "\n", encoding="utf8")
        print(name, im.size, "pane", panes)
