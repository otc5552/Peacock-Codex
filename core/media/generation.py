import base64
import json
import mimetypes
import os
from datetime import datetime
from pathlib import Path
from urllib.request import urlretrieve



class ModelProviderRegistry:
    ROOT_DIR = Path(__file__).resolve().parents[2]
    CONFIG_PATH = ROOT_DIR / "data" / "model_providers.json"

    DEFAULT_CONFIG = {
        "image": {
            "default": "local_stable_diffusion",
            "providers": {
                "local_stable_diffusion": {
                    "name": "Stable Diffusion WebUI",
                    "type": "image",
                    "endpoint": "http://127.0.0.1:7860/sdapi/v1/txt2img",
                    "method": "POST",
                    "headers": {},
                    "payload_template": {
                        "prompt": "{{prompt}}",
                        "negative_prompt": "{{negative_prompt}}",
                        "width": "{{width}}",
                        "height": "{{height}}",
                        "steps": "{{steps}}",
                    },
                    "response_format": "automatic1111",
                }
            },
        },
        "video": {
            "default": "generic_video_api",
            "providers": {
                "generic_video_api": {
                    "name": "Generic Video API",
                    "type": "video",
                    "endpoint": "",
                    "method": "POST",
                    "headers": {},
                    "payload_template": {"prompt": "{{prompt}}", "seconds": "{{seconds}}"},
                    "response_format": "url_or_base64",
                }
            },
        },
    }

    @classmethod
    def load(cls):
        cls.CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        if not cls.CONFIG_PATH.exists():
            cls.save(cls.DEFAULT_CONFIG)
        try:
            return json.loads(cls.CONFIG_PATH.read_text(encoding="utf-8"))
        except Exception:
            cls.save(cls.DEFAULT_CONFIG)
            return cls.DEFAULT_CONFIG.copy()

    @classmethod
    def save(cls, config):
        cls.CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        cls.CONFIG_PATH.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def list_providers(cls):
        return cls.load()

    @classmethod
    def add_provider(cls, media_type, provider_id, provider):
        config = cls.load()
        media_type = media_type.lower()
        config.setdefault(media_type, {"default": provider_id, "providers": {}})
        provider["type"] = media_type
        config[media_type]["providers"][provider_id] = provider
        config[media_type]["default"] = provider_id
        cls.save(config)
        return {"success": True, "provider_id": provider_id, "message": "تم حفظ النموذج"}

    @classmethod
    def get_provider(cls, media_type, provider_id=None):
        config = cls.load()
        media_config = config.get(media_type, {})
        provider_id = provider_id or media_config.get("default")
        provider = media_config.get("providers", {}).get(provider_id)
        if not provider:
            return None, provider_id
        return provider, provider_id


