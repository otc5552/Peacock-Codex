"""
جلسة تحكم في الجهاز: الوكيل يبص على الشاشة، يقرر الخطوة الجاية، ينفذها،
ويعيد لحد ما المهمة تخلص — وكل خطوة بتظهر في المسار وبتتسجل في سجل التدقيق.

أوامر Shell برة قائمة القراءة والحذف بيستنوا موافقة؛ باقي الخطوات بتشتغل لوحدها.
"""
import base64
import json
import re
import time

from . import apps, input as input_backend, ocr, policy, screen, shell

MAX_STEPS = 12
JSON_OBJECT = re.compile(r"\{.*\}", re.S)

ACTION_PROMPT = """انت وكيل بيتحكم في جهاز {platform} حقيقي بالماوس والكيبورد والنوافذ.

المهمة المطلوبة من المستخدم:
{task}

الخطوة {step} من {max_steps}.

حالة الشاشة دلوقتي:
{screen_text}

آخر خطوات عملتها:
{history}

اختار خطوة واحدة بس اللي تقرّبك من إنهاء المهمة. رد بـ JSON بس، من غير أي كلام حواليه:
{{"action": "click|double_click|type|keys|scroll|focus|open|shell|wait|done",
  "x": 0, "y": 0,
  "text": "",
  "keys": "",
  "title": "",
  "command": "",
  "seconds": 1,
  "reason": "ليه اخترت الخطوة دي في سطر"}}

قواعد:
- الإحداثيات بالبكسل من الشاشة الحقيقية ({width}x{height}).
- لو الشاشة فيها برنامج مفتوح، ركّز عليه الأول بـ focus قبل ما تكتب أو تدوس.
- استخدم done لما المهمة تخلص، وحط في text ملخص قصير.
- متكررش نفس الخطوة لو مش بتغيّر حاجة.
"""


def _parse_action(raw):
    """يستخرج أول كائن JSON من رد الموديل."""
    text = str(raw or "").strip()
    match = JSON_OBJECT.search(text)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None


def _image_data_uri(path, max_width=1280):
    """يحوّل الصورة لـ data URI عشان الموديلات اللي بتشوف الصور."""
    try:
        from PIL import Image
    except ImportError:
        return None
    try:
        image = Image.open(path)
        if image.width > max_width:
            ratio = max_width / image.width
            image = image.resize((max_width, int(image.height * ratio)))
        import io

        buffer = io.BytesIO()
        image.convert("RGB").save(buffer, format="JPEG", quality=70)
        return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode()
    except Exception:
        return None


