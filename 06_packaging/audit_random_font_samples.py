from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import random
import re
import math
import csv


# ==================================================
# CONFIG
# ==================================================

FONT_PATH = Path(r"C:\Users\user\Documents\AI\font_project\inputs\NotoSansTC-ExtraLight.ttf")

OUTPUT_DIR = Path(r"C:\Users\user\Documents\AI\font_project\outputs\audit_random_samples")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# How many random samples per dataset
SAMPLES_PER_DATASET = 30

# Random seed for reproducibility
RANDOM_SEED = 113590032

# Datasets to audit
DATASETS = {
    "MOE": Path(r"C:\Users\user\Documents\AI\z_train\fontdiffuser-finetune\outputs_resized"),
    "Big5": Path(r"C:\Users\user\Documents\AI\z_train\fontdiffuser-finetune\big5_outputs_resized"),
    "Noto": Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized"),
}

# Layout
GLYPH_BOX = 300
LABEL_HEIGHT = 120
MARGIN = 20
TITLE_HEIGHT = 60
PAIR_GAP = 20

# Each sample row has:
# [left info text] [reference glyph] [produced glyph]
INFO_WIDTH = 330
CELL_WIDTH = INFO_WIDTH + GLYPH_BOX + PAIR_GAP + GLYPH_BOX
ROW_HEIGHT = max(GLYPH_BOX, LABEL_HEIGHT) + 40

# Number of samples per page
ROWS_PER_PAGE = 10

REFERENCE_FONT_SIZE = 210
TITLE_FONT_SIZE = 28
TEXT_FONT_SIZE = 20


# ==================================================
# HELPERS
# ==================================================

def extract_codepoint(filename: str):
    m = re.search(r"U\+([0-9A-Fa-f]{1,6})", filename)
    if not m:
        return None
    return int(m.group(1), 16)


def safe_chr(cp: int):
    try:
        return chr(cp)
    except Exception:
        return "?"


def load_font(path: Path, size: int):
    try:
        return ImageFont.truetype(str(path), size)
    except Exception:
        return ImageFont.load_default()


