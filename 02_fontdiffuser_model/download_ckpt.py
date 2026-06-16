import os
import subprocess
import sys


try:
    import gdown
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "gdown"], check=True)
    import gdown


FILES = {
    "1UF4nIcL3PRJeQOQOPFFuGzj30v67rlNn": "ckpt/scr_210000.pth",
    "1XIY1QnEIKYmciFnxJ0r48f2LpS8KfZXh": "ckpt/unet.pth",
    "1-ywYwsfr8ryE86FgY9Xlub2uhPzZ_WWR": "ckpt/style_encoder.pth",
    "1xX-yTNXhniBNR9R5sc1v7-Ghd64HsKIo": "ckpt/content_encoder.pth",
}


def main():
    os.makedirs("ckpt", exist_ok=True)
    for file_id, output_path in FILES.items():
        print(f"Downloading to {output_path} ...")
        gdown.download(id=file_id, output=output_path, quiet=False)


if __name__ == "__main__":
    main()
