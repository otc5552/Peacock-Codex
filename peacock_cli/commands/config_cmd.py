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
        return _update(args)

    return fail(f"عملية إعداد مش معروفة: {args.action}", code=2, as_json=args.json)


def _update(args):
    """يفحص التحديث، ومع --install ينزّل ويتأكد منه ويشغّل المثبّت."""
    from core import updates

    install = bool(getattr(args, "install", False))
    info = updates.check()
    as_json = getattr(args, "json", False)
    if info["error"]:
        return fail(info["error"], code=1, as_json=as_json)

    if not install:
        if as_json:
            return emit(info, as_json=True)
        print(f"الحالي: {info['current']} | الأحدث: {info['latest']} | تحديث متاح: {'نعم' if info['update_available'] else 'لا'}")
        if info["download_url"]:
            print(info["download_url"])
        if info["update_available"]:
            print("للتنزيل والتثبيت: peacock update --install")
        return 0

    if not info["update_available"]:
        if as_json:
            return emit({"ok": True, "installed": False, "current": info["current"], "reason": "مفيش إصدار أحدث"}, as_json=True)
        print(f"مفيش تحديث: عندك {info['current']} وهو الأحدث.")
        return 0

    def progress(done, total):
        if total and not as_json:
            print(f"\rبننزّل: {int(done * 100 / total)}%", end="", flush=True)

    result = updates.update_now(info, progress=progress)
    if not as_json:
        print()
    if not result.get("ok"):
        if result.get("downloaded"):
            # الملف نزل واتأكد منه، بس مفيش مثبّت للنظام ده
            if as_json:
                return emit({"ok": True, "downloaded": True, "installed": False,
                             "file": result.get("path"), "size": result.get("size"),
                             "reason": result.get("reason")}, as_json=True)
            print(f"اتنزّل واتأكد منه: {result.get('path')} ({result.get('size')} بايت)")
            print(result.get("reason"))
            return 0
        if as_json:
            return emit({"ok": False, "reason": result.get("reason"), "current": info["current"]}, as_json=True)
        print(f"التحديث ماحصلش: {result.get('reason')}")
        print(f"التطبيق زي ما هو على {info['current']}.")
        return 1
    payload = {
        "ok": True, "installed": True, "from": info["current"], "to": result.get("version"),
        "file": result.get("path"), "size": result.get("size"), "command": result.get("command"),
    }
    if as_json:
        return emit(payload, as_json=True)
    print(f"اتنزّل واتأكد منه: {result.get('path')} ({result.get('size')} بايت)")
    if result.get("command"):
        print(f"المثبّت اتشغّل. التطبيق هيتقفل ويتفتح على {result.get('version')}.")
        print("ذاكرتك وتذكيراتك وإعداداتك ومفاتيحك مش هتتأثر.")
    else:
        print("التثبيت التلقائي على ويندوز بس، لكن الملف نزل واتأكد من حجمه وبصمته.")
    return 0


def run_update(args):
    """أمر peacock update."""
    return _update(args)
