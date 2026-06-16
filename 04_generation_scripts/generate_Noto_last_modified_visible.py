from pathlib import Path
from PIL import Image
import sys
import os
import shutil
import subprocess
import re


# ==================================================
# CONFIG
# ==================================================

STUDENT_ID = "113590032"

REPO_ROOT = Path(r"C:\Users\user\Documents\AI\z_train\fontdiffuser-finetune")
PROJECT_ROOT = Path(r"C:\Users\user\Documents\AI\font_project")
FINAL_DATASET_ROOT = Path(r"C:\Users\user\Documents\AI\final_font_dataset")

TARGET_NAME = "Noto_last_modified_visible"

INPUT_LIST = PROJECT_ROOT / "outputs" / "noto_last_modified_visible_regen.txt"

TARGET_NORMALIZED_DIR = FINAL_DATASET_ROOT / "noto113590032_normalized"

ORIGINAL_HANDWRITING_FOLDER = Path(
    r"C:\Users\user\Documents\AI\svg\02-1_crop_paper\crop\crop_113590032_3"
)

OUTPUT_RAW = REPO_ROOT / "noto_last_modified_visible_raw"
OUTPUT_RESIZED = REPO_ROOT / "noto_last_modified_visible_resized"
BATCH_FOLDER = PROJECT_ROOT / "batches" / TARGET_NAME

experiment_name = f"FontDiffuser_{STUDENT_ID}_finetuning"
source_checkpoint_folder = REPO_ROOT / "outputs" / experiment_name / "global_step_5000"
target_ckpt_folder = REPO_ROOT / "ckpt"

style_image_source = ORIGINAL_HANDWRITING_FOLDER / "U+4E4B_24.png"
style_image_target = REPO_ROOT / "data_examples" / "sampling" / "example_style.png"

BATCH_SIZE = 8


# ==================================================
# HELPERS
# ==================================================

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
        print(result.stdout[-4000:])

    if result.stderr:
        print(result.stderr[-4000:])

    if result.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(str(x) for x in cmd)}")

    return result


