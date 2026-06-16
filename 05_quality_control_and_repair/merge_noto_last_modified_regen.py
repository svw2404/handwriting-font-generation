from pathlib import Path
from PIL import Image
import re


SRC_DIR = Path(r"C:\Users\user\Documents\AI\z_train\fontdiffuser-finetune\noto_last_modified_visible_resized")
DST_DIR = Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized")


def extract_cp(filename):
    m = re.search(r"U\+([0-9A-Fa-f]{1,6})", filename)
    return int(m.group(1), 16) if m else None


def main():
    if not SRC_DIR.exists():
        raise FileNotFoundError(f"Source folder not found: {SRC_DIR}")

    if not DST_DIR.exists():
        raise FileNotFoundError(f"Destination folder not found: {DST_DIR}")

    pngs = sorted(SRC_DIR.rglob("*.png"))

    replaced = 0
    skipped = 0

    for src in pngs:
        cp = extract_cp(src.name)

        if cp is None:
            print("Skipping invalid filename:", src.name)
            skipped += 1
            continue

        dst = DST_DIR / f"U+{cp:04X}.png"

        with Image.open(src) as img:
            img = img.convert("RGBA")
            img = img.resize((300, 300), Image.LANCZOS)
            img.save(dst)

        print("Merged regenerated AI glyph:", dst.name)
        replaced += 1

    print()
    print("Merge complete.")
    print("Source PNGs:", len(pngs))
    print("Replaced:", replaced)
    print("Skipped:", skipped)
    print("Destination:", DST_DIR)


if __name__ == "__main__":
    main()