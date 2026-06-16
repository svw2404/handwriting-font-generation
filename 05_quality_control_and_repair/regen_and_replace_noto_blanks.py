from pathlib import Path
from PIL import Image
import xml.etree.ElementTree as ET
import subprocess
import shutil
import re
import os


# ==================================================
# PATH CONFIG
# ==================================================

STUDENT_ID = "113590032"

FONT_PROJECT = Path(r"C:\Users\user\Documents\AI\font_project")
REPO_ROOT = Path(r"C:\Users\user\Documents\AI\z_train\fontdiffuser-finetune")
VENV_PYTHON = Path(r"C:\Users\user\Documents\AI\z_train\venv_cuda\Scripts\python.exe")

PICO_DIR = Path(r"C:\Users\user\Documents\AI\svg\02-2_glyph_vector\noto113590032\pico")
REGEN_LIST = FONT_PROJECT / "outputs" / "noto_blank_visible_regen.txt"

TARGET_NORMALIZED_DIR = Path(
    r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized"
)

REGEN_RAW_DIR = REPO_ROOT / "noto_regen_blank_outputs_raw"
REGEN_FINAL_DIR = Path(
    r"C:\Users\user\Documents\AI\final_font_dataset\noto_regen_blank_outputs_final"
)

ORIGINAL_HANDWRITING_FOLDER = Path(
    r"C:\Users\user\Documents\AI\svg\02-1_crop_paper\crop\crop_113590032_3"
)

BATCH_FOLDER = FONT_PROJECT / "batches" / "Noto_Regen_Blanks"

EXPERIMENT_NAME = f"FontDiffuser_{STUDENT_ID}_finetuning"
SOURCE_CHECKPOINT_FOLDER = REPO_ROOT / "outputs" / EXPERIMENT_NAME / "global_step_5000"
TARGET_CKPT_FOLDER = REPO_ROOT / "ckpt"

STYLE_IMAGE_SOURCE = ORIGINAL_HANDWRITING_FOLDER / "U+4E4B_24.png"
STYLE_IMAGE_TARGET = REPO_ROOT / "data_examples" / "sampling" / "example_style.png"

BATCH_SIZE = 100


# These should stay blank/invisible.
INVISIBLE_OR_SPACE = {
    0x0020,  # normal space
    0x00A0,  # non-breaking space
    0x2002,  # en space
    0x2003,  # em space
    0x0300, 0x0301, 0x0304, 0x0307, 0x030C,  # combining marks
    0x00AD,  # soft hyphen
}


# ==================================================
# HELPERS
# ==================================================

def has_path(svg_path: Path) -> bool:
    try:
        tree = ET.parse(svg_path)
        root = tree.getroot()

        paths = root.findall(".//{http://www.w3.org/2000/svg}path")
        if not paths:
            paths = root.findall(".//path")

        return any(p.attrib.get("d", "").strip() for p in paths)

    except Exception:
        return False


