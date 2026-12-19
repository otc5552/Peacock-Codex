"""قائمة النماذج الحقيقية من إعدادات المزودين، مش قائمة ثابتة."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/models")
def models():
    try:
        from core.providers import chat_providers

        active = chat_providers.get_active() or {}
        specs = chat_providers.provider_specs() or {}
    except Exception:
        return {"models": [], "active": {}, "providers": {}}
    active_provider = active.get("provider") or ""
    active_models = list((specs.get(active_provider) or {}).get("models") or [])
    if active.get("model") and active["model"] not in active_models:
        active_models.insert(0, active["model"])
    return {
        "models": active_models,
        "active": {"provider": active_provider, "model": active.get("model") or ""},
        "providers": {
            provider_id: {
                "name": spec.get("name") or provider_id,
                "models": list(spec.get("models") or []),
            }
            for provider_id, spec in specs.items()
        },
    }
