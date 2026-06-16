from pathlib import Path
from PIL import Image


FINAL_DIR = Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032")

SPACE_CODEPOINTS = [
    0x0020,
    0x00A0,
    0x2002,
    0x2003,
]

FINAL_DIR.mkdir(parents=True, exist_ok=True)

for cp in SPACE_CODEPOINTS:
    filename = f"U+{cp:04X}.png"
    out_path = FINAL_DIR / filename

    if out_path.exists():
        print("Already exists:", filename)
        continue

    img = Image.new("RGBA", (300, 300), (255, 255, 255, 255))
    img.save(out_path)

    print("Created blank:", filename)

print()
print("Final Noto PNG count:", len(list(FINAL_DIR.rglob("*.png"))))