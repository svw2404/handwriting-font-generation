import shutil
import re
import argparse
from pathlib import Path


ROOT = Path(r"C:\Users\user\Documents\AI\svg\02-2_glyph_vector")

DEFAULT_INPUTS = {
    "MOE113590032": Path(r"C:\Users\user\Documents\AI\final_font_dataset\MOE113590032"),
    "Big5113590032": Path(r"C:\Users\user\Documents\AI\final_font_dataset\Big5113590032"),
    # Noto goes through normalization/repair before vectorization.
    "noto113590032": Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized"),
}


def extract_unicode_from_name(filename: str):
    match = re.search(r"U\+([0-9A-Fa-f]{4,6})", filename)
    if not match:
        return None
    return "U+" + match.group(1).upper()


def clean_dataset(package_name: str, input_dir: str = None):
    if input_dir is None:
        input_path = DEFAULT_INPUTS.get(package_name)
    else:
        input_path = Path(input_dir)

    if input_path is None:
        raise ValueError(f"No default input path for package: {package_name}")

    if not input_path.exists():
        raise FileNotFoundError(f"Input dataset does not exist: {input_path}")

    output_dir = ROOT / package_name / "final_dataset"

    if output_dir.exists():
        shutil.rmtree(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)

    png_files = sorted(input_path.rglob("*.png"))

    glyph_map = {}

    for file in png_files:
        unicode_name = extract_unicode_from_name(file.name)

        if unicode_name is None:
            print(f"Skipping file without Unicode name: {file.name}")
            continue

        if unicode_name not in glyph_map:
            glyph_map[unicode_name] = file
        else:
            current = glyph_map[unicode_name]

            # If duplicate exists, keep the larger file.
            if file.stat().st_size > current.stat().st_size:
                glyph_map[unicode_name] = file

    copied = 0

    for unicode_name, src in sorted(glyph_map.items()):
        dst = output_dir / f"{unicode_name}.png"
        shutil.copy2(src, dst)
        copied += 1

    print("\n======= CLEANING COMPLETE =======")
    print("Package:", package_name)
    print("Input dataset:", input_path)
    print("Input PNG count:", len(png_files))
    print("Unique glyph count:", copied)
    print("Output folder:", output_dir)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--package", required=True, help="Example: MOE113590032")
    parser.add_argument("--input-dir", default=None, help="Optional custom input folder")
    args = parser.parse_args()

    clean_dataset(args.package, args.input_dir)
