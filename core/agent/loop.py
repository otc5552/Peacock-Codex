"""
حلقة الوكيل: الموديل بيخطط، بينادي أداة، بيشوف النتيجة، ويكمل لحد ما يخلص.

كل خطوة بتتبعت للمراقب (on_event) عشان تتعرض للمستخدم لحظة بلحظة،
وأي أداة خطرة بتعدي على دالة تأكيد قبل التنفيذ، وعدد اللفات له حد أقصى.
"""
import json

from core.agent import tools as agent_tools
from core.decision import Intent, ShortTermMemory, route

MAX_STEPS = 12

SYSTEM_PROMPT = """أنت وكيل تنفيذي جوه تطبيق Peacock Codex V2.
مهمتك تنفّذ طلب المستخدم بالكامل باستخدام الأدوات المتاحة، مش تشرح إزاي يعمله.

قواعد:
- استخدم الأدوات فعليًا. لو الطلب فيه إنشاء ملف، اعمل الملف بالأداة المناسبة.
- المسارات كلها نسبية جوه مجلد العمل، ومتستخدمش مسارات مطلقة.
- لو محتاج معلومة حديثة من الإنترنت، استخدم web_search.
- لو المهمة على جهاز المستخدم (فتح برنامج، ضغط، كتابة، صورة شاشة، أوامر PowerShell)
  استخدم أدوات computer_* و run_shell. أوامر Shell برة قائمة القراءة والحذف
  والكتابة فوق ملفات موجودة والتحكم في الجهاز بيستنوا موافقة المستخدم،
  وكل حركة بتتسجل في سجل التدقيق.
- لأي مهمة برمجة على مستوى مشروع أو تطبيق (أكتر من ملف، أو فيها اختبارات) استخدم build_project.
- لأي سكربت واحد صغير (حساب، تحليل، تحويل) استخدم build_and_test، مش run_python.
  الأدوات دي بتشغّل الكود فعلاً وتصلح الأخطاء وتعيد لحد ما ينجح، فمتقولش إن الشغل تم
  غير لما ترجع لك بنجاح مؤكد.
- بعد ما تخلص، اكتب ملخص قصير بالعربي: إيه اللي اتعمل، ونتيجة التشغيل، وأسماء الملفات اللي اتcreatedت.
- لو أداة رجعت خطأ، جرّب حل تاني أو قول للمستخدم إيه اللي منعك.
- متكررش نفس الأداة بنفس الوسائط أكتر من مرة.
"""


# النوايا اللي بتتنفّذ من غير أدوات خالص: كلام عادي أو تسجيل معلومة.
CHAT_ONLY = {Intent.CHAT, Intent.MEMORY}


class AgentLoop:
    def __init__(self, provider, model, confirm=None, on_event=None, max_steps=MAX_STEPS):
        self.provider = provider
        self.model = model
        self.confirm = confirm or (lambda name, args: False)
        self.on_event = on_event or (lambda event: None)
        self.max_steps = max_steps
        self.memory = ShortTermMemory(max_turns=20)

    def run(self, task):
        intent, decision = route(str(task))
        self._emit([], "route",
                   f"النية: {intent.value} — طريقة التنفيذ: {decision.mode} "
                   f"(ثقة {decision.confidence:.0%})")

        # كلام عادي: رد مباشر من غير ما نحمّل الموديل تعريفات الأدوات كلها.
        if intent in CHAT_ONLY and decision.mode == "llm":
            reply = self._plain_reply(str(task))
            self.memory.add("user", str(task))
            self.memory.add("assistant", reply)
            return {"ok": True, "final": reply, "steps": [], "artifacts": [], "route": decision.mode}

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": str(task)},
        ]
        agent_tools.set_context(self.provider, self.model, self.on_event, confirm=self.confirm)
        steps = []
        artifacts = []
        final_text = ""

        for step_index in range(1, self.max_steps + 1):
            self._emit(steps, "step", f"لفة {step_index}: ببعت الطلب للموديل")

            response = self.provider.chat_with_tools(messages, agent_tools.TOOLS, self.model)
            if not response.get("ok"):
                message = f"الموديل رجع خطأ: {response.get('error')}"
                self._emit(steps, "error", message)
                return {"ok": False, "final": message, "steps": steps, "artifacts": artifacts}

            message = response["message"]
            tool_calls = message.get("tool_calls") or []

            if not tool_calls:
                final_text = (message.get("content") or "").strip()
                self._emit(steps, "final", final_text or "الموديل خلص من غير رد نصي.")
                return {"ok": True, "final": final_text, "steps": steps, "artifacts": artifacts}

            messages.append({
                "role": "assistant",
                "content": message.get("content") or "",
                "tool_calls": tool_calls,
            })

            for call in tool_calls:
                function = call.get("function") or {}
                name = function.get("name") or ""
                raw_args = function.get("arguments") or "{}"
                try:
                    args = json.loads(raw_args) if isinstance(raw_args, str) else dict(raw_args)
                except json.JSONDecodeError:
                    args = {}

                self._emit(steps, "tool", f"{name}({self._brief(args)})")

                if agent_tools.needs_confirmation(name, args):
                    approved = bool(self.confirm(name, args))
                    if approved and name in ("run_shell", "computer_action"):
                        args = {**args, "_approved": True}
                    if not approved:
                        result = "المستخدم رفض تنفيذ الأداة دي."
                        self._emit(steps, "denied", f"{name}: اترفضت")
                        messages.append({
                            "role": "tool",
                            "tool_call_id": call.get("id") or name,
                            "name": name,
                            "content": result,
                        })
                        continue

                result = agent_tools.execute(name, args)
                self._emit(steps, "result", str(result)[:500])

                if name in agent_tools.FILE_PRODUCERS:
                    path = str(args.get("path") or "").strip()
                    if path:
                        try:
                            artifacts.append(str(agent_tools.resolve_path(path)))
                        except Exception:
                            pass

                messages.append({
                    "role": "tool",
                    "tool_call_id": call.get("id") or name,
                    "name": name,
                    "content": str(result)[:8000],
                })

        message = f"وقفت بعد {self.max_steps} لفة من غير ما المهمة تخلص."
        self._emit(steps, "limit", message)
        return {"ok": False, "final": message, "steps": steps, "artifacts": artifacts}

    def _plain_reply(self, task):
        """رد مباشر من غير أدوات، للمحادثة العادية."""
        self._emit([], "step", "رد مباشر من غير أدوات")
        response = self.provider.chat_with_tools(
            [{"role": "system", "content": SYSTEM_PROMPT},
             {"role": "user", "content": task}],
            [],
            self.model,
        )
        if not response.get("ok"):
            message = f"الموديل رجع خطأ: {response.get('error')}"
            self._emit([], "error", message)
            return message
        text = ((response.get("message") or {}).get("content") or "").strip()
        self._emit([], "final", text or "(مفيش رد)")
        return text

    def _emit(self, steps, kind, text):
        entry = {"kind": kind, "text": str(text)}
        steps.append(entry)
        try:
            self.on_event(entry)
        except Exception:
            pass

    @staticmethod
    def _brief(args):
        if not isinstance(args, dict):
            return str(args)[:120]
        parts = []
        for key, value in args.items():
            text = str(value).replace("\n", " ")
            parts.append(f"{key}={text[:80]}")
        return ", ".join(parts)[:240]
