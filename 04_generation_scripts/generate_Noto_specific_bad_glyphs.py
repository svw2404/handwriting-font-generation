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
FONT_PROJECT = Path(r"C:\Users\user\Documents\AI\font_project")

TARGET_NORMALIZED_DIR = Path(
    r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized"
)

ORIGINAL_HANDWRITING_FOLDER = Path(
    r"C:\Users\user\Documents\AI\svg\02-1_crop_paper\crop\crop_113590032_3"
)

BAD_GLYPHS = {
    0x254C: "╌",
    0x301C: "〜",
    0x1F107: "🄇",
    0x3135: "ㄵ",
    0x31B7: "ㆷ",
    0xFFA5: "￥",
}

REGEN_LIST = FONT_PROJECT / "outputs" / "noto_specific_bad_glyphs_regen.txt"
BATCH_FOLDER = FONT_PROJECT / "batches" / "Noto_Specific_Bad_Glyphs"

OUTPUT_RAW = REPO_ROOT / "noto_specific_bad_glyphs_raw"
OUTPUT_RESIZED = REPO_ROOT / "noto_specific_bad_glyphs_resized"

experiment_name = f"FontDiffuser_{STUDENT_ID}_finetuning"
source_checkpoint_folder = REPO_ROOT / "outputs" / experiment_name / "global_step_5000"
target_ckpt_folder = REPO_ROOT / "ckpt"

style_image_source = ORIGINAL_HANDWRITING_FOLDER / "U+4E4B_24.png"
style_image_target = REPO_ROOT / "data_examples" / "sampling" / "example_style.png"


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
        errors="replace",
    )

    if result.stdout:
        print(result.stdout[-3000:])

    if result.stderr:
        print(result.stderr[-3000:])

    if result.returncode != 0:
        raise RuntimeError("Command failed.")

    return result


def resize_and_save(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(src) as img:
        img = img.convert("RGBA")
        img = img.resize((300, 300), Image.LANCZOS)
        img.save(dst)


# ==================================================
# MAIN
# ==================================================

def main():
    os.chdir(REPO_ROOT)

    print("=" * 70)
    print("REGENERATING SPECIFIC BAD NOTO GLYPHS WITH SAMPLE.PY")
    print("=" * 70)

    print("Python:", sys.executable)
    print("Repo:", REPO_ROOT)

    if not (REPO_ROOT / "sample.py").exists():
        raise FileNotFoundError("sample.py not found.")

    if not TARGET_NORMALIZED_DIR.exists():
        raise FileNotFoundError(f"Target normalized folder not found: {TARGET_NORMALIZED_DIR}")

    # ------------------------------
    # Write character list
    # ------------------------------
    REGEN_LIST.parent.mkdir(parents=True, exist_ok=True)

    chars = list(BAD_GLYPHS.values())

    with open(REGEN_LIST, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(chars))

    print("\nCharacters to regenerate:", len(chars))
    for cp, ch in BAD_GLYPHS.items():
        print(f"U+{cp:04X}", repr(ch))

    print("Regeneration list:", REGEN_LIST)

    # ------------------------------
    # Check GPU
    # ------------------------------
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

    # ------------------------------
    # Copy checkpoints
    # ------------------------------
    if not source_checkpoint_folder.exists():
        raise FileNotFoundError(f"Checkpoint folder not found: {source_checkpoint_folder}")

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
            raise FileNotFoundError(f"Missing checkpoint: {src}")

        shutil.copy2(src, dst)
        print("Copied checkpoint:", file_name)

    for file_name in optional_files:
        src = source_checkpoint_folder / file_name
        dst = target_ckpt_folder / file_name

        if src.exists():
            shutil.copy2(src, dst)
            print("Copied optional checkpoint:", file_name)

    # ------------------------------
    # Copy style image
    # ------------------------------
    if not style_image_source.exists():
        raise FileNotFoundError(f"Style image not found: {style_image_source}")

    style_image_target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(style_image_source, style_image_target)

    print("Style image copied to:", style_image_target)

    # ------------------------------
    # Prepare output folders
    # ------------------------------
    if OUTPUT_RAW.exists():
        shutil.rmtree(OUTPUT_RAW)

    if OUTPUT_RESIZED.exists():
        shutil.rmtree(OUTPUT_RESIZED)

    if BATCH_FOLDER.exists():
        shutil.rmtree(BATCH_FOLDER)

    OUTPUT_RAW.mkdir(parents=True, exist_ok=True)
    OUTPUT_RESIZED.mkdir(parents=True, exist_ok=True)
    BATCH_FOLDER.mkdir(parents=True, exist_ok=True)

    batch_path = BATCH_FOLDER / "Noto_specific_bad_glyphs_batch_1.txt"

    with open(batch_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(chars))

    output_dir = OUTPUT_RAW / "batch_1"
    output_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------
    # Run sample.py
    # ------------------------------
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

    generated_pngs = list(OUTPUT_RAW.rglob("*.png"))

    print("\nGenerated raw PNG count:", len(generated_pngs))
    print("Expected:", len(chars))

    # ------------------------------
    # Resize and replace into normalized dataset
    # ------------------------------
    replaced = 0

    for src in generated_pngs:
        # sample.py usually saves as U+XXXX.png
        name = src.name.upper()

        # Normalize to U+XXXX / U+XXXXX format
        # The filename from sample.py should already be okay.
        dst_resized = OUTPUT_RESIZED / src.name
        resize_and_save(src, dst_resized)

        # Replace into final normalized Noto folder
        dst_final = TARGET_NORMALIZED_DIR / src.name.upper()
        resize_and_save(src, dst_final)

        print("Replaced:", dst_final.name)
        replaced += 1

    print("\nReplacement complete.")
    print("Replaced PNGs:", replaced)
    print("Target folder:", TARGET_NORMALIZED_DIR)

    if replaced != len(chars):
        print("WARNING: Not all requested glyphs were generated.")
        print("If sample.py still produces blobs or blanks, the model may not handle these rare symbols well.")


if __name__ == "__main__":
    main()