"""Step 4a's first batch of gags (2026-11-18): `assets/sprites/gags.png`, cells of 128 px, one row per
clip, and `gags.json` (each clip's cells, and where the game stands each one). From
`assets/source/her-mishaps/batch-4a/` (its README has the PixelLab ids and what was fixed by hand).
Every frame: the floor under row 120 (the world's `y` is the canvas row 121).

  door-burst    13a's door alone: shut, bursting open toward us, flat against the wall, slammed
                shut (frame 0 and 12: the world's shut door itself). The door's middle at x 40
  door-squash   13a: the same with her standing 30 px past it, slammed flat against the wall under
                the leaf, then left flat on the wall facing us; the door's middle at x 40
  door-slide    13a's end: she slides down the wall and sits (her alone; the world's shut door)
  flamingo-*    10g: off the flamingo dad's ring about 1 m back onto her bottom, walked or jumped into (../flamingo-bounce/)
  tray-ride     3: from her run frame 7 she hops onto the tray and rides it, arms wheeling; her
                middle at x 52 in frame 0. Under her the breakfast stewardess tray's own base
                (`starts/retray.py`), none in frames 0 and 1 (the world's tray lies where it is until
                she lands); `trayAt`: the base's left column in each frame
  tray-ride3, tray-ride1, tray-ride5   3: the same from her run frames 3, 1 and 5: one start each
                quarter of her stride, so that the tray is always within a short hop
  chair-collapse 7b: from her slip frame 0 the deck chair takes her behind the knees, she sits,
                it collapses flat under her; her middle at x 64, the chair's at 46
  chair-sledge  7a: sliding into the deck chair as it slides at her (frame 0: her slip frame 0, the world's chair
                flipped 18 px ahead of her middle): it trips her, she dives face first onto it, it folds flat,
                she lies on it on her belly like on a sled, arms ahead, legs up (`chair-sledge/`, cut by
                `chair-sledge/cut.py`); her middle at x 52 (`sledge.x`), the chair's at 70
  gull-flail    20: the world's gull landed on her head; she flails, breaks into a run; her middle
                at x 54
  gull-run      20: running off flailing, the gull on her head (a loop; frame 0 = flail's 8)
  door-burst-full  the same swing as door-burst in the full-colour door's own colours (the muting taken
                back out, exactly: `starts/fullcolour.py`): a "Do Not Disturb" door opening on the
                guest and shutting (the user, 2026-11-18: it vanished with its frame); built from
                `door-burst-dnd/`, the same frames with the door's "Do Not Disturb" hanger on its lever
                (2026-11-19: `assets/source/ship/dnd-hanger/swing.py`; frame 0 and 12 the shut door with it)
  sprinkler-stand  16: from her standing frame, drenched: she flinches, her hair falls flat over her
                face (frame 8: her soaked picture, `starts/sprinkler/wet-9b13cff9-...png`); her middle
                at x 64
  sprinkler-run1, -run3, -run5, -run7  16: the same from her run frames 1, 3, 5 and 7 (her middle at
                x 54 in frame 0): she stops short in two steps, ending on the soaked picture at x 64
  sprinkler-sneeze  16: soaked, a sneeze (from and back to the soaked picture)
  sprinkler-walk  16: soaked, squelching off, a walk loop on the spot (the game moves her)
  steam-fan     17: her hair frizzed by the sauna's steam into a huge puff (frame 0 and 8: her puff
                picture, `starts/steam/s17-puff.png`), she fans her face
  steam-swoon   17: from the puff picture she sways, a hand to her forehead, and sits down dazed
  flare-blink   19: singed by Teppanyaki's flare (frame 0 and 8: her soot picture,
                `starts/flare/s19-soot.png`): her face black, her hair on end, singed at the tips; a
                wisp of smoke curls up off her hair, her white eye blinks
  flare-cough   19: from and back to the soot picture, she bends and coughs out a puff of smoke
  stairs-sit    21: a funnel gull's swoop on the stairway: from her standing she sits down hard on the
                step, legs out down the flight (`stairs-bump/sit/`, cut by `stairs-bump/cut.py`)
  stairs-bump   21: one bump on her bottom in place (from and back to the sit's last picture); the
                game plays 3, 5, 7 a step, a step down at 5. Both stand on a step's corner at
                (48, 64): the left edge of column 48, row 64
  stairs-foot   21: the last two steps and off onto the roof's floor, slumped; it stands on the foot
                of the flight at (50, 100). All three face east and descend east (the game flips them)
  stairs-dazed  21's end: slumped at the foot, dizzy, her head wobbling, two butterflies circling over
                it (a loop; stood as the foot's)
  parasol-flip  22: a gull across her glide: frame 0 her glide picture with the open parasol as the game
                draws it, 1 to 3 the parasol blown inside out, 4 to 8 she looks up at it and kicks her
                legs (a loop as she drops); her feet at (56, 112), the left edge of column 56, as her
                own sprite's middle (`parasol-flip/flip/`, cut by `parasol-flip/cut.py`)
  dnd-cover     23: a "Do Not Disturb" door opened on its guest: from her standing frame a startled hop,
                both hands over her eyes, her cheek blushing (`dnd-sorry/cover/`)
  jog-bowled    9b: the jogger runs into her standing, facing him: knocked off her feet, back about 20 px and down on
                her bottom, a little bounce (frame 0: her standing frame; its last, her dazed sit's first; PixMiniMax,
                `starts/jog9/`, the generator's speed lines and specks taken out: `starts/jog9/clean.py`); her middle
                at x 84 (`jog.x`)
  jog-spin1..7   9a: head on into the jogger, both running: from her run frame 1, 3, 5 or 7 (one each quarter of her
                stride) she is spun round like a top, through her front and back, and sits (her dazed sit's first
                frame); the generator's streaks were across her in frame 2 (and 3 from frame 1): left out. Her middle
                at x 72, at the end 64 (`jog.spin`). `jog-spin-stand`: the same from her standing frame (not
                running; the stage light's 12a too)
  jog-shoved    9c: he runs into her back: she pitches forward, stumbles bent over, dives and lands flat on her
                belly (her dazed lie's first frame, the last frame 2 px lower as the game draws her lying); her middle
                at x 36, at the end 86 (`jog.shove`)
  ball-back*, ball-front*   14a, 14b: a basketball in her face or on the back of her head: stiff as a plank she tips
                over backward onto her back (14a) or forward onto her face (14b), from her standing frame (`-stand`) or
                her run frame 1, 3, 5 or 7, PixMiniMax pinned to a redrawn picture of her lying flat
                (`starts/ball14/`, its README); `-lie`: lying so, her dazed lie's butterflies over her head (a loop).
                Her middle at x 92 (14a) or 36 (14b) (`ball.back`, `ball.front`); a run's clip ends further on, and
                the lying loop is set `ball.dx[way][clip]` on
  dnd-tiptoe    23: off on tiptoe, her hands over her eyes, two tiny steps (a loop; frame 0 = cover's 8;
                `dnd-sorry/tiptoe/`, cut by `dnd-sorry/cut.py`). Both: her middle at x 64 (`dnd.x`)

The door's clips keep their colours (the world's muted shut door is not on the palette, and the
leaf is drawn in its colours): only her pixels are put on the palette there.

python tools/build_gags.py"""
import json
from pathlib import Path
from PIL import Image
import epaulettes
from palettize import palettize, blouse_grey, water_blue

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "her-mishaps" / "batch-4a"
CELL, COLS = 128, 17          # (17: a clip of 17 frames, 9c; one longer than a row ran off the sheet)
CLIPS = [("door-burst", 13), ("door-squash", 13), ("door-slide", 9), ("flamingo-walk", 8), ("flamingo-jump", 9), ("tray-ride", 9), ("tray-ride3", 9), ("tray-ride1", 9), ("tray-ride5", 9),
         ("chair-collapse", 9), ("chair-sledge", 13), ("gull-flail", 9), ("gull-run", 9), ("door-burst-full", 13),
         ("sprinkler-stand", 9), ("sprinkler-run1", 9), ("sprinkler-run3", 9), ("sprinkler-run5", 9), ("sprinkler-run7", 9),
         ("sprinkler-sneeze", 9), ("sprinkler-walk", 9), ("steam-fan", 9), ("steam-swoon", 9),
         ("flare-blink", 9), ("flare-cough", 9), ("stairs-sit", 6), ("stairs-bump", 9), ("stairs-foot", 7), ("stairs-dazed", 8),
         ("parasol-flip", 9), ("dnd-cover", 9), ("dnd-tiptoe", 9), ("jog-bowled", 13),
         ("jog-spin1", 11), ("jog-spin3", 12), ("jog-spin5", 12), ("jog-spin7", 12), ("jog-shoved", 17), ("jog-spin-stand", 13)]
