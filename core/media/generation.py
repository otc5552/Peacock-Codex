import base64
import binascii
import copy
import ipaddress
import json
import mimetypes
import os
import re
import shutil
import socket
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit



def _peacock_home():
    return Path(os.environ.get("PEACOCK_HOME") or Path.home() / ".peacock-codex").expanduser()


def validate_endpoint(endpoint):
    """Endpoint صالح وآمن، أو رسالة خطأ.

    http/https بس، ومن غير بيانات دخول في الرابط. العناوين الخاصة
    والمحجوزة مرفوضة (SSRF) ما عدا loopback عشان Stable Diffusion
    المحلي، أو لو المستخدم فعّل PEACOCK_ALLOW_PRIVATE_MEDIA_ENDPOINTS=1.
    """
    endpoint = str(endpoint or "").strip()
    if not endpoint:
        return "endpoint فاضي"
    parts = urlsplit(endpoint)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        return "endpoint لازم يكون http أو https"
    if parts.username or parts.password:
        return "endpoint ما ينفعش يحتوي بيانات دخول"
    if os.environ.get("PEACOCK_ALLOW_PRIVATE_MEDIA_ENDPOINTS") == "1":
        return None
    host = parts.hostname.lower()
    if host in ("localhost",):
        return None
    try:
        addresses = {info[4][0] for info in socket.getaddrinfo(host, None)}
    except OSError:
        return "مش قادر أحل اسم مضيف endpoint"
    for address in addresses:
        try:
            ip = ipaddress.ip_address(address)
        except ValueError:
            return "عنوان endpoint غير صالح"
        if ip.is_loopback:
            continue
        if ip.is_private or ip.is_link_local or ip.is_multicast or ip.is_reserved or ip.is_unspecified:
            return "endpoint على شبكة خاصة مرفوض"
    return None


