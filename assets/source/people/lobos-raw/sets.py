"""Los Lobos' bartender (12AT) behind the game's own counter on magenta (the drink is green): set.png, 128 x 128, the floor's line row 124, room x = canvas x + 16.
He stands 10 px up, his middle at x 50; the blender's place is x 76."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parents[3]; sys.path[:0] = [str(R / "tools")]
from PIL import Image
import build_restaurants as br
G, OFF, FLOOR, TOP = (230, 0, 230), 16, 124, 86        # (TOP: the counter's first row in the room's picture)
def counter():
    """The counter and its stools, full colours, rows TOP to the floor, the room's x 40 to 105."""
    return br.lobos().convert("RGBA").crop((40, TOP, 105, 128))
def put(him, at=50, up=10):
    im = Image.new("RGBA", (128, 128), (*G, 255)); im.alpha_composite(him, (at - 32, FLOOR + 1 - 62 - up)); im.paste(counter(), (40 - OFF, FLOOR - 42)); im.paste((*G, 255), (0, FLOOR, 128, 128)); return im
if __name__ == "__main__":
    put(Image.open(H / "tries/A-south.png").convert("RGBA")).convert("RGB").save(H / "set.png"); Image.open(H / "set.png").resize((768, 768), 0).save(H / "tries/set-big.png")
