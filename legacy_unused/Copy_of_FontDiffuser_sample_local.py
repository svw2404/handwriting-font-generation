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

repo_root = Path(r"C:\Users\user\Documents\AI\z_train\fontdiffuser-finetune")

experiment_name = f"FontDiffuser_{STUDENT_ID}_finetuning"
source_checkpoint_folder = repo_root / "outputs" / experiment_name / "global_step_5000"
target_ckpt_folder = repo_root / "ckpt"

style_image_source = Path(r"C:\Users\user\Documents\AI\svg\02-1_crop_paper\crop\crop_113590032_3\U+4E4B_24.png")
style_image_target = repo_root / "data_examples" / "sampling" / "example_style.png"

manuscripts_path = repo_root / "0_written_newline.txt"
font_package_path = repo_root / "1_MOE4808_newline.txt"
vtxt_path = repo_root / "V.txt"

output_root = repo_root / "outputs_generater_character_list"
output_resized = repo_root / "outputs_resized"


# ==================================================
# HELPER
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


# ==================================================
# STEP 1 â€” BASIC CHECKS
# ==================================================

os.chdir(repo_root)

print("Using local repo:")
print(repo_root)

print("\nPython executable:")
print(sys.executable)

print("\nPython version:")
print(sys.version)

if not repo_root.exists():
    raise FileNotFoundError(f"Repo folder not found: {repo_root}")


# ==================================================
# STEP 2 â€” CHECK PYTORCH / GPU
# ==================================================

try:
    import torch
    print("\nGPU available:", torch.cuda.is_available())
    print("PyTorch version:", torch.__version__)

    if torch.cuda.is_available():
        print("GPU name:", torch.cuda.get_device_name(0))
    else:
        print("WARNING: CUDA is not available. Sampling will be very slow.")

except Exception as e:
    print("Torch check failed:", e)


# ==================================================
# STEP 3 â€” INSTALL REQUIREMENTS
# ==================================================

run_cmd([sys.executable, "-m", "pip", "install", "-r", "requirements_windows.txt"], cwd=repo_root)
run_cmd([sys.executable, "-m", "pip", "install", "pillow"], cwd=repo_root)


# ==================================================
# STEP 4 â€” COPY FINETUNED CHECKPOINTS INTO ckpt/
# ==================================================

print("\nSource checkpoint folder:")
print(source_checkpoint_folder)

if not source_checkpoint_folder.exists():
    raise FileNotFoundError(
        f"Finetuned checkpoint folder not found: {source_checkpoint_folder}\n"
        "Run finetuning first and make sure global_step_5000 exists."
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

    print("Copying:", src)
    shutil.copy2(src, dst)

for file_name in optional_files:
    src = source_checkpoint_folder / file_name
    dst = target_ckpt_folder / file_name

    if src.exists():
        print("Copying optional:", src)
        shutil.copy2(src, dst)
    else:
        print("Optional file not found, skipping:", src)

scr_path = target_ckpt_folder / "scr_210000.pth"

if not scr_path.exists():
    print("WARNING: scr_210000.pth is missing.")
    print("If sample.py fails, run download_ckpt.py again.")
else:
    print("scr_210000.pth exists.")

print("Checkpoint copy done.")


# ==================================================
# STEP 5 â€” COPY STYLE REFERENCE IMAGE
# ==================================================

if not style_image_source.exists():
    raise FileNotFoundError(f"Style image not found: {style_image_source}")

style_image_target.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(style_image_source, style_image_target)

print("\nStyle image copied to:")
print(style_image_target)


# ==================================================
# STEP 6 â€” CREATE V.txt
# ==================================================

if not manuscripts_path.exists():
    raise FileNotFoundError(f"Missing file: {manuscripts_path}")

if not font_package_path.exists():
    raise FileNotFoundError(f"Missing file: {font_package_path}")

with open(manuscripts_path, "r", encoding="utf-8-sig") as file:
    manuscripts_text = file.read()

with open(font_package_path, "r", encoding="utf-8-sig") as file:
    font_package_text = file.read()

set_manuscripts = set(c for c in manuscripts_text if c.strip())
set_font_package = set(c for c in font_package_text if c.strip())

unseen_chars = sorted(set_font_package - set_manuscripts)

with open(vtxt_path, "w", encoding="utf-8", newline="\n") as file:
    file.write("\n".join(unseen_chars))

print("\nUpdated V.txt:")
print(vtxt_path)
print("Characters to generate:", len(unseen_chars))
print("First 20:", unseen_chars[:20])


# ==================================================
# STEP 7 â€” SAMPLE / GENERATE CHARACTERS IN BATCHES
# ==================================================

if output_root.exists():
    shutil.rmtree(output_root)

output_root.mkdir(parents=True, exist_ok=True)

with open(vtxt_path, "r", encoding="utf-8-sig") as f:
    chars = [line.strip() for line in f if line.strip()]

chars = list(dict.fromkeys(chars))

print("\nTotal characters to sample:", len(chars))

batch_size = 400
batch_files = []

for i in range(0, len(chars), batch_size):
    batch_chars = chars[i:i + batch_size]
    batch_num = i // batch_size + 1
    batch_path = repo_root / f"V_batch_{batch_num}.txt"

    with open(batch_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(batch_chars))

    batch_files.append(batch_path)

print("Total batches:", len(batch_files))

for idx, batch_path in enumerate(batch_files, start=1):
    output_dir = output_root / f"batch_{idx}"
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n===== Running batch {idx}/{len(batch_files)}: {batch_path.name} =====")

    cmd = [
        sys.executable,
        "sample.py",
        "--ckpt_dir=ckpt/",
        "--style_image_path=data_examples/sampling/example_style.png",
        "--save_image",
        "--character_input",
        f"--character_list_path={batch_path.name}",
        f"--save_image_dir={output_dir.as_posix()}/",
        "--device=cuda:0",
        "--algorithm_type=dpmsolver++",
        "--guidance_type=classifier-free",
        "--guidance_scale=7.5",
        "--num_inference_steps=20",
        "--method=multistep",
    ]

    run_cmd(cmd, cwd=repo_root)

    batch_png_count = len(list(output_dir.glob("*.png")))
    print(f"Batch {idx} finished. PNGs: {batch_png_count}")

png_files = list(output_root.rglob("*.png"))

print("\nAll batches finished.")
print("Total PNG count:", len(png_files))
print("Expected:", len(chars))

for d in sorted(output_root.glob("batch_*")):
    print(d.name, len(list(d.glob("*.png"))))


# ==================================================
# STEP 8 â€” RESIZE TO 300x300
# ==================================================

if output_resized.exists():
    shutil.rmtree(output_resized)

output_resized.mkdir(parents=True, exist_ok=True)

png_files = list(output_root.rglob("*.png"))

print("\nResizing PNG files...")
print("Found:", len(png_files))

for file_path in png_files:
    try:
        rel_path = file_path.relative_to(output_root)
        new_path = output_resized / rel_path
        new_path.parent.mkdir(parents=True, exist_ok=True)

        with Image.open(file_path) as img:
            img_resized = img.resize((300, 300), Image.LANCZOS)
            img_resized.save(new_path)

    except Exception as e:
        print(f"Error: {file_path.name} -> {e}")

print("Resize finished.")
print("Resized PNG count:", len(list(output_resized.rglob("*.png"))))


# ==================================================
# STEP 9 â€” ZIP FINAL RESIZED OUTPUTS
# ==================================================

zip_base = repo_root / "outputs_resized"

archive = shutil.make_archive(str(zip_base), "zip", str(output_resized))

print("\nCreated local zip:")
print(archive)
