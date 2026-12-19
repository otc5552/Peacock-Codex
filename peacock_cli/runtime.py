"""بناء المزود والمساعد من نفس إعدادات التطبيق، وطباعة النتائج."""
import json
import os
import sys


def provider(model=None):
    """المزود النشط من إعدادات التطبيق نفسه (~/.peacock-codex/chat_providers.json)."""
    from core.providers import chat_providers
    from core.providers.openai_compatible import OpenAICompatibleProvider

    active = chat_providers.get_active() or {}
    provider_id = active.get("provider")
    specs = (chat_providers.provider_specs() or {}).get(provider_id)
    if not specs:
        raise SystemExit("مفيش مزود متظبط. ظبطه من التطبيق أو من ~/.peacock-codex/chat_providers.json.")
    instance = OpenAICompatibleProvider(
        provider_id, specs.get("name", provider_id), specs.get("base_url", ""),
        specs.get("api_key_env", ""), models=specs.get("models") or [],
        default_model=model or active.get("model"), models_url=specs.get("models_url"),
    )
    if not instance.is_configured():
        raise SystemExit(f"مفتاح {instance.name} مش متظبط ({instance.api_key_env}).")
    return instance, (model or active.get("model"))


def assistant(model=None):
    """مساعد بنفس قاعدة البيانات المحلية اللي التطبيق بيستخدمها."""
    from core.agent.loop import AgentLoop
    from core.assistant import Assistant

    instance, chosen = provider(model)

    def runner(step):
        loop = AgentLoop(instance, chosen, max_steps=4, confirm=lambda name, args: False)
        return (loop.run(step) or {}).get("final") or "تم"

    return Assistant(provider=instance, model=chosen, runner=runner)


def emit(payload, as_json=False, text=None):
    """يطبع JSON لو مطلوب، وإلا نص مقروء."""
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=1))
    else:
        print(text if text is not None else payload)
    return 0


def fail(message, code=1, as_json=False):
    if as_json:
        print(json.dumps({"ok": False, "error": message}, ensure_ascii=False))
    else:
        print(f"خطأ: {message}", file=sys.stderr)
    return code


def workspace():
    from core.agent import tools as agent_tools

    return agent_tools.workspace()
