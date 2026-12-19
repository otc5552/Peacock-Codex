"""أدوات ملفات الباك إند، محصورة داخل مجلد عمل التطبيق.

كل مسار ييجي من طلب HTTP لازم يفضل جوه ``PEACOCK_WORKSPACE`` (أو
``<repo>/workspace``) أو مجلد المخرجات ``<repo>/outputs``. المسارات
المطلقة برة الحدود دي بتترفض، والملفات الحساسة (.env والمفاتيح
والأسرار) ممنوعة قراءة وتعديلًا ورفعًا حتى لو جوه الحدود.
"""
import json
import os
import tarfile
import zipfile
from datetime import datetime
from pathlib import Path


class FileToolkit:
    ROOT_DIR = Path(__file__).resolve().parents[2]
    WORKSPACE_DIR = Path(
        os.environ.get("PEACOCK_WORKSPACE") or ROOT_DIR / "workspace"
    ).expanduser()
    OUTPUTS_DIR = ROOT_DIR / "outputs"
    UPLOADS_DIR = WORKSPACE_DIR / "uploads"
    EXTRACT_DIR = WORKSPACE_DIR / "extracted"

    MAX_UPLOAD_BYTES = 25 * 1024 * 1024
    MAX_ARCHIVE_MEMBERS = 2000
    MAX_EXTRACT_BYTES = 200 * 1024 * 1024

    TEXT_EXTENSIONS = {
        ".txt", ".md", ".py", ".js", ".jsx", ".ts", ".tsx", ".html", ".css",
        ".json", ".csv", ".xml", ".yaml", ".yml", ".ini", ".log",
    }

    SENSITIVE_NAMES = {
        ".env", "id_rsa", "id_ed25519", "credentials.json", "secrets.json",
        "service-account.json",
    }
    SENSITIVE_SUFFIXES = {".pem", ".key", ".p12", ".pfx"}

    # ── حدود المسارات ──────────────────────────────────────────────────────
    @classmethod
    def _allowed_roots(cls):
        return [cls.WORKSPACE_DIR.resolve(), cls.OUTPUTS_DIR.resolve()]

    @classmethod
    def resolve(cls, raw_path, default_name=None):
        """مسار آمن جوه الحدود، أو None لو بيحاول يخرج منها."""
        if raw_path:
            candidate = Path(str(raw_path)).expanduser()
            if not candidate.is_absolute():
                candidate = cls.WORKSPACE_DIR / candidate
        elif default_name:
            candidate = cls.OUTPUTS_DIR / default_name
        else:
            return None
        resolved = candidate.resolve()
        for root in cls._allowed_roots():
            if resolved == root or root in resolved.parents:
                return resolved
        return None

    @classmethod
    def _is_sensitive(cls, path):
        name = Path(path).name.lower()
        return (
            name in cls.SENSITIVE_NAMES
            or name.startswith(".env.")
            or Path(name).suffix in cls.SENSITIVE_SUFFIXES
        )

    @classmethod
    def _denied(cls):
        return {"success": False, "error": "المسار خارج مجلد عمل التطبيق أو ملف حساس"}

    @classmethod
    def ensure_dirs(cls):
        cls.OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
        cls.UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
        cls.EXTRACT_DIR.mkdir(parents=True, exist_ok=True)

    # ── إنشاء مستندات ───────────────────────────────────────────────────────
    @classmethod
    def create_readme(cls, title, content="", output_path=None):
        cls.ensure_dirs()
        output = cls.resolve(output_path, "README.md")
        if output is None or cls._is_sensitive(output):
            return cls._denied()
        output.parent.mkdir(parents=True, exist_ok=True)
        body = str(content or "").strip() or "وصف المشروع هنا."
        output.write_text(f"# {title or 'Project'}\n\n{body}\n", encoding="utf-8")
        return cls._ok(output, "تم إنشاء ملف README")

    @classmethod
    def create_word(cls, title, content="", output_path=None):
        try:
            from docx import Document
        except Exception as exc:
            return cls._missing("python-docx", exc)
        cls.ensure_dirs()
        output = cls.resolve(output_path, cls._stamp("document", ".docx"))
        if output is None or cls._is_sensitive(output):
            return cls._denied()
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
        output = cls.resolve(output_path, cls._stamp("presentation", ".pptx"))
        if output is None or cls._is_sensitive(output):
            return cls._denied()
        output.parent.mkdir(parents=True, exist_ok=True)
        prs = Presentation()
        title_slide = prs.slides.add_slide(prs.slide_layouts[0])
        title_slide.shapes.title.text = title or "Peacock Codex Presentation"
        title_slide.placeholders[1].text = "تم إنشاؤه بواسطة Peacock Codex V2"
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
        output = cls.resolve(output_path, cls._stamp("document", ".pdf"))
        if output is None or cls._is_sensitive(output):
            return cls._denied()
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
        try:
            return handler(title, content, output_path)
        except Exception as exc:
            return {"success": False, "error": f"فشل إنشاء المستند: {exc}"}

    # ── رفع وقراءة وتعديل ───────────────────────────────────────────────────
    @classmethod
    def save_upload(cls, file_name, data):
        cls.ensure_dirs()
        name = Path(str(file_name or "")).name
        if not name or cls._is_sensitive(name):
            return {"success": False, "error": "اسم ملف غير صالح أو حساس"}
        if data is None or len(data) > cls.MAX_UPLOAD_BYTES:
            return {"success": False, "error": "الملف أكبر من الحد المسموح للرفع"}
        output = (cls.UPLOADS_DIR / name).resolve()
        if cls.UPLOADS_DIR.resolve() not in output.parents:
            return cls._denied()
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
        file_path = cls.resolve(path)
        if file_path is None or cls._is_sensitive(file_path):
            return cls._denied()
        if not file_path.is_file():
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
        file_path = cls.resolve(path)
        if file_path is None or cls._is_sensitive(file_path):
            return cls._denied()
        if file_path.suffix.lower() not in cls.TEXT_EXTENSIONS:
            return {"success": False, "error": "التعديل المباشر متاح للملفات النصية فقط"}
        if not file_path.is_file():
            return {"success": False, "error": "الملف غير موجود"}
        try:
            if content is None:
                content = file_path.read_text(encoding="utf-8")
                for old, new in (replacements or {}).items():
                    content = content.replace(old, new)
            file_path.write_text(str(content), encoding="utf-8")
        except Exception as exc:
            return {"success": False, "error": f"فشل تعديل الملف: {exc}"}
        return cls._ok(file_path, "تم تعديل الملف")

    # ── ضغط وفك ضغط آمن ─────────────────────────────────────────────────────
    @classmethod
    def compress(cls, paths, output_path=None):
        cls.ensure_dirs()
        output = cls.resolve(output_path, cls._stamp("archive", ".zip"))
        if output is None or cls._is_sensitive(output):
            return cls._denied()
        sources = []
        for raw_path in paths or []:
            path = cls.resolve(raw_path)
            if path is None or cls._is_sensitive(path) or not path.exists():
                return {"success": False, "error": f"مسار غير صالح للضغط: {raw_path}"}
            sources.append(path)
        if not sources:
            return {"success": False, "error": "مفيش ملفات للضغط"}
        output.parent.mkdir(parents=True, exist_ok=True)
        try:
            with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
                for path in sources:
                    if path.is_dir():
                        for child in sorted(path.rglob("*")):
                            if child.is_file() and not child.is_symlink():
                                archive.write(child, child.relative_to(path.parent))
                    elif not path.is_symlink():
                        archive.write(path, path.name)
        except Exception as exc:
            return {"success": False, "error": f"فشل الضغط: {exc}"}
        return cls._ok(output, "تم ضغط الملفات")

    @classmethod
    def extract(cls, archive_path, output_dir=None):
        cls.ensure_dirs()
        archive = cls.resolve(archive_path)
        if archive is None or cls._is_sensitive(archive):
            return cls._denied()
        if not archive.is_file():
            return {"success": False, "error": "ملف الضغط غير موجود"}
        target = cls.resolve(output_dir) if output_dir else (cls.EXTRACT_DIR / archive.stem).resolve()
        if target is None or not any(
            target == root or root in target.parents for root in cls._allowed_roots()
        ):
            return cls._denied()
        target.mkdir(parents=True, exist_ok=True)
        try:
            if archive.suffix.lower() == ".zip":
                cls._extract_zip(archive, target)
            else:
                cls._extract_tar(archive, target)
        except Exception as exc:
            return {"success": False, "error": f"فشل فك الضغط: {exc}"}
        return cls._ok(target, "تم فك الضغط")

    @classmethod
    def _safe_member_target(cls, target, member_name):
        name = str(member_name or "").replace("\\", "/")
        if not name or name.startswith("/") or ":" in name.split("/")[0]:
            return None
        dest = (target / name).resolve()
        if dest != target and target not in dest.parents:
            return None
        return dest

    @classmethod
    def _extract_zip(cls, archive, target):
        with zipfile.ZipFile(archive, "r") as zip_ref:
            infos = zip_ref.infolist()
            if len(infos) > cls.MAX_ARCHIVE_MEMBERS:
                raise ValueError("الأرشيف فيه ملفات أكتر من الحد المسموح")
            total = sum(info.file_size for info in infos)
            if total > cls.MAX_EXTRACT_BYTES:
                raise ValueError("حجم الأرشيف بعد الفك أكبر من الحد المسموح")
            for info in infos:
                dest = cls._safe_member_target(target, info.filename)
                if dest is None:
                    raise ValueError(f"مسار خطر في الأرشيف: {info.filename}")
                # روابط رمزية في ZIP بتتخزن بصلاحيات Unix في external_attr
                if (info.external_attr >> 16) & 0o170000 == 0o120000:
                    raise ValueError(f"رابط رمزي مرفوض في الأرشيف: {info.filename}")
                if info.is_dir():
                    dest.mkdir(parents=True, exist_ok=True)
                    continue
                dest.parent.mkdir(parents=True, exist_ok=True)
                with zip_ref.open(info) as src, dest.open("wb") as out:
                    while True:
                        chunk = src.read(1024 * 1024)
                        if not chunk:
                            break
                        out.write(chunk)

    @classmethod
    def _extract_tar(cls, archive, target):
        with tarfile.open(archive, "r:*") as tar_ref:
            members = tar_ref.getmembers()
            if len(members) > cls.MAX_ARCHIVE_MEMBERS:
                raise ValueError("الأرشيف فيه ملفات أكتر من الحد المسموح")
            total = sum(member.size for member in members if member.isfile())
            if total > cls.MAX_EXTRACT_BYTES:
                raise ValueError("حجم الأرشيف بعد الفك أكبر من الحد المسموح")
            for member in members:
                dest = cls._safe_member_target(target, member.name)
                if dest is None:
                    raise ValueError(f"مسار خطر في الأرشيف: {member.name}")
                if member.isdir():
                    dest.mkdir(parents=True, exist_ok=True)
                    continue
                if not member.isfile():
                    raise ValueError(f"عنصر غير عادي مرفوض في الأرشيف: {member.name}")
                source = tar_ref.extractfile(member)
                if source is None:
                    raise ValueError(f"مش قادر أقرأ عنصر الأرشيف: {member.name}")
                dest.parent.mkdir(parents=True, exist_ok=True)
                with source, dest.open("wb") as out:
                    while True:
                        chunk = source.read(1024 * 1024)
                        if not chunk:
                            break
                        out.write(chunk)

    # ── قراءة صيغ ───────────────────────────────────────────────────────────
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
