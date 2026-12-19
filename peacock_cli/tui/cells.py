"""خلية شاشة واحدة وإطار كامل: الأساس اللي كل حاجة بتترسم عليه."""


class Cell:
    """خلية واحدة: حرف + لون النص + لون الخلفية + شكل."""

    __slots__ = ("char", "fg", "bg", "bold", "dim", "reverse")

    def __init__(self, char=" ", fg=None, bg=None, bold=False, dim=False, reverse=False):
        self.char = char
        self.fg = fg
        self.bg = bg
        self.bold = bold
        self.dim = dim
        self.reverse = reverse

    def copy(self):
        return Cell(self.char, self.fg, self.bg, self.bold, self.dim, self.reverse)

    def same_style(self, other):
        return (self.fg == other.fg and self.bg == other.bg and self.bold == other.bold
                and self.dim == other.dim and self.reverse == other.reverse)


def new_frame(cols, rows, bg=None):
    return [[Cell(" ", None, bg) for _ in range(cols)] for _ in range(rows)]


def put(frame, x, y, char, fg=None, bg=None, bold=False, dim=False, reverse=False):
    if 0 <= y < len(frame) and 0 <= x < len(frame[0]):
        frame[y][x] = Cell(char, fg, bg, bold, dim, reverse)


def fill(frame, x, y, width, height, char=" ", fg=None, bg=None, bold=False, dim=False):
    for row in range(y, y + height):
        for col in range(x, x + width):
            put(frame, col, row, char, fg, bg, bold, dim)


def put_text(frame, x, y, text, fg=None, bg=None, bold=False, dim=False, reverse=False, limit=None):
    """كتابة نص (بعد التشكيل والترتيب البصري) من موضع معيّن.

    بيرجع العمود اللي بعد آخر حرف.
    """
    from .arabic import char_width

    col = x
    if limit is None:
        limit = len(frame[0])
    for char in text:
        width = char_width(char)
        if width == 0:
            continue
        if col + width > limit:
            break
        put(frame, col, y, char, fg, bg, bold, dim, reverse)
        if width == 2:
            put(frame, col + 1, y, "", fg, bg, bold, dim, reverse)
        col += width
    return col
