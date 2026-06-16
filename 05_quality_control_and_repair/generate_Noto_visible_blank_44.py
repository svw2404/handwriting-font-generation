from pathlib import Path
from PIL import Image
import sys
import os
import shutil
import subprocess


# ==================================================
# CONFIG
# ==================================================

STUDENT_ID = "113590032"

REPO_ROOT = Path(r"C:\Users\user\Documents\AI\z_train\fontdiffuser-finetune")
PROJECT_ROOT = Path(r"C:\Users\user\Documents\AI\font_project")
FINAL_DATASET_ROOT = Path(r"C:\Users\user\Documents\AI\final_font_dataset")

TARGET_NAME = "Noto_visible_blank_44"

INPUT_LIST = PROJECT_ROOT / "outputs" / "noto_visible_blank_44.txt"

TARGET_NORMALIZED_DIR = FINAL_DATASET_ROOT / "noto113590032_normalized"

ORIGINAL_HANDWRITING_FOLDER = Path(
    r"C:\Users\user\Documents\AI\svg\02-1_crop_paper\crop\crop_113590032_3"
)

OUTPUT_RAW = REPO_ROOT / "noto_visible_blank_44_raw"
OUTPUT_RESIZED = REPO_ROOT / "noto_visible_blank_44_resized"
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


# ==================================================
# MAIN
# ==================================================

def main():
    os.chdir(REPO_ROOT)

    print("=" * 70)
    print("REGENERATING EXACTLY THE CURRENT 44 VISIBLE BLANK NOTO GLYPHS")
    print("=" * 70)

    print("Repo:", REPO_ROOT)
    print("Python:", sys.executable)

    if not (REPO_ROOT / "sample.py").exists():
        raise FileNotFoundError(f"sample.py not found in: {REPO_ROOT}")

    if not INPUT_LIST.exists():
        raise FileNotFoundError(f"Input list not found: {INPUT_LIST}")

    if not TARGET_NORMALIZED_DIR.exists():
        raise FileNotFoundError(f"Normalized Noto dataset not found: {TARGET_NORMALIZED_DIR}")

    if not ORIGINAL_HANDWRITING_FOLDER.exists():
        raise FileNotFoundError(f"Original handwriting folder not found: {ORIGINAL_HANDWRITING_FOLDER}")

    chars = read_char_list(INPUT_LIST)

    print("Characters loaded:", len(chars))
    for ch in chars:
        print(f"U+{ord(ch):04X}", repr(ch))

    if len(chars) != 44:
        print(f"WARNING: current extracted visible blank count is {len(chars)}, not 44.")
        print("If that is expected from your current state, continue. Otherwise stop and inspect the txt.")

    try:
        import torch
        print("\nGPU available:", torch.cuda.is_available())
        print("PyTorch version:", torch.__version__)
        if torch.cuda.is_available():
            print("GPU name:", torch.cuda.get_device_name(0))
        else:
            print("WARNING: CUDA is not available.")
    except Exception as e:
        print("Torch check failed:", e)

    if not source_checkpoint_folder.exists():
        raise FileNotFoundError(f"Checkpoint folder not found: {source_checkpoint_folder}")

    target_ckpt_folder.mkdir(parents=True, exist_ok=True)

    for file_name in ["content_encoder.pth", "style_encoder.pth", "unet.pth"]:
        src = source_checkpoint_folder / file_name
        dst = target_ckpt_folder / file_name
        if not src.exists():
            raise FileNotFoundError(f"Missing checkpoint: {src}")
        shutil.copy2(src, dst)

    total_model = source_checkpoint_folder / "total_model.pth"
    if total_model.exists():
        shutil.copy2(total_model, target_ckpt_folder / "total_model.pth")

    if not style_image_source.exists():
        raise FileNotFoundError(f"Style image not found: {style_image_source}")

    style_image_target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(style_image_source, style_image_target)

    if OUTPUT_RAW.exists():
        shutil.rmtree(OUTPUT_RAW)
    if OUTPUT_RESIZED.exists():
        shutil.rmtree(OUTPUT_RESIZED)
    if BATCH_FOLDER.exists():
        shutil.rmtree(BATCH_FOLDER)

    OUTPUT_RAW.mkdir(parents=True, exist_ok=True)
    OUTPUT_RESIZED.mkdir(parents=True, exist_ok=True)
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

    for idx, batch_path in enumerate(batch_files, start=1):
        output_dir = OUTPUT_RAW / f"batch_{idx}"
        output_dir.mkdir(parents=True, exist_ok=True)

        print(f"\n===== Running batch {idx}/{len(batch_files)} =====")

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

        print("Batch PNG count:", len(list(output_dir.glob('*.png'))))

    generated_pngs = list(OUTPUT_RAW.rglob("*.png"))

    print("\nGenerated raw PNG count:", len(generated_pngs))
    print("Requested count:", len(chars))

    replaced = 0

    for src in generated_pngs:
        dst_resized = OUTPUT_RESIZED / src.name.upper()
        dst_final = TARGET_NORMALIZED_DIR / src.name.upper()

        resize_and_save(src, dst_resized)
        resize_and_save(src, dst_final)

        print("Replaced:", src.name.upper())
        replaced += 1

    print("\nReplacement complete.")
    print("Replaced:", replaced)
    print("Raw output:", OUTPUT_RAW)
    print("Resized output:", OUTPUT_RESIZED)
    print("Updated normalized dataset:", TARGET_NORMALIZED_DIR)
    print("\nDONE. Now inspect visually before rerunning the Noto SVG/font pipeline.")


if __name__ == "__main__":
    main()