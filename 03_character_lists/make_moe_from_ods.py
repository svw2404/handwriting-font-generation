from pathlib import Path
import pandas as pd


ods_file = Path(r"C:\Users\user\Documents\AI\font_project\inputs\MOE4808.ods")
output_file = Path(r"C:\Users\user\Documents\AI\font_project\inputs\1_MOE4808_newline.txt")

EXPECTED = 4808


def is_cjk(ch):
    code = ord(ch)
    return (
        0x4E00 <= code <= 0x9FFF or
        0x3400 <= code <= 0x4DBF or
        0xF900 <= code <= 0xFAFF
    )


def main():
    if not ods_file.exists():
        raise FileNotFoundError(ods_file)

    sheets = pd.read_excel(ods_file, sheet_name=None, header=None, engine="odf")

    chars = []
    seen = set()

    for sheet_name, df in sheets.items():
        for value in df.values.flatten():
            if pd.isna(value):
                continue

            text = str(value).strip()

            for ch in text:
                if is_cjk(ch) and ch not in seen:
                    chars.append(ch)
                    seen.add(ch)

    output_file.write_text("\n".join(chars) + "\n", encoding="utf-8")

    print("MOE file created:")
    print(output_file)
    print("MOE characters:", len(chars), "/ expected", EXPECTED)
    print("First 20:", chars[:20])

    if len(chars) == EXPECTED:
        print("OK: MOE count matches 4808.")
    else:
        print("CHECK: MOE count does not match 4808.")
        print("Open the ODS and make sure this is the correct MOE common-character file.")


if __name__ == "__main__":
    main()