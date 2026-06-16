from pathlib import Path
import re


BASE = Path(r"C:\Users\user\Documents\AI\font_project")
FINAL = Path(r"C:\Users\user\Documents\AI\final_font_dataset")
SVG_FINAL = Path(r"C:\Users\user\Documents\AI\svg\02-3_font_packager\final_font")

FILES = {
    "Handwritten list": BASE / "inputs" / "0_written_newline.txt",
    "MOE full list": BASE / "inputs" / "1_MOE4808_newline.txt",
    "Big5 full list": BASE / "outputs" / "big5_full_from_txt.txt",
    "Noto full list": BASE / "outputs" / "noto_full.txt",
    "MOE missing list": BASE / "outputs" / "simple_moe_missing.txt",
    "Big5 missing list": BASE / "outputs" / "big5_missing_8188.txt",
    "Noto missing list": BASE / "outputs" / "noto_missing_6595.txt",
}

FOLDERS = {
    "MOE final PNG package": FINAL / "MOE113590032",
    "Big5 final PNG package": FINAL / "Big5113590032",
    "Noto final PNG package": FINAL / "noto113590032_normalized",
}

SVG_FONTS = {
    "MOE SVG font": SVG_FINAL / "MOE113590032" / "MOE113590032_fontpico.svg",
    "Big5 SVG font": SVG_FINAL / "Big5113590032" / "Big5113590032_fontpico.svg",
    "Noto SVG font": SVG_FINAL / "noto113590032" / "noto113590032_fontpico.svg",
}

EXPECTED = {
    "Handwritten list": 2826,
    "MOE full list": 4808,
    "Big5 full list": 13459,
    "Noto full list": 20745,
    "MOE missing list": 3296,
    "Big5 missing list": 8188,
    "Noto missing list": 6595,
    "MOE final PNG package": 6122,
    "Big5 final PNG package": 8188,
    "Noto final PNG package": 6595,
    "MOE SVG font": 6122,
    "Big5 SVG font": 8188,
    "Noto SVG font": 6595,
}


def read_chars(path):
    if not path.exists():
        return []

    chars = []
    seen = set()

    text = path.read_text(encoding="utf-8-sig", errors="ignore")

    for line in text.splitlines():
        if line == "":
            continue

        ch = line[0]

        if ch not in seen:
            chars.append(ch)
            seen.add(ch)

    return chars


def extract_cp(filename):
    m = re.search(r"U\+([0-9A-Fa-f]{1,6})", filename)
    return int(m.group(1), 16) if m else None


def count_png_folder(folder):
    if not folder.exists():
        return 0, 0

    pngs = list(folder.rglob("*.png"))
    cps = set()

    for p in pngs:
        cp = extract_cp(p.name)
        if cp is not None:
            cps.add(cp)

    return len(pngs), len(cps)


def count_svg_glyphs(path):
    if not path.exists():
        return 0

    text = path.read_text(encoding="utf-8", errors="ignore")
    return text.count("<glyph ")


def status(name, actual):
    expected = EXPECTED.get(name)
    if expected is None:
        return ""

    return "OK" if actual == expected else f"CHECK expected {expected}"


def main():
    print("=" * 70)
    print("SOURCE LIST COUNTS")
    print("=" * 70)

    for name, path in FILES.items():
        count = len(read_chars(path))
        print(f"{name}: {count} [{status(name, count)}]")

    print()
    print("=" * 70)
    print("FINAL PNG PACKAGE COUNTS")
    print("=" * 70)

    for name, folder in FOLDERS.items():
        total_pngs, unique_cps = count_png_folder(folder)
        print(f"{name}:")
        print(f"  PNG files: {total_pngs} [{status(name, total_pngs)}]")
        print(f"  Unique codepoints: {unique_cps} [{status(name, unique_cps)}]")

    print()
    print("=" * 70)
    print("FINAL SVG FONT GLYPH COUNTS")
    print("=" * 70)

    for name, path in SVG_FONTS.items():
        count = count_svg_glyphs(path)
        print(f"{name}: {count} [{status(name, count)}]")

    print()
    print("=" * 70)
    print("FORMULA CHECK")
    print("=" * 70)

    handwritten = len(read_chars(FILES["Handwritten list"]))
    moe_full = len(read_chars(FILES["MOE full list"]))
    big5_full = len(read_chars(FILES["Big5 full list"]))
    noto_full = len(read_chars(FILES["Noto full list"]))

    moe_missing = len(read_chars(FILES["MOE missing list"]))
    big5_missing = len(read_chars(FILES["Big5 missing list"]))
    noto_missing = len(read_chars(FILES["Noto missing list"]))

    print(f"Handwritten unique: {handwritten}")
    print(f"MOE full: {moe_full}")
    print(f"Big5 full: {big5_full}")
    print(f"Noto full: {noto_full}")
    print()
    print(f"Simple / MOE missing: {moe_missing} / expected 3296")
    print(f"Medium / Big5 missing: {big5_missing} / expected 8188")
    print(f"Strong / Noto missing: {noto_missing} / expected 6595")


if __name__ == "__main__":
    main()