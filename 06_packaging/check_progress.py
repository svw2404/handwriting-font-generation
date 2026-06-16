from pathlib import Path


# =========================
# PATHS
# =========================

font_project = Path(r"C:\Users\user\Documents\AI\font_project")
final_dataset = Path(r"C:\Users\user\Documents\AI\final_font_dataset")
fontdiffuser = Path(r"C:\Users\user\Documents\AI\z_train\fontdiffuser-finetune")

# Final package folders
moe_package = final_dataset / "MOE113590032"
big5_package = final_dataset / "Big5113590032"
noto_package = final_dataset / "noto113590032"

# FontDiffuser generation output folders
moe_generated = fontdiffuser / "outputs_resized"
big5_generated = fontdiffuser / "big5_outputs_resized"
noto_generated = fontdiffuser / "noto_outputs_resized"

# Character-list files
big5_list = font_project / "outputs" / "big5_missing_8188.txt"
noto_list = font_project / "outputs" / "noto_missing_6595.txt"

image_exts = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tif", ".tiff"}


# =========================
# HELPERS
# =========================

def count_images(folder: Path) -> int:
    if not folder.exists():
        return 0

    return sum(
        1 for file in folder.rglob("*")
        if file.is_file() and file.suffix.lower() in image_exts
    )


def count_chars_in_txt(path: Path) -> int:
    if not path.exists():
        return 0

    text = path.read_text(encoding="utf-8-sig", errors="ignore")

    chars = []
    seen = set()

    for line in text.splitlines():
        if line == "":
            continue

        ch = line[0]

        if ch not in seen:
            chars.append(ch)
            seen.add(ch)

    return len(chars)


def status_line(name, actual, expected):
    status = "OK" if actual == expected else "CHECK"
    print(f"{name}: {actual} / expected {expected} [{status}]")


# =========================
# MAIN CHECK
# =========================

def main():
    print("========== CHARACTER LISTS ==========")
    status_line("Big5 missing list", count_chars_in_txt(big5_list), 8188)
    status_line("Noto missing list", count_chars_in_txt(noto_list), 6595)

    print()
    print("========== FONTDIFFUSER RAW GENERATION OUTPUTS ==========")
    status_line("MOE generated raw folder", count_images(moe_generated), 3296)
    status_line("Big5 generated raw folder", count_images(big5_generated), 8188)
    status_line("Noto generated raw folder", count_images(noto_generated), 6595)

    print()
    print("========== FINAL SUBMISSION PACKAGES ==========")
    # MOE merged package includes handwritten + generated, so your current expected count is 6122.
    status_line("MOE final package", count_images(moe_package), 6122)
    status_line("Big5 final package", count_images(big5_package), 8188)
    status_line("Noto final package", count_images(noto_package), 6595)

    print()
    print("========== INTERPRETATION ==========")

    moe_done = count_images(moe_package) == 6122
    big5_done = count_images(big5_package) == 8188 or count_images(big5_generated) == 8188
    noto_list_ready = count_chars_in_txt(noto_list) == 6595
    noto_done = count_images(noto_package) == 6595 or count_images(noto_generated) == 6595

    if moe_done:
        print("MOE/Simple looks DONE.")
    else:
        print("MOE/Simple needs checking.")

    if big5_done:
        print("Big5/Medium looks DONE or ready to package.")
    else:
        print("Big5/Medium is not done yet.")

    if noto_done:
        print("Noto/Strong looks DONE or ready to package.")
    elif noto_list_ready:
        print("Noto/Strong character list is ready, but generation/package is not complete yet.")
    else:
        print("Noto/Strong list is not ready yet. Run prepare_noto_missing_from_txt.py first.")


if __name__ == "__main__":
    main()