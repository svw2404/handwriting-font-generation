from pathlib import Path
import re


LIST_FILE = Path(r"C:\Users\user\Documents\AI\font_project\outputs\noto_missing_6595.txt")
FINAL_DIR = Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032")


def read_chars(path):
    chars = []
    seen = set()

    text = path.read_text(encoding="utf-8-sig", errors="ignore")

    for line in text.splitlines():
        if line == "":
            continue

        ch = line[0]

        if ch not in seen:
            chars.append(ch)
            seen.add(ch)

    return chars


def extract_unicode_from_filename(filename):
    # Accept U+20, U+A8, U+00A8, U+3106C, etc.
    match = re.search(r"U\+([0-9A-Fa-f]{1,6})", filename)

    if not match:
        return None

    return int(match.group(1), 16)


def collect_codepoints(folder):
    cps = set()

    for file in folder.rglob("*.png"):
        cp = extract_unicode_from_filename(file.name)

        if cp is not None:
            cps.add(cp)

    return cps


def main():
    chars = read_chars(LIST_FILE)
    expected_cps = [ord(ch) for ch in chars]
    generated_cps = collect_codepoints(FINAL_DIR)

    missing = [cp for cp in expected_cps if cp not in generated_cps]

    print("Expected chars:", len(expected_cps))
    print("Generated files:", len(list(FINAL_DIR.rglob('*.png'))))
    print("Recognized generated codepoints:", len(generated_cps))
    print("Missing:", len(missing))
    print()

    for cp in missing:
        print(f"U+{cp:04X}", repr(chr(cp)))


if __name__ == "__main__":
    main()