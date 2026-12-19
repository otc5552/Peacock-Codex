"""تشكيل النص العربي وترتيبه بصريًا للتيرمنال، من غير أي مكتبة خارجية.

التيرمنال بيعرض الحروف بترتيبها المنطقي وبشكل منفصل، فالعربي بيطلع مقطّع
ومقلوب. الموديول ده بيعمل حاجتين قبل العرض:

1. تشكيل: بيحوّل الحرف لشكله (منفصل/أول/وسط/آخر) حسب اللي قبله واللي بعده.
   الجداول بتتبني وقت الاستيراد من أسماء الحروف في Unicode، مش مكتوبة بإيد.
2. ترتيب بصري: بيعكس المقاطع العربي عشان تتعرض صح من اليمين للشمال،
   وسايب الأرقام واللاتيني بترتيبهم.
"""
import unicodedata

_ARABIC_LETTER_START = 0x0621
_ARABIC_LETTER_END = 0x064B
_PRESENTATION_START = 0xFE70
_PRESENTATION_END = 0xFEFF
_FORMS = ("ISOLATED", "FINAL", "INITIAL", "MEDIAL")


def _build_tables():
    """خريطة (حرف، شكل) -> حرف العرض، وخرائط الوصل، من أسماء Unicode."""
    base_by_name = {}
    for code in range(_ARABIC_LETTER_START, _ARABIC_LETTER_END):
        try:
            name = unicodedata.name(chr(code))
        except ValueError:
            continue
        if name.startswith("ARABIC LETTER "):
            base_by_name[name[len("ARABIC LETTER "):]] = code

    forms = {}
    for code in range(_PRESENTATION_START, _PRESENTATION_END):
        try:
            name = unicodedata.name(chr(code))
        except ValueError:
            continue
        if not name.startswith("ARABIC "):
            continue
        rest = name[len("ARABIC "):]
        for form in _FORMS:
            suffix = " " + form + " FORM"
            if not rest.endswith(suffix):
                continue
            label = rest[: -len(suffix)]
            if label.startswith("LIGATURE "):
                forms[("ligature", label[len("LIGATURE "):], form)] = code
            elif label.startswith("LETTER "):
                letter = label[len("LETTER "):]
                if letter in base_by_name:
                    forms[(base_by_name[letter], form)] = code
            break
    return forms


_FORMS_TABLE = _build_tables()


def _is_mark(char):
    return unicodedata.category(char) in ("Mn", "Me")


def is_arabic(char):
    """حرف عربي (بيتكتب من اليمين) أو رقم عربي-هندي."""
    code = ord(char)
    if 0x0600 <= code <= 0x06FF or 0x0750 <= code <= 0x077F or 0xFB50 <= code <= 0xFEFF:
        return True
    return unicodedata.bidirectional(char) in ("AL", "AN", "R")


def _joins_backward(code):
    return (code, "FINAL") in _FORMS_TABLE or (code, "MEDIAL") in _FORMS_TABLE


def _joins_forward(code):
    return (code, "INITIAL") in _FORMS_TABLE or (code, "MEDIAL") in _FORMS_TABLE


_LAM = 0x0644
_ALEFS = {0x0622, 0x0623, 0x0625, 0x0627, 0x0671}


def _neighbour(text, index, step):
    """أول حرف مش تشكيل قبل/بعد الموضع."""
    pos = index + step
    while 0 <= pos < len(text) and _is_mark(text[pos]):
        pos += step
    return text[pos] if 0 <= pos < len(text) else None


def shape(text):
    """تحويل الحروف لأشكالها المتصلة (بدون تغيير الترتيب)."""
    out = []
    index = 0
    while index < len(text):
        char = text[index]
        code = ord(char)
        if _is_mark(char) or (code, "ISOLATED") not in _FORMS_TABLE:
            out.append(char)
            index += 1
            continue

        previous = _neighbour(text, index, -1)
        following = _neighbour(text, index, 1)
        joins_previous = previous is not None and _joins_forward(ord(previous)) and _joins_backward(code)
        joins_following = following is not None and _joins_forward(code) and _joins_backward(ord(following))

        # لام + ألف = حرف واحد مدموج
        if code == _LAM and following is not None and ord(following) in _ALEFS:
            form = "FINAL" if joins_previous else "ISOLATED"
            alef_name = unicodedata.name(following)[len("ARABIC LETTER "):]
            key = ("ligature", "LAM WITH " + alef_name, form)
            if key in _FORMS_TABLE:
                out.append(chr(_FORMS_TABLE[key]))
                index += 2
                continue

        if joins_previous and joins_following and (code, "MEDIAL") in _FORMS_TABLE:
            form = "MEDIAL"
        elif joins_previous and (code, "FINAL") in _FORMS_TABLE:
            form = "FINAL"
        elif joins_following and (code, "INITIAL") in _FORMS_TABLE:
            form = "INITIAL"
        else:
            form = "ISOLATED"
        out.append(chr(_FORMS_TABLE.get((code, form), code)))
        index += 1
    return "".join(out)