CLIPS += [(f"ball-{w}{n}", 9) for w in ("back", "front") for n in ("-stand", "1", "3", "5", "7")]
CLIPS += [("ball-back-lie", 5), ("ball-front-lie", 5)]
# (Gags 7a's and 21's to 23's frames are cut from the generator's in a folder of their own.)
PATH = {"stairs-sit": "stairs-bump/sit", "stairs-bump": "stairs-bump/bump", "stairs-foot": "stairs-bump/foot", "stairs-dazed": "stairs-bump/dazed",
        "parasol-flip": "parasol-flip/flip", "dnd-cover": "dnd-sorry/cover", "dnd-tiptoe": "dnd-sorry/tiptoe",
        "door-burst-full": "door-burst-dnd",
        # (The swinging door's own frames mended, its leaf onto the shut door's colours and its holes filled: the user,
        # 2026-12-10, "the door changing pixel colors between frames"; batch-4a/mend_door.py.)
        "door-burst": "door-burst-mended",
        # (13a's end with her own face, its closing frames steadied, her sit 2 px lower: the user, 2026-12-10, "The only issue I
        # have with the squash frames is her face"; batch-4a/mend_13a.py.)
        "door-squash": "door-squash-own", "door-slide": "door-slide-own",
        # (10g: her bounce off the flamingo dad's ring, about 1 m back; walked into, or a jump into him: ../flamingo-bounce/.)
        "flamingo-walk": "../flamingo-bounce/walk", "flamingo-jump": "../flamingo-bounce/jump"}