def run_cmd(cmd, cwd=None):
    print("\nRunning:")
    print(" ".join(str(x) for x in cmd))

    result = subprocess.run(
        cmd,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    if result.stdout:
        print(result.stdout[-3000:])

    if result.returncode != 0:
        if result.stderr:
            print(result.stderr)
        raise RuntimeError("Command failed.")

    return result


def resize_and_save(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(src) as img:
        img = img.convert("RGBA")
        img = img.resize((300, 300), Image.LANCZOS)
        img.save(dst)


def extract_cp_from_name(filename: str):
    match = re.search(r"U\+([0-9A-Fa-f]{1,6})", filename)
    if not match:
        return None
    return int(match.group(1), 16)


# ==================================================
# STEP 1 — FIND BLANK VISIBLE NOTO SVGs
# ==================================================

def find_blank_visible_svgs():
    if not PICO_DIR.exists():
        raise FileNotFoundError(f"Pico folder not found: {PICO_DIR}")

    chars_to_regen = []
    blank_files = []

    for svg_file in sorted(PICO_DIR.glob("U+*.svg")):
        if has_path(svg_file):
            continue

        cp = extract_cp_from_name(svg_file.name)
        if cp is None:
            continue

        ch = chr(cp)
        blank_files.append((cp, svg_file.name, ch))

        if cp not in INVISIBLE_OR_SPACE:
            chars_to_regen.append(ch)

    REGEN_LIST.parent.mkdir(parents=True, exist_ok=True)
    REGEN_LIST.write_text("\n".join(chars_to_regen) + "\n", encoding="utf-8")

    print("\n======= BLANK SVG CHECK =======")
    print("Blank SVG files:", len(blank_files))

    for cp, name, ch in blank_files:
        print(f"U+{cp:04X}", repr(ch), name)

    print()
    print("Visible characters to regenerate:", len(chars_to_regen))
    print("Saved list to:", REGEN_LIST)

    if not chars_to_regen:
        print("No visible blank characters found. Nothing to regenerate.")

    return chars_to_regen


# ==================================================
# STEP 2 — PREPARE CHECKPOINTS AND STYLE IMAGE
# ==================================================

def prepare_fontdiffuser_files():
    if not REPO_ROOT.exists():
        raise FileNotFoundError(f"Repo folder not found: {REPO_ROOT}")

    if not (REPO_ROOT / "sample.py").exists():
        raise FileNotFoundError(f"sample.py not found in: {REPO_ROOT}")

    if not VENV_PYTHON.exists():
        raise FileNotFoundError(f"CUDA Python not found: {VENV_PYTHON}")

    if not SOURCE_CHECKPOINT_FOLDER.exists():
        raise FileNotFoundError(f"Checkpoint folder not found: {SOURCE_CHECKPOINT_FOLDER}")

    TARGET_CKPT_FOLDER.mkdir(parents=True, exist_ok=True)

    required_files = [
        "content_encoder.pth",
        "style_encoder.pth",
        "unet.pth",
    ]

    optional_files = [
        "total_model.pth",
    ]

    for file_name in required_files:
        src = SOURCE_CHECKPOINT_FOLDER / file_name
        dst = TARGET_CKPT_FOLDER / file_name

        if not src.exists():
            raise FileNotFoundError(f"Missing checkpoint: {src}")

        shutil.copy2(src, dst)
        print("Copied checkpoint:", file_name)

    for file_name in optional_files:
        src = SOURCE_CHECKPOINT_FOLDER / file_name
        dst = TARGET_CKPT_FOLDER / file_name

        if src.exists():
            shutil.copy2(src, dst)
            print("Copied optional checkpoint:", file_name)

    if not STYLE_IMAGE_SOURCE.exists():
        raise FileNotFoundError(f"Style image not found: {STYLE_IMAGE_SOURCE}")

    STYLE_IMAGE_TARGET.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(STYLE_IMAGE_SOURCE, STYLE_IMAGE_TARGET)

    print("Style image copied:", STYLE_IMAGE_TARGET)


# ==================================================
# STEP 3 — RUN SAMPLE.PY TO REGENERATE ONLY BLANK VISIBLE CHARACTERS
# ==================================================

def regenerate_chars(chars):
    if not chars:
        return

    if REGEN_RAW_DIR.exists():
        shutil.rmtree(REGEN_RAW_DIR)

    if REGEN_FINAL_DIR.exists():
        shutil.rmtree(REGEN_FINAL_DIR)

    if BATCH_FOLDER.exists():
        shutil.rmtree(BATCH_FOLDER)

    REGEN_RAW_DIR.mkdir(parents=True, exist_ok=True)
    REGEN_FINAL_DIR.mkdir(parents=True, exist_ok=True)
    BATCH_FOLDER.mkdir(parents=True, exist_ok=True)

    batch_files = []

    for i in range(0, len(chars), BATCH_SIZE):
        batch_chars = chars[i:i + BATCH_SIZE]
        batch_num = i // BATCH_SIZE + 1
        batch_path = BATCH_FOLDER / f"Noto_Regen_Blanks_batch_{batch_num}.txt"

        batch_path.write_text("\n".join(batch_chars), encoding="utf-8")
        batch_files.append(batch_path)

    print("\n======= REGENERATION =======")
    print("Characters to regenerate:", len(chars))
    print("Total batches:", len(batch_files))

    for idx, batch_path in enumerate(batch_files, start=1):
        output_dir = REGEN_RAW_DIR / f"batch_{idx}"
        output_dir.mkdir(parents=True, exist_ok=True)

        print(f"\n===== Running regen batch {idx}/{len(batch_files)} =====")

        cmd = [
            str(VENV_PYTHON),
            "sample.py",
            "--ckpt_dir=ckpt/",
            "--style_image_path=data_examples/sampling/example_style.png",
            "--save_image",
            "--character_input",
            f"--character_list_path={batch_path.as_posix()}",
            f"--save_image_dir={output_dir.as_posix()}/",
            "--device=cuda:0",
            "--algorithm_type=dpmsolver++",
            "--guidance_type=classifier-free",
            "--guidance_scale=7.5",
            "--num_inference_steps=20",
            "--method=multistep",
        ]

        run_cmd(cmd, cwd=REPO_ROOT)

        print("Batch PNG count:", len(list(output_dir.glob("*.png"))))

    generated = list(REGEN_RAW_DIR.rglob("*.png"))

    print("\nGenerated raw PNG count:", len(generated))
    print("Expected:", len(chars))

    print("\nResizing regenerated PNGs...")
    copied = 0

    for src in generated:
        dst = REGEN_FINAL_DIR / src.name
        resize_and_save(src, dst)
        copied += 1

    print("Regenerated final PNG count:", copied)
    print("Final regen folder:", REGEN_FINAL_DIR)


# ==================================================
# STEP 4 — REPLACE REGENERATED PNGs INTO NORMALIZED NOTO DATASET
# ==================================================

def replace_into_normalized_dataset():
    if not REGEN_FINAL_DIR.exists():
        print("No regenerated final folder found. Skipping replacement.")
        return

    if not TARGET_NORMALIZED_DIR.exists():
        raise FileNotFoundError(f"Target normalized Noto folder not found: {TARGET_NORMALIZED_DIR}")

    replaced = 0

    for f in REGEN_FINAL_DIR.rglob("*.png"):
        cp = extract_cp_from_name(f.name)
        if cp is None:
            continue

        dst = TARGET_NORMALIZED_DIR / f"U+{cp:04X}.png"
        resize_and_save(f, dst)

        print("Replaced:", dst.name)
        replaced += 1

    print("\n======= REPLACEMENT COMPLETE =======")
    print("Total replaced:", replaced)
    print("Target folder:", TARGET_NORMALIZED_DIR)


# ==================================================
# MAIN
# ==================================================

def main():
    print("=" * 70)
    print("NOTO BLANK VISIBLE GLYPH REGENERATION + REPLACEMENT")
    print("=" * 70)

    chars = find_blank_visible_svgs()

    if not chars:
        return

    prepare_fontdiffuser_files()
    regenerate_chars(chars)
    replace_into_normalized_dataset()

    print("\nDONE.")
    print()
    print("Next rerun the Noto vector/font pipeline:")
    print(r'cd C:\Users\user\Documents\AI\svg\02-2_glyph_vector')
    print(r'Remove-Item "C:\Users\user\Documents\AI\svg\02-2_glyph_vector\noto113590032" -Recurse -Force -ErrorAction SilentlyContinue')
    print(r'python cleaning.py --package noto113590032 --input-dir "C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized"')
    print(r'python pickone.py --package noto113590032')
    print(r'python potrace.py --package noto113590032')
    print(r'python run_pico.py --package noto113590032')
    print()
    print(r'cd C:\Users\user\Documents\AI\svg\02-3_font_packager')
    print(r'Remove-Item "C:\Users\user\Documents\AI\svg\02-3_font_packager\final_font\noto113590032" -Recurse -Force -ErrorAction SilentlyContinue')
    print(r'python merge_svgfont.py --package noto113590032')


if __name__ == "__main__":
    main()