def resize_and_save(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(src) as img:
        img = img.convert("RGBA")
        img_resized = img.resize((300, 300), Image.LANCZOS)
        img_resized.save(dst)


def read_char_list(path: Path):
    """
    Reads one character per line.
    This file is the visible regen list, so we keep the first character of each line.
    """
    chars = []
    seen = set()

    with open(path, "r", encoding="utf-8-sig", errors="ignore") as f:
        for line in f.read().splitlines():
            if line == "":
                continue

            ch = line[0]

            if ch not in seen:
                chars.append(ch)
                seen.add(ch)

    return chars


def extract_cp_from_filename(filename: str):
    m = re.search(r"U\+([0-9A-Fa-f]{1,6})", filename)
    if not m:
        return None
    return int(m.group(1), 16)


# ==================================================
# MAIN
# ==================================================

def main():
    os.chdir(REPO_ROOT)

    print("=" * 70)
    print("REGENERATING NOTO LAST-MODIFIED VISIBLE GLYPHS")
    print("=" * 70)

    print("Repo:", REPO_ROOT)
    print("Project:", PROJECT_ROOT)
    print("Python:", sys.executable)

    if not REPO_ROOT.exists():
        raise FileNotFoundError(f"Repo folder not found: {REPO_ROOT}")

    if not (REPO_ROOT / "sample.py").exists():
        raise FileNotFoundError(f"sample.py not found in: {REPO_ROOT}")

    if not INPUT_LIST.exists():
        raise FileNotFoundError(f"Input list not found: {INPUT_LIST}")

    if not TARGET_NORMALIZED_DIR.exists():
        raise FileNotFoundError(f"Target normalized Noto folder not found: {TARGET_NORMALIZED_DIR}")

    if not ORIGINAL_HANDWRITING_FOLDER.exists():
        raise FileNotFoundError(f"Original handwriting folder not found: {ORIGINAL_HANDWRITING_FOLDER}")

    # ==================================================
    # STEP 1 — READ LIST
    # ==================================================
    chars = read_char_list(INPUT_LIST)

    print("\nInput list:")
    print(INPUT_LIST)
    print("Characters loaded:", len(chars))
    print("First 20:", chars[:20])

    for ch in chars:
        print(f"U+{ord(ch):04X}", repr(ch))

    # You currently got 45 visible regen characters.
    EXPECTED_COUNT = 45

    if len(chars) != EXPECTED_COUNT:
        print(f"\nWARNING: loaded {len(chars)} characters, expected {EXPECTED_COUNT}.")
        print("If your txt file is correct and intentional, you may continue.")
        print("Otherwise stop and inspect the txt file.")

    # ==================================================
    # STEP 2 — GPU CHECK
    # ==================================================
    try:
        import torch
        print("\nGPU available:", torch.cuda.is_available())
        print("PyTorch version:", torch.__version__)

        if torch.cuda.is_available():
            print("GPU name:", torch.cuda.get_device_name(0))
        else:
            print("WARNING: CUDA is not available. This will be very slow.")

    except Exception as e:
        print("Torch check failed:", e)

    # ==================================================
    # STEP 3 — COPY CHECKPOINTS
    # ==================================================
    print("\nSource checkpoint folder:")
    print(source_checkpoint_folder)

    if not source_checkpoint_folder.exists():
        raise FileNotFoundError(
            f"Finetuned checkpoint folder not found: {source_checkpoint_folder}"
        )

    target_ckpt_folder.mkdir(parents=True, exist_ok=True)

    required_files = [
        "content_encoder.pth",
        "style_encoder.pth",
        "unet.pth",
    ]

    optional_files = [
        "total_model.pth",
    ]

    for file_name in required_files:
        src = source_checkpoint_folder / file_name
        dst = target_ckpt_folder / file_name

        if not src.exists():
            raise FileNotFoundError(f"Missing required checkpoint file: {src}")

        print("Copying checkpoint:", src)
        shutil.copy2(src, dst)

    for file_name in optional_files:
        src = source_checkpoint_folder / file_name
        dst = target_ckpt_folder / file_name

        if src.exists():
            print("Copying optional checkpoint:", src)
            shutil.copy2(src, dst)

    scr_path = target_ckpt_folder / "scr_210000.pth"

    if not scr_path.exists():
        print("WARNING: scr_210000.pth is missing. If sample.py fails, run download_ckpt.py.")
    else:
        print("scr_210000.pth exists.")

    print("Checkpoint setup done.")

    # ==================================================
    # STEP 4 — COPY STYLE IMAGE
    # ==================================================
    if not style_image_source.exists():
        raise FileNotFoundError(f"Style image not found: {style_image_source}")

    style_image_target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(style_image_source, style_image_target)

    print("\nStyle image copied to:")
    print(style_image_target)

    # ==================================================
    # STEP 5 — CREATE BATCH FILES
    # ==================================================
    if BATCH_FOLDER.exists():
        shutil.rmtree(BATCH_FOLDER)

    BATCH_FOLDER.mkdir(parents=True, exist_ok=True)

    batch_files = []

    for i in range(0, len(chars), BATCH_SIZE):
        batch_chars = chars[i:i + BATCH_SIZE]
        batch_num = i // BATCH_SIZE + 1
        batch_path = BATCH_FOLDER / f"{TARGET_NAME}_batch_{batch_num}.txt"

        with open(batch_path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(batch_chars))

        batch_files.append(batch_path)

    print("\nTotal batches:", len(batch_files))

    # ==================================================
    # STEP 6 — PREPARE OUTPUT FOLDERS
    # ==================================================
    if OUTPUT_RAW.exists():
        shutil.rmtree(OUTPUT_RAW)

    if OUTPUT_RESIZED.exists():
        shutil.rmtree(OUTPUT_RESIZED)

    OUTPUT_RAW.mkdir(parents=True, exist_ok=True)
    OUTPUT_RESIZED.mkdir(parents=True, exist_ok=True)

    # ==================================================
    # STEP 7 — RUN SAMPLE.PY
    # ==================================================
    for idx, batch_path in enumerate(batch_files, start=1):
        output_dir = OUTPUT_RAW / f"batch_{idx}"
        output_dir.mkdir(parents=True, exist_ok=True)

        print(f"\n===== Running {TARGET_NAME} batch {idx}/{len(batch_files)} =====")

        cmd = [
            sys.executable,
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

        batch_png_count = len(list(output_dir.glob("*.png")))
        print(f"Batch {idx} finished. PNGs: {batch_png_count}")

    generated_pngs = list(OUTPUT_RAW.rglob("*.png"))

    print("\nGenerated raw PNG count:", len(generated_pngs))
    print("Requested glyph count:", len(chars))

    if len(generated_pngs) != len(chars):
        print("WARNING: generated PNG count does not match requested character count.")

    # ==================================================
    # STEP 8 — RESIZE + REPLACE INTO NORMALIZED DATASET
    # ==================================================
    print("\nReplacing regenerated PNGs into normalized Noto dataset...")

    replaced = 0
    generated_cps = set()

    for src in generated_pngs:
        cp = extract_cp_from_filename(src.name)

        if cp is None:
            print("Skipping file with invalid name:", src.name)
            continue

        generated_cps.add(cp)

        normalized_name = f"U+{cp:04X}.png"
        dst_resized = OUTPUT_RESIZED / normalized_name
        dst_final = TARGET_NORMALIZED_DIR / normalized_name

        try:
            resize_and_save(src, dst_resized)
            resize_and_save(src, dst_final)
            print("Replaced:", normalized_name, repr(chr(cp)))
            replaced += 1
        except Exception as e:
            print(f"Could not replace {src.name}: {e}")

    requested_cps = {ord(ch) for ch in chars}
    missing_generated = sorted(requested_cps - generated_cps)

    print("\nReplacement complete.")
    print("Replaced count:", replaced)

    if missing_generated:
        print("\nMissing generated codepoints:")
        for cp in missing_generated:
            print(f"U+{cp:04X}", repr(chr(cp)))

    print("\nRaw output folder:")
    print(OUTPUT_RAW)

    print("\nResized output folder:")
    print(OUTPUT_RESIZED)

    print("\nUpdated normalized Noto dataset:")
    print(TARGET_NORMALIZED_DIR)

    print("\nDONE.")
    print("Now visually inspect the regenerated glyphs before rerunning the Noto vector/font pipeline.")


if __name__ == "__main__":
    main()