import argparse
import os
import random
import shutil


def build_parser():
    parser = argparse.ArgumentParser(
        description="Select and copy font images into FontDiffuser train format."
    )
    parser.add_argument(
        "--folder_param",
        type=str,
        required=True,
        help="Source folder name or path, e.g. 112598018",
    )
    parser.add_argument(
        "--repo_root",
        type=str,
        default=None,
        help="Path to the FontDiffuser repo root. Defaults to the parent of this script folder.",
    )
    parser.add_argument(
        "--output_dir",
        type=str,
        default=None,
        help="Destination for the generated train dataset. Defaults to <repo_root>/data_examples/train",
    )
    parser.add_argument(
        "--train_txt_out",
        type=str,
        default=None,
        help="Optional path to also copy train.txt to.",
    )
    parser.add_argument(
        "--max_samples",
        type=int,
        default=800,
        help="Maximum number of shared characters to sample.",
    )
    return parser


def is_chinese(char):
    return "\u4e00" <= char <= "\u9fff"


def decode_filename(filename):
    base, _ = os.path.splitext(filename)
    if base.startswith("U+"):
        try:
            return chr(int(base[2:], 16))
        except ValueError:
            return None
    return None


def get_chinese_images(directory):
    images = {}
    for file in os.listdir(directory):
        if file.lower().endswith((".png", ".jpg", ".jpeg")):
            char = decode_filename(file)
            if char and is_chinese(char) and char not in images:
                images[char] = os.path.join(directory, file)
    return images


def main():
    args = build_parser().parse_args()
    folder_param = args.folder_param.strip()

    script_dir = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.abspath(args.repo_root) if args.repo_root else os.path.dirname(script_dir)

    source_dir1 = folder_param if os.path.isabs(folder_param) else os.path.join(script_dir, folder_param)
    source_dir2 = os.path.join(script_dir, "Noto_Sans_TC_JPG")
    style_name = os.path.basename(os.path.normpath(folder_param))

    working_train_dir = os.path.join(script_dir, "train")
    target_dir1 = os.path.join(working_train_dir, "TargetImage", style_name)
    target_dir2 = os.path.join(working_train_dir, "ContentImage")

    if not os.path.isdir(source_dir1):
        raise FileNotFoundError(f"Source folder not found: {source_dir1}")
    if not os.path.isdir(source_dir2):
        raise FileNotFoundError(f"Reference folder not found: {source_dir2}")

    os.makedirs(target_dir1, exist_ok=True)
    os.makedirs(target_dir2, exist_ok=True)

    images1 = get_chinese_images(source_dir1)
    images2 = get_chinese_images(source_dir2)

    common_chars = list(set(images1.keys()) & set(images2.keys()))
    print("Common Chinese character count:", len(common_chars))
    if not common_chars:
        raise RuntimeError("No shared Chinese characters were found between the source folder and Noto_Sans_TC_JPG.")

    select_count = min(args.max_samples, len(common_chars))
    selected_chars = random.sample(common_chars, select_count)
    print("Randomly selected characters:", selected_chars)

    local_train_txt = os.path.join(script_dir, "train.txt")
    with open(local_train_txt, "w", encoding="utf-8") as f:
        for char in selected_chars:
            f.write(f"{char}\n")

    for char in selected_chars:
        source_path1 = images1[char]
        target_path1 = os.path.join(target_dir1, f"{style_name}+{char}.jpg")
        shutil.copy2(source_path1, target_path1)

        source_path2 = images2[char]
        target_path2 = os.path.join(target_dir2, f"{char}.jpg")
        shutil.copy2(source_path2, target_path2)

    print("Files copied and renamed successfully.")

    final_target = os.path.abspath(args.output_dir) if args.output_dir else os.path.join(repo_root, "data_examples", "train")
    if os.path.exists(final_target):
        shutil.rmtree(final_target)
    shutil.copytree(working_train_dir, final_target)
    print(f"Train dataset copied to: {final_target}")

    if args.train_txt_out:
        train_txt_out = os.path.abspath(args.train_txt_out)
        os.makedirs(os.path.dirname(train_txt_out), exist_ok=True)
        shutil.copy(local_train_txt, train_txt_out)
        print(f"train.txt copied to: {train_txt_out}")


if __name__ == "__main__":
    main()
