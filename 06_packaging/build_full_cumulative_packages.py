from pathlib import Path
from PIL import Image
import shutil
import re


# ==================================================
# PATHS
# ==================================================

BASE = Path(r"C:\Users\user\Documents\AI\font_project")

OUTPUT_ROOT = Path(r"C:\Users\user\Documents\AI\final_font_dataset_full")

MOE_FULL_LIST = BASE / "inputs" / "1_MOE4808_newline.txt"
BIG5_FULL_LIST = BASE / "outputs" / "big5_full_from_txt.txt"
NOTO_FULL_LIST = BASE / "outputs" / "noto_full.txt"

# Source folders, ordered from most personal/handwritten to generated/fallback.
SOURCE_FOLDERS = [
    Path(r"C:\Users\user\Documents\AI\svg\02-1_crop_paper\crop\crop_113590032_3"),  # original handwritten
    Path(r"C:\Users\user\Documents\AI\final_font_dataset\MOE113590032"),            # MOE final/mixed
    Path(r"C:\Users\user\Documents\AI\final_font_dataset\Big5113590032"),           # Big5 generated
    Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized"),# Noto final normalized
]

TARGETS = {
    "MOE_full_4808": {
        "list": MOE_FULL_LIST,
        "expected": 4808,
    },
    "Big5_full_13459": {
        "list": BIG5_FULL_LIST,
        "expected": 13459,
    },
    "Noto_full_20745": {
        "list": NOTO_FULL_LIST,
        "expected": 20745,
    },
}


# ==================================================
# HELPERS
# ==================================================

def extract_cp_from_filename(filename):
    m = re.search(r"U\+([0-9A-Fa-f]{1,6})", filename)
    return int(m.group(1), 16) if m else None


def read_char_list(path: Path):
    if not path.exists():
        raise FileNotFoundError(f"Missing list file: {path}")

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


def build_source_index():
    """
    Build codepoint -> best source image path.
    Priority follows SOURCE_FOLDERS order.
    Earlier source wins.
    """
    source_index = {}

    for folder in SOURCE_FOLDERS:
        if not folder.exists():
            print("WARNING source folder missing:", folder)
            continue

        pngs = sorted(folder.rglob("*.png"))

        added = 0

        for p in pngs:
            cp = extract_cp_from_filename(p.name)

            if cp is None:
                continue

            if cp not in source_index:
                source_index[cp] = p
                added += 1

        print("Indexed source:", folder)
        print("  PNGs found:", len(pngs))
        print("  New codepoints added:", added)

    print()
    print("Total available unique source codepoints:", len(source_index))
    return source_index


def resize_copy(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(src) as img:
        img = img.convert("RGBA")
        img = img.resize((300, 300), Image.LANCZOS)
        img.save(dst)


def make_blank(dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGBA", (300, 300), (255, 255, 255, 255))
    img.save(dst)


def build_package(package_name, list_path, expected, source_index):
    chars = read_char_list(list_path)
    target_dir = OUTPUT_ROOT / package_name

    if target_dir.exists():
        shutil.rmtree(target_dir)

    target_dir.mkdir(parents=True, exist_ok=True)

    print()
    print("=" * 70)
    print("Building:", package_name)
    print("=" * 70)
    print("Target list:", list_path)
    print("List count:", len(chars), "/ expected", expected)

    copied = 0
    blanks = 0
    missing = []

    for ch in chars:
        cp = ord(ch)
        dst = target_dir / f"U+{cp:04X}.png"

        src = source_index.get(cp)

        if src is not None:
            resize_copy(src, dst)
            copied += 1
        else:
            # Should almost never happen if the sources are complete.
            make_blank(dst)
            blanks += 1
            missing.append(cp)

    final_pngs = list(target_dir.glob("*.png"))
    final_cps = set()

    for p in final_pngs:
        cp = extract_cp_from_filename(p.name)
        if cp is not None:
            final_cps.add(cp)

    print("Copied real glyphs:", copied)
    print("Blank placeholders:", blanks)
    print("Final PNG files:", len(final_pngs), "/ expected", expected)
    print("Final unique codepoints:", len(final_cps), "/ expected", expected)

    if missing:
        print()
        print("WARNING missing source glyphs:")
        for cp in missing[:100]:
            print(f"U+{cp:04X}", repr(chr(cp)))
        if len(missing) > 100:
            print("... more not shown")

    status = (
        len(chars) == expected
        and len(final_pngs) == expected
        and len(final_cps) == expected
    )

    print("STATUS:", "OK" if status else "CHECK")

    zip_base = OUTPUT_ROOT / package_name
    archive = shutil.make_archive(str(zip_base), "zip", str(target_dir))
    print("Created ZIP:", archive)

    return status


# ==================================================
# MAIN
# ==================================================

def main():
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("BUILDING FULL CUMULATIVE FONT PACKAGES")
    print("=" * 70)

    source_index = build_source_index()

    all_ok = True

    for package_name, cfg in TARGETS.items():
        ok = build_package(
            package_name=package_name,
            list_path=cfg["list"],
            expected=cfg["expected"],
            source_index=source_index,
        )
        all_ok = all_ok and ok

    print()
    print("=" * 70)
    print("DONE")
    print("=" * 70)
    print("Output root:", OUTPUT_ROOT)
    print("Overall status:", "OK" if all_ok else "CHECK")


if __name__ == "__main__":
    main()

