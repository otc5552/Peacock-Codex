"""Tools package exports used by the UI and orchestration layer."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Iterable, Optional

from core.tools.file_tools import list_files, read_file, write_file
from core.tools.registry import execute_tool, list_tools, register_tool
from core.tools.terminal_tools import run_python_file


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _user_projects_dir() -> Path:
    """مجلد المشاريع في بيانات المستخدم، مش جوه مجلد التثبيت.

    التحديث بيستبدل ملفات البرنامج، فأي شغل المستخدم لازم يكون برة المجلد ده.
    لو فيه مشاريع قديمة في مجلد التثبيت بننقلها مرة واحدة.
    """
    from core.assistant import store

    home = store.home() / "projects"
    legacy = PROJECT_ROOT / "projects"
    if not home.exists() and legacy.is_dir():
        try:
            shutil.copytree(legacy, home)
        except OSError:
            pass
    try:
        home.mkdir(parents=True, exist_ok=True)
    except OSError:
        pass
    return home


class Tools:
    """Compatibility facade expected by the PyQt UI."""

    PROJECTS_DIR = str(_user_projects_dir())

    @staticmethod
    def _ensure_projects_dir() -> Path:
        path = Path(Tools.PROJECTS_DIR)
        path.mkdir(parents=True, exist_ok=True)
        return path

    @staticmethod
    def read_file(path: str):
        try:
            content = Path(path).read_text(encoding="utf-8", errors="replace")
            return {"success": True, "content": content, "path": str(path)}
        except Exception as exc:
            return {"success": False, "error": str(exc), "path": str(path)}

    @staticmethod
    def edit_text_file(path: str, content: str = ""):
        try:
            target = Path(path)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
            return {"success": True, "message": "file saved", "path": str(target)}
        except Exception as exc:
            return {"success": False, "error": str(exc), "path": str(path)}

    @staticmethod
    def save_project(content: str, name: str = "project") -> str:
        projects_dir = Tools._ensure_projects_dir()
        safe_name = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in name or "project")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        project_dir = projects_dir / f"{safe_name}_{timestamp}"
        project_dir.mkdir(parents=True, exist_ok=True)

        lowered = content.lower()
        filename = "index.html" if "<html" in lowered or "<!doctype html" in lowered else "main.py"
        output_path = project_dir / filename
        output_path.write_text(content, encoding="utf-8")
        return str(output_path)

    @staticmethod
    def open_folder(path: Optional[str] = None):
        folder = Path(path or Tools.PROJECTS_DIR)
        folder.mkdir(parents=True, exist_ok=True)
        try:
            if sys.platform == "win32":
                os.startfile(str(folder))
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(folder)])
            else:
                subprocess.Popen(["xdg-open", str(folder)])
            return {"success": True, "path": str(folder)}
        except Exception as exc:
            return {"success": False, "error": str(exc), "path": str(folder)}

    @staticmethod
    def create_document(kind: str, title: str, content: str = ""):
        try:
            projects_dir = Tools._ensure_projects_dir()
            safe_title = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in title or "document")
            kind = (kind or "text").lower()
            extensions = {
                "readme": ".md",
                "markdown": ".md",
                "word": ".docx",
                "powerpoint": ".pptx",
                "pdf": ".pdf",
                "text": ".txt",
            }
            extension = extensions.get(kind, ".txt")
            path = projects_dir / f"{safe_title}{extension}"

            if extension == ".md":
                path.write_text(f"# {title}\n\n{content}\n", encoding="utf-8")
            elif extension == ".pdf":
                Tools._write_simple_pdf(path, title, content)
            else:
                path.write_text(f"{title}\n\n{content}\n", encoding="utf-8")

            return {"success": True, "message": "document created", "path": str(path)}
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    @staticmethod
    def compress(paths: Iterable[str], output: Optional[str] = None):
        try:
            items = [Path(path) for path in paths if path]
            if not items:
                return {"success": False, "error": "no files selected"}

            output_path = Path(output) if output else Tools._ensure_projects_dir() / f"archive_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
            output_path.parent.mkdir(parents=True, exist_ok=True)

            with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as archive:
                for item in items:
                    if item.is_dir():
                        for child in item.rglob("*"):
                            if child.is_file():
                                archive.write(child, child.relative_to(item.parent))
                    elif item.is_file():
                        archive.write(item, item.name)

            return {"success": True, "message": "archive created", "path": str(output_path)}
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    @staticmethod
    def extract(archive_path: str, target: Optional[str] = None):
        try:
            archive = Path(archive_path)
            destination = Path(target) if target else Tools._ensure_projects_dir() / archive.stem
            destination.mkdir(parents=True, exist_ok=True)

            if zipfile.is_zipfile(archive):
                with zipfile.ZipFile(archive) as zip_file:
                    zip_file.extractall(destination)
            else:
                shutil.unpack_archive(str(archive), str(destination))

            return {"success": True, "message": "archive extracted", "path": str(destination)}
        except Exception as exc:
            return {"success": False, "error": str(exc), "path": str(archive_path)}

    @staticmethod
    def _write_simple_pdf(path: Path, title: str, content: str):
        text = f"{title}\n\n{content}".replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        stream = f"BT /F1 12 Tf 72 720 Td ({text[:1500]}) Tj ET"
        objects = [
            "1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj",
            "2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj",
            "3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >> endobj",
            "4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj",
            f"5 0 obj << /Length {len(stream.encode('latin-1', errors='replace'))} >> stream\n{stream}\nendstream endobj",
        ]
        body = "%PDF-1.4\n"
        offsets = [0]
        for obj in objects:
            offsets.append(len(body.encode("latin-1", errors="replace")))
            body += obj + "\n"
        xref_offset = len(body.encode("latin-1", errors="replace"))
        body += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n"
        body += "".join(f"{offset:010d} 00000 n \n" for offset in offsets[1:])
        body += f"trailer << /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF"
        path.write_bytes(body.encode("latin-1", errors="replace"))


register_tool("write_file", write_file, "write a file")
register_tool("read_file", read_file, "read a file")
register_tool("list_files", list_files, "list files")
register_tool("run_python_file", run_python_file, "run a Python file")

__all__ = [
    "Tools",
    "execute_tool",
    "list_files",
    "list_tools",
    "read_file",
    "register_tool",
    "run_python_file",
    "write_file",
]
