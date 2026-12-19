"""
جلسة مشروع كامل: يخطط ملفات المشروع، يكتبها كلها، يثبّت أي اعتماديات،
يشغّل الاختبارات، يقرا الفشل الحقيقي، يصلح، ويعيد لحد ما كل الاختبارات تعدي،
وبعدها يسلّم المشروع مع تقرير قصير.

القرار في الكود مش في الموديل: "خلصنا" بتتقال بس لما أمر الاختبارات يرجع
كود خروج 0 وهو فعلاً شغّل اختبارات (مش صفر اختبارات).
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

from core.agent import tools as agent_tools

MAX_ROUNDS = 4
TEST_TIMEOUT = 180
INSTALL_TIMEOUT = 240

JSON_BLOCK = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.S)
FENCE = re.compile(r"```[a-zA-Z0-9_+-]*\s*\n(.*?)```", re.S)
IMPORT_LINE = re.compile(r"^\s*(?:from|import)\s+([A-Za-z_][\w.]*)", re.M)

PLAN_PROMPT = """انت مهندس برمجيات. حوّل الطلب ده لمشروع بايثون صغير كامل:

{request}

رد بـ JSON بس (من غير شرح) بالشكل ده:
{{
  "project": "اسم المجلد بحروف صغيرة وشرطات",
  "files": [
    {{"path": "package/module.py", "purpose": "وصف سطر واحد"}}
  ],
  "entry": "main.py",
  "run": "python main.py"
}}

شروط:
- من 4 لـ 7 ملفات بالظبط، كل ملف ليه وظيفة حقيقية (منطق، مش stub).
- لازم تشمل ملفات اختبار باسم tests/test_<حاجة>.py، وملف README.md.
- ممنوع أي مكتبة خارجية إلا لو مفيش بديل في المكتبة القياسية.
"""

FILE_PROMPT = """انت بتكتب ملف واحد جوه مشروع بايثون.

الطلب الأصلي:
{request}

خطة المشروع (الملفات كلها):
{plan}

الملف المطلوب دلوقتي: {path}
وظيفته: {purpose}

{existing}

اكتب محتوى الملف كامل وجاهز للتشغيل. بايثون 3.10، والمكتبة القياسية بس.
- لو الملف اختبار: استخدم unittest، واقفل الملف بـ:
  if __name__ == "__main__":
      unittest.main()
