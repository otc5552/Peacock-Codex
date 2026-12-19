"""
جلسة برمجة: يكتب الكود، يشغّله، يقرا الخطأ الحقيقي، يصلح، يعيد، وبعد ما يعدي
يعمل مراجعة تحسين ويعيد التشغيل تاني.

القرار هنا في الكود مش في الموديل: النجاح بيتقرر من كود الخروج الفعلي
للتشغيل، ومفيش "تم" من غير تشغيل ناجح.
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

from core.agent import tools as agent_tools

MAX_ATTEMPTS = 3
RUN_TIMEOUT = 90

CODE_BLOCK = re.compile(r"```(?:python|py)?\s*(.*?)```", re.S)

WRITE_PROMPT = """اكتب سكربت بايثون كامل يحقق المطلوب ده:

{goal}

شروط:
- كود كامل قابل للتشغيل من غير أي تعديل، بايثون 3.10.
- ممنوع أي مكتبة خارجية غير المكتبة القياسية.
- رد بكود السكربت بس جوه بلوك ```python، من غير أي شرح قبله أو بعده.
"""

REPAIR_PROMPT = """السكربت اللي كتبته فشل لما شغلته.

المطلوب الأصلي:
{goal}

الكود الحالي:
```python
{code}
```

الأمر اللي شغلته:
{command}

كود الخروج: {exit_code}

المخرجات والخطأ الحقيقي:
{output}

محتوى مجلد العمل (عشان تعرف الملفات الحقيقية اللي عندك):
{workspace}

صلّح المشكلة دي بالظبط. رد بالسكربت كامل بعد التصليح جوه بلوك ```python، من غير أي شرح.
"""

REVIEW_PROMPT = """السكربت ده شغال وعدّى التشغيل بنجاح.

المطلوب الأصلي:
{goal}

الكود الشغال:
```python
{code}
```

