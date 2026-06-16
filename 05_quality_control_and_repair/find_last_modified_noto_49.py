from pathlib import Path
import re


NOTO_DIR = Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized")

OUT_CODES = Path(r"C:\Users\user\Documents\AI\font_project\outputs\noto_last_modified_49_codes.txt")
OUT_CHARS = Path(r"C:\Users\user\Documents\AI\font_project\outputs\noto_last_modified_49_chars.txt")
OUT_VISIBLE_CHARS = Path(r"C:\Users\user\Documents\AI\font_project\outputs\noto_last_modified_visible_regen.txt")

TOP_N = 49

ALLOWED_BLANK = {
    0x0020,
    0x00A0,
    0x0307,
    0x2002,
    0x2003,
}

KNOWN_FIRST_30 = {
    0x0020,
    0x00A0,
    0x00E7,
    0x0103,
    0x0113,
    0x01A1,
    0x0307,
    0x0414,
    0x0427,
    0x044F,
    0x1EA1,
    0x1ECD,
    0x1EE2,
    0x1F101,
    0x1F107,
    0x1F108,
    0x2002,
    0x2003,
    0x21FE8,
    0x2205,
    0x228A,
    0x248C,
    0x248E,
    0x251F,
    0x2531,
    0x254C,
    0x257A,
    0x257C,
    0x301C,
    0x3030,
}


def extract_cp(filename):
    m = re.search(r"U\+([0-9A-Fa-f]{1,6})", filename)
    if not m:
        return None
    return int(m.group(1), 16)


def main():
    if not NOTO_DIR.exists():
        raise FileNotFoundError(NOTO_DIR)

    pngs = []

    for f in NOTO_DIR.rglob("*.png"):
        cp = extract_cp(f.name)
        if cp is None:
            continue

        pngs.append((f.stat().st_mtime, cp, f))

    pngs.sort(reverse=True, key=lambda x: x[0])

    top = pngs[:TOP_N]
    top_cps = [cp for _, cp, _ in top]
    top_set = set(top_cps)

    matched_known = sorted(top_set & KNOWN_FIRST_30)
    missing_known = sorted(KNOWN_FIRST_30 - top_set)
    extra_top = sorted(top_set - KNOWN_FIRST_30)

    visible_regen = [cp for cp in top_cps if cp not in ALLOWED_BLANK]

    OUT_CODES.parent.mkdir(parents=True, exist_ok=True)

    with open(OUT_CODES, "w", encoding="utf-8", newline="\n") as f:
        for _, cp, path in top:
            f.write(f"U+{cp:04X}\t{repr(chr(cp))}\t{path.name}\n")

    with open(OUT_CHARS, "w", encoding="utf-8", newline="\n") as f:
        for cp in top_cps:
            f.write(chr(cp) + "\n")

    with open(OUT_VISIBLE_CHARS, "w", encoding="utf-8", newline="\n") as f:
        for cp in visible_regen:
            f.write(chr(cp) + "\n")

    print("Top last-modified PNGs:", len(top_cps))
    print("Known first-30 blank glyphs:", len(KNOWN_FIRST_30))
    print("Matched known first-30:", len(matched_known), "/", len(KNOWN_FIRST_30))
    print("Missing from known first-30:", len(missing_known))
    print("Extra in top-49 not in known first-30:", len(extra_top))
    print()

    print("=== TOP 49 LAST MODIFIED ===")
    for _, cp, path in top:
        print(f"U+{cp:04X}", repr(chr(cp)), path.name)

    print()
    print("=== KNOWN FIRST-30 FOUND IN LAST-MODIFIED LIST ===")
    for cp in matched_known:
        print(f"U+{cp:04X}", repr(chr(cp)))

    print()
    print("=== KNOWN FIRST-30 MISSING FROM LAST-MODIFIED LIST ===")
    for cp in missing_known:
        print(f"U+{cp:04X}", repr(chr(cp)))

    print()
    print("=== EXTRA LAST-MODIFIED GLYPHS NOT IN KNOWN FIRST-30 ===")
    for cp in extra_top:
        print(f"U+{cp:04X}", repr(chr(cp)))

    print()
    print("Saved code list:")
    print(OUT_CODES)
    print()
    print("Saved full char list:")
    print(OUT_CHARS)
    print()
    print("Saved visible regen char list, excluding allowed blanks:")
    print(OUT_VISIBLE_CHARS)
    print("Visible regen count:", len(visible_regen))


if __name__ == "__main__":
    main()