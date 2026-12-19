"""
إعدادات مزودي نماذج المحادثة.

الاختيار الحالي وبيانات المزودين بيتحفظوا في مجلد بيانات المستخدم
(~/.peacock-codex/chat_providers.json)، مش جوه مجلد التثبيت، عشان التحديث
ما يمسحهمش. مفاتيح الـ API بتتقرا من متغيرات البيئة بس ومابتتحفظش في الملف.
"""
import json
import os
from pathlib import Path

# مكان الإعداد في النسخ القديمة (جوه مجلد التثبيت) — بننقله لمجلد المستخدم مرة واحدة
LEGACY_CONFIG_PATH = Path(__file__).resolve().parents[2] / "data" / "chat_providers.json"


def _peacock_home():
    from core.assistant import store

    return store.home()


def config_path():
    """مسار الإعداد في مجلد بيانات المستخدم."""
    return _peacock_home() / "chat_providers.json"


def _migrate_legacy(path):
    """ينقل إعداد النسخة القديمة لمجلد المستخدم لو لسه مفيش إعداد هناك."""
    if path.exists() or not LEGACY_CONFIG_PATH.is_file():
        return False
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(LEGACY_CONFIG_PATH.read_text(encoding="utf-8"), encoding="utf-8")
        return True
    except OSError:
        return False

# القوائم دي بذرة أولية؛ زر "جلب النماذج" في الواجهة بيقرا القائمة الحقيقية من /models
DEFAULT_PROVIDERS = {
    "nvidia": {
        "name": "NVIDIA NIM",
        "base_url": "https://integrate.api.nvidia.com/v1",
        "api_key_env": "NVIDIA_API_KEY",
        "models": [
            "nvidia/nemotron-3.5-lightning-30b-a3b",
            "nvidia/nemotron-3-ultra-550b-a55b",
            "qwen/qwen4-35b-a3b",
            "z-ai/glm-5.3-flash",
            "moonshotai/kimi-k3.1-pro",
            "google/gemma-3-12b-it",
        ],
    },
    "openrouter": {
        "name": "OpenRouter",
        "base_url": "https://openrouter.ai/api/v1",
        "api_key_env": "OPENROUTER_API_KEY",
        "models": [
            "google/gemma-4-31b-it:free",
            "nvidia/nemotron-3.5-lightning:free",
            "nvidia/nemotron-3-ultra-550b-a55b:free",
            "recursive/flint-v1.1:free",
            "google/gemma-4-26b-a4b-it:free",
            "liquid/lfm-3-1.7b:free",
        ],
    },
    "opencode": {
        "name": "OpenCode",
        "base_url": "https://opencode.ai/inference/openai/v1",
        "models_url": "https://opencode.ai/zen/v1/models",
        "api_key_env": "OPENCODE_API_KEY",
        "models": [
            "big-pickle",
            "mimo-v2.6-flash-free",
            "deepseek-v4.1-flash-free",
            "nemotron-3.5-lightning-free",
            "flint-v1.1-free",
        ],
    },
}

DEFAULT_ACTIVE = {"provider": "nvidia", "model": None}


def _read_file():
    path = config_path()
    _migrate_legacy(path)
    if not path.exists():
        return {}
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def load_config():
    """الإعدادات كاملة: الافتراضي + أي تعديل محفوظ."""
    stored = _read_file()
    providers = {}
    for provider_id, spec in DEFAULT_PROVIDERS.items():
        merged = dict(spec)
        saved = (stored.get("providers") or {}).get(provider_id) or {}
        for key in ("name", "base_url", "models_url", "api_key_env", "model"):
            if saved.get(key):
                merged[key] = saved[key]
        if isinstance(saved.get("models"), list) and saved["models"]:
            merged["models"] = saved["models"]
        providers[provider_id] = merged

    active = dict(DEFAULT_ACTIVE)
    saved_active = stored.get("active") or {}
    if saved_active.get("provider"):
        active["provider"] = saved_active["provider"]
    if saved_active.get("model"):
        active["model"] = saved_active["model"]
    if active["provider"] not in providers:
        active["provider"] = DEFAULT_ACTIVE["provider"]

    return {"active": active, "providers": providers}


def save_config(config):
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(config, handle, indent=2, ensure_ascii=False)
    return path


def provider_specs():
    return load_config()["providers"]


def get_active():
    return load_config()["active"]


def set_active(provider, model=None):
    config = load_config()
    config["active"] = {"provider": provider, "model": model}
    save_config(config)
    return config["active"]


def save_models(provider, models):
    """حفظ قائمة نماذج جاية من /models عشان تفضل موجودة بعد إعادة التشغيل."""
    config = load_config()
    if provider in config["providers"] and models:
        config["providers"][provider]["models"] = list(models)
        save_config(config)
    return config["providers"].get(provider, {})


def key_status(provider):
    """(متظبط؟، اسم المتغير)"""
    spec = provider_specs().get(provider) or {}
    env_name = spec.get("api_key_env")
    if not env_name:
        return True, None
    return bool((os.environ.get(env_name) or "").strip()), env_name
