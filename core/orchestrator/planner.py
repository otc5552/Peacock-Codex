"""
Planner System
المسؤول عن:
- فهم نوع المهمة
- تصنيف الطلب
- بناء خطة تنفيذ
"""


class Planner:

    def __init__(self):

        self.strategies = {
            "website": self._plan_website,
            "code": self._plan_code,
            "game": self._plan_game,
            "desktop_app": self._plan_desktop_app,
            "chat": self._plan_chat
        }

    def create_plan(self, user_goal: str) -> list:

        goal_lower = user_goal.lower()

        task_type = self.detect_task_type(goal_lower)

        strategy = self.strategies.get(
            task_type,
            self._plan_chat
        )

        return strategy(user_goal)

    def detect_task_type(self, goal: str):

        # مواقع
        if any(word in goal for word in [
            "موقع",
            "website",
            "html",
            "css",
            "javascript",
            "صفحة"
        ]):
            return "website"

        # ألعاب
        if any(word in goal for word in [
            "لعبة",
            "game",
            "pygame",
            "unity"
        ]):
            return "game"

        # تطبيقات سطح المكتب
        if any(word in goal for word in [
            "سطح مكتب",
            "desktop",
            "pyqt",
            "واجهة"
        ]):
            return "desktop_app"

        # برمجة
        if any(word in goal for word in [
            "كود",
            "code",
            "بايثون",
            "python",
            "برنامج",
            "تطبيق",
            "api",
            "دالة",
            "function",
            "آلة حاسبة",
            "calculator",
            "سكريبت",
            "script"
        ]):
            return "code"

        return "chat"

    # =========================
    # Website Planning
    # =========================

    def _plan_website(self, goal: str):

        return [
            {
                "step": "تحليل متطلبات الموقع",
                "tool": "analyze"
            },
            {
                "step": "إنشاء index.html",
                "tool": "write_file"
            },
            {
                "step": "إنشاء style.css",
                "tool": "write_file"
            },
            {
                "step": "إنشاء script.js",
                "tool": "write_file"
            },
            {
                "step": "اختبار الموقع",
                "tool": "run_browser"
            }
        ]

    # =========================
    # Code Planning
    # =========================

    def _plan_code(self, goal: str):

        return [
            {
                "step": "فهم المطلوب",
                "tool": "analyze"
            },
            {
                "step": "تصميم بنية البرنامج",
                "tool": "planning"
            },
            {
                "step": "توليد كود بايثون",
                "tool": "generate_code"
            },
            {
                "step": "حفظ الملف",
                "tool": "write_file"
            },
            {
                "step": "تشغيل البرنامج",
                "tool": "run_python_file"
            },
            {
                "step": "تحليل النتائج",
                "tool": "reflection"
            }
        ]

    # =========================
    # Game Planning
    # =========================

    def _plan_game(self, goal: str):

        return [
            {
                "step": "تحليل فكرة اللعبة",
                "tool": "analyze"
            },
            {
                "step": "تصميم هيكل اللعبة",
                "tool": "planning"
            },
            {
                "step": "كتابة المحرك الأساسي",
                "tool": "generate_code"
            },
            {
                "step": "إضافة الرسومات",
                "tool": "generate_assets"
            },
            {
                "step": "تشغيل اللعبة",
                "tool": "run_python_file"
            }
        ]

    # =========================
    # Desktop App Planning
    # =========================

    def _plan_desktop_app(self, goal: str):

        return [
            {
                "step": "تحليل التطبيق",
                "tool": "analyze"
            },
            {
                "step": "إنشاء الواجهة",
                "tool": "generate_ui"
            },
            {
                "step": "كتابة المنطق البرمجي",
                "tool": "generate_code"
            },
            {
                "step": "ربط الواجهة بالكود",
                "tool": "integration"
            },
            {
                "step": "تشغيل التطبيق",
                "tool": "run_python_file"
            }
        ]

    # =========================
    # Chat Planning
    # =========================

    def _plan_chat(self, goal: str):

        return [
            {
                "step": "فهم الرسالة",
                "tool": "analyze"
            },
            {
                "step": "توليد الرد",
                "tool": "chat"
            }
        ]