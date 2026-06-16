from pathlib import Path

cp950_file = Path(r"C:\Users\user\Documents\AI\font_project\inputs\CP950.TXT")
output_file = Path(r"C:\Users\user\Documents\AI\font_project\outputs\big5_full_from_txt.txt")

EXPECTED = 13459


def is_allowed_big5_code(code):
    """
    Keep only the official Big5 ranges from the slides:

    0xA140–0xA3BF: symbols
    0xA440–0xC67E: common Chinese characters
    0xC940–0xF9DC: less common Chinese characters + 7 extensions

    Exclude:
    0x8140–0xA0FE user-defined
    0xA3C0–0xA3FE reserved
    0xC6A1–0xC8FE user-defined
    0xF9DD–0xFEFE user-defined / extra mappings
    """
    return (
        0xA140 <= code <= 0xA3BF or
        0xA440 <= code <= 0xC67E or
        0xC940 <= code <= 0xF9D5
    )


def extract_big5_from_cp950(path):
    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()

    chars = []
    seen = set()

    skipped_outside_range = 0
    skipped_duplicates = 0

    for line in lines:
        line = line.strip()

        if not line or line.startswith("#"):
            continue

        parts = line.split()

        if len(parts) < 2:
            continue

        big5_hex = parts[0]
        unicode_hex = parts[1]

        if not big5_hex.startswith("0x") or not unicode_hex.startswith("0x"):
            continue

        try:
            big5_code = int(big5_hex, 16)
            unicode_code = int(unicode_hex, 16)
        except ValueError:
            continue

        if not is_allowed_big5_code(big5_code):
            skipped_outside_range += 1
            continue

        if unicode_code == 0x0000:
            continue

        try:
            ch = chr(unicode_code)
        except ValueError:
            continue

        if ch in seen:
            skipped_duplicates += 1
            continue

        chars.append(ch)
        seen.add(ch)

    return chars, skipped_outside_range, skipped_duplicates


def main():
    chars, skipped_outside_range, skipped_duplicates = extract_big5_from_cp950(cp950_file)

    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text("\n".join(chars) + "\n", encoding="utf-8")

    print("Big5 file created:")
    print(output_file)
    print("Big5 characters:", len(chars), "/ expected", EXPECTED)
    print("Skipped outside official Big5 ranges:", skipped_outside_range)
    print("Skipped duplicate Unicode chars:", skipped_duplicates)
    print("First 20:", chars[:20])

    if len(chars) == EXPECTED:
        print("OK: Big5 count matches TA expected 13459.")
    else:
        print("CHECK: Big5 count does not match 13459.")


if __name__ == "__main__":
    main()