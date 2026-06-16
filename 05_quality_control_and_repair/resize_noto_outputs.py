from pathlib import Path
from PIL import Image
import shutil


output_root = Path(r"C:\Users\user\Documents\AI\z_train\fontdiffuser-finetune\noto_outputs_raw")
output_resized = Path(r"C:\Users\user\Documents\AI\z_train\fontdiffuser-finetune\noto_outputs_resized")

if not output_root.exists():
    raise FileNotFoundError(f"Noto raw output folder not found: {output_root}")

if output_resized.exists():
    shutil.rmtree(output_resized)

output_resized.mkdir(parents=True, exist_ok=True)

png_files = list(output_root.rglob("*.png"))

print("\nResizing Noto PNG files...")
print("Found:", len(png_files))

for file_path in png_files:
    try:
        rel_path = file_path.relative_to(output_root)
        new_path = output_resized / rel_path
        new_path.parent.mkdir(parents=True, exist_ok=True)

        with Image.open(file_path) as img:
            img = img.convert("RGBA")
            img_resized = img.resize((300, 300), Image.LANCZOS)
            img_resized.save(new_path)

    except Exception as e:
        print(f"Error: {file_path.name} -> {e}")

print("Resize finished.")
print("Resized PNG count:", len(list(output_resized.rglob('*.png'))))

zip_base = Path(r"C:\Users\user\Documents\AI\z_train\fontdiffuser-finetune\noto_outputs_resized")

archive = shutil.make_archive(str(zip_base), "zip", str(output_resized))

print("\nCreated local zip:")
print(archive)