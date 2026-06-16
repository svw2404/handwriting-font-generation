import os
import argparse
import subprocess
import time
from pathlib import Path
from tqdm import tqdm
from PIL import Image


ROOT = Path(r"C:\Users\user\Documents\AI\svg\02-2_glyph_vector")
POTRACE_EXE = ROOT / "potrace.exe"


def convert_package(package_name: str):
    input_dir = ROOT / package_name / "final_dataset"
    output_dir = ROOT / package_name / "output"

    if not input_dir.exists():
        raise FileNotFoundError(f"Input final_dataset not found: {input_dir}")

    if not POTRACE_EXE.exists():
        raise FileNotFoundError(f"potrace.exe not found: {POTRACE_EXE}")

    if output_dir.exists():
        for f in output_dir.glob("*"):
            if f.is_file():
                f.unlink()
    else:
        output_dir.mkdir(parents=True, exist_ok=True)

    png_files = sorted(input_dir.glob("*.png"))

    if not png_files:
        print("No PNG files found.")
        return

    start_time = time.time()
    success_count = 0

    for img_path in tqdm(png_files, desc=f"Potrace {package_name}"):
        svg_path = output_dir / f"{img_path.stem}.svg"
        temp_bmp = output_dir / f"{img_path.stem}.bmp"

        try:
            with Image.open(img_path) as img:
                img = img.convert("L")

                threshold = 200
                binary_img = img.point(lambda p: 255 if p > threshold else 0, mode="1")
                binary_img.save(temp_bmp)

            subprocess.run(
                [
                    str(POTRACE_EXE),
                    "-s",
                    "--turdsize", "1",
                    "--alphamax", "1.0",
                    "--opttolerance", "0.2",
                    str(temp_bmp),
                    "-o", str(svg_path)
                ],
                check=True,
                capture_output=True
            )

            if temp_bmp.exists():
                os.remove(temp_bmp)

            success_count += 1

        except Exception as e:
            print(f"Failed to convert {img_path.name}: {e}")

    elapsed = time.time() - start_time

    print("\n======= POTRACE COMPLETE =======")
    print("Package:", package_name)
    print("Converted:", success_count, "/", len(png_files))
    print("Output:", output_dir)
    print("Time:", round(elapsed, 2), "seconds")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--package", required=True)
    args = parser.parse_args()

    convert_package(args.package)