- استيراد بين ملفات المشروع يبقى بالمسار الكامل من جذر المشروع (مثال: from pkg.calc import total).
- رد بمحتوى الملف بس جوه بلوك ```، من غير أي شرح.
"""

REPAIR_PROMPT = """المشروع اللي بنيته فشل في الاختبارات.

الطلب الأصلي:
{request}

ملفات المشروع:
{listing}

الأمر اللي شغلته:
{command}

كود الخروج: {exit_code}

المخرجات والخطأ الحقيقي:
{output}

محتوى الملفات الحالية:
{files}

صلّح المشكلة الحقيقية دي. رد بـ JSON بس بالشكل:
{{"files": [{{"path": "المسار", "content": "المحتوى الكامل بعد التصليح"}}]}}
لو محتاج تضيف ملف جديد ضيفه بنفس الشكل. اكتب الملفات اللي هتتغير بس.
"""

ALL_FILES_PROMPT = """انت بتكتب مشروع بايثون كامل.

الطلب:
{request}

خطة الملفات:
{plan}

اكتب كل ملف من الملفات دي كامل. لكل ملف اكتب سطر بالشكل ده بالظبط:
### FILE: المسار
وبعده محتوى الملف جوه بلوك ``` ... ```

شروط:
- بايثون 3.10، والمكتبة القياسية بس.
- كل ملف كامل وجاهز للتشغيل، ومفيش أي stub أو TODO.
- ملفات الاختبار بـ unittest، وكل ملف اختبار يقفل بـ:
  if __name__ == "__main__":
      unittest.main()
- الاستيراد بين الملفات بالمسار الكامل من جذر المشروع (مثال: from billsplit.logic import subtotal).
- من غير أي شرح بره البلوكات.
"""

FILE_MARK = re.compile(r"###\s*FILE:\s*(\S+)\s*\n(.*?)(?=###\s*FILE:|\Z)", re.S)

TESTS_PROMPT = """مشروع بايثون موجود ومفيهوش اختبارات.

الطلب الأصلي:
{request}

ملفات المشروع:
{listing}

محتوى الملفات:
{files}

اكتب اختبارات حقيقية تغطي المنطق الأساسي (حالات عادية وحالات حافة).
رد بـ JSON بس: {{"files": [{{"path": "tests/test_core.py", "content": "..."}}]}}
استخدم unittest، واقفل الملف بـ if __name__ == "__main__": unittest.main()
"""

REPORT_PROMPT = """اكتب تقرير قصير بالعربي عن المشروع ده.

الطلب الأصلي:
{request}

الملفات:
{listing}

نتيجة الاختبارات النهائية:
{test_output}

رد بماركداون بس (بدون بلوك كود) فيه أربع عناوين:
## اللي اتبنى
## طريقة التشغيل
## الاختبارات بتغطي إيه
## اللي لسه ناقص
خليها مختصرة وحقيقية، ومتكتبش أي حاجة مش موجودة في الملفات.
"""


def _json_from(text):
    """يستخرج أول كائن JSON من رد الموديل، حتى لو حاطه في بلوك أو حواليه كلام."""
    text = text or ""
    match = JSON_BLOCK.search(text)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass
    start = text.find("{")
    while start != -1:
        depth = 0
        for index in range(start, len(text)):
            if text[index] == "{":
                depth += 1
            elif text[index] == "}":
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(text[start:index + 1])
                    except json.JSONDecodeError:
                        break
        start = text.find("{", start + 1)
    return None


def _file_content(text):
    """محتوى ملف من رد الموديل: أول بلوك، أو الرد كله لو مفيش بلوك."""
    match = FENCE.search(text or "")
    if match:
        return match.group(1).strip() + "\n"
    stripped = (text or "").strip()
    return (stripped + "\n") if stripped else ""


def _clean_content(text):
    """ينضف محتوى ملف جاي من الموديل: يشيل بلوك الكود، ويفك الأسطر المشفرة حرفيًا.

    الموديلات ساعات بترجع المحتوى جوه JSON بأسطر مشفرة (\\n) ومعاها أسطر حقيقية،
    فبنفك التشفير لما عدد الأسطر المشفرة يبقى أكتر من الحقيقية.
    """
    text = str(text or "").strip()
    fenced = FENCE.search(text)
    if fenced and text.count("```") >= 2:
        text = fenced.group(1).strip()
    escaped = text.count("\\n")
    real = text.count("\n")
    if escaped and escaped >= max(1, real):
        text = text.replace("\\n", "\n").replace("\\t", "\t").replace('\\"', '"')
    return text.strip() + "\n"


def _is_test_path(path):
    name = Path(str(path or "")).name
    return name.startswith("test_") and name.endswith(".py") or name.endswith("_test.py")


def _safe_rel(raw):
    """مسار نسبي آمن جوه المشروع."""
    text = str(raw or "").strip().replace("\\", "/").lstrip("/")
    parts = [part for part in text.split("/") if part not in ("", ".", "..")]
    return "/".join(parts)


