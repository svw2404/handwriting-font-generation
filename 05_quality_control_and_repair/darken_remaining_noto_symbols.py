from pathlib import Path
from PIL import Image

FILES = [
    Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized\U+1F107.png"),
    Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized\U+3135.png"),
    Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized\U+31B7.png"),
    Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized\U+FFA5.png"),
]

for path in FILES:
    if not path.exists():
        print("Missing:", path)
        continue

    with Image.open(path) as img:
        img = img.convert("RGBA")
        pixels = []

        for r, g, b, a in img.getdata():
            if a > 10 and (r < 254 or g < 254 or b < 254):
                pixels.append((0, 0, 0, a))
            else:
                pixels.append((255, 255, 255, a))

        img.putdata(pixels)
        img.save(path)

    print("Darkened:", path.name)