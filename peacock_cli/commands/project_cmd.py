"""بناء مشروع كامل بالاختبارات من سطر الأوامر."""
from ..runtime import emit, fail, provider


def run(args):
    instance, model = provider(args.model)
    from core.agent.project import ProjectSession

    def on_event(entry):
        if not args.json:
            print(f"[{entry['kind']}] {entry['text'][:300]}", flush=True)

    session = ProjectSession(instance, model, on_event=on_event, max_rounds=args.rounds)
    result = session.run(args.request, name=args.name or None)
    payload = {
        "ok": bool(result.get("ok")),
        "project": result.get("project", ""),
        "rounds": len(result.get("rounds") or []),
        "report": result.get("report", ""),
        "files": result.get("files", ""),
        "note": result.get("note", ""),
    }
    if args.json:
        emit(payload, as_json=True)
    else:
        print(("نجح" if payload["ok"] else "فشل") + f" — {payload['project']}")
        if payload["report"]:
            print(f"التقرير: {payload['report']}")
    return 0 if payload["ok"] else 1