حسّن الكود: أداء أوضح وأسرع لو ممكن، وأسماء أوضح، ومعالجة حالات حافة،
من غير ما تغيّر السلوك المطلوب. متضيفش مكتبات خارجية.
رد بالسكربت الكامل بعد التحسين جوه بلوك ```python، من غير أي شرح.
"""


def extract_code(text):
    match = CODE_BLOCK.search(text or "")
    if match:
        return match.group(1).strip()
    stripped = (text or "").strip()
    # نص خطأ من مزود قديم مش كود
    if stripped.startswith(("❌", "⏱️", "⚠️", "Error:")):
        return ""
    return stripped


class CodingSession:
    def __init__(self, provider, model, on_event=None, max_attempts=MAX_ATTEMPTS, timeout=RUN_TIMEOUT):
        self.provider = provider
        self.model = model
        self.on_event = on_event or (lambda entry: None)
        self.max_attempts = max_attempts
        self.timeout = timeout

    def run(self, goal, filename="solution.py", test_file=None):
        root = agent_tools.workspace()
        try:
            target = agent_tools.resolve_path(filename)
            if test_file:
                agent_tools.resolve_path(test_file)
        except Exception as exc:
            return {"ok": False, "attempts": [], "path": "", "code": "",
                    "output": "", "note": f"مسار غير صالح: {exc}"}
        before = self._snapshot(root)
        if not test_file:
            detected = self._autodetect_test(target)
            if detected:
                test_file = detected
                self._emit("verify", f"لقيت ملف اختبار في مجلد العمل، هحاسب عليه: {detected}")
        if test_file:
            self._emit("verify", f"الحكم على التشغيل هيبقى من: {test_file}")
        attempts = []
        code = ""
        last_output = ""
        exit_code = None
        passed = False

        for attempt in range(1, self.max_attempts + 1):
            prompt = WRITE_PROMPT.format(goal=goal) if attempt == 1 else REPAIR_PROMPT.format(
                goal=goal, code=code, command=self._command(target, test_file),
                exit_code=exit_code, output=last_output[-4000:],
                workspace=self._workspace_context(),
            )
            self._emit("attempt", f"محاولة {attempt} من {self.max_attempts}: بطلب كود من الموديل")
            try:
                raw = self.provider.generate(prompt, self.model, timeout=180)
            except Exception as exc:
                self._emit("error", f"المزود فشل: {exc}")
                attempts.append({"attempt": attempt, "ok": False, "error": str(exc)})
                last_output = str(exc)
                continue
            code = extract_code(raw)
            if not code:
                self._emit("error", "الموديل مارجعش كود مفهوم.")
                attempts.append({"attempt": attempt, "ok": False, "error": "no code"})
                continue

            target.write_text(code, encoding="utf-8")
            self._emit("run", f"بشغل: {self._command(target, test_file)}")

            exit_code, output = self._run(target, test_file)
            last_output = output
            passed = exit_code == 0
            attempts.append({"attempt": attempt, "ok": passed, "exit_code": exit_code})

            if passed:
                self._emit("pass", f"التشغيل نجح (كود الخروج 0) في المحاولة {attempt}")
                break

            self._emit("error", f"التشغيل فشل (كود الخروج {exit_code}):\n{output[-1200:]}")
            if attempt == self.max_attempts:
                self._emit("limit", f"خلصت محاولات الإصلاح ({self.max_attempts}) والتشغيل لسه فاشل.")
                return {
                    "ok": False,
                    "attempts": attempts,
                    "path": str(target),
                    "code": code,
                    "output": output,
                    "note": "التشغيل فشل بعد كل المحاولات.",
                }

        if not passed:
            self._emit("limit", "مفيش تشغيل ناجح، فالنتيجة فشل مهما قال الموديل.")
            return {
                "ok": False,
                "attempts": attempts,
                "path": str(target),
                "code": code,
                "output": last_output,
                "note": "مفيش كود عدّى التشغيل في أي محاولة.",
            }

        # مرحلة المراجعة: بس بعد نجاح فعلي
        self._emit("review", "الكود شغال. بطلب مراجعة تحسين قبل التسليم.")
        review_prompt = REVIEW_PROMPT.format(goal=goal, code=code)
        try:
            improved_raw = self.provider.generate(review_prompt, self.model, timeout=180)
        except Exception as exc:
            improved_raw = ""
            self._emit("error", f"مراجعة التحسين فشلت: {exc}")
        improved = extract_code(improved_raw)

        review_note = "مفيش تحسين مقترح."
        if improved and improved.strip() != code.strip():
            target.write_text(improved, encoding="utf-8")
            self._emit("run", "بشغل النسخة المحسّنة للتأكد إنها لسه شغالة")
            review_exit, review_output = self._run(target, test_file)
            if review_exit == 0:
                code = improved
                last_output = review_output
                exit_code = review_exit
                self._emit("pass", "النسخة المحسّنة عدّت التشغيل برضه")
                review_note = "اتطبق تحسين واتأكد إنه شغال."
            else:
                target.write_text(code, encoding="utf-8")
                self._emit("rollback", "النسخة المحسّنة فشلت، رجعت للنسخة اللي كانت شغالة.")
                review_note = "التحسين فشل في التشغيل، فاترفض ورجعنا للنسخة الشغالة."
        else:
            self._emit("review", "الموديل مردش بكود مختلف، النسخة الحالية اتسابت زي ما هي.")

        artifacts = [str(target)]
        for extra in self._produced_files(root, before):
            if extra not in artifacts:
                artifacts.append(extra)

        return {
            "ok": True,
            "attempts": attempts,
            "path": str(target),
            "code": code,
            "output": last_output,
            "review_note": review_note,
            "artifacts": artifacts,
        }

    # ── تشغيل ────────────────────────────────────────────────────────────────
    def _autodetect_test(self, target):
        """لو الموديل مابعتش ملف اختبار، بندور على واحد في مجلد العمل."""
        root = agent_tools.workspace()
        candidates = [
            f"test_{target.stem}.py",
            f"tests_{target.stem}.py",
            f"test_{target.name}",
        ]
        for name in candidates:
            if (root / name).is_file():
                return name
        found = sorted(p.name for p in root.glob("test_*.py"))
        return found[0] if found else None

    def _command(self, target, test_file):
        if test_file:
            return f"python {test_file}  (بيستورد {target.name})"
        return f"python {target.name}"

    def _run(self, target, test_file):
        root = agent_tools.workspace()
        script = agent_tools.resolve_path(test_file) if test_file else target
        started = time.time()
        try:
            result = subprocess.run(
                [sys.executable, str(script)],
                cwd=str(root),
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )
        except subprocess.TimeoutExpired:
            return 124, f"التشغيل عدّى {self.timeout} ثانية واتوقف."
        output = ((result.stdout or "") + ("\n" + result.stderr if result.stderr else "")).strip()
        elapsed = time.time() - started
        self._emit("result", f"({elapsed:.1f} ثانية)\n{output[-800:] or '(مفيش مخرجات)'}")
        return result.returncode, output

    def _workspace_context(self, max_files=12, max_lines=20):
        """قائمة ملفات مجلد العمل، وأول أسطر أي ملف بيانات، عشان الإصلاح يبقى بمعلومة حقيقية."""
        root = agent_tools.workspace()
        lines = []
        for path in sorted(root.iterdir()):
            if not path.is_file() or path.name.startswith("."):
                continue
            lines.append(f"- {path.name} ({path.stat().st_size} بايت)")
            if len(lines) >= max_files:
                break
        data_files = [p for p in sorted(root.iterdir())
                      if p.is_file() and p.suffix.lower() in {".csv", ".txt", ".json", ".tsv"}]
        for path in data_files[:3]:
            try:
                head = path.read_text(encoding="utf-8", errors="replace").splitlines()[:max_lines]
            except Exception:
                continue
            lines.append(f"\nأول {len(head)} سطر من {path.name}:")
            lines.extend(head)
        return "\n".join(lines) or "(مجلد العمل فاضي)"

    @staticmethod
    def _snapshot(root):
        snapshot = {}
        for path in Path(root).iterdir():
            try:
                if path.is_file():
                    snapshot[path.name] = path.stat().st_mtime_ns
            except OSError:
                continue
        return snapshot

    @classmethod
    def _produced_files(cls, root, before=None):
        """ملفات جديدة أو اتعدلت أثناء التشغيل بس، مش كل اللي كان موجود."""
        before = before or {}
        files = []
        for path in sorted(Path(root).iterdir()):
            try:
                if not path.is_file():
                    continue
                if path.suffix.lower() not in {".docx", ".pptx", ".pdf", ".csv", ".txt", ".json"}:
                    continue
                if before.get(path.name) == path.stat().st_mtime_ns:
                    continue
                files.append(str(path))
            except OSError:
                continue
        return files

    def _emit(self, kind, text):
        entry = {"kind": kind, "text": str(text)}
        try:
            self.on_event(entry)
        except Exception:
            pass
