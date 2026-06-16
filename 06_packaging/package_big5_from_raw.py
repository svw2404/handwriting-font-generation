from pathlib import Path
from PIL import Image
import shutil
import re


RAW_DIR = Path(r"C:\Users\user\Documents\AI\z_train\fontdiffuser-finetune\big5_outputs_raw")
OUT_DIR = Path(r"C:\Users\user\Documents\AI\final_font_dataset\Big5113590032")

EXPECTED = 8188


def extract_unicode_from_name(filename):
    match = re.search(r"U\+([0-9A-Fa-f]{4,6})", filename)
    if not match:
        return None
    return "U+" + match.group(1).upper()


def resize_and_save(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(src) as img:
        img = img.convert("RGBA")
        img = img.resize((300, 300), Image.LANCZOS)
        img.save(dst)


def main():
    if not RAW_DIR.exists():
        raise FileNotFoundError(f"Raw Big5 folder not found: {RAW_DIR}")

    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    pngs = sorted(RAW_DIR.rglob("*.png"))

    glyph_map = {}

    for f in pngs:
        unicode_name = extract_unicode_from_name(f.name)

        if unicode_name is None:
            print("Skipping invalid filename:", f.name)
            continue

        if unicode_name not in glyph_map:
            glyph_map[unicode_name] = f
        else:
            current = glyph_map[unicode_name]
            if f.stat().st_size > current.stat().st_size:
                glyph_map[unicode_name] = f

    copied = 0

    for unicode_name, src in sorted(glyph_map.items()):
        dst = OUT_DIR / f"{unicode_name}.png"
        resize_and_save(src, dst)
        copied += 1

    print("Big5 final dataset created.")
    print("Raw PNGs found:", len(pngs))
    print("Unique glyphs copied:", copied)
    print("Expected:", EXPECTED)
    print("Output:", OUT_DIR)

    if copied == EXPECTED:
        print("OK: Big5 final dataset count is correct.")
    else:
        print("CHECK: Big5 final dataset count is not 8188.")


if __name__ == "__main__":
    main()