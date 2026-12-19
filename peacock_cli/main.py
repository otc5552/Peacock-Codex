"""
نقطة الدخول: `peacock` بعد pip install، أو `python -m peacock_cli`.

كل الأوامر بتشتغل على نفس إعدادات التطبيق ونفس قاعدة بياناته، فالحاجة اللي
بتقولها هنا بتلاقيها هناك والعكس.
"""
import argparse
import sys

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_USAGE = 2
EXIT_BLOCKED = 3
EXIT_MODEL = 4

# لازم يفضل متطابق مع core.__version__ (فيه اختبار بيتأكد من ده)
CLI_VERSION = "2.0.1"


def _configure_output():
    """المخرجات المتوجّهة لملف أو pipe على ويندوز بتاخد ترميز النظام، والنص العربي بيتكسر.

    بنثبّتها UTF-8 عشان `peacock ... > out.txt` والسكربتات تشتغل زي لينكس.
    """
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

EPILOG = """أمثلة:
  peacock ask "اشرحلي الفرق بين list و tuple"
  peacock agent "اعمل ملف report.md فيه ملخص المشروع" --yes
  peacock files ls
  peacock files write notes.txt "أول سطر" --stdin < notes.md
  peacock project "مشروع صغير لحساب الفواتير بالاختبارات" --name bills
  peacock export pdf out.pdf --title "تقرير" --paragraph "سطر أول"
  peacock auto screenshot
  peacock auto selfcheck
  peacock memory add "بحب الردود القصيرة" --kind preference
  peacock memory search "الردود"
  peacock remind add "أراجع التقرير" --in-minutes 15
  peacock ui                                      # واجهة كاملة باللوجو
  peacock chat
  peacock config show --json
  peacock update                       # يفحص لو فيه إصدار أحدث
  peacock update --install             # ينزّل المثبّت ويثبّت ويحافظ على بياناتك
"""


