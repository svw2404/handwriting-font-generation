from pathlib import Path
import shutil

handwritten_dir = Path(r"C:\Users\user\Documents\AI\svg\02-1_crop_paper\my_font")
generated_dir = Path(r"C:\Users\user\Documents\AI\z_train\fontdiffuser-finetune\outputs_resized")
output_dir = Path(r"C:\Users\user\Documents\AI\final_font_dataset\MOE113590032")

output_dir.mkdir(parents=True, exist_ok=True)

image_exts = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"}

handwritten_count = 0
generated_count = 0

for file in handwritten_dir.rglob("*"):
    if file.is_file() and file.suffix.lower() in image_exts:
        new_name = f"hw_{file.name}"
        shutil.copy2(file, output_dir / new_name)
        handwritten_count += 1

for file in generated_dir.rglob("*"):
    if file.is_file() and file.suffix.lower() in image_exts:
        new_name = f"gen_{file.name}"
        shutil.copy2(file, output_dir / new_name)
        generated_count += 1

print("Merge complete.")
print("Handwritten copied:", handwritten_count)
print("Generated copied:", generated_count)
print("Total in final folder:", handwritten_count + generated_count)
print("Output folder:", output_dir)