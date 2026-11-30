"""Genera los iconos PNG de Kanán a partir de static/core/img/logo-mark.svg.

    python3 scripts/make_icons.py

Requiere Pillow y ImageMagick (`magick`), que rasteriza el SVG. Los iconos
se escriben en static/core/img/ y son los que declara el manifiesto PWA.
"""

import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent
IMG_DIR = BASE_DIR / "static" / "core" / "img"
SVG = IMG_DIR / "logo-mark.svg"

BG = "#f6f3ee"
SIZES = {
    "icon-192.png": 192,
    "apple-touch-icon.png": 180,
}


def render(size, mark_ratio=1.0):
    """Rasteriza el SVG sobre el fondo crema y lo centra en un cuadrado."""
    if not shutil.which("magick"):
        raise SystemExit(
            "Falta ImageMagick. Instala el comando `magick` o usa los PNG ya "
            "incluidos en static/core/img/."
        )

    with tempfile.TemporaryDirectory() as tmp:
        master = Path(tmp) / "logo.png"
        subprocess.run(
            ["magick", "-background", BG, str(SVG), "-resize", f"{size}x{size}", str(master)],
            check=True,
        )
        image = Image.open(master).convert("RGB")

    if mark_ratio >= 1:
        return image

    canvas = Image.new("RGB", (size, size), BG)
    inner = round(size * mark_ratio)
    mark = image.resize((inner, inner), Image.LANCZOS)
    offset = (size - inner) // 2
    canvas.paste(mark, (offset, offset))
    return canvas


def main():
    base = render(512)
    base.save(IMG_DIR / "icon-512.png", optimize=True)

    for name, size in SIZES.items():
        if size == 512:
            continue
        base.resize((size, size), Image.LANCZOS).save(IMG_DIR / name, optimize=True)

    # Zona segura del 70 % para iconos maskable de Android.
    render(512, mark_ratio=0.7).save(IMG_DIR / "icon-maskable-512.png", optimize=True)
    print("Iconos actualizados desde", SVG.name)


if __name__ == "__main__":
    main()