DOOR = {"door-burst", "door-squash", "door-burst-full"}
# (19's soot: its greys fall on the palette's two cool, greenish greys, and her face read as green; they
# go on the charcoal greys of her hair's own family instead. No other colour of hers falls there.)
SOOT = {(49, 54, 56): (62, 53, 70), (55, 78, 74): (98, 85, 101)}


def frame(clip, i):
    im = Image.open(SRC / PATH.get(clip, clip) / f"{i}.png").convert("RGBA")
    if clip == "door-slide":
        # (Her flattened picture's canvas is 96 px: set beside the door as the squash's last frame.)
        c = Image.new("RGBA", (CELL, CELL))
        c.alpha_composite(im, (33, 40))
        im = c
    if clip.startswith("door-squash") and i == 1:
        # (Her own sprite is shown until the leaf covers her, frame 2: she is taken out of frame 1, the
        # leaf ending at column 56 and she starting at 59.)
        px = im.load()
        for y in range(CELL):
            for x in range(57, CELL):
                px[x, y] = (0, 0, 0, 0)
    if clip in DOOR:
        shut = Image.open(SRC / ("door-burst-full" if clip == "door-burst-full" else "door-burst") / "0.png").convert("RGBA")
        keep = set(p[:3] for p in shut.getdata() if p[3]) | {(233, 223, 204)}
        pal = palettize(im)
        a, b = im.load(), pal.load()
        for y in range(CELL):
            for x in range(CELL):
                if a[x, y][3] and a[x, y][:3] not in keep:
                    a[x, y] = b[x, y]
        return blouse_grey(im)
    # (Her blouse's sky blue grey-blue, as in her sheets: `blouse_grey`.)
    # (On the wet gag's clips the water on her keeps its blue, told from the blouse's by its tint: `water_blue`,
    # the user, 2026-11-23.)
    pal = blouse_grey(palettize(im, SOOT if clip.startswith("flare-") else None))
    return water_blue(im, pal) if clip.startswith("sprinkler-") else pal