def build_parser():
    parser = argparse.ArgumentParser(
        prog="peacock",
        description="Peacock Codex V2 من سطر الأوامر — نفس المحرك ونفس البيانات اللي في التطبيق.",
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--version", action="version", version=f"Peacock Codex V2 {CLI_VERSION}")
    sub = parser.add_subparsers(dest="subcommand", metavar="الأمر")

    # ask
    ask = sub.add_parser("ask", help="سؤال واحد ورد واحد (للسكربتات)")
    ask.add_argument("text", nargs="?", default="")
    ask.add_argument("--stdin", action="store_true", help="اقرا السؤال من المدخل القياسي")
    ask.add_argument("--persona", action="store_true", help="رد بشخصية المساعد")
    ask.add_argument("--model", default=None)
    ask.add_argument("--timeout", type=int, default=120)
    ask.add_argument("--json", action="store_true")

    # agent
    agent = sub.add_parser("agent", help="شغّل وكيل البرمجة على مهمة")
    agent.add_argument("task")
    agent.add_argument("--max-steps", type=int, default=8)
    agent.add_argument("--yes", action="store_true", help="وافق تلقائيًا على الأدوات الخطرة")
    agent.add_argument("--model", default=None)
    agent.add_argument("--json", action="store_true")

    # files
    files = sub.add_parser("files", help="عمليات الملفات في مجلد العمل")
    files.add_argument("action", choices=["ls", "cat", "write", "rm"])
    files.add_argument("path", nargs="?", default="")
    files.add_argument("content", nargs="?", default="")
    files.add_argument("--stdin", action="store_true")
    files.add_argument("--yes", action="store_true", help="تأكيد الحذف")
    files.add_argument("--json", action="store_true")

    # project
    project = sub.add_parser("project", help="ابنِ مشروع كامل بالاختبارات")
    project.add_argument("request")
    project.add_argument("--name", default=None)
    project.add_argument("--rounds", type=int, default=4)
    project.add_argument("--model", default=None)
    project.add_argument("--json", action="store_true")

    # export
    export = sub.add_parser("export", help="صدّر مستند Word / PowerPoint / PDF")
    export.add_argument("kind", choices=["pdf", "docx", "pptx"])
    export.add_argument("path")
    export.add_argument("--title", default="مستند")
    export.add_argument("--paragraph", action="append", default=[])
    export.add_argument("--bullet", action="append", default=[])
    export.add_argument("--slide", action="append", default=[])
    export.add_argument("--json", action="store_true")

    # auto
    auto = sub.add_parser("auto", help="أتمتة الجهاز: شاشة، ماوس، كيبورد، نوافذ، shell")
    auto.add_argument("action", choices=["screenshot", "windows", "click", "type", "keys",
                                         "focus", "shell", "task", "selfcheck"])
    auto.add_argument("request", nargs="?", default="")
    auto.add_argument("--path", default=None)
    auto.add_argument("--x", type=int, default=None)
    auto.add_argument("--y", type=int, default=None)
    auto.add_argument("--button", default="left")
    auto.add_argument("--clicks", type=int, default=1)
    auto.add_argument("--text", default="")
    auto.add_argument("--keys", default="")
    auto.add_argument("--title", default="")
    auto.add_argument("--command", default="")
    auto.add_argument("--timeout", type=int, default=120)
    auto.add_argument("--max-steps", type=int, default=8)
    auto.add_argument("--model", default=None)
    auto.add_argument("--yes", action="store_true", help="وافق على خطوات الحذف")
    auto.add_argument("--json", action="store_true")

    # memory
    memory = sub.add_parser("memory", help="ذاكرة المساعد")
    memory.add_argument("action", choices=["add", "list", "search", "forget"])
    memory.add_argument("body", nargs="?", default="")
    memory.add_argument("--subject", default="")
    memory.add_argument("--kind", default="fact", choices=["fact", "preference", "project", "request"])
    memory.add_argument("--query", default="")
    memory.add_argument("--id", type=int, default=0)
    memory.add_argument("--limit", type=int, default=20)
    memory.add_argument("--json", action="store_true")

    # remind
    remind = sub.add_parser("remind", help="تذكيرات المساعد")
    remind.add_argument("action", choices=["add", "list", "cancel", "fire"])
    remind.add_argument("text", nargs="?", default="")
    remind.add_argument("--in-minutes", type=float, default=None)
    remind.add_argument("--when", default="")
    remind.add_argument("--id", type=int, default=0)
    remind.add_argument("--json", action="store_true")

    # assistant chat
    talk = sub.add_parser("assistant", help="المساعد الشخصي: رد أو خطة")
    talk.add_argument("action", choices=["ask", "plan"])
    talk.add_argument("text")
    talk.add_argument("--model", default=None)
    talk.add_argument("--json", action="store_true")

    # chat
    chat = sub.add_parser("chat", help="وضع المحادثة التفاعلي")
    chat.add_argument("--model", default=None)

    # ui
    ui = sub.add_parser("ui", help="واجهة تيرمنال كاملة: اللوجو واللوحات والمحادثة")
    ui.add_argument("--no-logo", action="store_true", help="من غير اللوجو")
    ui.add_argument("--size", default=None, help="مقاس المعاينة لما المخرجات مش تيرمنال، مثال 120x30")

    # config
    config = sub.add_parser("config", help="حالة الإعداد والمزودين والتحديثات")
    config.add_argument("action", choices=["show", "providers", "update"])
    config.add_argument("--json", action="store_true")

    # update
    upd = sub.add_parser("update", help="فحص التحديثات، ومع --install ينزّل ويثبّت")
    upd.add_argument("--install", action="store_true", help="نزّل المثبّت واتأكد منه وشغّله")
    upd.add_argument("--json", action="store_true")

    return parser


HANDLERS = {
    "ask": ("peacock_cli.commands.ask", "run"),
    "agent": ("peacock_cli.commands.agent", "run"),
    "files": ("peacock_cli.commands.files", "run"),
    "project": ("peacock_cli.commands.project_cmd", "run"),
    "export": ("peacock_cli.commands.export_cmd", "run"),
    "auto": ("peacock_cli.commands.auto_cmd", "run"),
    "memory": ("peacock_cli.commands.assistant_cmd", "run"),
    "remind": ("peacock_cli.commands.assistant_cmd", "run"),
    "assistant": ("peacock_cli.commands.assistant_cmd", "run"),
    "chat": ("peacock_cli.commands.chat", "run"),
    "ui": ("peacock_cli.commands.ui_cmd", "run"),
    "config": ("peacock_cli.commands.config_cmd", "run"),
    "update": ("peacock_cli.commands.config_cmd", "run_update"),
}


def main(argv=None):
    _configure_output()
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "subcommand", None):
        parser.print_help()
        return EXIT_USAGE

    # أوامر المساعد بتتقاسم نفس الموديول، فبنمرر المجموعة
    if args.subcommand in ("memory", "remind", "assistant"):
        args.group = args.subcommand

    module_name, function_name = HANDLERS[args.subcommand]
    import importlib

    module = importlib.import_module(module_name)
    handler = getattr(module, function_name)
    try:
        return handler(args) or EXIT_OK
    except SystemExit as exc:
        return int(exc.code or 0)
    except KeyboardInterrupt:
        print()
        return 130
    except Exception as exc:
        print(f"خطأ غير متوقع: {type(exc).__name__}: {exc}", file=sys.stderr)
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
