from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


FONT_PATH = Path(r"C:\Users\user\Documents\AI\font_project\inputs\NotoSansTC-ExtraLight.ttf")
OUT_DIR = Path(r"C:\Users\user\Documents\AI\final_font_dataset\noto113590032_normalized")

BAD_GLYPHS = {
    0x254C: "╌",
    0x301C: "〜",
    0x1F107: "🄇",
    0x3135: "ㄵ",
    0x31B7: "ㆷ",
    0xFFA5: "￥",
}

CANVAS = 300
FONT_SIZE = 210


def render_char(cp, ch):
    img = Image.new("RGBA", (CANVAS, CANVAS), (255, 255, 255, 255))
    draw = ImageDraw.Draw(img)

    font = ImageFont.truetype(str(FONT_PATH), FONT_SIZE)

    bbox = draw.textbbox((0, 0), ch, font=font)

    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    x = (CANVAS - text_w) // 2 - bbox[0]
    y = (CANVAS - text_h) // 2 - bbox[1]

    draw.text((x, y), ch, font=font, fill=(0, 0, 0, 255))

    out_path = OUT_DIR / f"U+{cp:04X}.png"
    img.save(out_path)

    print("Replaced with Noto fallback:", out_path.name, repr(ch))


def main():
    if not FONT_PATH.exists():
        raise FileNotFoundError(f"Missing font: {FONT_PATH}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for cp, ch in BAD_GLYPHS.items():
        render_char(cp, ch)

    print()
    print("Done. Replaced bad Noto glyphs with clean Noto Sans TC fallback PNGs.")


if __name__ == "__main__":
    main()