def main():
    sheet = Image.new("RGBA", (CELL * COLS, CELL * len(CLIPS)))
    anims = {}
    for r, (clip, n) in enumerate(CLIPS):
        assert n <= COLS, (clip, n, COLS)
        anims[clip] = []
        for i in range(n):
            sheet.alpha_composite(frame(clip, i), (i * CELL, r * CELL))
            anims[clip].append(r * COLS + i)
    out = ROOT / "assets" / "sprites" / "gags.png"
    sheet.save(out)
    # (10g's frames' middles, her pixels' mean, [x, y] in each cell: the game slides her picture between them, so that her
    # flight off his ring is continuous on the screen, not a jump each frame: the user, 2026-12-10, "the flight is too fast.
    # The change of pace is too contrasting".)
    def middles(clip):
        pts = []
        for i in anims[clip]:
            cell = sheet.crop((i % COLS * CELL, i // COLS * CELL, i % COLS * CELL + CELL, i // COLS * CELL + CELL))
            px = cell.load()
            xs = [(x, y) for y in range(CELL) for x in range(CELL) if px[x, y][3]]
            # (and her lowest row: a jump into him meets her own feet's height in the air.)
            pts.append([round(sum(x for x, _ in xs) / len(xs), 1), round(sum(y for _, y in xs) / len(xs), 1), max(y for _, y in xs)])
        return pts
    meta = {"cell": CELL, "floor": 121, "anims": anims,
            "door": {"x": 40, "her": 30, "zone": [22, 38]},
            "tray": {"x": 52, "clips": {"7": {"key": "tray-ride", "toe": 8, "trayAt": [62, 62, 64, 60, 57, 55, 53, 51, 49]},
                                        "3": {"key": "tray-ride3", "toe": 6, "trayAt": [60, 60, 62, 60, 59, 58, 57, 56, 55]},
                                        "1": {"key": "tray-ride1", "toe": 12, "trayAt": [66, 64, 63, 61, 59, 58, 56, 54, 53]},
                                        "5": {"key": "tray-ride5", "toe": 13, "trayAt": [67, 67, 67, 67, 66, 64, 62, 59, 57]}}},
            "chair": {"x": 64, "chair": 46},
            "sledge": {"x": 52, "chair": 70},
            "gull": {"x": 54},
            "sprinkler": {"x": 64, "run": 54},
            "steam": {"x": 64},
            "flare": {"x": 64},
            "stairs": {"corner": [48, 64], "foot": [50, 100]},
            "parasol": {"feet": [56, 112]},
            "dnd": {"x": 64},
            # (10g: his middle in her bounce's frames, so she meets his ring's front; the frame she is thrown at, when his
            # ring bobs.)
            "flamingo": {"walk": {"his": 131, "thrown": 1, "mid": middles("flamingo-walk")},
                         "jump": {"his": 132, "thrown": 0, "mid": middles("flamingo-jump")}},
            "jog": {"x": 84, "spin": [72, 64], "shove": [36, 86]},
            "ball": {"back": [92, 92], "front": [36, 36], "dx": {"back": {"-stand": 0, "1": 1, "3": 5, "5": 13, "7": 7}, "front": {"-stand": 0, "1": 8, "3": 12, "5": 20, "7": 14}}}}
    (ROOT / "assets" / "sprites" / "gags.json").write_text(json.dumps(meta))
    print(out, sheet.size)


if __name__ == "__main__":
    main()
    epaulettes.apply("gags")                  # (her navy epaulettes, and the stray pink pixels gone)
