"""
Executor - تنفيذ الخطوات الحقيقية عبر الطبقات المتكاملة
"""

from core.tools.registry import execute_tool

import os
from datetime import datetime


class Executor:

    def __init__(self, use_advanced_layers=True):

        self.executed_steps = []
        self.results = []
        
        # =========================
        # تحديد نظام المعالجة
        # =========================
        
        self.use_layers = use_advanced_layers
        self.runtime = None  # تحميل كسول (Lazy Loading)
        
        if use_advanced_layers:
            print("✅ Executor: الطبقات المتقدمة مفعلة (تحميل كسول)")
        else:
            print("⚠️ Executor: بدون طبقات متقدمة")

    def _load_runtime(self):
        """تحميل Runtime عند الحاجة فقط (Lazy Loading)"""
        if self.runtime is None and self.use_layers:
            try:
                from core.kernel.runtime_kernel import RuntimeKernel
                self.runtime = RuntimeKernel()
            except Exception as e:
                print(f"⚠️ تعذر تحميل RuntimeKernel: {e}")
                try:
                    from core.universal_runtime import UniversalRuntime
                    self.runtime = UniversalRuntime()
                except Exception as e2:
                    print(f"⚠️ تعذر تحميل UniversalRuntime: {e2}")
                    self.runtime = None
        return self.runtime is not None

    def execute_step(self, step_data, context=None):

        step = step_data["step"]
        tool = step_data["tool"]

        print(f"⚡ تنفيذ: {step}")

        result = {
            "step": step,
            "tool": tool,
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "layers_used": "متقدمة" if self.use_layers else "أساسية"
        }

        try:

            # =========================
            # توليد الكود مع الطبقات
            # =========================

            if tool == "generate_code":

                prompt = """
                اكتب برنامج آلة حاسبة بسيط ببايثون.
                استخدم input().
                """

                # استخدام النظام المتقدم مع الطبقات
                if self.use_layers and self._load_runtime():
                    try:
                        # يمر عبر جميع الطبقات:
                        # Context→Memory→Model→Parse→Validate→Reflect
                        generated_code = self.runtime.generate(prompt)
                        result["processing"] = "متقدم (Context+Memory+Reflection+Validation)"
                    except Exception as e:
                        print(f"⚠️ الطبقات المتقدمة: {e}")
                        # رجوع للطريقة المباشرة
                        from core.models.deepseek import ask_deepseek
                        generated_code = ask_deepseek(prompt)
                        result["processing"] = "مباشر"
                else:
                    # استخدام النموذج مباشرة بدون طبقات
                    from core.models.deepseek import ask_deepseek
                    generated_code = ask_deepseek(prompt)
                    result["processing"] = "مباشر"

                result["generated_code"] = generated_code

                # حفظ الكود في الـ context
                if context is not None:
                    context["generated_code"] = generated_code

                result["output"] = "تم توليد الكود"

            # =========================
            # حفظ الملف
            # =========================

            elif tool == "write_file":

                os.makedirs("generated", exist_ok=True)

                code = context.get("generated_code", "")

                save_result = execute_tool(
                    "write_file",
                    "generated/calculator.py",
                    code
                )

                result["output"] = save_result

            # =========================
            # تشغيل الملف
            # =========================

            elif tool == "run_python_file":

                run_result = execute_tool(
                    "run_python_file",
                    "generated/calculator.py"
                )

                result["output"] = run_result

            else:

                result["output"] = f"تم تنفيذ: {step}"

        except Exception as e:

            result["status"] = "error"
            result["output"] = str(e)

        self.executed_steps.append(step)
        self.results.append(result)

        return result

    def execute_plan(self, plan, context=None):

        results = []

        for step in plan:

            result = self.execute_step(
                step,
                context
            )

            results.append(result)

        return results

    def get_execution_report(self):

        return {
            "total_steps": len(self.executed_steps),
            "completed_steps": self.executed_steps,
            "results": self.results
        }