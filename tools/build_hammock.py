"""The boat walkway's hammock (plan-the-rest §7f, row H; the user, 2026-12-06): a striped canvas hammock at the
walkway's forward end (CY), its forward end tied inside the walkway behind the hull's outer wall, its aft end on a strap
from the ceiling (CW); E at it, she gets in and reads her books there as at the armchairs (DC, DE: her head at the forward
end, half sitting, her knees up; DG with the user's own touches, `assets/source/things/hammock/de/dg-by-hand.png`, read
only). Every picture approved in the chat (`assets/source/things/hammock/README.md` has the jobs).

- `assets/ship/hammock/hammock.png`: the empty hammock as it hangs (`cy.png`), less its columns forward of the recess's
  edge (behind the outer wall: the wall is opaque, so they are simply not drawn).
- `assets/ship/hammock/clips.png` (160 x 96 frames, eight to a row): getting in (`in`, 15: her standing frame over the
  empty hammock to DG) and getting out (`out`, 15: DG to her standing frame), cut by `clips/cut.py`; the canvas is in
  them, the railing, the strap and the outer wall are the game's.
- `assets/ship/hammock/hammock.json`: where each picture stands from the recess's edge (x) and the walkway's floor (y),
  the strap's column and ring, and which frames are her sitting down, the book opening and her getting up.

    python tools/build_hammock.py"""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "things" / "hammock"
OUT = ROOT / "assets" / "ship" / "hammock"
W, H, COLS = 160, 96, 8
CROP_X, CROP_Y = -30, -90           # the clips' canvas from the recess's edge and the floor (clips/start.py: edge x 30, floor row 90)
INSIDE = 12                          # the hammock's forward ring this far forward of the edge (docs/part-11-round-3/deck7/h_cy.py)
RING = (10, 8)                       # cy.png's forward ring
LOW = 20                             # its lowest row this far over the floor
STRAP_C = (74, 84, 98)
HER_AT = 43 + 42                     # her middle in the clips' canvas as she stands (clips/start.py: her cell's left 43)


def pack(frames):
    rows = (len(frames) + COLS - 1) // COLS
    sheet = Image.new("RGBA", (W * COLS, H * rows), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, ((i % COLS) * W, (i // COLS) * H))
    return sheet


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cy = Image.open(SRC / "cy.png").convert("RGBA")
    box = cy.getchannel("A").getbbox()
    left = -INSIDE - RING[0]                       # cy.png's left from the edge
    cut = -left                                    # its columns forward of the edge
    piece = cy.crop((cut, 0, cy.width, box[3]))
    piece.save(OUT / "hammock.png")
    top = -LOW - box[3]                            # its top over the floor
    # the strap: its columns and ring as the clips' set has them
    st = Image.open(SRC / "clips" / "set.png").convert("RGB")
    cols = [x for x in range(st.width) if st.getpixel((x, 5)) == STRAP_C]
    ring = max(y for y in range(st.height) if st.getpixel((cols[0], y)) == STRAP_C)
    frames = []
    clips = {}
    for name in ("in", "out"):
        fs = sorted((SRC / "clips" / "cut" / name).glob("*.png"), key=lambda q: int(q.stem))
        clips[name] = list(range(len(frames), len(frames) + len(fs)))
        frames += [Image.open(f).convert("RGBA") for f in fs]
    for f in frames:
        assert f.size == (W, H)
    pack(frames).save(OUT / "clips.png")
    i, o = clips["in"], clips["out"]
    meta = {
        "piece": {"x": 0, "y": top, "w": piece.width, "h": piece.height},       # (from the edge: its first column is the edge's)
        "strap": {"x": cols[0] + CROP_X, "w": len(cols), "ring": ring + CROP_Y},
        "clip": {"x": CROP_X, "y": CROP_Y, "w": W, "h": H, "her": HER_AT + CROP_X},
        # (in: 0 her standing, 1-5 she sits back and lies, 5 held while she chooses, 6-14 the book comes up and opens, 14
        # the user's DG; out: 0 DG, 1-5 the book closes, 6 lying with none, 6-14 she sits up and stands)
        "sit": i[:6], "open": i[6:], "up": o[6:],
    }
    (OUT / "hammock.json").write_text(json.dumps(meta, indent=1), encoding="utf8")
    print("piece", piece.size, "top", top, "strap", meta["strap"], "frames", len(frames))


if __name__ == "__main__":
    main()
    import epaulettes                      # (her navy epaulettes: tools/epaulettes.py)
    epaulettes.scenes("assets/ship/hammock/clips.png")