class MediaGenerationService:
    OUTPUT_DIR = Path(__file__).resolve().parents[2] / "outputs" / "media"

    @classmethod
    def generate_image(cls, prompt, provider_id=None, **options):
        provider, provider_id = ModelProviderRegistry.get_provider("image", provider_id)
        if not provider:
            return cls._missing_provider("image")
        return cls._call_provider("image", provider, provider_id, prompt, options)

    @classmethod
    def generate_video(cls, prompt, provider_id=None, **options):
        provider, provider_id = ModelProviderRegistry.get_provider("video", provider_id)
        if not provider:
            return cls._missing_provider("video")
        return cls._call_provider("video", provider, provider_id, prompt, options)

    @classmethod
    def _call_provider(cls, media_type, provider, provider_id, prompt, options):
        endpoint = (provider.get("endpoint") or "").strip()
        if not endpoint:
            return {
                "success": False,
                "error": "هذا النموذج يحتاج endpoint أو API URL قبل الاستخدام.",
                "provider": provider_id,
            }

        payload = cls._render_payload(provider.get("payload_template", {}), prompt, options)
        headers = cls._render_headers(provider.get("headers", {}))
        timeout = int(options.get("timeout", provider.get("timeout", 600)))

        try:
            import requests

            response = requests.request(
                provider.get("method", "POST").upper(),
                endpoint,
                json=payload,
                headers=headers,
                timeout=timeout,
            )
            response.raise_for_status()
        except Exception as exc:
            return {"success": False, "error": f"فشل استدعاء النموذج: {exc}", "provider": provider_id}

        try:
            data = response.json()
        except Exception:
            data = {"raw": response.content}

        return cls._save_response(media_type, provider, provider_id, data, response.content)

    @classmethod
    def _save_response(cls, media_type, provider, provider_id, data, raw):
        cls.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        response_format = provider.get("response_format", "url_or_base64")

        if response_format == "automatic1111" and isinstance(data, dict) and data.get("images"):
            file_path = cls.OUTPUT_DIR / f"image_{stamp}.png"
            file_path.write_bytes(base64.b64decode(data["images"][0].split(",", 1)[-1]))
            return cls._ok(file_path, provider_id, "تم توليد الصورة")

        if isinstance(data, dict):
            for key in ("image_base64", "video_base64", "base64", "data"):
                if data.get(key):
                    ext = ".mp4" if media_type == "video" else ".png"
                    file_path = cls.OUTPUT_DIR / f"{media_type}_{stamp}{ext}"
                    file_path.write_bytes(base64.b64decode(str(data[key]).split(",", 1)[-1]))
                    return cls._ok(file_path, provider_id, "تم توليد الملف")

            for key in ("url", "image_url", "video_url", "output_url"):
                if data.get(key):
                    url = data[key]
                    ext = Path(url.split("?", 1)[0]).suffix or (".mp4" if media_type == "video" else ".png")
                    file_path = cls.OUTPUT_DIR / f"{media_type}_{stamp}{ext}"
                    urlretrieve(url, file_path)
                    return cls._ok(file_path, provider_id, "تم تحميل نتيجة التوليد")

        content_type = mimetypes.guess_extension(provider.get("content_type", "")) or (
            ".mp4" if media_type == "video" else ".png"
        )
        file_path = cls.OUTPUT_DIR / f"{media_type}_{stamp}{content_type}"
        file_path.write_bytes(raw)
        return cls._ok(file_path, provider_id, "تم حفظ استجابة النموذج")

    @staticmethod
    def _render_payload(template, prompt, options):
        defaults = {
            "prompt": prompt,
            "negative_prompt": options.get("negative_prompt", ""),
            "width": options.get("width", 1024),
            "height": options.get("height", 1024),
            "steps": options.get("steps", 30),
            "seconds": options.get("seconds", 5),
        }
        defaults.update(options)

        def render(value):
            if isinstance(value, str) and value.startswith("{{") and value.endswith("}}"):
                key = value[2:-2].strip()
                return defaults.get(key, value)
            if isinstance(value, str):
                for key, replacement in defaults.items():
                    value = value.replace(f"{{{{{key}}}}}", str(replacement))
                return value
            if isinstance(value, dict):
                return {k: render(v) for k, v in value.items()}
            if isinstance(value, list):
                return [render(item) for item in value]
            return value

        return render(template)

    @staticmethod
    def _render_headers(headers):
        rendered = {}
        for key, value in (headers or {}).items():
            if isinstance(value, str) and "env:" in value:
                for token in value.split():
                    if token.startswith("env:"):
                        value = value.replace(token, os.getenv(token[4:], ""))
                rendered[key] = value
            else:
                rendered[key] = value
        return rendered

    @staticmethod
    def _ok(path, provider_id, message):
        return {"success": True, "path": str(path), "provider": provider_id, "message": message}

    @staticmethod
    def _missing_provider(media_type):
        return {
            "success": False,
            "error": f"لا يوجد نموذج {media_type} مضبوط. أضف نموذجاً محلياً أو API من الإعدادات.",
        }
