"""The conga kids' folders for tools/build_people.py: `conga_<name>/stand.png` (the conga pose, as they always stand in the
line), `front.png` and `back.png` (their rotations: the turn's middle, the tangerine shared with their backs to us), and
`conga/0..7.png` (their step, `clips/<name>-step-1`, its pinned last frame left out)."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).parent
PEOPLE = HERE.parent
POSE = {"bowtie": "bowtie-1", "yellow": "yellow-1", "dungarees": "dungarees-2"}
for n, pose in POSE.items():
    out = PEOPLE / f"conga_{n}"
    (out / "conga").mkdir(parents=True, exist_ok=True)
    Image.open(HERE / "pose" / f"{pose}.png").save(out / "stand.png")
    Image.open(HERE / n / "Idle" / "rotations" / "south.png").save(out / "front.png")
    Image.open(HERE / n / "Idle" / "rotations" / "north.png").save(out / "back.png")
    for i in range(8):
        Image.open(HERE / "clips" / f"{n}-step-1" / f"{i:02d}.png").save(out / "conga" / f"{i}.png")
    print(out.name)
