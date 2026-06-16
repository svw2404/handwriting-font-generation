from pathlib import Path
from PIL import Image
import re
import numpy as np


NOTO_DIR = Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized")

EXPECTED_TOTAL = 6594

# These are allowed to be blank because they are spaces/invisible characters.
ALLOWED_BLANK = {
    0x0020,  # space
    0x00A0,  # non-breaking space
    0x2002,  # en space
    0x2003,  # em space
}


def extract_cp(filename):
    m = re.search(r"U\+([0-9A-Fa-f]{1,6})", filename)
    return int(m.group(1), 16) if m else None


def is_blank_png(path):
    with Image.open(path) as img:
        img = img.convert("RGBA")
        arr = np.array(img)

    # If almost all pixels are white/transparent, treat as blank.
    rgb = arr[:, :, :3]
    alpha = arr[:, :, 3]

    non_white = np.any(rgb < 245, axis=2) & (alpha > 10)
    return int(non_white.sum()) < 10


def main():
    pngs = sorted(NOTO_DIR.rglob("*.png"))

    codepoints = {}
    duplicates = []
    blank = []
    visible = []

    for f in pngs:
        cp = extract_cp(f.name)

        if cp is None:
            print("Invalid filename:", f.name)
            continue

        if cp in codepoints:
            duplicates.append((cp, f.name, codepoints[cp].name))
        else:
            codepoints[cp] = f

        if is_blank_png(f):
            blank.append(cp)
        else:
            visible.append(cp)

    unexpected_blank = [cp for cp in blank if cp not in ALLOWED_BLANK]
    missing_allowed_blank = [cp for cp in ALLOWED_BLANK if cp not in blank]

    print("Noto normalized folder:", NOTO_DIR)
    print("PNG files:", len(pngs), "/ expected", EXPECTED_TOTAL)
    print("Unique codepoints:", len(codepoints), "/ expected", EXPECTED_TOTAL)
    print("Duplicates:", len(duplicates))
    print("Blank PNGs:", len(blank))
    print("Visible/nonblank PNGs:", len(visible))
    print()

    print("Allowed blank codepoints found:")
    for cp in sorted([cp for cp in blank if cp in ALLOWED_BLANK]):
        print(f"U+{cp:04X}", repr(chr(cp)))

    print()
    print("Unexpected blank visible codepoints:", len(unexpected_blank))
    for cp in unexpected_blank[:100]:
        print(f"U+{cp:04X}", repr(chr(cp)), codepoints[cp])

    if len(unexpected_blank) > 100:
        print("... more unexpected blanks not shown")

    print()
    print("Allowed blanks missing from blank list:", len(missing_allowed_blank))
    for cp in missing_allowed_blank:
        print(f"U+{cp:04X}", repr(chr(cp)))

    print()
    if (
        len(pngs) == EXPECTED_TOTAL
        and len(codepoints) == EXPECTED_TOTAL
        and len(duplicates) == 0
        and len(unexpected_blank) == 0
    ):
        print("OK: Count is correct, no duplicates, and only allowed space characters are blank.")
    else:
        print("CHECK: Something still needs review before vectorizing.")


if __name__ == "__main__":
    main()