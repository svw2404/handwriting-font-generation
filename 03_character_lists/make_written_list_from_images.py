from pathlib import Path
import re


handwritten_dir = Path(r"C:\Users\user\Documents\AI\svg\02-1_crop_paper\my_font")
output_file = Path(r"C:\Users\user\Documents\AI\font_project\inputs\0_written_newline.txt")

image_exts = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tif", ".tiff"}

chars = []
seen = set()


def char_from_filename(file: Path):
    name = file.stem

    # Case 1: filename like U+4E00 or U_4E00
    match = re.search(r"U\+([0-9A-Fa-f]{4,6})", name)
    if match:
        return chr(int(match.group(1), 16))

    match = re.search(r"U_([0-9A-Fa-f]{4,6})", name)
    if match:
        return chr(int(match.group(1), 16))

    # Case 2: filename contains unicode hex like 4E00
    match = re.search(r"([0-9A-Fa-f]{4,6})", name)
    if match:
        try:
            return chr(int(match.group(1), 16))
        except ValueError:
            return None

    # Case 3: filename itself is one Chinese character
    if len(name) == 1:
        return name

    return None


for file in handwritten_dir.rglob("*"):
    if file.is_file() and file.suffix.lower() in image_exts:
        ch = char_from_filename(file)

        if ch is None:
            continue

        if ch not in seen:
            chars.append(ch)
            seen.add(ch)

output_file.write_text("\n".join(chars) + "\n", encoding="utf-8")

print("Written character list created:")
print(output_file)
print("Unique handwritten chars:", len(chars))
print("First 20:", chars[:20])