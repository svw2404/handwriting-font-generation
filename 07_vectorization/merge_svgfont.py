import argparse
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from tqdm import tqdm


VECTOR_ROOT = Path(r"C:\Users\user\Documents\AI\svg\02-2_glyph_vector")
OUTPUT_ROOT = Path(r"C:\Users\user\Documents\AI\svg\02-3_font_packager\final_font")


def extract_path_data(svg_path: Path):
    try:
        tree = ET.parse(svg_path)
        root = tree.getroot()

        ns = {"svg": "http://www.w3.org/2000/svg"}
        paths = root.findall(".//svg:path", ns)

        if not paths:
            paths = root.findall(".//path")

        raw_d_list = [
            p.attrib.get("d", "").strip()
            for p in paths
            if p.attrib.get("d", "").strip()
        ]

        raw_d = " ".join(raw_d_list)

        if raw_d:
            return raw_d

        return None

    except Exception as e:
        print(f"Failed to parse {svg_path.name}: {e}")
        return None


def flip_path_y(raw_d: str, canvas_height=300):
    tokens = re.findall(r"([a-zA-Z])|([-+]?\d*\.\d+|[-+]?\d+)", raw_d)

    new_tokens = []
    is_x = True

    for cmd, val in tokens:
        if cmd:
            new_tokens.append(cmd)
            is_x = True
        elif val:
            num = float(val)

            if is_x:
                new_tokens.append(format(num, ".2f"))
                is_x = False
            else:
                flipped_y = canvas_height - num
                new_tokens.append(format(flipped_y, ".2f"))
                is_x = True

    return " ".join(new_tokens)


def create_svg_font(package_name: str):
    font_name = package_name

    pico_folder = VECTOR_ROOT / package_name / "pico"
    fallback_folder = VECTOR_ROOT / package_name / "output"

    output_dir = OUTPUT_ROOT / package_name
    output_path = output_dir / f"{package_name}_fontpico.svg"

    if not pico_folder.exists():
        raise FileNotFoundError(f"Pico folder not found: {pico_folder}")

    output_dir.mkdir(parents=True, exist_ok=True)

    svg_files = sorted(pico_folder.glob("*.svg"))

    print("Package:", package_name)
    print("SVG files found:", len(svg_files))

    svg_header = f'''<?xml version="1.0" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd" >
<svg xmlns="http://www.w3.org/2000/svg">
<defs>
  <font id="{font_name}" horiz-adv-x="300">
    <font-face font-family="{font_name}"
      units-per-em="300" ascent="300"
      descent="0" />
    <missing-glyph horiz-adv-x="0" />
'''

    glyph_definitions = []
    blank_used = []
    fallback_used = []

    for svg_path in tqdm(svg_files, desc=f"Merging {package_name}"):
        match = re.search(r"[Uu]\+([0-9A-Fa-f]{4,6})", svg_path.name)

        if not match:
            continue

        hex_code = match.group(1).upper()
        glyph_name = f"icon_{hex_code}"
        unicode_entity = f"&#x{hex_code};"

        raw_d = extract_path_data(svg_path)

        if not raw_d:
            fallback_svg = fallback_folder / svg_path.name

            if fallback_svg.exists():
                raw_d = extract_path_data(fallback_svg)

                if raw_d:
                    fallback_used.append(svg_path.name)

        if raw_d:
            flipped_d = flip_path_y(raw_d, canvas_height=300)

            glyph_def = (
                f'    <glyph glyph-name="{glyph_name}"\n'
                f'      unicode="{unicode_entity}"\n'
                f'      horiz-adv-x="300" d="{flipped_d}" />'
            )
        else:
            # Keep the codepoint in the font even if the SVG has no visible path.
            glyph_def = (
                f'    <glyph glyph-name="{glyph_name}"\n'
                f'      unicode="{unicode_entity}"\n'
                f'      horiz-adv-x="300" />'
            )
            blank_used.append(svg_path.name)

        glyph_definitions.append(glyph_def)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(svg_header)
        f.write("\n".join(glyph_definitions))
        f.write("\n  </font>\n</defs>\n</svg>")

    print("\n======= SVG FONT MERGE COMPLETE =======")
    print("Package:", package_name)
    print("Output:", output_path)
    print("Glyphs merged:", len(glyph_definitions))
    print("Fallback used:", len(fallback_used))
    print("Blank glyphs used:", len(blank_used))

    if blank_used:
        print("First blank glyphs:")
        for x in blank_used[:30]:
            print(" ", x)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--package", required=True)
    args = parser.parse_args()

    create_svg_font(args.package)