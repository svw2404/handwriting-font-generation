from pathlib import Path
from PIL import Image

FILES = [
    Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized\U+254C.png"),
    Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized\U+301C.png"),
]

for path in FILES:
    with Image.open(path) as img:
        img = img.convert("RGBA")
        pixels = []

        for r, g, b, a in img.getdata():
            # Darken faint strokes while keeping white background white.
            if a > 10 and (r < 254 or g < 254 or b < 254):
                pixels.append((0, 0, 0, a))
            else:
                pixels.append((255, 255, 255, a))

        img.putdata(pixels)
        img.save(path)

    print("Darkened:", path.name)