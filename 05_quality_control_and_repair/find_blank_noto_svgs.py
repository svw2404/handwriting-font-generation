from pathlib import Path
import xml.etree.ElementTree as ET
import re

PICO_DIR = Path(r"C:\Users\user\Documents\AI\svg\02-2_glyph_vector\noto113590032\pico")
OUT_TXT = Path(r"C:\Users\user\Documents\AI\font_project\outputs\noto_blank_visible_regen.txt")

INVISIBLE_OR_SPACE = {
    0x0020, 0x00A0, 0x2002, 0x2003,
    0x0300, 0x0301, 0x0304, 0x0307, 0x030C,
    0x00AD,
}

def has_path(svg_path):
    try:
        tree = ET.parse(svg_path)
        root = tree.getroot()
        paths = root.findall(".//{http://www.w3.org/2000/svg}path")
        if not paths:
            paths = root.findall(".//path")
        return any(p.attrib.get("d", "").strip() for p in paths)
    except Exception:
        return False

chars = []
blank_files = []

for f in sorted(PICO_DIR.glob("U+*.svg")):
    if has_path(f):
        continue

    m = re.search(r"U\+([0-9A-Fa-f]{1,6})", f.name)
    if not m:
        continue

    cp = int(m.group(1), 16)
    blank_files.append((cp, f.name, chr(cp)))

    if cp not in INVISIBLE_OR_SPACE:
        chars.append(chr(cp))

OUT_TXT.write_text("\n".join(chars) + "\n", encoding="utf-8")

print("Blank SVG files:", len(blank_files))
for cp, name, ch in blank_files:
    print(f"U+{cp:04X}", repr(ch), name)

print()
print("Visible characters to regenerate:", len(chars))
print("Saved to:", OUT_TXT)