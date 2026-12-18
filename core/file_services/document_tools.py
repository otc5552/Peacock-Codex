import json
import shutil
import zipfile
from datetime import datetime
from pathlib import Path


class FileToolkit:
    ROOT_DIR = Path(__file__).resolve().parents[2]
    OUTPUTS_DIR = ROOT_DIR / "outputs"
    UPLOADS_DIR = ROOT_DIR / "workspace" / "uploads"
    EXTRACT_DIR = ROOT_DIR / "workspace" / "extracted"

    TEXT_EXTENSIONS = {
        ".txt", ".md", ".py", ".js", ".jsx", ".ts", ".tsx", ".html", ".css",
        ".json", ".csv", ".xml", ".yaml", ".yml", ".ini", ".env", ".log",
    }

    @classmethod
    def ensure_dirs(cls):
        cls.OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
        cls.UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
        cls.EXTRACT_DIR.mkdir(parents=True, exist_ok=True)

    @classmethod
    def create_readme(cls, title, content="", output_path=None):
        cls.ensure_dirs()
        output = Path(output_path) if output_path else cls.OUTPUTS_DIR / "README.md"
        output.parent.mkdir(parents=True, exist_ok=True)
        body = content.strip() or "وصف المشروع هنا."
        output.write_text(f"# {title or 'Project'}\n\n{body}\n", encoding="utf-8")
        return cls._ok(output, "تم إنشاء ملف README")

    @classmethod
    def create_word(cls, title, content="", output_path=None):
        try:
            from docx import Document
        except Exception as exc:
            return cls._missing("python-docx", exc)

        cls.ensure_dirs()
        output = Path(output_path) if output_path else cls.OUTPUTS_DIR / cls._stamp("document", ".docx")
        output.parent.mkdir(parents=True, exist_ok=True)

        doc = Document()
        doc.add_heading(title or "Peacock Codex Document", level=1)
        for paragraph in cls._paragraphs(content):
            doc.add_paragraph(paragraph)
        doc.save(output)
        return cls._ok(output, "تم إنشاء ملف Word")

    @classmethod
    def create_powerpoint(cls, title, content="", output_path=None):
        try:
            from pptx import Presentation
        except Exception as exc:
            return cls._missing("python-pptx", exc)

        cls.ensure_dirs()
        output = Path(output_path) if output_path else cls.OUTPUTS_DIR / cls._stamp("presentation", ".pptx")
        output.parent.mkdir(parents=True, exist_ok=True)

        prs = Presentation()
        title_slide = prs.slides.add_slide(prs.slide_layouts[0])
        title_slide.shapes.title.text = title or "Peacock Codex Presentation"
        title_slide.placeholders[1].text = "تم إنشاؤه بواسطة Peacock Codex v1"

        bullets = cls._paragraphs(content) or ["اكتب النقاط الرئيسية هنا."]
        for index in range(0, len(bullets), 5):
            slide = prs.slides.add_slide(prs.slide_layouts[1])
            slide.shapes.title.text = f"شريحة {index // 5 + 1}"
            frame = slide.placeholders[1].text_frame
            frame.clear()
            for bullet in bullets[index:index + 5]:
                paragraph = frame.add_paragraph()
                paragraph.text = bullet
                paragraph.level = 0

        prs.save(output)
        return cls._ok(output, "تم إنشاء ملف PowerPoint")

    @classmethod
    def create_pdf(cls, title, content="", output_path=None):
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.units import cm
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            from reportlab.pdfgen import canvas
        except Exception as exc:
            return cls._missing("reportlab", exc)

        cls.ensure_dirs()
        output = Path(output_path) if output_path else cls.OUTPUTS_DIR / cls._stamp("document", ".pdf")
        output.parent.mkdir(parents=True, exist_ok=True)

        pdf = canvas.Canvas(str(output), pagesize=A4)
        width, height = A4
        font_name = "Helvetica"
        arial = Path("C:/Windows/Fonts/arial.ttf")
        if arial.exists():
            pdfmetrics.registerFont(TTFont("Arial", str(arial)))
            font_name = "Arial"
        y = height - 2 * cm
        pdf.setFont(font_name, 16)
        pdf.drawString(2 * cm, y, title or "Peacock Codex PDF")
        y -= 1 * cm
        pdf.setFont(font_name, 11)
        for paragraph in cls._paragraphs(content):
            for line in cls._wrap(paragraph, 92):
                if y < 2 * cm:
                    pdf.showPage()
                    pdf.setFont(font_name, 11)
                    y = height - 2 * cm
                pdf.drawString(2 * cm, y, line)
                y -= 0.55 * cm
            y -= 0.25 * cm
        pdf.save()
        return cls._ok(output, "تم إنشاء ملف PDF")

    @classmethod
    def save_upload(cls, file_name, data):
        cls.ensure_dirs()
        output = cls.UPLOADS_DIR / Path(file_name).name
        output.write_bytes(data)
        read_result = cls.read_file(output)
        return {
            "success": True,
            "path": str(output),
            "name": output.name,
            "content": read_result.get("content", ""),
            "message": read_result.get("message", "تم رفع الملف"),
        }

    @classmethod
    def read_file(cls, path):
        file_path = Path(path)
        if not file_path.exists():
            return {"success": False, "error": "الملف غير موجود"}

        ext = file_path.suffix.lower()
        try:
            if ext in cls.TEXT_EXTENSIONS:
                return cls._read_text(file_path)
            if ext == ".docx":
                return cls._read_docx(file_path)
            if ext == ".pptx":
                return cls._read_pptx(file_path)
            if ext == ".pdf":
                return cls._read_pdf(file_path)
            return {"success": False, "error": f"نوع الملف غير مدعوم للقراءة: {ext}"}
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    @classmethod
    def edit_text_file(cls, path, content=None, replacements=None):
        file_path = Path(path)
        if file_path.suffix.lower() not in cls.TEXT_EXTENSIONS:
            return {"success": False, "error": "التعديل المباشر متاح للملفات النصية فقط"}
        if not file_path.exists():
            return {"success": False, "error": "الملف غير موجود"}

        if content is None:
            content = file_path.read_text(encoding="utf-8")
            for old, new in (replacements or {}).items():
                content = content.replace(old, new)

        file_path.write_text(content, encoding="utf-8")
        return cls._ok(file_path, "تم تعديل الملف")

    @classmethod
    def compress(cls, paths, output_path=None):
        cls.ensure_dirs()
        output = Path(output_path) if output_path else cls.OUTPUTS_DIR / cls._stamp("archive", ".zip")
        output.parent.mkdir(parents=True, exist_ok=True)

        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
            for raw_path in paths:
                path = Path(raw_path)
                if not path.exists():
                    continue
                if path.is_dir():
                    for child in path.rglob("*"):
                        if child.is_file():
                            archive.write(child, child.relative_to(path.parent))
                else:
                    archive.write(path, path.name)
        return cls._ok(output, "تم ضغط الملفات")

    @classmethod
    def extract(cls, archive_path, output_dir=None):
        cls.ensure_dirs()
        archive = Path(archive_path)
        if not archive.exists():
            return {"success": False, "error": "ملف الضغط غير موجود"}

        target = Path(output_dir) if output_dir else cls.EXTRACT_DIR / archive.stem
        target.mkdir(parents=True, exist_ok=True)
        suffix = archive.suffix.lower()

        try:
            if suffix == ".zip":
                with zipfile.ZipFile(archive, "r") as zip_ref:
                    zip_ref.extractall(target)
            else:
                shutil.unpack_archive(str(archive), str(target))
        except Exception as exc:
            return {"success": False, "error": f"فشل فك الضغط: {exc}"}

        return cls._ok(target, "تم فك الضغط")

    @classmethod
    def create_document(cls, kind, title, content="", output_path=None):
        handlers = {
            "readme": cls.create_readme,
            "md": cls.create_readme,
            "word": cls.create_word,
            "docx": cls.create_word,
            "powerpoint": cls.create_powerpoint,
            "pptx": cls.create_powerpoint,
            "pdf": cls.create_pdf,
        }
        handler = handlers.get((kind or "").lower())
        if not handler:
            return {"success": False, "error": f"نوع غير مدعوم: {kind}"}
        return handler(title, content, output_path)

    @staticmethod
    def _read_text(path):
        return {"success": True, "path": str(path), "content": path.read_text(encoding="utf-8")}

    @staticmethod
    def _read_docx(path):
        try:
            from docx import Document
        except Exception as exc:
            return FileToolkit._missing("python-docx", exc)
        doc = Document(path)
        content = "\n".join(paragraph.text for paragraph in doc.paragraphs)
        return {"success": True, "path": str(path), "content": content}

    @staticmethod
    def _read_pptx(path):
        try:
            from pptx import Presentation
        except Exception as exc:
            return FileToolkit._missing("python-pptx", exc)
        prs = Presentation(path)
        chunks = []
        for slide_no, slide in enumerate(prs.slides, start=1):
            chunks.append(f"Slide {slide_no}")
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text:
                    chunks.append(shape.text)
        return {"success": True, "path": str(path), "content": "\n".join(chunks)}

    @staticmethod
    def _read_pdf(path):
        try:
            from pypdf import PdfReader
        except Exception:
            try:
                from PyPDF2 import PdfReader
            except Exception as exc:
                return FileToolkit._missing("pypdf", exc)
        reader = PdfReader(str(path))
        content = "\n".join(page.extract_text() or "" for page in reader.pages)
        return {"success": True, "path": str(path), "content": content}

    @staticmethod
    def _paragraphs(content):
        if isinstance(content, (list, tuple)):
            return [str(item).strip() for item in content if str(item).strip()]
        if isinstance(content, dict):
            return [json.dumps(content, ensure_ascii=False, indent=2)]
        return [line.strip() for line in str(content or "").splitlines() if line.strip()]

    @staticmethod
    def _wrap(text, width):
        words = text.split()
        lines = []
        current = ""
        for word in words:
            next_line = f"{current} {word}".strip()
            if len(next_line) > width and current:
                lines.append(current)
                current = word
            else:
                current = next_line
        if current:
            lines.append(current)
        return lines or [""]

    @staticmethod
    def _stamp(prefix, extension):
        return f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}{extension}"

    @staticmethod
    def _ok(path, message):
        return {"success": True, "path": str(path), "message": message}

    @staticmethod
    def _missing(package, exc):
        return {
            "success": False,
            "error": f"المكتبة المطلوبة غير مثبتة: {package}",
            "details": str(exc),
        }
