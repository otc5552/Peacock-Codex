"""تشغيل وكيل البرمجة على مهمة، بمسار مرئي وخطوات محدودة."""
import json

from ..runtime import emit, fail, provider


def run(args):
    instance, model = provider(args.model)
    from core.agent.loop import AgentLoop

    events = []
    auto_yes = args.yes

    def confirm(name, payload):
        if auto_yes:
            events.append({"kind": "confirm", "text": f"{name}: موافقة تلقائية"})
            return True
        events.append({"kind": "confirm", "text": f"{name}: مرفوض (مفيش --yes)"})
        return False

    def on_event(entry):
        events.append(entry)
        if not args.json:
            print(f"[{entry['kind']}] {entry['text'][:400]}", flush=True)

    loop = AgentLoop(instance, model, confirm=confirm, on_event=on_event, max_steps=args.max_steps)
    result = loop.run(args.task)
    ok = bool(result.get("ok"))
    payload = {
        "ok": ok,
        "final": result.get("final", ""),
        "artifacts": result.get("artifacts", []),
        "steps": len(result.get("steps") or []),
    }
    if args.json:
        emit(payload, as_json=True)
    return 0 if ok else 1