class ProjectSession:
    def __init__(self, provider, model, on_event=None, max_rounds=MAX_ROUNDS,
                 timeout=TEST_TIMEOUT, install=True):
        self.provider = provider
        self.model = model
        self.on_event = on_event or (lambda entry: None)
        self.max_rounds = max_rounds
        self.timeout = timeout
        self.install = install

    # ── التشغيل الكامل ───────────────────────────────────────────────────────
    def run(self, request, name=None, plan=None):
        base = agent_tools.workspace()
        if not plan:
            self._emit("step", "بخطط ملفات المشروع")
            try:
                plan = self.plan_request(request, name)
            except Exception as exc:
                self._emit("error", f"التخطيط فشل: {exc}")
                return {"ok": False, "note": f"التخطيط فشل: {exc}", "rounds": []}
        if not isinstance(plan, dict) or not isinstance(plan.get("files"), list) \
                or not plan.get("files"):
            self._emit("error", "الموديل مارجعش خطة ملفات مفهومة.")
            return {"ok": False, "note": "مفيش خطة مشروع.", "rounds": []}

        project_name = _safe_rel(plan.get("project") or name or "project") or "project"
        project_dir = agent_tools.resolve_path(project_name)
        project_dir.mkdir(parents=True, exist_ok=True)
        files = [(_safe_rel(item.get("path")), str(item.get("purpose") or ""))
                 for item in plan["files"]
                 if isinstance(item, dict) and _safe_rel(item.get("path"))]
        if not files:
            return {"ok": False, "note": "خطة المشروع من غير ملفات صالحة.", "rounds": []}
        self._emit("plan", f"{project_dir.name}: " + ", ".join(path for path, _ in files))

        rounds = []
        written = self._write_all(project_dir, request, plan, files)
        missing = [(path, purpose) for path, purpose in files if path not in written]
        if missing:
            self._emit("verify", f"ناقص {len(missing)} ملف، هكتبهم واحد واحد: "
                                 + ", ".join(path for path, _ in missing))
            self._write_files(project_dir, request, plan, missing, round_no=1)
        still_missing = [
            path for path, _purpose in files
            if not (project_dir / path).is_file()
            or ((project_dir / path).stat().st_size == 0
                and Path(path).name != "__init__.py")
        ]
        if still_missing:
            self._emit("error", "ملفات مخططة ما اتكتبتش: " + ", ".join(still_missing))
            return {"ok": False, "note": "ملفات مخططة ناقصة: " + ", ".join(still_missing),
                    "project": str(project_dir), "rounds": rounds,
                    "files": self._listing(project_dir)}
        deps = self._install_deps(project_dir, request)

        for round_no in range(1, self.max_rounds + 1):
            test_files = self._test_files(project_dir)
            if not test_files:
                self._emit("verify", "مفيش ملفات اختبار، هطلب كتابة اختبارات الأول")
                self._write_tests(project_dir, request)
                test_files = self._test_files(project_dir)
            if not test_files:
                self._emit("error", "مفيش اختبارات في المشروع، ومش هقدر أأكد إنه شغال.")
                return {"ok": False, "note": "مفيش اختبارات.", "project": str(project_dir),
                        "rounds": rounds, "files": self._listing(project_dir)}

            self._emit("attempt", f"دورة {round_no} من {self.max_rounds}: بشغل الاختبارات")
            exit_code, output, command = self._run_tests(project_dir, test_files)
            rounds.append({"round": round_no, "exit_code": exit_code, "command": command})
            if exit_code == 0:
                self._emit("pass", f"كل الاختبارات عدّت (كود الخروج 0) في الدورة {round_no}")
                return self._finish(project_dir, request, output, rounds, deps)

            self._emit("error", f"الاختبارات فشلت (كود الخروج {exit_code}):\n{output[-1500:]}")
            if round_no == self.max_rounds:
                self._emit("limit", f"خلصت دورات الإصلاح ({self.max_rounds}) والاختبارات لسه فاشلة.")
                return {"ok": False, "note": "الاختبارات فشلت بعد كل الدورات.",
                        "project": str(project_dir), "rounds": rounds,
                        "output": output, "files": self._listing(project_dir)}
            self._emit("repair", "ببعت الخطأ الحقيقي للموديل يصلح بيه الملفات")
            self._repair(project_dir, request, command, exit_code, output)

        return {"ok": False, "note": "خلصت المحاولات.", "rounds": rounds}

    # ── التخطيط والكتابة ─────────────────────────────────────────────────────
    def plan_request(self, request, name=None):
        """خطة الملفات، منفصلة عشان تقدر تتحفظ وتُعاد لو التشغيل اتقطع."""
        return self._plan(request, name)

    def _plan(self, request, name):
        prompt = PLAN_PROMPT.format(request=request)
        if name:
            prompt += f"\nاسم المشروع المطلوب: {name}\n"
        raw = self.provider.generate(prompt, self.model, timeout=180)
        plan = _json_from(raw)
        if plan and name:
            plan["project"] = name
        return plan

    def _write_all(self, project_dir, request, plan, files):
        """بيكتب كل الملفات في نداء واحد؛ أسرع بكتير من نداء لكل ملف."""
        plan_text = json.dumps(plan, ensure_ascii=False, indent=1)[:2000]
        prompt = ALL_FILES_PROMPT.format(request=request, plan=plan_text)
        self._emit("write", f"بطلب كل ملفات المشروع في نداء واحد ({len(files)} ملف)")
        try:
            raw = self.provider.generate(prompt, self.model, timeout=300)
        except Exception as exc:
            self._emit("error", f"كتابة الملفات فشلت: {exc}")
            return []
        planned = {path for path, _purpose in files}
        written = []
        for match in FILE_MARK.finditer(raw or ""):
            path = _safe_rel(match.group(1))
            body = match.group(2)
            content = _file_content(body)
            if path not in planned or not content.strip():
                if path:
                    self._emit("verify", f"تجاهلت ملف برة الخطة: {path}")
                continue
            target = project_dir / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
            written.append(path)
            self._emit("result", f"{path}: {len(content.splitlines())} سطر")
        return written

    def _write_files(self, project_dir, request, plan, files, round_no=1):
        plan_text = json.dumps(plan, ensure_ascii=False, indent=1)[:2500]
        for path, purpose in files:
            target = project_dir / path
            if target.is_file():
                self._emit("write", f"{path} موجود بالفعل، مش هكتبه تاني")
                continue
            self._emit("write", f"بكتب {path} — {purpose}")
            prompt = FILE_PROMPT.format(
                request=request, plan=plan_text, path=path, purpose=purpose,
                existing="(ملف جديد)",
            )
            try:
                raw = self.provider.generate(prompt, self.model, timeout=180)
            except Exception as exc:
                self._emit("error", f"كتابة {path} فشلت: {exc}")
                continue
            content = _file_content(raw)
            if not content.strip():
                self._emit("error", f"الموديل رجع {path} فاضي")
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
            self._emit("result", f"{path}: {len(content.splitlines())} سطر")

    def _write_tests(self, project_dir, request):
        listing = self._listing(project_dir)
        prompt = TESTS_PROMPT.format(request=request, listing=listing,
                                     files=self._file_dump(project_dir, limit=4000))
        try:
            raw = self.provider.generate(prompt, self.model, timeout=180)
        except Exception as exc:
            self._emit("error", f"كتابة الاختبارات فشلت: {exc}")
            return
        data = _json_from(raw) or {}
        written = 0
        for item in data.get("files") or []:
            if not isinstance(item, dict):
                continue
            path = _safe_rel(item.get("path"))
            content = _clean_content(item.get("content"))
            if not _is_test_path(path) or not content.strip():
                if path:
                    self._emit("verify", f"تجاهلت ملف مش اختبار في مرحلة الاختبارات: {path}")
                continue
            target = project_dir / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
            written += 1
            self._emit("write", f"اختبارات: {path}")
        if not written:
            self._emit("error", "الموديل مارجعش ملفات اختبار.")

    # ── الاعتماديات ──────────────────────────────────────────────────────────
    def _install_deps(self, project_dir, request):
        """يثبّت أي مكتبة خارجية المشروع بيستوردها، جوه مجلد المشروع."""
        third_party = self._third_party_imports(project_dir)
        if not third_party:
            self._emit("deps", "مفيش اعتماديات خارجية، المكتبة القياسية كفاية")
            return {"needed": [], "installed": False}
        self._emit("deps", "اعتماديات خارجية: " + ", ".join(sorted(third_party)))
        (project_dir / "requirements.txt").write_text(
            "\n".join(sorted(third_party)) + "\n", encoding="utf-8")
        if not self.install:
            return {"needed": sorted(third_party), "installed": False}
        target_dir = project_dir / ".deps"
        target_dir.mkdir(exist_ok=True)
        command = [sys.executable, "-m", "pip", "install", "--disable-pip-version-check",
                   "--target", str(target_dir)] + sorted(third_party)
        self._emit("run", "pip install --target .deps " + " ".join(sorted(third_party)))
        try:
            result = subprocess.run(command, cwd=str(project_dir), capture_output=True,
                                    text=True, timeout=INSTALL_TIMEOUT)
        except subprocess.TimeoutExpired:
            self._emit("error", f"تثبيت الاعتماديات عدّى {INSTALL_TIMEOUT} ثانية واتوقف")
            return {"needed": sorted(third_party), "installed": False}
        ok = result.returncode == 0
        tail = ((result.stdout or "") + (result.stderr or "")).strip()[-800:]
        self._emit("result" if ok else "error", f"pip: {tail or '(مفيش مخرجات)'}")
        return {"needed": sorted(third_party), "installed": ok}

    def _third_party_imports(self, project_dir):
        local = set()
        for path in project_dir.rglob("*.py"):
            rel = path.relative_to(project_dir)
            if rel.parts and rel.parts[0] in {".deps", ".venv"}:
                continue
            if path.stem != "__init__":
                local.add(path.stem)
            for part in rel.parts[:-1]:
                local.add(part)
        found = set()
        for path in project_dir.rglob("*.py"):
            rel = path.relative_to(project_dir)
            if rel.parts and rel.parts[0] in {".deps", ".venv"}:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            for name in IMPORT_LINE.findall(text):
                top = name.split(".")[0]
                if top in local or top in sys.stdlib_module_names or top.startswith("_"):
                    continue
                found.add(top)
        return found

    # ── تشغيل الاختبارات ─────────────────────────────────────────────────────
    def _test_files(self, project_dir):
        return sorted(
            str(path.relative_to(project_dir))
            for path in project_dir.rglob("test_*.py")
            if ".deps" not in path.parts and ".venv" not in path.parts
        ) + sorted(
            str(path.relative_to(project_dir))
            for path in project_dir.rglob("*_test.py")
            if ".deps" not in path.parts and ".venv" not in path.parts
        )

    def _env(self, project_dir):
        import os
        env = dict(os.environ)
        # جذر المشروع لازم يبقى على المسار، وإلا الاختبار اللي بيتشغل من جوه tests/
        # مش هيلاقي الباكدج، والفشل يبقى في الهارنس مش في الكود.
        parts = [str(project_dir)]
        deps = project_dir / ".deps"
        if deps.is_dir():
            parts.append(str(deps))
        if env.get("PYTHONPATH"):
            parts.append(env["PYTHONPATH"])
        env["PYTHONPATH"] = ":".join(parts)
        return env

    def _run_tests(self, project_dir, test_files):
        outputs = []
        total_ran = 0
        worst_code = 0
        commands = []
        for pattern in ("test_*.py", "*_test.py"):
            command = [sys.executable, "-m", "unittest", "discover", "-s", ".",
                       "-p", pattern, "-v"]
            commands.append(" ".join(command[1:]))
            started = time.time()
            try:
                result = subprocess.run(command, cwd=str(project_dir), capture_output=True,
                                        text=True, timeout=self.timeout,
                                        env=self._env(project_dir))
            except subprocess.TimeoutExpired:
                outputs.append(f"{pattern}: الاختبارات عدّت {self.timeout} ثانية واتوقفت.")
                return 124, "\n\n".join(outputs), " ; ".join(commands)
            output = ((result.stdout or "") + ("\n" + result.stderr if result.stderr else "")).strip()
            elapsed = time.time() - started
            self._emit("result", f"({elapsed:.1f} ثانية)\n{output[-1200:] or '(مفيش مخرجات)'}")
            match = re.search(r"Ran (\d+) tests?", output)
            ran = int(match.group(1)) if match else 0
            total_ran += ran
            if output:
                outputs.append(output)
            if result.returncode != 0 and ran > 0 and worst_code == 0:
                worst_code = result.returncode
            elif result.returncode != 0 and ran == 0 and "ImportError" in output:
                worst_code = result.returncode
        combined = "\n\n".join(outputs)
        if total_ran == 0:
            self._emit("verify", "مفيش أي اختبار اتنفذ فعليًا، فدي مش نتيجة نجاح.")
            return 1, combined + "\nمفيش اختبارات اتنفذت (Ran 0).", " ; ".join(commands)
        return worst_code, combined, " ; ".join(commands)

    # ── الإصلاح ──────────────────────────────────────────────────────────────
    def _repair(self, project_dir, request, command, exit_code, output):
        prompt = REPAIR_PROMPT.format(
            request=request, listing=self._listing(project_dir), command=command,
            exit_code=exit_code, output=output[-6000:],
            files=self._file_dump(project_dir, limit=9000),
        )
        try:
            raw = self.provider.generate(prompt, self.model, timeout=240)
        except Exception as exc:
            self._emit("error", f"الإصلاح فشل: {exc}")
            return False
        data = _json_from(raw) or {}
        changes = data.get("files") or []
        if not changes:
            self._emit("error", "الموديل مارجعش تعديلات مفهومة.")
            return False
        applied = 0
        for item in changes:
            if not isinstance(item, dict):
                continue
            path = _safe_rel(item.get("path"))
            content = _clean_content(item.get("content"))
            if not path or not content.strip():
                continue
            if _is_test_path(path):
                # الإصلاح ما يعدّلش الاختبارات اللي بتحكم عليه
                self._emit("verify", f"رفضت تعديل ملف اختبار في الإصلاح: {path}")
                continue
            target = project_dir / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
            applied += 1
            self._emit("write", f"عدّلت {path} ({len(content.splitlines())} سطر)")
        return applied > 0

    # ── التسليم ──────────────────────────────────────────────────────────────
    def _finish(self, project_dir, request, test_output, rounds, deps):
        self._emit("report", "بكتب تقرير المشروع")
        prompt = REPORT_PROMPT.format(request=request, listing=self._listing(project_dir),
                                      test_output=test_output[-3000:])
        try:
            raw = self.provider.generate(prompt, self.model, timeout=180)
        except Exception as exc:
            raw = ""
            self._emit("error", f"كتابة التقرير فشلت: {exc}")
        report = (raw or "").strip()
        if not report:
            report = "## اللي اتبنى\n(التقرير فشل)\n"
        header = f"# {project_dir.name}\n\nالاختبارات: عدّت (كود خروج 0) في {len(rounds)} دورة.\n\n"
        if deps.get("needed"):
            header += "الاعتماديات: " + ", ".join(deps["needed"]) + "\n\n"
        report_path = project_dir / "REPORT.md"
        report_path.write_text(header + report + "\n", encoding="utf-8")
        self._emit("result", f"REPORT.md: {len(report.splitlines())} سطر")
        return {
            "ok": True,
            "project": str(project_dir),
            "rounds": rounds,
            "deps": deps,
            "test_output": test_output,
            "report": str(report_path),
            "files": self._listing(project_dir),
            "run": "python main.py",
        }

    # ── مساعدات ──────────────────────────────────────────────────────────────
    def _listing(self, project_dir, max_files=40):
        lines = []
        for path in sorted(project_dir.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(project_dir)
            if rel.parts and rel.parts[0] in {".deps", ".venv", "__pycache__"}:
                continue
            if "__pycache__" in rel.parts:
                continue
            lines.append(f"- {rel} ({path.stat().st_size} بايت)")
            if len(lines) >= max_files:
                break
        return "\n".join(lines) or "(مفيش ملفات)"

    def _file_dump(self, project_dir, limit=8000):
        chunks = []
        used = 0
        for path in sorted(project_dir.rglob("*.py")) + sorted(project_dir.rglob("*.md")):
            rel = path.relative_to(project_dir)
            if rel.parts and rel.parts[0] in {".deps", ".venv"}:
                continue
            if "__pycache__" in rel.parts:
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue
            block = f"### {rel}\n```\n{text[:2500]}\n```\n"
            if used + len(block) > limit:
                break
            chunks.append(block)
            used += len(block)
        return "".join(chunks) or "(مفيش ملفات)"

    def _emit(self, kind, text):
        entry = {"kind": kind, "text": str(text)}
        try:
            self.on_event(entry)
        except Exception:
            pass
