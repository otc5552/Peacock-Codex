"""عمليات الملفات جوه مجلد العمل، بنفس حماية التطبيق."""
import json
from pathlib import Path

from ..runtime import emit, fail, workspace


def _path(raw):
    from core.agent import tools as agent_tools

    return agent_tools.resolve_path(raw)


def run(args):
    action = args.action
    if action == "ls":
        root = workspace()
        target = _path(args.path) if args.path else root
        if not target.is_dir():
            return fail(f"مش مجلد: {target}", code=1, as_json=args.json)
        items = []
        for path in sorted(target.iterdir()):
            items.append({"name": path.name, "dir": path.is_dir(), "size": 0 if path.is_dir() else path.stat().st_size})
        if args.json:
            return emit({"ok": True, "path": str(target), "items": items}, as_json=True)
        for item in items:
            print(f"{'DIR ' if item['dir'] else '    '}{item['name']:<40} {item['size']}")
        return 0

    if action == "cat":
        target = _path(args.path)
        if not target.is_file():
            return fail(f"مفيش ملف: {target}", code=1, as_json=args.json)
        text = target.read_text(encoding="utf-8", errors="replace")
        if args.json:
            return emit({"ok": True, "path": str(target), "content": text}, as_json=True)
        print(text)
        return 0

    if action == "write":
        target = _path(args.path)
        content = args.content
        if args.stdin:
            import sys

            content = sys.stdin.read()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content or "", encoding="utf-8")
        return emit({"ok": True, "path": str(target), "bytes": target.stat().st_size},
                    as_json=args.json, text=f"اتكتب: {target} ({target.stat().st_size} بايت)")

    if action == "rm":
        from core.automation import policy

        target = _path(args.path)
        verdict = policy.classify("shell", {"command": f"rm {target}"})
        if verdict["risk"] == "confirm" and not args.yes:
            policy.log("rm", {"path": str(target)}, risk="confirm", decision="denied", ok=False,
                       output="محتاج --yes")
            return fail("حذف ملف محتاج تأكيد: ضيف --yes.", code=3, as_json=args.json)
        if not target.exists():
            return fail(f"مفيش حاجة بالمسار ده: {target}", code=1, as_json=args.json)
        if target.is_dir():
            import shutil

            shutil.rmtree(target)
        else:
            target.unlink()
        policy.log("rm", {"path": str(target)}, risk="confirm", decision="approved", ok=True)
        return emit({"ok": True, "removed": str(target)}, as_json=args.json, text=f"اتحذف: {target}")

    return fail(f"عملية مش معروفة: {action}", code=2, as_json=args.json)