def render_reference_glyph(ch: str, font_path: Path, canvas=300, font_size=210):
    img = Image.new("RGBA", (canvas, canvas), (255, 255, 255, 255))
    draw = ImageDraw.Draw(img)

    glyph_font = load_font(font_path, font_size)

    try:
        bbox = draw.textbbox((0, 0), ch, font=glyph_font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        x = (canvas - text_w) // 2 - bbox[0]
        y = (canvas - text_h) // 2 - bbox[1]
    except Exception:
        x, y = 20, 20

    draw.text((x, y), ch, font=glyph_font, fill=(0, 0, 0, 255))
    return img


def open_and_fit_png(path: Path, canvas=300):
    with Image.open(path) as img:
        img = img.convert("RGBA")
        img = img.resize((canvas, canvas), Image.LANCZOS)
        return img


def draw_multiline(draw, xy, lines, font, fill=(0, 0, 0, 255), line_gap=6):
    x, y = xy
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        try:
            bbox = draw.textbbox((x, y), line, font=font)
            h = bbox[3] - bbox[1]
        except Exception:
            h = 20
        y += h + line_gap


def make_sheet_for_dataset(dataset_name, folder, samples, page_index):
    title_font = load_font(FONT_PATH, TITLE_FONT_SIZE)
    text_font = load_font(FONT_PATH, TEXT_FONT_SIZE)

    rows_on_this_page = len(samples)

    width = MARGIN * 2 + CELL_WIDTH
    height = TITLE_HEIGHT + MARGIN * 2 + rows_on_this_page * ROW_HEIGHT

    sheet = Image.new("RGBA", (width, height), (245, 245, 245, 255))
    draw = ImageDraw.Draw(sheet)

    title = f"{dataset_name} Random Audit Samples — Page {page_index}"
    draw.text((MARGIN, 15), title, font=title_font, fill=(0, 0, 0, 255))

    y = TITLE_HEIGHT + MARGIN

    for item in samples:
        cp = item["codepoint"]
        ch = item["char"]
        produced_path = item["path"]

        # Panels
        row_top = y
        info_x = MARGIN
        ref_x = MARGIN + INFO_WIDTH
        prod_x = ref_x + GLYPH_BOX + PAIR_GAP

        # White boxes
        draw.rectangle([info_x, row_top, info_x + INFO_WIDTH - 10, row_top + GLYPH_BOX], fill=(255, 255, 255, 255), outline=(180, 180, 180, 255))
        draw.rectangle([ref_x, row_top, ref_x + GLYPH_BOX, row_top + GLYPH_BOX], fill=(255, 255, 255, 255), outline=(180, 180, 180, 255))
        draw.rectangle([prod_x, row_top, prod_x + GLYPH_BOX, row_top + GLYPH_BOX], fill=(255, 255, 255, 255), outline=(180, 180, 180, 255))

        # Info text
        info_lines = [
            f"Dataset: {dataset_name}",
            f"Codepoint: U+{cp:04X}",
            f"Character: {repr(ch)}",
            f"Rendered char: {ch}",
            f"File: {produced_path.name}",
        ]
        draw_multiline(draw, (info_x + 10, row_top + 10), info_lines, text_font)

        # Headers
        draw.text((ref_x, row_top - 24), "Reference / Content", font=text_font, fill=(0, 0, 0, 255))
        draw.text((prod_x, row_top - 24), "Your Produced Glyph", font=text_font, fill=(0, 0, 0, 255))

        # Images
        ref_img = render_reference_glyph(ch, FONT_PATH, canvas=GLYPH_BOX, font_size=REFERENCE_FONT_SIZE)
        prod_img = open_and_fit_png(produced_path, canvas=GLYPH_BOX)

        sheet.paste(ref_img, (ref_x, row_top), ref_img)
        sheet.paste(prod_img, (prod_x, row_top), prod_img)

        y += ROW_HEIGHT

    out_path = OUTPUT_DIR / f"{dataset_name}_audit_page_{page_index}.png"
    sheet.save(out_path)
    return out_path


def sample_dataset(dataset_name, folder, n):
    if not folder.exists():
        raise FileNotFoundError(f"{dataset_name} folder not found: {folder}")

    pngs = sorted(folder.rglob("*.png"))
    valid = []

    for p in pngs:
        cp = extract_codepoint(p.name)
        if cp is None:
            continue
        valid.append((cp, p))

    if not valid:
        raise RuntimeError(f"No valid U+XXXX PNG files found in {folder}")

    count = min(n, len(valid))
    chosen = random.sample(valid, count)

    records = []
    for cp, path in chosen:
        records.append({
            "dataset": dataset_name,
            "codepoint": cp,
            "char": safe_chr(cp),
            "path": path,
        })

    records.sort(key=lambda x: x["codepoint"])
    return records


def save_csv(all_records):
    csv_path = OUTPUT_DIR / "audit_random_samples.csv"
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["dataset", "codepoint", "char", "filename", "full_path"])
        for r in all_records:
            writer.writerow([
                r["dataset"],
                f"U+{r['codepoint']:04X}",
                r["char"],
                r["path"].name,
                str(r["path"]),
            ])
    return csv_path


# ==================================================
# MAIN
# ==================================================

def main():
    random.seed(RANDOM_SEED)

    if not FONT_PATH.exists():
        raise FileNotFoundError(f"Reference font not found: {FONT_PATH}")

    all_records = []
    all_output_pages = []

    for dataset_name, folder in DATASETS.items():
        print("=" * 70)
        print(f"Sampling dataset: {dataset_name}")
        print("Folder:", folder)

        records = sample_dataset(dataset_name, folder, SAMPLES_PER_DATASET)
        all_records.extend(records)

        total_pages = math.ceil(len(records) / ROWS_PER_PAGE)

        for page_num in range(total_pages):
            start = page_num * ROWS_PER_PAGE
            end = start + ROWS_PER_PAGE
            page_records = records[start:end]

            out_path = make_sheet_for_dataset(
                dataset_name=dataset_name,
                folder=folder,
                samples=page_records,
                page_index=page_num + 1
            )
            all_output_pages.append(out_path)
            print("Saved:", out_path)

    csv_path = save_csv(all_records)

    print()
    print("=" * 70)
    print("DONE")
    print("Audit sheets saved in:")
    print(OUTPUT_DIR)
    print()
    print("CSV log:")
    print(csv_path)
    print()
    print("Generated pages:")
    for p in all_output_pages:
        print(p)


if __name__ == "__main__":
    main()