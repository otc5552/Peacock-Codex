"""تحويل إطار الخلايا لنص ANSI، مع احترام مستوى الألوان اللي التيرمنال بيدعمه."""

RESET = "\x1b[0m"

_ANSI16 = [
    (0, 0, 0), (128, 0, 0), (0, 128, 0), (128, 128, 0),
    (0, 0, 128), (128, 0, 128), (0, 128, 128), (192, 192, 192),
    (128, 128, 128), (255, 0, 0), (0, 255, 0), (255, 255, 0),
    (0, 0, 255), (255, 0, 255), (0, 255, 255), (255, 255, 255),
]


def _xterm256():
    palette = []
    for red in (0, 95, 135, 175, 215, 255):
        for green in (0, 95, 135, 175, 215, 255):
            for blue in (0, 95, 135, 175, 215, 255):
                palette.append((red, green, blue))
    for step in range(24):
        value = 8 + step * 10
        palette.append((value, value, value))
    return palette


_XTERM256 = _xterm256()


def _nearest(pixel, palette):
    return min(
        range(len(palette)),
        key=lambda index: (palette[index][0] - pixel[0]) ** 2
        + (palette[index][1] - pixel[1]) ** 2
        + (palette[index][2] - pixel[2]) ** 2,
    )


class Renderer:
    """بيحوّل الإطار لنص ANSI حسب مستوى الألوان."""

    def __init__(self, color_level="truecolor"):
        self.color_level = color_level
        self._cache = {}

    def color(self, rgb, background=False):
        if rgb is None:
            return ""
        key = (rgb, background)
        cached = self._cache.get(key)
        if cached is not None:
            return cached
        if self.color_level == "truecolor":
            code = f"\x1b[{48 if background else 38};2;{rgb[0]};{rgb[1]};{rgb[2]}m"
        elif self.color_level == "256":
            index = _nearest(rgb, _XTERM256)
            code = f"\x1b[{48 if background else 38};5;{index}m"
        elif self.color_level == "16":
            index = _nearest(rgb, _ANSI16)
            base = 40 if background else 30
            code = f"\x1b[{base + (index % 8) + (60 if index >= 8 else 0)}m"
        else:
            code = ""
        self._cache[key] = code
        return code

    def style(self, cell):
        parts = []
        if cell.bold:
            parts.append("\x1b[1m")
        if cell.dim:
            parts.append("\x1b[2m")
        if cell.reverse:
            parts.append("\x1b[7m")
        if self.color_level != "mono":
            if cell.fg is not None:
                parts.append(self.color(cell.fg, False))
            if cell.bg is not None:
                parts.append(self.color(cell.bg, True))
        return "".join(parts)

    def line(self, row):
        """سطر واحد من الخلايا لنص ANSI، مع تجميع الخلايا اللي بنفس الشكل."""
        out = []
        current = None
        for cell in row:
            style = (cell.fg, cell.bg, cell.bold, cell.dim, cell.reverse)
            if style != current:
                out.append(RESET)
                out.append(self.style(cell))
                current = style
            out.append(cell.char or " ")
        out.append(RESET)
        return "".join(out)

    def frame(self, rows):
        # \r\n مش \n: التيرمنال في الوضع الخام، فـ \n لوحده ما بيرجعش لأول السطر
        return "\r\n".join(self.line(row) for row in rows)
