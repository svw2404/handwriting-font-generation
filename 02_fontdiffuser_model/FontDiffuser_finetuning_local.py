from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import sys
import os
import shutil
import subprocess


# ==================================================
# CONFIG
# ==================================================

STUDENT_ID = "113590032"

THIS_REPO_ROOT = Path(__file__).resolve().parent.parent
repo_root = Path(r"C:\Users\user\Documents\AI\z_train\fontdiffuser-finetune")
split_root = repo_root / "split_train_test"
requirements_file = THIS_REPO_ROOT / "requirements.txt"

font_path = Path(r"C:\Users\user\Documents\AI\svg\02-3_font_packager\final_font\Font_113590032.ttf")
char_list_path = repo_root / "1_MOE4808_newline.txt"

dataset_name = "my_font"
dataset_folder = split_root / dataset_name
zip_base = split_root / dataset_name
zip_path = split_root / f"{dataset_name}.zip"

experiment_name = f"FontDiffuser_{STUDENT_ID}_finetuning"
training_output = repo_root / "outputs" / experiment_name


# ==================================================
# HELPER
# ==================================================

def run_cmd(cmd, cwd=None):
    print("\nRunning:")
    print(" ".join(str(x) for x in cmd))
    result = subprocess.run(cmd, cwd=cwd, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(str(x) for x in cmd)}")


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

if not font_path.exists():
    raise FileNotFoundError(f"Font file not found: {font_path}")

if not char_list_path.exists():
    raise FileNotFoundError(f"Character list not found: {char_list_path}")

print("\nFont source:")
print(font_path)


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
        print("WARNING: CUDA is not available. Training will be very slow.")

except Exception as e:
    print("Torch check failed:", e)


# ==================================================
# STEP 3 â€” INSTALL REQUIREMENTS
# ==================================================

# IMPORTANT:
# Use Python 3.10 venv if possible.
# This repo may fail on Python 3.12/3.13.

run_cmd([sys.executable, "-m", "pip", "install", "--upgrade", "pip", "setuptools", "wheel"], cwd=repo_root)

# Install project requirements from this cleaned repository.
# If this fails because of kornia/kornia-rs, you are probably not using Python 3.10.
if not requirements_file.exists():
    raise FileNotFoundError(f"requirements.txt not found: {requirements_file}")

run_cmd([sys.executable, "-m", "pip", "install", "-r", str(requirements_file)], cwd=repo_root)

# Extra local dependencies.
run_cmd([sys.executable, "-m", "pip", "install", "pillow", "fonttools", "opencv-python", "pygame", "accelerate"], cwd=repo_root)


# ==================================================
# STEP 4 â€” DOWNLOAD / CHECK PRETRAINED CKPT
# ==================================================

download_script = repo_root / "download_ckpt.py"

if download_script.exists():
    run_cmd([sys.executable, str(download_script)], cwd=repo_root)
else:
    print("\ndownload_ckpt.py not found. Checking ckpt folder only.")

ckpt_dir = repo_root / "ckpt"

required_pretrained = [
    "scr_210000.pth",
    "unet.pth",
    "style_encoder.pth",
    "content_encoder.pth",
]

print("\nChecking pretrained checkpoint files:")

for file_name in required_pretrained:
    p = ckpt_dir / file_name
    if p.exists():
        print("Found:", p)
    else:
        print("Missing:", p)


# ==================================================
# STEP 5 â€” RENDER Font_113590032.ttf INTO PNG DATASET
# ==================================================

print("\nRendering font into PNG dataset...")

if dataset_folder.exists():
    shutil.rmtree(dataset_folder)

dataset_folder.mkdir(parents=True, exist_ok=True)

with open(char_list_path, "r", encoding="utf-8-sig") as f:
    chars = [line.strip() for line in f if line.strip()]

chars = list(dict.fromkeys(chars))

print("Total characters to render:", len(chars))
print("Dataset folder:", dataset_folder)

img_size = 300
font_size = 240

font = ImageFont.truetype(str(font_path), font_size)

for i, char in enumerate(chars, start=1):
    img = Image.new("L", (img_size, img_size), 255)
    draw = ImageDraw.Draw(img)

    bbox = draw.textbbox((0, 0), char, font=font)

    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]

    x = (img_size - w) // 2 - bbox[0]
    y = (img_size - h) // 2 - bbox[1]

    draw.text((x, y), char, fill=0, font=font)

    filename = f"{char}.png"
    img.save(dataset_folder / filename)

    if i % 500 == 0:
        print(f"Rendered {i}/{len(chars)}")

png_count = len(list(dataset_folder.glob("*.png")))

print("\nRendered PNG count:", png_count)

if png_count == 0:
    raise RuntimeError("No PNG files were rendered. Stop here.")


# ==================================================
# STEP 6 â€” ZIP DATASET
# ==================================================

if zip_path.exists():
    zip_path.unlink()

archive = shutil.make_archive(str(zip_base), "zip", str(dataset_folder))

print("\nCreated zip:")
print(archive)


# ==================================================
# STEP 7 â€” RUN colab_split_data.py
# ==================================================

split_script = THIS_REPO_ROOT / "legacy_unused" / "colab_split_data.py"

if not split_script.exists():
    raise FileNotFoundError(f"colab_split_data.py not found: {split_script}")

run_cmd([
    sys.executable,
    str(split_script),
    "--folder_param",
    dataset_name,
    "--repo_root",
    str(repo_root)
], cwd=THIS_REPO_ROOT)


# ==================================================
# STEP 8 â€” CHECK data_examples
# ==================================================

data_examples = repo_root / "data_examples"

print("\nChecking data_examples:")
print(data_examples)

if not data_examples.exists():
    raise FileNotFoundError("data_examples was not created. colab_split_data.py may have failed.")

for item in data_examples.iterdir():
    print(item)


# ==================================================
# STEP 9 â€” TRAIN FONTDIFFUSER
# ==================================================

print("\nTraining output will be saved to:")
print(training_output)

train_cmd = [
    sys.executable,
    "-m",
    "accelerate.commands.launch",
    "train.py",
    "--seed=123",
    f"--experience_name={experiment_name}",
    "--data_root=data_examples",
    f"--output_dir=outputs/{experiment_name}",
    "--report_to=tensorboard",
    "--resolution=96",
    "--style_image_size=96",
    "--content_image_size=96",
    "--content_encoder_downsample_size=3",
    "--channel_attn=True",
    "--content_start_channel=64",
    "--style_start_channel=64",
    "--train_batch_size=4",
    "--perceptual_coefficient=0.01",
    "--offset_coefficient=0.5",
    "--max_train_steps=5000",
    "--ckpt_interval=1000",
    "--gradient_accumulation_steps=1",
    "--log_interval=50",
    "--learning_rate=5e-5",
    "--lr_scheduler=linear",
    "--lr_warmup_steps=500",
    "--drop_prob=0.1",
    "--mixed_precision=fp16",
]

run_cmd(train_cmd, cwd=repo_root)


# ==================================================
# STEP 10 â€” VERIFY FINAL CHECKPOINT
# ==================================================

checkpoint_folder = training_output / "global_step_5000"

print("\nExpected checkpoint folder:")
print(checkpoint_folder)

if checkpoint_folder.exists():
    print("Checkpoint folder exists.")
    for p in checkpoint_folder.glob("*.pth"):
        print("Found:", p.name)
else:
    print("Checkpoint folder not found. Training may not have finished.")
