from pathlib import Path
import os


REPO_ROOT = Path(__file__).resolve().parent.parent
INPUT_DIR = Path(os.environ.get("HANDWRITING_FONT_INPUT_DIR", REPO_ROOT / "inputs"))
OUTPUT_DIR = Path(os.environ.get("HANDWRITING_FONT_OUTPUT_DIR", REPO_ROOT / "outputs"))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

HANDWRITTEN_FILE = INPUT_DIR / "0_written_newline.txt"
MOE_FILE = INPUT_DIR / "1_MOE4808_newline.txt"
BIG5_CANDIDATES = [
    OUTPUT_DIR / "big5_full_from_txt.txt",
    OUTPUT_DIR / "2_big5_full.txt",
]
NOTO_CANDIDATES = [
    OUTPUT_DIR / "noto_full.txt",
    OUTPUT_DIR / "3_noto_full.txt",
]
OUTPUT_FILE = OUTPUT_DIR / "noto_missing_6595.txt"

TA_EXPECTED = 6595


def resolve_existing(candidates):
    for path in candidates:
        if path.exists():
            return path

    joined = "\n".join(str(path) for path in candidates)
    raise FileNotFoundError(f"Could not find any of these files:\n{joined}")


def read_chars(path: Path):
    text = path.read_text(encoding="utf-8-sig", errors="ignore")

    chars = []
    seen = set()

    for line in text.splitlines():
        if line == "":
            continue

        # Keep the first character exactly so space-like glyphs survive.
        ch = line[0]

        if ch not in seen:
            chars.append(ch)
            seen.add(ch)

    return chars


def ordered_difference(base, *remove_lists):
    remove_set = set()

    for values in remove_lists:
        remove_set.update(values)

    result = []
    seen = set()

    for ch in base:
        if ch in remove_set or ch in seen:
            continue

        result.append(ch)
        seen.add(ch)

    return result


def main():
    big5_file = resolve_existing(BIG5_CANDIDATES)
    noto_file = resolve_existing(NOTO_CANDIDATES)

    handwritten = read_chars(HANDWRITTEN_FILE)
    moe = read_chars(MOE_FILE)
    big5 = read_chars(big5_file)
    noto = read_chars(noto_file)

    missing = ordered_difference(noto, big5, moe, handwritten)

    OUTPUT_FILE.write_text("\n".join(missing) + "\n", encoding="utf-8")

    print("Handwritten:", len(handwritten))
    print("MOE:", len(moe))
    print("Big5:", len(big5))
    print("Noto full:", len(noto))
    print("Noto missing:", len(missing), "/ TA expected", TA_EXPECTED)
    print("Big5 source:", big5_file)
    print("Noto source:", noto_file)
    print("Saved to:", OUTPUT_FILE)

    if len(missing) == TA_EXPECTED:
        print("OK: Noto missing count matches the TA target.")
    else:
        print("CHECK: Noto missing count differs from the TA target.")
        print("This repository documents that some verified local runs produced 6594 instead of 6595.")


if __name__ == "__main__":
    main()
