from pathlib import Path


BASE_DIR = Path(r"C:\Users\user\Documents\AI\font_project")

INPUT_DIR = BASE_DIR / "inputs"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

HANDWRITTEN_FILE = INPUT_DIR / "0_written_newline.txt"
MOE_FILE = INPUT_DIR / "1_MOE4808_newline.txt"
CP950_FILE = INPUT_DIR / "CP950.TXT"

BIG5_FULL_OUTPUT = OUTPUT_DIR / "big5_full.txt"
BIG5_MISSING_OUTPUT = OUTPUT_DIR / "big5_missing_8188.txt"

EXPECTED_BIG5_FULL = 13459
EXPECTED_BIG5_MISSING = 8188


def read_chars_from_txt(path):
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    text = path.read_text(encoding="utf-8-sig", errors="ignore")

    chars = []
    seen = set()

    for ch in text:
        if ch in seen:
            continue

        if ch.isspace():
            continue

        # Skip common separators / table symbols
        if ch in {",", ".", ";", ":", "|", "\t"}:
            continue

        chars.append(ch)
        seen.add(ch)

    return chars


def extract_big5_from_cp950(path):
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()

    chars = []
    seen = set()

    for line in lines:
        line = line.strip()

        if not line:
            continue

        if line.startswith("#"):
            continue

        parts = line.split()

        if len(parts) < 2:
            continue

        big5_hex = parts[0]
        unicode_hex = parts[1]

        if not big5_hex.startswith("0x"):
            continue

        if not unicode_hex.startswith("0x"):
            continue

        try:
            big5_code = int(big5_hex, 16)
            unicode_code = int(unicode_hex, 16)
        except ValueError:
            continue

        # Big5 Chinese/symbol range starts from 0xA140
        if big5_code < 0xA140:
            continue

        try:
            ch = chr(unicode_code)
        except ValueError:
            continue

        if ch not in seen:
            chars.append(ch)
            seen.add(ch)

    return chars


def ordered_difference(base, *remove_lists):
    remove_set = set()

    for lst in remove_lists:
        remove_set.update(lst)

    result = []
    seen = set()

    for ch in base:
        if ch not in remove_set and ch not in seen:
            result.append(ch)
            seen.add(ch)

    return result


def write_chars(chars, path):
    path.write_text("\n".join(chars) + "\n", encoding="utf-8")


def main():
    handwritten = read_chars_from_txt(HANDWRITTEN_FILE)
    moe = read_chars_from_txt(MOE_FILE)
    big5 = extract_big5_from_cp950(CP950_FILE)

    big5_missing = ordered_difference(big5, moe, handwritten)

    write_chars(big5, BIG5_FULL_OUTPUT)
    write_chars(big5_missing, BIG5_MISSING_OUTPUT)

    print("Handwritten unique:", len(handwritten))
    print("MOE full:", len(moe))
    print("Big5 full:", len(big5), "/ expected", EXPECTED_BIG5_FULL)
    print("Big5 missing:", len(big5_missing), "/ expected", EXPECTED_BIG5_MISSING)
    print()
    print("Big5 full saved to:")
    print(BIG5_FULL_OUTPUT)
    print()
    print("Big5 missing list saved to:")
    print(BIG5_MISSING_OUTPUT)

    if len(big5_missing) == EXPECTED_BIG5_MISSING:
        print()
        print("OK: Big5 missing count matches TA expected count.")
    else:
        print()
        print("CHECK: Big5 missing count does not match 8188.")
        print("Check 0_written_newline.txt, 1_MOE4808_newline.txt, or CP950.TXT.")


if __name__ == "__main__":
    main()