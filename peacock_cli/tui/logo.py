"""رسم لوجو بيكوك كودكس جوه التيرمنال: تصغير الصورة لخلايا ولونين لكل خلية.

كل خلية بتاخد بكسلين من الصورة: العلوي كلون النص والسفلي كلون الخلفية،
والحرف ▀ بيرسم الاتنين. النتيجة نفس الصورة بألوانها الحقيقية بمقاس التيرمنال.
"""
import os
import sys
from pathlib import Path

from .cells import Cell

LOGO_CANDIDATES = (
    ("assets", "branding", "peacock-codex-icon-256.png"),
    ("assets", "branding", "peacock-codex-icon.png"),
    ("assets", "branding", "peacock-codex.ico"),
)
BACKGROUND = (1, 10, 27)


def _bundle_root():
    """مكان ملفات الحزمة: جوّه exe المضغوط أو جنب الكود."""
    override = os.environ.get("PEACOCK_ASSETS")
    if override:
        return Path(override).expanduser()
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        return Path(meipass)
    return Path(__file__).resolve().parents[2]


def logo_path():
    root = _bundle_root()
    for parts in LOGO_CANDIDATES:
        candidate = root.joinpath(*parts)
        if candidate.is_file():
            return candidate
    return None


def _load_image(path):
    from PIL import Image

    image = Image.open(path)
    if image.mode != "RGBA":
        image = image.convert("RGBA")
    return image


def _composite(image, background=BACKGROUND):
    from PIL import Image

    canvas = Image.new("RGBA", image.size, tuple(background) + (255,))
    canvas.alpha_composite(image)
    return canvas.convert("RGB")


def _quantize(pixel, colors):
    """أقرب لون في لوحة محدودة (للترمنالات اللي مش بتدعم truecolor)."""
    best = min(colors, key=lambda c: (c[0] - pixel[0]) ** 2 + (c[1] - pixel[1]) ** 2 + (c[2] - pixel[2]) ** 2)
    return best


def _ansi16():
    return [
        (0, 0, 0), (128, 0, 0), (0, 128, 0), (128, 128, 0),
        (0, 0, 128), (128, 0, 128), (0, 128, 128), (192, 192, 192),
        (128, 128, 128), (255, 0, 0), (0, 255, 0), (255, 255, 0),
        (0, 0, 255), (255, 0, 255), (0, 255, 255), (255, 255, 255),
    ]


def render_logo(width, height, color_level="truecolor", path=None, background=BACKGROUND):
    """مصفوفة خلايا بمقاس (width, height) فيها اللوجو.

    بيرجع قائمة صفوف من الخلايا، أو None لو الصورة مش موجودة.
    """
    if width < 4 or height < 2:
        return None
    path = path or logo_path()
    if path is None:
        return None

    image = _composite(_load_image(path), background)
    pixels = image.resize((width, height * 2), resample=1)  # 1 = LANCZOS
    palette = _ansi16() if color_level in ("16", "mono") else None

    rows = []
    for row in range(height):
        line = []
        for col in range(width):
            top = pixels.getpixel((col, row * 2))
            bottom = pixels.getpixel((col, row * 2 + 1))
            if color_level == "mono":
                # درجات رمادية بحروف: أوضح للترمنالات اللي مفيهاش لون
                shade = sum(top) / 3
                char = " ░▒▓█"[min(4, int(shade / 51) + 1)] if shade > 8 else " "
                line.append(Cell(char, None, None))
                continue
            if palette:
                top = _quantize(top, palette)
                bottom = _quantize(bottom, palette)
            line.append(Cell("▀", top, bottom))
        rows.append(line)
    return rows
