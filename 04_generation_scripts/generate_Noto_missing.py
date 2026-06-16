from pathlib import Path
from PIL import Image
import sys
import os
import shutil
import subprocess


# ==================================================
# CONFIG — NOTO / STRONG
# ==================================================

STUDENT_ID = "113590032"

REPO_ROOT = Path(r"C:\Users\user\Documents\AI\z_train\fontdiffuser-finetune")
PROJECT_ROOT = Path(r"C:\Users\user\Documents\AI\font_project")
FINAL_DATASET_ROOT = Path(r"C:\Users\user\Documents\AI\final_font_dataset")

TARGET_NAME = "Noto"

INPUT_MISSING_LIST = Path(
    r"C:\Users\user\Documents\AI\font_project\outputs\noto_missing_6595.txt"
)

ORIGINAL_HANDWRITING_FOLDER = Path(
    r"C:\Users\user\Documents\AI\svg\02-1_crop_paper\crop\crop_113590032_3"
)

FINAL_FOLDER_NAME = "noto113590032"

OUTPUT_RAW = REPO_ROOT / "noto_outputs_raw"
OUTPUT_FINAL = FINAL_DATASET_ROOT / FINAL_FOLDER_NAME
BATCH_FOLDER = PROJECT_ROOT / "batches" / TARGET_NAME

experiment_name = f"FontDiffuser_{STUDENT_ID}_finetuning"
source_checkpoint_folder = REPO_ROOT / "outputs" / experiment_name / "global_step_5000"
target_ckpt_folder = REPO_ROOT / "ckpt"

style_image_source = ORIGINAL_HANDWRITING_FOLDER / "U+4E4B_24.png"
style_image_target = REPO_ROOT / "data_examples" / "sampling" / "example_style.png"

BATCH_SIZE = 400

# Your actual computed Noto missing list is 6594.
# TA expected 6595, but your verified source files produce 6594.
EXPECTED_GENERATED = 6594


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
        print(result.stdout[-3000:])

    if result.returncode != 0:
        if result.stderr:
            print(result.stderr)
        raise RuntimeError(f"Command failed: {' '.join(str(x) for x in cmd)}")

    return result


def resize_and_save(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(src) as img:
        img = img.convert("RGBA")
        img_resized = img.resize((300, 300), Image.LANCZOS)
        img_resized.save(dst)


def read_missing_char_list(path):
    """
    Reads one character per line.
    Important:
    Do NOT use strip(), because the Noto missing list includes space-like characters.
    """
    chars = []

    with open(path, "r", encoding="utf-8-sig", errors="ignore") as f:
        for line in f.read().splitlines():
            if line == "":
                continue

            # Keep the first character exactly, even if it is a normal space or NBSP.
            chars.append(line[0])

    # Remove duplicates while preserving order
    return list(dict.fromkeys(chars))


# ==================================================
# STEP 1 — BASIC CHECKS
# ==================================================

os.chdir(REPO_ROOT)

print("=" * 70)
print(f"STARTING FINAL PACKAGE GENERATION: {TARGET_NAME}")
print("=" * 70)

print("Repo:", REPO_ROOT)
print("Project:", PROJECT_ROOT)
print("Python:", sys.executable)

if not REPO_ROOT.exists():
    raise FileNotFoundError(f"Repo folder not found: {REPO_ROOT}")

if not (REPO_ROOT / "sample.py").exists():
    raise FileNotFoundError(f"sample.py not found in: {REPO_ROOT}")

if not INPUT_MISSING_LIST.exists():
    raise FileNotFoundError(f"Missing character list: {INPUT_MISSING_LIST}")

if not ORIGINAL_HANDWRITING_FOLDER.exists():
    raise FileNotFoundError(f"Original handwriting folder not found: {ORIGINAL_HANDWRITING_FOLDER}")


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
# STEP 5 — PREPARE FINAL FOLDER
# ==================================================

if OUTPUT_FINAL.exists():
    shutil.rmtree(OUTPUT_FINAL)

OUTPUT_FINAL.mkdir(parents=True, exist_ok=True)

print("\nNoto package will contain generated Strong characters only.")
print("Original handwritten PNGs are NOT copied for Noto.")


# ==================================================
# STEP 6 — READ MISSING CHARACTER LIST
# ==================================================

chars = read_missing_char_list(INPUT_MISSING_LIST)

print("\nMissing character list:")
print(INPUT_MISSING_LIST)
print("Characters to generate:", len(chars))
print("Expected characters:", EXPECTED_GENERATED)
print("First 20:", chars[:20])

if len(chars) != EXPECTED_GENERATED:
    raise ValueError(
        f"Noto character list count is {len(chars)}, expected {EXPECTED_GENERATED}."
    )


# ==================================================
# STEP 7 — CREATE BATCH FILES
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

print("Total batches:", len(batch_files))


# ==================================================
# STEP 8 — RUN SAMPLE.PY
# ==================================================

if OUTPUT_RAW.exists():
    shutil.rmtree(OUTPUT_RAW)

OUTPUT_RAW.mkdir(parents=True, exist_ok=True)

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
print("Expected generated:", len(chars))

if len(generated_pngs) != len(chars):
    print("WARNING: raw generated PNG count does not match character count.")


# ==================================================
# STEP 9 — RESIZE GENERATED PNGS INTO FINAL FOLDER
# ==================================================

print("\nCopying generated Noto PNGs into final package...")

copied_generated_count = 0

for src in generated_pngs:
    dst = OUTPUT_FINAL / src.name

    try:
        resize_and_save(src, dst)
        copied_generated_count += 1
    except Exception as e:
        print(f"Could not copy generated {src.name}: {e}")

print("Generated PNGs copied:", copied_generated_count)


# ==================================================
# STEP 10 — ZIP FINAL OUTPUT
# ==================================================

final_count = len(list(OUTPUT_FINAL.glob("*.png")))

print("\nFinal package folder:")
print(OUTPUT_FINAL)
print("Final PNG count:", final_count)
print("Expected final PNG count:", EXPECTED_GENERATED)

if final_count != EXPECTED_GENERATED:
    print("WARNING: final Noto package count does not match expected count.")

zip_base = FINAL_DATASET_ROOT / FINAL_FOLDER_NAME
archive = shutil.make_archive(str(zip_base), "zip", str(OUTPUT_FINAL))

print("\nCreated zip:")
print(archive)

print("\nDONE:", TARGET_NAME)