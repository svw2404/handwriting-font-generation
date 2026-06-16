import argparse
import re
from pathlib import Path
from collections import defaultdict


ROOT = Path(r"C:\Users\user\Documents\AI\svg\02-2_glyph_vector")


def extract_unicode_from_name(filename: str):
    match = re.search(r"U\+([0-9A-Fa-f]{4,6})", filename)
    if not match:
        return None
    return "U+" + match.group(1).upper()


def check_duplicates(package_name: str):
    input_dir = ROOT / package_name / "final_dataset"

    if not input_dir.exists():
        raise FileNotFoundError(f"final_dataset not found: {input_dir}")

    glyphs = defaultdict(list)

    for file in input_dir.glob("*.png"):
        unicode_name = extract_unicode_from_name(file.name)

        if unicode_name:
            glyphs[unicode_name].append(file)

    duplicates = {k: v for k, v in glyphs.items() if len(v) > 1}

    print("\n======= DUPLICATE CHECK =======")
    print("Package:", package_name)
    print("Glyph count:", len(glyphs))
    print("Duplicate groups:", len(duplicates))

    if duplicates:
        for unicode_name, files in duplicates.items():
            print(unicode_name, "=>", [f.name for f in files])
    else:
        print("OK: no duplicates found.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--package", required=True)
    args = parser.parse_args()

    check_duplicates(args.package)