"""سؤال واحد ورد واحد — للاستخدام في السكربتات."""
import sys

from ..runtime import emit, fail, provider


def run(args):
    instance, model = provider(args.model)
    from core.assistant.persona import ASSISTANT_PROMPT

    prompt = ASSISTANT_PROMPT if args.persona else ""
    message = args.text
    if args.stdin:
        message = sys.stdin.read().strip()
    if not message:
        return fail("مفيش نص للسؤال.", code=2, as_json=args.json)
    text = f"{prompt}\n\nرسالة المستخدم:\n{message}" if prompt else message
    try:
        reply = (instance.generate(text, model, timeout=args.timeout) or "").strip()
    except Exception as exc:
        return fail(f"الموديل فشل: {type(exc).__name__}: {exc}", code=4, as_json=args.json)
    if not reply:
        return fail("الموديل رجع رد فاضي.", code=4, as_json=args.json)
    if args.json:
        return emit({"ok": True, "model": model, "reply": reply}, as_json=True)
    print(reply)
    return 0
