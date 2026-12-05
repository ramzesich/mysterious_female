"""Row 89's art for the two at the plaques (deck 7, 2026-12-05): each one's walk (PixMiniMax from `stand.png`, pinned
to it as its end) and two tries of their holding pose (edit_image_pro_flash of `stand.png`), into
plaquewoman-raw/ and plaqueman-raw/ (walk/00..08.png, hold-1.png, hold-2.png, bite-a/ and bite-b/ from hold-1, pinned to it). The jobs are in README.md."""
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
PEOPLE = HERE.parent
JOBS = {
    "plaquewoman": {"walk": "7bf21f45-7a9a-420b-a2ac-a51649ebc599", "hold-1": "cb476683-4eb4-4e5f-8842-7f3e451cca0e",
                    "hold-2": "32bf3c21-e326-4215-92eb-6484bc39b03b",
                    "bite-a": "3eb50e2d-4cce-4f15-8c23-0f3c40ae0739", "bite-b": "5cab63e3-ae52-4f74-81ed-8770f082626b"},
    "plaqueman": {"walk": "bb655d53-867e-40d0-b1a7-1d686af4a0d5", "hold-1": "f03290cc-1416-4eb5-ad32-bd1df40b267c",
                  "hold-2": "2345cb80-0e50-4424-92ea-08befebf3ea8",
                  "bite-a": "f8be9bb0-217b-4963-8290-f4736acefe45", "bite-b": "f556633a-04d0-44f9-a143-89953de83e56"},
}


def get(job, i=None):
    q = f"?index={i}" if i is not None else ""
    req = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{job}/download{q}", headers={"User-Agent": "bumbusik-build"})
    return urllib.request.urlopen(req).read()


if __name__ == "__main__":
    import sys
    want = sys.argv[1:] or None
    for who, jobs in JOBS.items():
        out = PEOPLE / f"{who}-raw"
        for name, job in jobs.items():
            if want and name not in want:
                continue
            if name.startswith("walk") or name.startswith("bite"):
                (out / name).mkdir(parents=True, exist_ok=True)
                for i in range(9):
                    (out / name / f"{i:02d}.png").write_bytes(get(job, i))
            else:
                (out / f"{name}.png").write_bytes(get(job))
