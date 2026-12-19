"""أتمتة الجهاز من سطر الأوامر."""
import json

from ..runtime import emit, fail


def run(args):
    from core.automation import apps, input as input_backend, policy, screen, shell

    action = args.action
    try:
        if action == "screenshot":
            shot = screen.screenshot(args.path or None)
            return emit({"ok": True, **shot}, as_json=args.json,
                        text=f"لقطة: {shot['path']} ({shot['width']}x{shot['height']})")
        if action == "windows":
            windows = apps.list_windows()
            if args.json:
                return emit({"ok": True, "windows": windows}, as_json=True)
            for window in windows:
                print(f"- {window.get('title', '')}")
            return 0
        if action == "click":
            message = input_backend.click(args.x, args.y, args.button, args.clicks)
            return emit({"ok": True, "result": message}, as_json=args.json, text=message)
        if action == "type":
            message = input_backend.type_text(args.text)
            return emit({"ok": True, "result": message}, as_json=args.json, text=message)
        if action == "keys":
            message = input_backend.press(args.keys)
            return emit({"ok": True, "result": message}, as_json=args.json, text=message)
        if action == "focus":
            result = apps.focus_window(args.title)
            return emit({"ok": bool(result.get("ok")), **result}, as_json=args.json,
                        text=str(result))
        if action == "shell":
            verdict = policy.classify("shell", {"command": args.command})
            if verdict["risk"] == "confirm" and not args.yes:
                return fail("الأمر ده بيحذف حاجة، محتاج --yes.", code=3, as_json=args.json)
            result = shell.run(args.command, timeout=args.timeout)
            payload = {"ok": result["ok"], "exit_code": result["exit_code"], "output": result["output"]}
            if args.json:
                return emit(payload, as_json=True)
            print(result["output"])
            return 0 if result["ok"] else 1
        if action == "task":
            from core.agent import tools as agent_tools
            from core.automation import ComputerSession
            from ..runtime import provider

            instance, model = provider(args.model)
            events = []

            def on_event(entry):
                events.append(entry)
                if not args.json:
                    print(f"[{entry['kind']}] {entry['text'][:300]}", flush=True)

            session = ComputerSession(instance, model, on_event=on_event,
                                      max_steps=args.max_steps, confirm=lambda n, p: args.yes)
            result = session.run(args.request)
            payload = {"ok": bool(result.get("ok")), "final": result.get("final", ""),
                       "note": result.get("note", ""), "steps": len(result.get("steps") or [])}
            if args.json:
                return emit(payload, as_json=True)
            return 0 if payload["ok"] else 1
        if action == "selfcheck":
            from core.automation import selfcheck

            results = selfcheck.run()
            if args.json:
                return emit({"ok": all(item["ok"] for item in results), "results": results},
                            as_json=True)
            for line in selfcheck.report_lines(results):
                print(line)
            return 0 if all(item["ok"] for item in results) else 1
    except Exception as exc:
        return fail(f"{type(exc).__name__}: {exc}", code=1, as_json=args.json)
    return fail(f"عملية مش معروفة: {action}", code=2, as_json=args.json)