class ModelProviderRegistry:
    ROOT_DIR = Path(__file__).resolve().parents[2]
    LEGACY_CONFIG_PATH = ROOT_DIR / "data" / "model_providers.json"

    @classmethod
    def config_path(cls):
        return _peacock_home() / "model_providers.json"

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
        path = cls.config_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            if cls.LEGACY_CONFIG_PATH.is_file():
                try:
                    shutil.copyfile(cls.LEGACY_CONFIG_PATH, path)
                except OSError:
                    pass
            if not path.exists():
                cls.save(copy.deepcopy(cls.DEFAULT_CONFIG))
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("config must be an object")
            return data
        except Exception:
            # ما نمسحش إعدادات تالفة بصمت: نحتفظ بنسخة ونبدأ من الافتراضي.
            try:
                backup = path.with_name(
                    f"model_providers.corrupt-{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                )
                shutil.copyfile(path, backup)
            except OSError:
                pass
            cls.save(copy.deepcopy(cls.DEFAULT_CONFIG))
            return copy.deepcopy(cls.DEFAULT_CONFIG)

    @classmethod
    def save(cls, config):
        path = cls.config_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
        try:
            os.chmod(path, 0o600)
        except OSError:
            pass

    @classmethod
    def list_providers(cls):
        """الإعدادات من غير أسرار: قيم headers والمفاتيح بتتخفي."""
        config = copy.deepcopy(cls.load())

        def redact(value):
            if isinstance(value, dict):
                return {
                    key: ("***" if any(word in key.lower() for word in
                                       ("key", "token", "secret", "password", "authorization"))
                          else redact(item))
                    for key, item in value.items()
                }
            if isinstance(value, list):
                return [redact(item) for item in value]
            return value

        for media_config in config.values():
            if isinstance(media_config, dict):
                for provider in (media_config.get("providers") or {}).values():
                    if isinstance(provider, dict) and isinstance(provider.get("headers"), dict):
                        provider["headers"] = {key: "***" for key in provider["headers"]}
        return redact(config)

    @classmethod
    def add_provider(cls, media_type, provider_id, provider):
        media_type = str(media_type or "").strip().lower()
        provider_id = str(provider_id or "").strip()
        if media_type not in ("image", "video"):
            return {"success": False, "error": "media_type لازم يكون image أو video"}
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", provider_id):
            return {"success": False, "error": "provider_id غير صالح"}
        if not isinstance(provider, dict):
            return {"success": False, "error": "بيانات المزود لازم تكون كائنًا"}
        endpoint = str(provider.get("endpoint") or "").strip()
        if endpoint:
            problem = validate_endpoint(endpoint)
            if problem:
                return {"success": False, "error": problem}
        method = str(provider.get("method") or "POST").upper()
        if method not in ("GET", "POST"):
            return {"success": False, "error": "method لازم يكون GET أو POST"}
        headers = provider.get("headers") or {}
        if not isinstance(headers, dict) or not all(
            isinstance(k, str) and isinstance(v, str) for k, v in headers.items()
        ):
            return {"success": False, "error": "headers لازم تكون نصوصًا"}
        clean = {
            "name": str(provider.get("name") or provider_id),
            "type": media_type,
            "endpoint": endpoint,
            "method": method,
            "headers": dict(headers),
            "payload_template": provider.get("payload_template") or {"prompt": "{{prompt}}"},
            "response_format": str(provider.get("response_format") or "url_or_base64"),
        }
        config = cls.load()
        config.setdefault(media_type, {"default": provider_id, "providers": {}})
        if not isinstance(config[media_type].get("providers"), dict):
            config[media_type]["providers"] = {}
        config[media_type]["providers"][provider_id] = clean
        config[media_type]["default"] = provider_id
        cls.save(config)
        return {"success": True, "provider_id": provider_id, "message": "تم حفظ النموذج"}

    @classmethod
    def get_provider(cls, media_type, provider_id=None):
        config = cls.load()
        media_config = config.get(media_type, {})
        if not isinstance(media_config, dict):
            return None, provider_id
        provider_id = provider_id or media_config.get("default")
        providers = media_config.get("providers")
        provider = providers.get(provider_id) if isinstance(providers, dict) else None
        if not isinstance(provider, dict):
            return None, provider_id
        return provider, provider_id


class MediaGenerationService:
    @classmethod
    def output_dir(cls):
        return _peacock_home() / "outputs" / "media"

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

        problem = validate_endpoint(endpoint)
        if problem:
            return {"success": False, "error": problem, "provider": provider_id}
        method = str(provider.get("method") or "POST").upper()
        if method not in ("GET", "POST"):
            return {"success": False, "error": "method غير مدعوم", "provider": provider_id}
        try:
            timeout = int(options.get("timeout", provider.get("timeout", 600)))
        except (TypeError, ValueError):
            return {"success": False, "error": "timeout غير صالح", "provider": provider_id}
        timeout = max(1, min(timeout, 600))

        payload = cls._render_payload(provider.get("payload_template", {}), prompt, options)
        headers = cls._render_headers(provider.get("headers", {}), endpoint)

        try:
            import requests

            response = requests.request(
                method,
                endpoint,
                json=payload,
                headers=headers,
                timeout=timeout,
                allow_redirects=False,
            )
            if 300 <= response.status_code < 400:
                return {"success": False, "error": "المزود رد بإعادة توجيه مرفوضة",
                        "provider": provider_id}
            response.raise_for_status()
        except Exception as exc:
            return {"success": False, "error": f"فشل استدعاء النموذج: {type(exc).__name__}",
                    "provider": provider_id}

        try:
            data = response.json()
        except Exception:
            data = {"raw": response.content}

        return cls._save_response(media_type, provider, provider_id, data, response.content)

    @classmethod
    def _save_response(cls, media_type, provider, provider_id, data, raw):
        output_dir = cls.output_dir()
        output_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        response_format = provider.get("response_format", "url_or_base64")
        default_ext = ".mp4" if media_type == "video" else ".png"

        def save_base64(value, ext):
            try:
                decoded = base64.b64decode(str(value).split(",", 1)[-1], validate=True)
            except (binascii.Error, ValueError):
                return {"success": False, "error": "رد المزود فيه base64 تالف",
                        "provider": provider_id}
            file_path = output_dir / f"{media_type}_{stamp}{ext}"
            file_path.write_bytes(decoded)
            return cls._ok(file_path, provider_id, "تم توليد الملف")

        if response_format == "automatic1111" and isinstance(data, dict) and data.get("images"):
            return save_base64(data["images"][0], ".png")

        if isinstance(data, dict):
            for key in ("image_base64", "video_base64", "base64", "data"):
                if data.get(key):
                    return save_base64(data[key], default_ext)

            for key in ("url", "image_url", "video_url", "output_url"):
                if data.get(key):
                    return cls._download_result(str(data[key]), media_type, provider_id,
                                                output_dir, stamp)

        content_type = mimetypes.guess_extension(provider.get("content_type", "")) or default_ext
        if content_type not in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".mp4", ".webm", ".mov"):
            content_type = default_ext
        file_path = output_dir / f"{media_type}_{stamp}{content_type}"
        file_path.write_bytes(raw or b"")
        return cls._ok(file_path, provider_id, "تم حفظ استجابة النموذج")

    @classmethod
    def _download_result(cls, url, media_type, provider_id, output_dir, stamp):
        problem = validate_endpoint(url)
        if problem:
            return {"success": False, "error": f"رابط نتيجة المزود مرفوض: {problem}",
                    "provider": provider_id}
        ext = Path(urlsplit(url).path).suffix.lower()
        if ext not in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".mp4", ".webm", ".mov"):
            ext = ".mp4" if media_type == "video" else ".png"
        file_path = output_dir / f"{media_type}_{stamp}{ext}"
        try:
            import requests

            with requests.get(url, timeout=60, stream=True, allow_redirects=False) as response:
                if 300 <= response.status_code < 400:
                    return {"success": False, "error": "رابط النتيجة أعاد توجيهًا مرفوضًا",
                            "provider": provider_id}
                response.raise_for_status()
                total = 0
                with file_path.open("wb") as out:
                    for chunk in response.iter_content(1024 * 1024):
                        total += len(chunk)
                        if total > 100 * 1024 * 1024:
                            out.close()
                            file_path.unlink(missing_ok=True)
                            return {"success": False, "error": "نتيجة المزود أكبر من الحد المسموح",
                                    "provider": provider_id}
                        out.write(chunk)
        except Exception as exc:
            return {"success": False, "error": f"فشل تحميل نتيجة المزود: {type(exc).__name__}",
                    "provider": provider_id}
        return cls._ok(file_path, provider_id, "تم تحميل نتيجة التوليد")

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
    def _render_headers(headers, endpoint=""):
        rendered = {}
        parts = urlsplit(endpoint or "")
        env_allowed = parts.scheme == "https" or (parts.hostname or "").lower() in (
            "localhost", "127.0.0.1", "::1",
        )
        for key, value in (headers or {}).items():
            if not isinstance(value, str):
                continue
            if "env:" in value:
                if not env_allowed:
                    continue
                for token in value.split():
                    clean = token.strip(" \"'")
                    if clean.startswith("env:"):
                        name = clean[4:]
                        # مفاتيح API بس، مش أي متغير بيئة يطلبه إعداد مزود
                        if re.fullmatch(r"[A-Z0-9_]*API_KEY", name):
                            value = value.replace(clean, os.getenv(name, ""))
                        else:
                            value = value.replace(clean, "")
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
