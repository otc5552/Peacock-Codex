"""ذاكرة المساعد وتذكيراته — نفس قاعدة بيانات التطبيق."""
import time

from ..runtime import emit, fail


def run(args):
    from core.assistant import Assistant, Memory, Reminders
    from core.assistant.reminders import parse_when

    group = args.group
    if group == "memory":
        memory = Memory()
        if args.action == "add":
            fact_id = memory.remember(args.subject or args.body[:40], args.body, kind=args.kind)
            return emit({"ok": True, "id": fact_id}, as_json=args.json,
                        text=f"اتحفظ في الذاكرة (#{fact_id}): {args.body[:80]}")
        if args.action == "list":
            facts = memory.all(limit=args.limit)
            if args.json:
                return emit({"ok": True, "facts": facts}, as_json=True)
            for fact in facts:
                print(f"#{fact['id']} [{fact['kind']}] {fact['subject']}: {fact['body'][:100]}")
            return 0
        if args.action == "search":
            facts = memory.recall(args.query, limit=args.limit)
            if args.json:
                return emit({"ok": True, "facts": facts}, as_json=True)
            if not facts:
                print("مفيش حاجة ليها علاقة.")
            for fact in facts:
                print(f"#{fact['id']} [{fact['kind']}] {fact['subject']}: {fact['body'][:100]}")
            return 0
        if args.action == "forget":
            memory.forget(args.id)
            return emit({"ok": True, "forgot": args.id}, as_json=args.json,
                        text=f"اتشال من الذاكرة: #{args.id}")
        return fail(f"عملية ذاكرة مش معروفة: {args.action}", code=2, as_json=args.json)

    if group == "remind":
        reminders = Reminders()
        if args.action == "add":
            minutes = args.in_minutes
            if minutes is None and args.when:
                minutes = parse_when(args.when)
            if minutes is None:
                return fail("حدد الوقت: --in-minutes 15 أو --when 'بعد 15 دقيقة'.", code=2,
                            as_json=args.json)
            item = reminders.add(args.text, minutes_from_now=minutes)
            when = time.strftime("%Y-%m-%d %H:%M", time.localtime(item["due_at"]))
            return emit({"ok": True, **item, "due": when}, as_json=args.json,
                        text=f"هفكرك {when}: {item['text']}")
        if args.action == "list":
            pending = reminders.pending()
            if args.json:
                return emit({"ok": True, "pending": pending}, as_json=True)
            if not pending:
                print("مفيش تذكيرات مستنية.")
            for item in pending:
                print(f"#{item['id']} {time.strftime('%Y-%m-%d %H:%M', time.localtime(item['due_at']))} — {item['text']}")
            return 0
        if args.action == "cancel":
            reminders.cancel(args.id)
            return emit({"ok": True, "cancelled": args.id}, as_json=args.json,
                        text=f"اتلغى: #{args.id}")
        if args.action == "fire":
            fired = reminders.fire_due()
            if args.json:
                return emit({"ok": True, "fired": fired}, as_json=True)
            for entry in fired:
                print(f"اتنفذ: {entry['text']} -> {entry['result'][:200]}")
            return 0
        return fail(f"عملية تذكير مش معروفة: {args.action}", code=2, as_json=args.json)

    if group in ("assistant", "chat"):
        from ..runtime import assistant

        bot = assistant(args.model)
        if args.action == "ask":
            result = bot.chat(args.text)
            if args.json:
                return emit({"ok": True, **result}, as_json=True)
            print(result["reply"])
            return 0
        if args.action == "plan":
            result = bot.handle(args.text)
            if args.json:
                return emit({"ok": True, **result}, as_json=True)
            print(result["reply"])
            return 0 if result.get("kind") == "plan" else 0
        return fail(f"عملية مش معروفة: {args.action}", code=2, as_json=args.json)

    return fail(f"مجموعة مش معروفة: {group}", code=2, as_json=args.json)
