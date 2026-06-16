from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import xml.etree.ElementTree as ET
import re


FONT_PATH = Path(r"C:\Users\user\Documents\AI\font_project\inputs\NotoSansTC-ExtraLight.ttf")
PICO_DIR = Path(r"C:\Users\user\Documents\AI\svg\02-2_glyph_vector\noto113590032\pico")
OUT_DIR = Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized")

CANVAS = 300
FONT_SIZE = 210

# These are allowed to stay blank.
ALLOWED_BLANK = {
    0x0020,  # normal space
    0x00A0,  # non-breaking space
    0x0307,  # combining dot above
    0x2002,  # en space
    0x2003,  # em space
}


def extract_cp(filename: str):
    match = re.search(r"U\+([0-9A-Fa-f]{1,6})", filename)
    if not match:
        return None
    return int(match.group(1), 16)


def svg_has_path(svg_path: Path) -> bool:
    try:
        tree = ET.parse(svg_path)
        root = tree.getroot()

        paths = root.findall(".//{http://www.w3.org/2000/svg}path")
        if not paths:
            paths = root.findall(".//path")

        return any(p.attrib.get("d", "").strip() for p in paths)

    except Exception:
        return False


def render_fallback(cp: int, font: ImageFont.FreeTypeFont):
    ch = chr(cp)

    img = Image.new("RGBA", (CANVAS, CANVAS), (255, 255, 255, 255))
    draw = ImageDraw.Draw(img)

    bbox = draw.textbbox((0, 0), ch, font=font)

    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    x = (CANVAS - text_w) // 2 - bbox[0]
    y = (CANVAS - text_h) // 2 - bbox[1]

    draw.text((x, y), ch, font=font, fill=(0, 0, 0, 255))

    out_path = OUT_DIR / f"U+{cp:04X}.png"
    img.save(out_path)

    print("Replaced visible blank with Noto fallback:", out_path.name, repr(ch))


def main():
    if not FONT_PATH.exists():
        raise FileNotFoundError(f"Missing font: {FONT_PATH}")

    if not PICO_DIR.exists():
        raise FileNotFoundError(f"Missing pico folder: {PICO_DIR}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    font = ImageFont.truetype(str(FONT_PATH), FONT_SIZE)

    visible_blanks = []

    for svg_file in sorted(PICO_DIR.glob("U+*.svg")):
        cp = extract_cp(svg_file.name)

        if cp is None:
            continue

        if cp in ALLOWED_BLANK:
            continue

        if not svg_has_path(svg_file):
            visible_blanks.append(cp)

    print("Visible blanks to replace:", len(visible_blanks))

    for cp in visible_blanks:
        print(f"U+{cp:04X}", repr(chr(cp)))

    print()

    for cp in visible_blanks:
        render_fallback(cp, font)

    print()
    print("Done.")
    print("Replaced only visible blank glyphs.")
    print("Dataset updated here:")
    print(OUT_DIR)


if __name__ == "__main__":
    main()