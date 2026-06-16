from pathlib import Path

BASE_DIR = Path(r"C:\Users\user\Documents\AI\font_project")

HANDWRITTEN_FILE = BASE_DIR / "inputs" / "0_written_newline.txt"
MOE_FILE = BASE_DIR / "inputs" / "1_MOE4808_newline.txt"
BIG5_FILE = BASE_DIR / "outputs" / "big5_full_from_txt.txt"

OUTPUT_FILE = BASE_DIR / "outputs" / "big5_missing_8188.txt"

EXPECTED = 8188


def read_chars(path):
    text = path.read_text(encoding="utf-8-sig", errors="ignore")

    chars = []
    seen = set()

    for ch in text:
        if ch.isspace():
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


def main():
    handwritten = read_chars(HANDWRITTEN_FILE)
    moe = read_chars(MOE_FILE)
    big5 = read_chars(BIG5_FILE)

    missing = ordered_difference(big5, moe, handwritten)

    OUTPUT_FILE.write_text("\n".join(missing) + "\n", encoding="utf-8")

    print("Handwritten:", len(handwritten))
    print("MOE:", len(moe))
    print("Big5:", len(big5))
    print("Big5 missing:", len(missing), "/ expected", EXPECTED)
    print("Saved to:", OUTPUT_FILE)

    if len(missing) == EXPECTED:
        print("OK: Big5 missing count matches.")
    else:
        print("CHECK: Big5 missing count does not match.")


if __name__ == "__main__":
    main()