class ComputerSession:
    def __init__(self, provider, model, confirm=None, on_event=None, max_steps=MAX_STEPS, vision=False):
        self.provider = provider
        self.model = model
        self.confirm = confirm or (lambda action, payload: False)
        self.on_event = on_event or (lambda entry: None)
        self.max_steps = max_steps
        self.vision = vision

    def run(self, task):
        task = str(task or "").strip()
        if not task:
            return {"ok": False, "note": "مفيش مهمة.", "steps": []}

        history = []
        steps = []
        for step in range(1, self.max_steps + 1):
            try:
                shot = screen.screenshot()
            except Exception as exc:
                self._emit("error", f"مش قادر أصور الشاشة: {exc}")
                return {"ok": False, "note": str(exc), "steps": steps}

            self._emit("shot", f"لقطة الشاشة: {shot['path']} ({shot['width']}x{shot['height']})")
            context = self._screen_context(shot)
            action = self._decide(task, step, context, history, shot)
            if action is None:
                self._emit("error", "الموديل مارجعش خطوة مفهومة.")
                return {"ok": False, "note": "رد الموديل مش JSON صالح.", "steps": steps}

            name = str(action.get("action") or "").strip().lower()
            self._emit("action", f"خطوة {step}: {name} — {action.get('reason', '')[:120]}")
            if name == "done":
                summary = str(action.get("text") or action.get("reason") or "خلصت").strip()
                self._emit("final", summary)
                return {"ok": True, "final": summary, "steps": steps, "shot": shot["path"]}

            verdict = policy.classify(name, action)
            if verdict["risk"] == "confirm":
                approved = bool(self.confirm(name, action))
                if not approved:
                    policy.log(name, action, risk="confirm", decision="denied", ok=False,
                               output=verdict["reason"])
                    self._emit("blocked", f"وقفت: {verdict['reason']} — محتاج موافقة المستخدم")
                    return {"ok": False, "note": "خطوة حذف اتوقفت لحد موافقة المستخدم.",
                            "steps": steps}

            ok, message = self._execute(
                name, action, approved=(verdict["risk"] == "confirm"))
            policy.log(name, action, risk=verdict["risk"],
                       decision="approved" if verdict["risk"] == "confirm" else "auto",
                       ok=ok, output=message)
            self._emit("result" if ok else "error", message)
            steps.append({"step": step, "action": name, "ok": ok, "message": message})
            history.append(f"{step}. {name}: {message[:120]}")
            if not ok:
                time.sleep(0.5)

        self._emit("limit", f"وقفت بعد {self.max_steps} خطوة من غير ما المهمة تخلص.")
        return {"ok": False, "note": "خلصت الخطوات.", "steps": steps}

    # ── القرار ───────────────────────────────────────────────────────────────
    def _screen_context(self, shot):
        windows = apps.list_windows()
        active = apps.active_window()
        lines = [f"- مقاس الشاشة: {shot['width']}x{shot['height']}"]
        if active.get("title"):
            lines.append(f"- النافذة النشطة: {active['title']}")
        if windows:
            lines.append("- النوافذ المفتوحة:")
            for window in windows[:12]:
                lines.append(f"  • {window.get('title', '')}")
        else:
            lines.append("- مفيش نوافذ مفتوحة.")
        # النص اللي على الشاشة: عشان الموديل يقرا بدل ما يخمّن ويكرر
        text = ocr.summary(shot["path"])
        lines.append("- " + text)
        return "\n".join(lines)

    def _decide(self, task, step, context, history, shot):
        from . import platform_backend

        prompt = ACTION_PROMPT.format(
            platform=platform_backend.name(), task=task, step=step,
            max_steps=self.max_steps, screen_text=context,
            history="\n".join(history[-6:]) or "(لسه مفيش)",
            width=shot["width"], height=shot["height"],
        )
        messages = [{"role": "user", "content": prompt}]
        if self.vision:
            data_uri = _image_data_uri(shot["path"])
            if data_uri:
                messages = [{"role": "user", "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": data_uri}},
                ]}]
        response = self.provider.chat_with_tools(messages, [], self.model, timeout=120)
        if not response.get("ok"):
            self._emit("error", f"الموديل رجع خطأ: {response.get('error')}")
            return None
        return _parse_action((response.get("message") or {}).get("content"))

    # ── التنفيذ ──────────────────────────────────────────────────────────────
    def _execute(self, name, action, approved=False):
        try:
            if name in ("click", "double_click"):
                clicks = 2 if name == "double_click" else 1
                return True, input_backend.click(action.get("x"), action.get("y"),
                                                 action.get("button", "left"), clicks)
            if name == "type":
                return True, input_backend.type_text(action.get("text", ""))
            if name == "keys":
                return True, input_backend.press(action.get("keys", ""))
            if name == "scroll":
                return True, input_backend.scroll(action.get("amount", 3))
            if name == "focus":
                result = apps.focus_window(action.get("title", ""))
                return bool(result.get("ok")), f"تركيز على نافذة: {action.get('title', '')} — {result}"
            if name == "open":
                result = apps.open_app(action.get("command") or action.get("text", ""))
                return True, f"فتحت: {result['command']} (pid {result['pid']})"
            if name == "shell":
                result = shell.run(action.get("command", ""), approved=approved)
                return bool(result["ok"]), f"أمر: {action.get('command', '')}\n{result['output'][:600]}"
            if name == "wait":
                seconds = float(action.get("seconds") or 1)
                time.sleep(min(seconds, 10))
                return True, f"استنيت {seconds} ثانية"
            return False, f"خطوة مش معروفة: {name}"
        except PermissionError as exc:
            return False, f"اتوقفت: {exc}"
        except Exception as exc:
            return False, f"الخطوة فشلت: {type(exc).__name__}: {exc}"

    def _emit(self, kind, text):
        entry = {"kind": kind, "text": str(text)}
        try:
            self.on_event(entry)
        except Exception:
            pass
