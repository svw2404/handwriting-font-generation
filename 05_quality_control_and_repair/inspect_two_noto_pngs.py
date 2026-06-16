from pathlib import Path
from PIL import Image

files = [
    Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized\U+254C.png"),
    Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized\U+301C.png"),
]

for path in files:
    with Image.open(path) as img:
        img = img.convert("RGBA")
        pixels = list(img.getdata())

    non_white_245 = sum(1 for r, g, b, a in pixels if a > 10 and (r < 245 or g < 245 or b < 245))
    non_white_250 = sum(1 for r, g, b, a in pixels if a > 10 and (r < 250 or g < 250 or b < 250))
    non_white_254 = sum(1 for r, g, b, a in pixels if a > 10 and (r < 254 or g < 254 or b < 254))

    darkest = min(min(r, g, b) for r, g, b, a in pixels if a > 10)

    print(path.name)
    print("non-white <245:", non_white_245)
    print("non-white <250:", non_white_250)
    print("non-white <254:", non_white_254)
    print("darkest pixel:", darkest)
    print()