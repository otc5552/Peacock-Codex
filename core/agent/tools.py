"""
أدوات الوكيل.

كل أداة ليها schema بصيغة OpenAI (اسم، وصف، باراميترات) ودالة تنفيذ
بترجع نص قصير بيتحط في سياق الموديل.

أي مسار بيتحسب جوه مجلد العمل، وأي مسار بيحاول يخرج منه بيترفض.
الأدوات المعلّمة بـ dangerous محتاجة تأكيد من المستخدم قبل التنفيذ.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

def _default_workspace():
    """مجلد العمل الافتراضي. لو المستخدم عنده مجلد النسخة القديمة بنستخدمه
    عشان ملفاته ماتضيعش بعد تغيير الاسم."""
    home = Path.home()
    new = home / "Peacock Codex Workspace"
    old = home / "Peacock Codex Workspace"
    if not new.exists() and old.exists():
        return old
    return new


WORKSPACE = Path(os.environ.get("PEACOCK_WORKSPACE") or _default_workspace()).expanduser()

MAX_READ_CHARS = 20000
MAX_TOOL_OUTPUT = 4000


# ── مسارات آمنة ──────────────────────────────────────────────────────────────
def workspace() -> Path:
    WORKSPACE.mkdir(parents=True, exist_ok=True)
    return WORKSPACE


def resolve_path(raw_path: str) -> Path:
    """مسار مطلق أو نسبي، لكن لازم يفضل جوه مجلد العمل."""
    root = workspace().resolve()
    candidate = Path(str(raw_path or "").strip())
    if not candidate.is_absolute():
        candidate = root / candidate
    resolved = candidate.resolve()
    if resolved != root and root not in resolved.parents:
        raise ValueError(f"المسار خارج مجلد العمل: {raw_path}")
    return resolved


def _as_list(value):
    """الموديلات ساعات بتبعت نص بدل لستة، أو عنصر واحد بدل لستة."""
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [value]
    if isinstance(value, (list, tuple)):
        return list(value)
    return [value]


def _short(text, limit=MAX_TOOL_OUTPUT):
    text = str(text)
    return text if len(text) <= limit else text[:limit] + "\n… (اتقص)"


# ── إنشاء الملفات ────────────────────────────────────────────────────────────
def create_docx(path: str, title: str, paragraphs=None, bullets=None) -> str:
    from docx import Document

    target = resolve_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    document = Document()
    if title:
        document.add_heading(str(title), level=0)
    for paragraph in _as_list(paragraphs):
        document.add_paragraph(str(paragraph))
    for bullet in _as_list(bullets):
        document.add_paragraph(str(bullet), style="List Bullet")
    document.save(str(target))
    return f"تم إنشاء ملف Word: {target} ({target.stat().st_size} بايت)"


def create_pptx(path: str, title: str, slides=None) -> str:
    from pptx import Presentation
    from pptx.util import Pt

    target = resolve_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    presentation = Presentation()

    cover = presentation.slides.add_slide(presentation.slide_layouts[0])
    cover.shapes.title.text = str(title or "عرض")
    if len(cover.placeholders) > 1:
        cover.placeholders[1].text = "Peacock Codex v1"

    for slide_data in _as_list(slides):
        if not isinstance(slide_data, dict):
            slide_data = {"title": str(slide_data), "bullets": []}
        slide = presentation.slides.add_slide(presentation.slide_layouts[1])
        slide.shapes.title.text = str(slide_data.get("title") or "شريحة")
        body = slide.placeholders[1].text_frame
        body.text = ""
        bullets = _as_list(slide_data.get("bullets") or slide_data.get("points"))
        for index, bullet in enumerate(bullets):
            paragraph = body.paragraphs[0] if index == 0 else body.add_paragraph()
            paragraph.text = str(bullet)
            paragraph.font.size = Pt(20)

    slide_count = len(presentation.slides)
    presentation.save(str(target))
    return f"تم إنشاء ملف PowerPoint: {target} ({target.stat().st_size} بايت، {slide_count} شريحة)"


def create_pdf(path: str, title: str, paragraphs=None, bullets=None) -> str:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

    target = resolve_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    story = []
    if title:
        story.append(Paragraph(str(title), styles["Title"]))
        story.append(Spacer(1, 0.4 * cm))
    for paragraph in _as_list(paragraphs):
        story.append(Paragraph(str(paragraph), styles["BodyText"]))
        story.append(Spacer(1, 0.2 * cm))
    for bullet in _as_list(bullets):
        story.append(Paragraph(f"• {bullet}", styles["BodyText"]))
    SimpleDocTemplate(str(target), pagesize=A4, title=str(title or "")).build(story)
    return f"تم إنشاء ملف PDF: {target} ({target.stat().st_size} بايت)"


# ── الملفات ──────────────────────────────────────────────────────────────────
def read_file(path: str) -> str:
    target = resolve_path(path)
    if not target.exists():
        return f"الملف مش موجود: {target}"
    if target.is_dir():
        return f"ده مجلد مش ملف: {target}"
    try:
        text = target.read_text(encoding="utf-8", errors="replace")
    except Exception as exc:
        return f"مش قادر أقرا الملف: {exc}"
    return _short(text, MAX_READ_CHARS)


def write_file(path: str, content: str) -> str:
    target = resolve_path(path)
    existed = target.exists()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(str(content), encoding="utf-8")
    action = "تم استبدال" if existed else "تم إنشاء"
    return f"{action} الملف: {target} ({target.stat().st_size} بايت)"


def list_dir(path: str = ".") -> str:
    target = resolve_path(path or ".")
    if not target.exists():
        return f"المسار مش موجود: {target}"
    if not target.is_dir():
        return f"ده ملف مش مجلد: {target}"
    lines = []
    for entry in sorted(target.iterdir(), key=lambda item: (item.is_file(), item.name)):
        kind = "مجلد" if entry.is_dir() else f"{entry.stat().st_size} بايت"
        lines.append(f"{entry.name}  ({kind})")
    return _short("\n".join(lines) or "المجلد فاضي.")


def delete_file(path: str) -> str:
    target = resolve_path(path)
    if not target.exists():
        return f"المسار مش موجود: {target}"
    if target.is_dir():
        return "حذف المجلدات مش مسموح من الأداة دي."
    target.unlink()
    return f"تم حذف: {target}"


# ── تنفيذ كود ────────────────────────────────────────────────────────────────
def run_python(code: str, timeout: int = 60) -> str:
    workdir = workspace()
    script = workdir / f".agent_run_{int(time.time() * 1000)}.py"
    script.write_text(str(code), encoding="utf-8")
    try:
        result = subprocess.run(
            [sys.executable, str(script)],
            cwd=str(workdir),
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        output = (result.stdout or "").strip()
        error = (result.stderr or "").strip()
        parts = []
        if output:
            parts.append(f"stdout:\n{output}")
        if error:
            parts.append(f"stderr:\n{error}")
        if not parts:
            parts.append("تم التنفيذ من غير أي مخرجات.")
        return _short("\n".join(parts))
    except subprocess.TimeoutExpired:
        return f"الكود عدّى {timeout} ثانية واتوقف."
    finally:
        try:
            script.unlink()
        except Exception:
            pass


# ── بحث الويب ────────────────────────────────────────────────────────────────
def web_search(query: str, max_results: int = 5) -> str:
    from core.search.web_search import WebSearchService

    result = WebSearchService.search(query, max_results=max_results)
    if not result.get("success"):
        return f"البحث فشل: {result.get('error') or result}"
    lines = [f"نتائج البحث عن: {query}"]
    for index, item in enumerate(result.get("results", []), start=1):
        lines.append(f"{index}. {item.get('title') or 'بدون عنوان'}")
        if item.get("url"):
            lines.append(f"   {item['url']}")
        if item.get("snippet"):
            lines.append(f"   {item['snippet']}")
    return _short("\n".join(lines))


# ── جلسة برمجة بإصلاح ذاتي ──────────────────────────────────────────────────
AGENT_CONTEXT = {}


def set_context(provider=None, model=None, on_event=None):
    """الحلقة بتحط المزود والموديل هنا قبل تنفيذ أي أداة."""
    AGENT_CONTEXT["provider"] = provider
    AGENT_CONTEXT["model"] = model
    AGENT_CONTEXT["on_event"] = on_event


def build_and_test(goal: str, filename: str = "solution.py", test_file: str = "") -> str:
    """يكتب سكربت، يشغله، يصلح من الخطأ الحقيقي، ويعيد لحد ما يعدي، وبعدها يحسّنه ويعيد."""
    from core.agent.coding import CodingSession

    provider = AGENT_CONTEXT.get("provider")
    if provider is None:
        return "مفيش مزود متاح لجلسة البرمجة."

    session = CodingSession(
        provider,
        AGENT_CONTEXT.get("model"),
        on_event=AGENT_CONTEXT.get("on_event"),
    )
    result = session.run(goal, filename=filename or "solution.py", test_file=test_file or None)

    lines = [
        "نجح: نعم" if result["ok"] else "نجح: لا",
        f"عدد المحاولات: {len(result['attempts'])}",
        f"الملف: {result['path']}",
    ]
    if result.get("note"):
        lines.append(f"ملاحظة: {result['note']}")
    if result.get("review_note"):
        lines.append(f"المراجعة: {result['review_note']}")
    if result["ok"]:
        lines.append("آخر مخرجات التشغيل:")
        lines.append((result.get("output") or "")[-1500:])
    else:
        lines.append("آخر خطأ:")
        lines.append((result.get("output") or "")[-1500:])
    return "\n".join(lines)


def build_project(request: str, name: str = "", max_rounds: int = 4) -> str:
    """يبني مشروع كامل: خطة ملفات، كتابة كل ملف، اعتماديات، اختبارات، إصلاح لحد ما تعدي، وتقرير."""
    from core.agent.project import ProjectSession

    provider = AGENT_CONTEXT.get("provider")
    if provider is None:
        return "مفيش مزود متاح لجلسة المشروع."

    rounds = int(max_rounds or 4)
    rounds = max(1, min(rounds, 6))
    session = ProjectSession(
        provider,
        AGENT_CONTEXT.get("model"),
        on_event=AGENT_CONTEXT.get("on_event"),
        max_rounds=rounds,
    )
    result = session.run(request, name=name or None)

    lines = [
        "نجح: نعم" if result.get("ok") else "نجح: لا",
        f"المشروع: {result.get('project', '')}",
        f"عدد الدورات: {len(result.get('rounds') or [])}",
    ]
    if result.get("note"):
        lines.append(f"ملاحظة: {result['note']}")
    if result.get("report"):
        lines.append(f"التقرير: {result['report']}")
    deps = result.get("deps") or {}
    if deps.get("needed"):
        lines.append("اعتماديات: " + ", ".join(deps["needed"]))
    lines.append("ملفات المشروع:")
    lines.append(result.get("files") or "(مفيش)")
    if result.get("ok"):
        lines.append("آخر مخرجات الاختبارات:")
        lines.append((result.get("test_output") or "")[-1500:])
    else:
        lines.append("آخر فشل:")
        lines.append((result.get("output") or result.get("note") or "")[-1500:])
    return "\n".join(lines)


def translate_text(text: str, target: str = "ar") -> str:
    """يترجم نص لأي لغة مدعومة عن طريق مزود المحادثة المتوصل."""
    from core.i18n.translation import translate

    provider = AGENT_CONTEXT.get("provider")
    if provider is None:
        return "مفيش مزود متاح للترجمة."
    try:
        result = translate(text, target=target, provider=provider,
                           model=AGENT_CONTEXT.get("model"))
    except ValueError as exc:
        return f"الترجمة فشلت: {exc}"
    return f"ترجمة ({target}):\n{result}"


# ── تعريف الأدوات للموديل ────────────────────────────────────────────────────
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "create_docx",
            "description": "إنشاء ملف Word (.docx) بعنوان وفقرات ونقاط.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "مسار الملف جوه مجلد العمل، مثال: plan.docx"},
                    "title": {"type": "string"},
                    "paragraphs": {"type": "array", "items": {"type": "string"}},
                    "bullets": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["path", "title"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_pptx",
            "description": "إنشاء عرض PowerPoint (.pptx) بعنوان وشرائح.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "title": {"type": "string"},
                    "slides": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "title": {"type": "string"},
                                "bullets": {"type": "array", "items": {"type": "string"}},
                            },
                            "required": ["title"],
                        },
                    },
                },
                "required": ["path", "title"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_pdf",
            "description": "إنشاء ملف PDF بعنوان وفقرات ونقاط.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "title": {"type": "string"},
                    "paragraphs": {"type": "array", "items": {"type": "string"}},
                    "bullets": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["path", "title"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "قراءة محتوى ملف نصي من مجلد العمل.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "كتابة ملف نصي في مجلد العمل. لو الملف موجود بيتم استبداله.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"},
                },
                "required": ["path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_dir",
            "description": "عرض محتويات مجلد جوه مجلد العمل.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string"}},
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_file",
            "description": "حذف ملف من مجلد العمل. بيحتاج تأكيد من المستخدم.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_python",
            "description": "تنفيذ كود بايثون قصير جوه مجلد العمل وإرجاع المخرجات. بيحتاج تأكيد من المستخدم.",
            "parameters": {
                "type": "object",
                "properties": {"code": {"type": "string"}},
                "required": ["code"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "build_and_test",
            "description": (
                "لمهام البرمجة: يكتب سكربت بايثون، يشغله، يقرا الخطأ الحقيقي، يصلح ويعيد "
                "لحد ما التشغيل ينجح، وبعدها يعمل مراجعة تحسين ويعيد التشغيل. "
                "بيرجع إن النجاح مؤكد بتشغيل فعلي أو لأ."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "goal": {"type": "string", "description": "المطلوب من السكربت بالتفصيل"},
                    "filename": {"type": "string", "description": "اسم ملف السكربت، مثال stats.py"},
                    "test_file": {"type": "string", "description": "ملف اختبار موجود في مجلد العمل (اختياري)"},
                },
                "required": ["goal"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "build_project",
            "description": (
                "لمهمة برمجة على مستوى مشروع: يخطط ملفات المشروع، يكتبها كلها، يثبّت أي "
                "اعتماديات، يشغّل الاختبارات، يصلح من الخطأ الحقيقي ويعيد لحد ما كل الاختبارات "
                "تعدي، وبعدها يسلّم المشروع مع تقرير. بيرجع نجاح مؤكد بتشغيل فعلي أو لأ."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "request": {"type": "string", "description": "وصف المشروع المطلوب بالتفصيل"},
                    "name": {"type": "string", "description": "اسم مجلد المشروع (اختياري)"},
                    "max_rounds": {"type": "integer", "description": "أقصى دورات إصلاح، من 1 لـ 6"},
                },
                "required": ["request"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "translate_text",
            "description": "ترجمة نص بين العربي والإنجليزي وأي لغة مدعومة.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {"type": "string"},
                    "target": {"type": "string", "description": "كود اللغة: ar, en, fr, de, es, tr"},
                },
                "required": ["text"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "بحث في الويب وإرجاع أهم النتائج والروابط.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "max_results": {"type": "integer"},
                },
                "required": ["query"],
            },
        },
    },
]

# الأدوات اللي بتحتاج تأكيد قبل التنفيذ
DANGEROUS = {"delete_file", "run_python", "build_and_test", "build_project"}

# أدوات بتنتج ملفات، بترجع مساراتها للتقرير
FILE_PRODUCERS = {"create_docx", "create_pptx", "create_pdf"}

HANDLERS = {
    "create_docx": create_docx,
    "create_pptx": create_pptx,
    "create_pdf": create_pdf,
    "read_file": read_file,
    "write_file": write_file,
    "list_dir": list_dir,
    "delete_file": delete_file,
    "run_python": run_python,
    "web_search": web_search,
    "build_and_test": build_and_test,
    "build_project": build_project,
    "translate_text": translate_text,
}


def tool_names():
    return [tool["function"]["name"] for tool in TOOLS]


def is_dangerous(name: str) -> bool:
    return name in DANGEROUS


def execute(name: str, arguments) -> str:
    handler = HANDLERS.get(name)
    if handler is None:
        return f"أداة غير معروفة: {name}"
    if isinstance(arguments, str):
        try:
            arguments = json.loads(arguments or "{}")
        except json.JSONDecodeError as exc:
            return f"وسائط الأداة مش JSON صالح: {exc}"
    if not isinstance(arguments, dict):
        return "وسائط الأداة لازم تكون كائن JSON."
    try:
        return _short(handler(**arguments))
    except TypeError as exc:
        return f"وسائط الأداة غلط: {exc}"
    except Exception as exc:
        return f"الأداة فشلت: {type(exc).__name__}: {exc}"
