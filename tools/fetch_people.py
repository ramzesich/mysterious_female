"""Downloads the people's frames from PixelLab (tools/cast.py) into assets/source/people/<name>/:
the standing pose as stand.png (turned to us: front.png, away: back.png), each animation's east frames as <animation>/<i>.png.

    python tools/fetch_people.py [name ...]      (no names: everyone not fetched yet; --all: everyone)

The download is PixelLab's ZIP of a character (no key needed), laid out as
<state>/rotations/<direction>.png and <state>/animations/<name>/<direction>/frame_NNN.png.
"""

import io
import sys
import urllib.request
import zipfile
from pathlib import Path

from cast import CAST

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "source" / "people"


def fetch(name, facing="east"):
    cid = CAST[name][0]
    req = urllib.request.Request(f"https://api.pixellab.ai/mcp/characters/{cid}/download",
                                 headers={"User-Agent": "Mozilla/5.0"})
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(req, timeout=120).read()))
    out = OUT / name
    out.mkdir(parents=True, exist_ok=True)
    clips = {}
    for entry in z.namelist():
        parts = entry.split("/")
        if len(parts) == 3 and parts[1] == "rotations" and parts[2] in (f"{facing}.png", "south.png", "north.png"):
            (out / {"south.png": "front.png", "north.png": "back.png"}.get(parts[2], "stand.png")).write_bytes(z.read(entry))
        elif len(parts) == 5 and parts[1] == "animations" and parts[3] == facing:
            clip = parts[2]
            (out / clip).mkdir(exist_ok=True)
            n = int(parts[4].split("_")[1].split(".")[0])
            (out / clip / f"{n}.png").write_bytes(z.read(entry))
            clips[clip] = max(clips.get(clip, 0), n + 1)
    return clips


# Figures whose frames are kept by hand (cut from a picture, clips not all on the character): a
# fetch would overwrite them with the character's own, so they are fetched only by name.
# (The steward's `tug` is a picture of him with his jammed trolley, made by hand from PixMiniMax:
# assets/source/people/steward-raw/README.md.)
BY_HAND = {"teppan_him", "teppan_her", "teppan_girl", "teppan_dad", "teppan_lanky", "teppan_strong", "sushi_master", "sushi_tourist", "sushi_expert", "cagneys_lady", "cagneys_gent", "anniversary", "beehive", "violinist", "go_reader", "balcony_guest", "twist", "bliss_lady", "spin_lady", "spin_man", "officer_10", "domeman", "hidegirl", "waltz", "cadet_m", "cadet_f", "scooter", "golfer", "officer_9", "capekid", "flamingo", "polisher", "filmer", "birdwatcher", "taichi_teacher", "taichi_man", "taichi_woman", "champs_fan", "champs_man", "champs_woman", "champs_tender", "conga_bowtie", "conga_yellow", "conga_dungarees", "dog", "dogowner", "steward", "viking", "technician", "sleepwalker", "kid", "roulettelady",
           # (The rail couple, 2026-12-03: her front is another try's, their `bite` cleaned: couple6-remake/.)
           "atriumwoman", "railman",
           # (Splash Academy's siege, 2026-11-27: their `throw` cut from a PixMiniMax clip, `splash_king-raw/throw2/`.)
           "splash_king", "splash_knight",
           # (The Photo Gallery's three, the buffet queue's with their plates edited out, 2026-11-26.)
           "gallery_a", "gallery_b", "gallery_e",
           # (The theatre's audience, 2026-11-19: in the one theatre seat, `assets/source/people/audience-seated/`.)
           "aud_popcorn", "aud_gent", "aud_lady", "aud_girl", "aud_granny",
           # (Champs' second seated fan, an edit of the first's frame, 2026-11-21.)
           "champs_d",
            # (The diners, the surfer, new people with no chair of their own, 2026-11-26.)
            "cucina_lady", "cucina_man", "seas_navy", "seas_white", "seas_green", "seas_burgundy", "seas_turban", "seas_burgundy2", "seas_hat", "seas_white2", "wj_guest2", "wj_burgundy2", "wj_wine2", "wj_beer2", "roulette_pair", "surfer_braids",
           # (The steward on his rounds, his push and carry cut from PixMiniMax loops, 2026-12-11: rounds-raw/cut.py.)
           "steward_rounds",
           # (The massage scene's two, 2026-11-22: frames cleaned by hand, `masseur-raw/`, `massage_guest-raw/`.)
           "masseur", "massage_guest",
           # (Her husband, 2026-11-22: one face, one pair of legs, his far leg apart, `husband-raw/make.py`.)
           "husband",
           # (Deck 8 aft's door guest in her nightgown, 2026-11-25: the generator drew a breath's puff in front of
           # her mouth in her idle; taken out, the frames' smaller pieces.)
           "swing_sunhat",
           # (La Cucina's waiter with his trolley, 2026-11-29: a picture and a clip, no character.)
           "cucina_waiter",
           # (Restaurant Reservations' clerk, 2026-11-29: the generator drew him a lectern; cut out of his side view.)
           "res_clerk",
           # (Deck 4's fill, 2026-11-30: from the approved tries, `tries-deck4/cast_deck4.py`.)
           "towel_steward", "minibar", "pj_boy", "pj_girl", "electrician", "housekeeper"}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    names = args or [n for n in CAST if n not in BY_HAND and ("--all" in sys.argv or not (OUT / n / "stand.png").exists())]
    for name in names:
        try:
            print(name, fetch(name))
        except Exception as e:          # still being drawn, most likely
            print(name, "FAILED:", e)


if __name__ == "__main__":
    main()
