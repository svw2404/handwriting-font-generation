from pathlib import Path
import shutil
import re


SRC_DIR = Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032")
OUT_DIR = Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized")


def extract_codepoint(filename):
    match = re.search(r"U\+([0-9A-Fa-f]{1,6})", filename)

    if not match:
        return None

    return int(match.group(1), 16)


def main():
    if not SRC_DIR.exists():
        raise FileNotFoundError(SRC_DIR)

    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    copied = 0
    skipped = 0
    duplicates = 0
    seen = set()

    for file in sorted(SRC_DIR.rglob("*.png")):
        cp = extract_codepoint(file.name)

        if cp is None:
            skipped += 1
            print("Skipping invalid filename:", file.name)
            continue

        normalized_name = f"U+{cp:04X}.png"
        dst = OUT_DIR / normalized_name

        if cp in seen:
            duplicates += 1
            continue

        shutil.copy2(file, dst)
        seen.add(cp)
        copied += 1

    print("Normalization complete.")
    print("Source:", SRC_DIR)
    print("Output:", OUT_DIR)
    print("Copied:", copied)
    print("Skipped:", skipped)
    print("Duplicates:", duplicates)


if __name__ == "__main__":
    main()