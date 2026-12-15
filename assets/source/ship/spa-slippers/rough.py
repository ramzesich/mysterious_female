"""The slippers' roughs at their true size beside her (her shoe is 9 px): a pair side on, toes right, for edit_image_pro_flash."""
from pathlib import Path
from PIL import Image
T = Path(__file__).resolve().parent / "tries"
C = {"#": (46, 34, 47), "w": (255, 255, 255), "l": (226, 230, 224), "g": (190, 200, 194), "s": (155, 171, 178), "d": (98, 85, 101)}
ONE = ["......####..",
       ".....#wwww#.",
       "....#wwwwlw#",
       "####dwwwlwl#",
       "#gggdwlwlwl#",
       "#ssssssssss#",
       "############"]
def lay(im, x, y):
    for j, r in enumerate(ONE):
        for i, c in enumerate(r):
            if c != ".": im.putpixel((x + i, y + j), C[c] + (255,))
im = Image.new("RGBA", (24, 16)); lay(im, 9, 8); lay(im, 3, 8); im.save(T / "rough-side.png")
