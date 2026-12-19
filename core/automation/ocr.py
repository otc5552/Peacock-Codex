"""
قراءة النص من الشاشة (OCR) — من غير إنترنت.

الباك إندات بالترتيب:
1. RapidOCR (onnxruntime) — بيشتغل أوفلاين على ويندوز ولينكس، وموديلاته بتيجي مع الباكدج.
2. Tesseract لو متسطّب (pytesseract).
3. ويندوز OCR الأصلي (Windows.Media.Ocr) لو winsdk متاح.
لو مفيش حاجة متاحة، بيرجع رسالة واضحة بدل ما يفضى بصمت.
"""
import os

BACKENDS = ("windows", "rapidocr", "tesseract", "easyocr")

# العربي محتاج محرك بيعرفه: OCR بتاع ويندوز الأصلي بيدعم العربي لو حزمة اللغة متسطبة،
# وeasyocr بيدعمه أوفلاين بموديلاته. rapidocr الافتراضي إنجليزي/صيني بس.
ARABIC_CAPABLE = ("windows", "easyocr", "tesseract")


def _order():
    """ترتيب المحاولة: على ويندوز نبدأ بمحرك النظام لأنه بيدعم العربي أوفلاين."""
    found = available()
    if os.name == "nt" and "windows" in found:
        found = ["windows"] + [name for name in found if name != "windows"]
    return found


def available():
    """أي باك إندات OCR موجودة فعلاً على الجهاز."""
    found = []
    try:
        import easyocr  # noqa: F401

        found.append("easyocr")
    except Exception:
        pass
    try:
        import rapidocr_onnxruntime  # noqa: F401

        found.append("rapidocr")
    except Exception:
        pass
    try:
        import pytesseract  # noqa: F401

        found.append("tesseract")
    except Exception:
        pass
    if os.name == "nt":
        try:
            import winsdk  # noqa: F401

            found.append("windows")
        except Exception:
            pass
    return found


def _rapidocr(path):
    from rapidocr_onnxruntime import RapidOCR

    engine = RapidOCR()
    result, _ = engine(path)
    if not result:
        return ""
    return "\n".join(str(line[1]) for line in result)


def _easyocr(path, languages=None):
    import easyocr

    reader = easyocr.Reader(languages or ["ar", "en"], gpu=False, verbose=False)
    lines = reader.readtext(str(path), detail=0)
    return "\n".join(str(line) for line in lines)


def _tesseract(path):
    import pytesseract
    from PIL import Image

    return pytesseract.image_to_string(Image.open(path), lang="ara+eng")


def _windows(path):
    import asyncio

    from winsdk.windows.graphics.imaging import BitmapDecoder, SoftwareBitmap
    from winsdk.windows.media.ocr import OcrEngine
    from winsdk.windows.storage import StorageFile

    async def run():
        file = await StorageFile.get_file_from_path_async(os.path.abspath(path))
        stream = await file.open_async(0)
        decoder = await BitmapDecoder.create_async(stream)
        bitmap = await decoder.get_software_bitmap_async()
        # محرك لغات البروفايل بيقرا لغة الواجهة بس: لو الويندوز إنجليزي
        # والعربي متسطّب كحزمة OCR، العربي بيطلع صفر. جرّب العربي صراحة الأول.
        engines = []
        try:
            from winsdk.windows.globalization import Language

            available = {lang.language_tag.lower()
                         for lang in OcrEngine.available_recognizer_languages}
            for tag in ("ar-SA", "ar-EG", "ar"):
                if tag.lower() in available:
                    engine = OcrEngine.try_create_from_language(Language(tag))
                    if engine is not None:
                        engines.append(engine)
                    break
        except Exception:
            pass
        profile_engine = OcrEngine.try_create_from_user_profile_languages()
        if profile_engine is not None:
            engines.append(profile_engine)
        best = ""
        for engine in engines:
            result = await engine.recognize_async(bitmap)
            text = "\n".join(line.text for line in result.lines)
            if len(text) > len(best):
                best = text
        return best

    return asyncio.run(run())


def read_text(path, backend=None):
    """يرجع dict فيه النص والباك إند اللي اشتغل، أو سبب الفشل."""
    if not path or not os.path.isfile(str(path)):
        return {"ok": False, "text": "", "backend": "", "error": "مفيش صورة أقراها."}
    order = [backend] if backend else _order()
    if not order:
        return {"ok": False, "text": "", "backend": "",
                "error": "مفيش OCR متاح. سطّب rapidocr-onnxruntime عشان يشتغل أوفلاين."}
    errors = []
    for name in order:
        try:
            if name == "easyocr":
                text = _easyocr(str(path))
            elif name == "rapidocr":
                text = _rapidocr(str(path))
            elif name == "tesseract":
                text = _tesseract(str(path))
            elif name == "windows":
                text = _windows(str(path))
            else:
                continue
            text = text.strip()
            if text:
                return {"ok": True, "text": text, "backend": name, "error": ""}
            # نتيجة فاضية مش نجاح: كمّل للباك إند اللي بعده
            errors.append(f"{name}: قرا صفر حروف")
        except Exception as exc:
            errors.append(f"{name}: {type(exc).__name__}: {exc}")
    return {"ok": False, "text": "", "backend": "", "error": " | ".join(errors)}


def summary(path, max_chars=1500):
    """نص مختصر للتحط في سياق الموديل."""
    result = read_text(path)
    if not result["ok"]:
        return f"(OCR مش متاح: {result['error'][:200]})"
    text = result["text"][:max_chars]
    return f"النص اللي على الشاشة (OCR بـ {result['backend']}):\n{text}" if text else "(الشاشة مفيهاش نص مقروء)"
