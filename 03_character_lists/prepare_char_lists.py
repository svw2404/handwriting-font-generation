from pathlib import Path
from typing import List
from fontTools.ttLib import TTFont


# =========================
# CONFIG
# =========================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_DIR = BASE_DIR / "inputs"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

HANDWRITTEN_FILE = INPUT_DIR / "0_written_newline.txt"
MOE_FILE = INPUT_DIR / "1_MOE4808_newline.txt"
CP950_FILE = INPUT_DIR / "CP950.TXT"
NOTO_TTF_FILE = INPUT_DIR / "NotoSansTC-ExtraLight.ttf"

# Use the filenames referenced by the downstream packaging and generation scripts.
SIMPLE_OUTPUT = OUTPUT_DIR / "simple_moe_missing.txt"
MEDIUM_OUTPUT = OUTPUT_DIR / "big5_missing_8188.txt"
STRONG_OUTPUT = OUTPUT_DIR / "noto_missing_6595.txt"

BIG5_FULL_OUTPUT = OUTPUT_DIR / "big5_full_from_txt.txt"
NOTO_FULL_OUTPUT = OUTPUT_DIR / "noto_full.txt"


# TA EXPECTED COUNTS
EXPECTED_HANDWRITTEN_UNIQUE = 2830
EXPECTED_MOE_TOTAL = 4808
EXPECTED_BIG5_TOTAL = 13459
EXPECTED_NOTO_TOTAL = 20745

EXPECTED_SIMPLE = 3296
EXPECTED_MEDIUM = 8188
EXPECTED_STRONG = 6595


# =========================
# HELPER FUNCTIONS
# =========================

def read_char_file(path: Path) -> List[str]:
    """
    Reads a character file.
    Supports:
    - one character per line
    - multiple characters in a line
    Removes empty lines and duplicates while preserving order.
    """
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    text = path.read_text(encoding="utf-8-sig")

    chars = []
    seen = set()

    for line in text.splitlines():
        line = line.strip()

        if not line:
            continue

        for ch in line:
            if ch.isspace():
                continue

            if ch not in seen:
                chars.append(ch)
                seen.add(ch)

    return chars


def write_char_file(chars: List[str], path: Path) -> None:
    """
    Writes one character per line.
    """
    path.write_text("\n".join(chars) + "\n", encoding="utf-8")


def write_legacy_compatibility_outputs(named_outputs) -> None:
    for path, chars in named_outputs.items():
        write_char_file(chars, path)


def ordered_difference(base: List[str], *remove_lists: List[str]) -> List[str]:
    """
    Keeps characters from base that do NOT appear in any remove list.
    Preserves original order from base.
    """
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


def extract_big5_from_cp950(path: Path) -> List[str]:
    """
    Extracts Big5 characters from CP950.TXT.

    Expected CP950 format examples:
    0xA140  0x3000  #IDEOGRAPHIC SPACE
    0xA141  0xFF0C  #FULLWIDTH COMMA

    We keep rows where Big5 code >= 0xA140.
    Then we convert Unicode codepoints to characters.
    """
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    chars = []
    seen = set()

    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()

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

        if not big5_hex.startswith("0x") or not unicode_hex.startswith("0x"):
            continue

        try:
            big5_code = int(big5_hex, 16)
            unicode_code = int(unicode_hex, 16)
        except ValueError:
            continue

        if big5_code < 0xA140:
            continue

        # Skip invalid/null control characters
        if unicode_code == 0x0000:
            continue

        try:
            ch = chr(unicode_code)
        except ValueError:
            continue

        if ch not in seen:
            chars.append(ch)
            seen.add(ch)

    return chars


def extract_chars_from_ttf(path: Path) -> List[str]:
    """
    Extracts Unicode characters supported by a TTF font.
    """
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    font = TTFont(str(path))

    codepoints = set()

    for table in font["cmap"].tables:
        if table.isUnicode():
            codepoints.update(table.cmap.keys())

    chars = []

    for cp in sorted(codepoints):
        # Skip control characters
        if cp < 0x20:
            continue

        try:
            ch = chr(cp)
        except ValueError:
            continue

        chars.append(ch)

    return chars


def print_check(name: str, actual: int, expected=None) -> None:
    if expected is None:
        print(f"{name}: {actual}")
        return

    status = "OK" if actual == expected else "CHECK"
    print(f"{name}: {actual} / expected {expected} [{status}]")


# =========================
# MAIN
# =========================

def main():
    print("Preparing character lists...")
    print()

    # 1. Read handwritten list
    handwritten = read_char_file(HANDWRITTEN_FILE)

    # 2. Read MOE list
    moe = read_char_file(MOE_FILE)

    # 3. Extract Big5 from CP950.TXT
    big5 = extract_big5_from_cp950(CP950_FILE)

    # 4. Extract Noto Sans TC from TTF
    noto = extract_chars_from_ttf(NOTO_TTF_FILE)

    # Save full extracted lists
    write_char_file(big5, BIG5_FULL_OUTPUT)
    write_char_file(noto, NOTO_FULL_OUTPUT)

    print("Full list counts:")
    print_check("Handwritten unique", len(handwritten), EXPECTED_HANDWRITTEN_UNIQUE)
    print_check("MOE full", len(moe), EXPECTED_MOE_TOTAL)
    print_check("Big5 full", len(big5), EXPECTED_BIG5_TOTAL)
    print_check("Noto full", len(noto), EXPECTED_NOTO_TOTAL)
    print()

    # 5. Compute missing sets
    simple_moe_missing = ordered_difference(moe, handwritten)

    medium_big5_missing = ordered_difference(
        big5,
        moe,
        handwritten
    )

    strong_noto_missing = ordered_difference(
        noto,
        big5,
        moe,
        handwritten
    )

    # 6. Write missing lists
    write_char_file(simple_moe_missing, SIMPLE_OUTPUT)
    write_char_file(medium_big5_missing, MEDIUM_OUTPUT)
    write_char_file(strong_noto_missing, STRONG_OUTPUT)

    # Keep the earlier filenames as compatibility aliases for older notes/scripts.
    write_legacy_compatibility_outputs(
        {
            OUTPUT_DIR / "2_big5_full.txt": big5,
            OUTPUT_DIR / "3_noto_full.txt": noto,
            OUTPUT_DIR / "medium_big5_missing.txt": medium_big5_missing,
            OUTPUT_DIR / "strong_noto_missing.txt": strong_noto_missing,
        }
    )

    print("Missing generation counts:")
    print_check("Simple / MOE missing", len(simple_moe_missing), EXPECTED_SIMPLE)
    print_check("Medium / Big5 missing", len(medium_big5_missing), EXPECTED_MEDIUM)
    print_check("Strong / Noto missing", len(strong_noto_missing), EXPECTED_STRONG)
    print()

    print("Output files created:")
    print(SIMPLE_OUTPUT)
    print(MEDIUM_OUTPUT)
    print(STRONG_OUTPUT)
    print()
    print("Done.")


if __name__ == "__main__":
    main()
