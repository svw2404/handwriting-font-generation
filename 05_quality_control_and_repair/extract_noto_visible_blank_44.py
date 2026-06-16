from pathlib import Path
import xml.etree.ElementTree as ET
import re

PICO_DIR = Path(r"C:\Users\user\Documents\AI\svg\02-2_glyph_vector\noto113590032\pico")
OUT_CHAR_LIST = Path(r"C:\Users\user\Documents\AI\font_project\outputs\noto_visible_blank_44.txt")
OUT_CODE_LIST = Path(r"C:\Users\user\Documents\AI\font_project\outputs\noto_visible_blank_44_codes.txt")

# These 5 are allowed to be blank
ALLOWED_BLANK = {
    0x0020,  # space
    0x00A0,  # nbsp
    0x0307,  # combining dot above
    0x2002,  # en space
    0x2003,  # em space
}


def has_path(svg_path: Path) -> bool:
    try:
        tree = ET.parse(svg_path)
        root = tree.getroot()

        paths = root.findall(".//{http://www.w3.org/2000/svg}path")
        if not paths:
            paths = root.findall(".//path")

        for p in paths:
            d = p.attrib.get("d", "").strip()
            if d:
                return True

        return False
    except Exception:
        return False


def extract_cp(name: str):
    m = re.search(r"U\+([0-9A-Fa-f]{1,6})", name)
    return int(m.group(1), 16) if m else None


def main():
    if not PICO_DIR.exists():
        raise FileNotFoundError(f"Pico folder not found: {PICO_DIR}")

    blank_all = []
    blank_visible = []

    for f in sorted(PICO_DIR.glob("U+*.svg")):
        cp = extract_cp(f.name)
        if cp is None:
            continue

        if not has_path(f):
            blank_all.append(cp)
            if cp not in ALLOWED_BLANK:
                blank_visible.append(cp)

    OUT_CHAR_LIST.parent.mkdir(parents=True, exist_ok=True)

    with open(OUT_CHAR_LIST, "w", encoding="utf-8", newline="\n") as f:
        for cp in blank_visible:
            f.write(chr(cp) + "\n")

    with open(OUT_CODE_LIST, "w", encoding="utf-8", newline="\n") as f:
        for cp in blank_visible:
            f.write(f"U+{cp:04X}\t{repr(chr(cp))}\n")

    print("Total blank SVGs found:", len(blank_all))
    print("Allowed blank SVGs:", len([cp for cp in blank_all if cp in ALLOWED_BLANK]))
    print("Visible blank glyphs to regenerate:", len(blank_visible))
    print()
    print("Saved char list to:")
    print(OUT_CHAR_LIST)
    print()
    print("Saved code list to:")
    print(OUT_CODE_LIST)
    print()

    for cp in blank_visible:
        print(f"U+{cp:04X}", repr(chr(cp)))


if __name__ == "__main__":
    main()