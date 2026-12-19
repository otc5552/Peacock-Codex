"""
المساعد الشخصي: بيربط الذاكرة والمشاريع والمهام والتذكيرات والتفكيك لخطوات،
وبيتكلم بشخصيته الخاصة — منفصلة عن وكيل البرمجة.
"""
import re
import time

from . import planner, projects as projects_module, reminders as reminders_module, store
from .memory import Memory
from .persona import ASSISTANT_PROMPT

REMIND_MARKERS = ("فكرني", "ذكرني", "افتكرني", "remind me")
PLAN_MARKERS = ("خطة", "خطوات", "خطوه", "خطوة", "plan", "رتب", "نظم")


class Assistant:
    def __init__(self, provider=None, model=None, runner=None, on_event=None):
        self.provider = provider
        self.model = model
        self.memory = Memory()
        self.projects = projects_module.Projects()
        self.reminders = reminders_module.Reminders()
        self.runner = runner            # دالة بتنفّذ خطوة واحدة (الوكيل بالأدوات)
        self.on_event = on_event or (lambda entry: None)

    # ── المحادثة ────────────────────────────────────────────────────────────
    def chat(self, text):
        """رد شخصي مع استخدام الذاكرة اللي ليها علاقة بالكلام."""
        text = str(text or "").strip()
        if not text:
            raise ValueError("مفيش رسالة.")
        self._learn(text)

        reminder = self._maybe_reminder(text)
        if reminder:
            return reminder

        context = self.memory.context_block(text)
        summary = self.projects.summary()
        prompt_parts = [ASSISTANT_PROMPT]
        if context:
            prompt_parts.append(context)
        prompt_parts.append("حالة المشاريع والمهام:\n" + summary)
        prompt_parts.append("رسالة المستخدم:\n" + text)

        reply = ""
        provider_failed = False
        if self.provider is not None:
            try:
                reply = (self.provider.generate("\n\n".join(prompt_parts), self.model,
                                                timeout=120) or "").strip()
            except Exception as exc:
                provider_failed = True
                reply = f"سجلت رسالتك، بس مش قادر أوصل للموديل دلوقتي: {exc}"
        if not reply:
            reply = ("سجلت رسالتك، بس الموديل ماردش." if self.provider is not None
                     else "تمام، سجلت الرسالة.")

        with store.connect() as connection:
            connection.execute(
                "INSERT INTO events (kind, body, created_at) VALUES ('chat', ?, ?)",
                (f"{text[:200]} -> {reply[:300]}", store.now()))
        return {"reply": reply, "memory_used": bool(context), "kind": "chat"}

    def _learn(self, text):
        """يحفظ اللي المستخدم بيقوله عن نفسه أو عن مشروعه."""
        saved = self.memory.extract_and_store(text)
        match = re.search(r"مشروع(?:ي|ى)?\s+(?:اسمه\s+)?([\w\s\u0600-\u06FF]{3,40})", text)
        if match:
            self.projects.add_project(match.group(1).strip()[:40])
        return saved

    def _maybe_reminder(self, text):
        lowered = text.lower()
        if not any(marker in lowered for marker in REMIND_MARKERS):
            return None
        minutes = reminders_module.parse_when(text)
        if minutes is None:
            return {"reply": "تمام، بعد قد إيه أفكرك؟ (مثال: بعد 10 دقايق)",
                    "kind": "reminder-question", "memory_used": False}
        task = re.sub(r"^(فكرني|ذكرني|افتكرني|remind me)\s*", "", text, flags=re.I)
        task = re.sub(r"بعد\s*\d+\s*[\w\u0600-\u06FF]+", "", task).strip(" :،-") or "تذكير"
        item = self.reminders.add(task, minutes_from_now=minutes)
        when = time.strftime("%H:%M", time.localtime(item["due_at"]))
        return {"reply": f"تمام، هفكرك الساعة {when}: {task}",
                "kind": "reminder-created", "reminder": item, "memory_used": False}

    # ── الطلبات الكبيرة ─────────────────────────────────────────────────────
    def is_big(self, text):
        text = str(text or "")
        if len(text) > 180:
            return True
        lowered = text.lower()
        return any(marker in lowered for marker in PLAN_MARKERS) and len(text) > 40

    def handle(self, text):
        """يقرر: رد عادي، تذكير، ولا خطة متعددة الخطوات."""
        text = str(text or "").strip()
        if not self.is_big(text):
            return self.chat(text)

        self._learn(text)
        try:
            plan = planner.make_plan(text, self.provider, self.model)
        except Exception as exc:
            # خطأ مزود أثناء التخطيط: ما ننفذش الطلب كله كخطوة واحدة
            return {"reply": f"مش قادر أخطط للطلب دلوقتي: {exc}", "kind": "plan",
                    "ok": False, "plan": None, "results": [], "memory_used": True}
        self._emit("plan", "خطوات: " + " | ".join(plan["steps"]))

        results = planner.execute(
            plan, self.runner or (lambda step: "مفيش منفذ متاح للخطوات."),
            on_step=lambda index, step: self._emit("step", f"خطوة {index}: {step}"),
        )
        for result in results:
            self._emit("result" if result["ok"] else "error",
                       f"{result['step']}. {result['output'][:300]}")

        done = sum(1 for result in results if result["ok"])
        summary_prompt = (
            ASSISTANT_PROMPT
            + "\n\nالطلب:\n" + text
            + "\n\nالخطوات ونتايجها:\n"
            + "\n".join(f"{r['step']}. {r['text']} -> {r['output'][:400]}" for r in results)
            + "\n\nاكتب للمستخدم ملخص قصير بالعربي: إيه اللي اتعمل، وإيه اللي فشل لو فيه."
        )
        reply = ""
        if self.provider is not None:
            try:
                reply = (self.provider.generate(summary_prompt, self.model, timeout=120) or "").strip()
            except Exception:
                reply = ""
        if not reply:
            reply = f"خلصت {done} من {len(results)} خطوة."
        self._emit("final", reply)
        return {"reply": reply, "kind": "plan", "ok": done == len(results),
                "plan": plan, "results": results, "memory_used": True}

    # ── المجدول ─────────────────────────────────────────────────────────────
    def start_scheduler(self, interval=2.0):
        self.reminders.start(self._run_reminder, on_event=lambda entry: self._emit(
            "reminder", f"تذكير اتنفذ: {entry['text']} -> {entry['result'][:200]}"), interval=interval)

    def _run_reminder(self, text):
        """اللي بيحصل لما التذكير ييجي وقته: يتنفذ فعلًا ويرجع نتيجة."""
        if self.runner is not None:
            return self.runner(text)
        if self.provider is not None:
            return self.provider.generate(
                ASSISTANT_PROMPT + "\n\nده تذكير جاي في وقته. نفّذه أو قول للمستخدم إيه المطلوب:\n"
                + text, self.model, timeout=90)
        return "اتفعل"

    def stop_scheduler(self):
        self.reminders.stop()

    def _emit(self, kind, text):
        try:
            self.on_event({"kind": kind, "text": str(text)})
        except Exception:
            pass
