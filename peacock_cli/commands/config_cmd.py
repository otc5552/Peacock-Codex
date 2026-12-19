"""حالة الإعداد: المزود، المصادر، مجلد البيانات، والتحديثات."""
from ..runtime import emit, fail


def run(args):
    from core import __version__, updates
    from core.assistant import sources
    from core.providers import chat_providers

    if args.action == "show":
        active = chat_providers.get_active() or {}
        state = sources.status()
        payload = {
            "version": __version__,
            "provider": active.get("provider"),
            "model": active.get("model"),
            "email": state["email"],
            "calendar": state["calendar"],
            "data_dir": updates.user_data_dir(),
        }
        if args.json:
            return emit(payload, as_json=True)
        print(f"الإصدار: {payload['version']}")
        print(f"المزود: {payload['provider']} — {payload['model']}")
        print("الإيميل: " + ("متظبط" if state["email"]["configured"] else "ناقص: " + ", ".join(state["email"]["needs"])))
        print("التقويم: " + ("متظبط" if state["calendar"]["configured"] else "ناقص: " + ", ".join(state["calendar"]["needs"])))
        print(f"مجلد البيانات: {payload['data_dir']}")
        return 0

    if args.action == "providers":
        specs = chat_providers.provider_specs() or {}
        rows = []
        for name, spec in specs.items():
            from core.providers.openai_compatible import OpenAICompatibleProvider

            instance = OpenAICompatibleProvider(name, spec.get("name", name), spec.get("base_url", ""),
                                                spec.get("api_key_env", ""))
            rows.append({"id": name, "name": spec.get("name", name), "configured": instance.is_configured()})
        if args.json:
            return emit({"ok": True, "providers": rows}, as_json=True)
        for row in rows:
            print(f"{row['id']:<12} {row['name']:<18} {'جاهز' if row['configured'] else 'محتاج مفتاح'}")
        return 0

    if args.action == "update":
        info = updates.check()
        if args.json:
            return emit(info, as_json=True)
        if info["error"]:
            return fail(info["error"], code=1)
        print(f"الحالي: {info['current']} | الأحدث: {info['latest']} | تحديث متاح: {'نعم' if info['update_available'] else 'لا'}")
        if info["download_url"]:
            print(info["download_url"])
        return 0

    return fail(f"عملية إعداد مش معروفة: {args.action}", code=2, as_json=args.json)