def _direction(char):
    """اتجاه الحرف: R عربي، L لاتيني، N رقم، None محايد."""
    kind = unicodedata.bidirectional(char)
    if kind in ("R", "AL"):
        return "R"
    if kind == "L":
        return "L"
    if kind in ("AN", "EN"):
        return "N"
    return None


def _segments(text):
    segments = []
    for char in text:
        direction = _direction(char)
        if segments and segments[-1][0] == direction:
            segments[-1][1].append(char)
        else:
            segments.append([direction, [char]])
    return segments


def _resolve_weak(segments, base_rtl):
    """المسافات والعلامات والأرقام بتاخد اتجاه جيرانها.

    - رقم ملزوق في كلمة لاتينية (زي 30b) بيفضل معاها.
    - علامة بين عربي ولاتيني بتاخد اتجاه السطر.
    """
    default = "R" if base_rtl else "L"
    for index, segment in enumerate(segments):
        if segment[0] not in (None, "N"):
            continue
        before = next((seg[0] for seg in reversed(segments[:index]) if seg[0] in ("R", "L")), None)
        after = next((seg[0] for seg in segments[index + 1:] if seg[0] in ("R", "L")), None)
        if before is not None and before == after:
            segment[0] = before
        elif segment[0] == "N" and "L" in (before, after):
            segment[0] = "L"
        elif segment[0] == "N":
            segment[0] = before or after or default
        else:
            segment[0] = default if before != after else (before or default)
    return segments


_NUMBER_CHARS = set("0123456789\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669.,:/-")


def _render_rtl(chunk):
    """قلب مقطع عربي: الأرقام وتواريخها تفضل بترتيبها، والباقي بيتقلب."""
    tokens = []
    index = 0
    while index < len(chunk):
        char = chunk[index]
        if char.isdigit():
            stop = index
            while stop < len(chunk):
                if chunk[stop].isdigit():
                    stop += 1
                elif chunk[stop] in ".,:/-" and stop + 1 < len(chunk) and chunk[stop + 1].isdigit():
                    stop += 1
                else:
                    break
            tokens.append(("digit", chunk[index:stop]))
            index = stop
        else:
            stop = index
            while stop < len(chunk) and not chunk[stop].isdigit():
                stop += 1
            tokens.append(("text", chunk[index:stop]))
            index = stop
    out = []
    for kind, piece in reversed(tokens):
        out.append(piece if kind == "digit" else piece[::-1])
    return "".join(out)


def visual(text):
    """النص جاهز للعرض في تيرمنال بيعرض من الشمال لليمين."""
    if not text:
        return ""
    shaped = shape(text)
    segments = _segments(shaped)
    strong = [segment for segment in segments if segment[0] is not None]
    base_rtl = bool(strong) and strong[0][0] == "R"
    segments = _resolve_weak(segments, base_rtl)

    # دمج المقاطع اللي ليها نفس الاتجاه عشان ما تتقلبش بالعكس
    merged = []
    for direction, chars in segments:
        if merged and merged[-1][0] == direction:
            merged[-1][1].extend(chars)
        else:
            merged.append([direction, list(chars)])
    segments = merged

    pieces = []
    for direction, chars in segments:
        chunk = "".join(chars)
        pieces.append(_render_rtl(chunk) if direction == "R" else chunk)
    if base_rtl:
        pieces.reverse()
    return "".join(pieces)


def is_rtl(text):
    for char in text:
        direction = _direction(char)
        if direction == "R":
            return True
        if direction == "L":
            return False
    return False


def char_width(char):
    if _is_mark(char) or unicodedata.combining(char):
        return 0
    if unicodedata.east_asian_width(char) in ("W", "F"):
        return 2
    return 1


def display_width(text):
    return sum(char_width(char) for char in text)


def wrap_logical(text, width):
    """تقسيم سطر منطقي لعرض معيّن (على المسافات، وبيقطع الكلمة الطويلة)."""
    if width <= 0:
        return [""]
    lines = []
    for paragraph in str(text).split("\n"):
        words = paragraph.split(" ")
        current = ""
        for word in words:
            candidate = word if not current else current + " " + word
            if display_width(candidate) <= width:
                current = candidate
                continue
            if current:
                lines.append(current)
            while display_width(word) > width:
                cut = ""
                for char in word:
                    if display_width(cut + char) > width:
                        break
                    cut += char
                lines.append(cut)
                word = word[len(cut):]
            current = word
        lines.append(current)
    return lines


def fit(text, width, align="right"):
    """قص/حشو نص منطقي لعرض خلايا معيّن، مع الحفاظ على العرض الصحيح."""
    if display_width(text) > width:
        cut = ""
        for char in text:
            if display_width(cut + char) > width - 1:
                break
            cut += char
        text = cut + "…"
    padding = width - display_width(text)
    if padding <= 0:
        return text
    return (" " * padding + text) if align == "right" else (text + " " * padding)
