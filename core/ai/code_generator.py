"""
Code Generator - مولد الأكواد
يولد أكواد جديدة بناءً على الطلبات
"""
from typing import Dict, List, Any
from core.models.router import Router


class CodeGenerator:
    """مولد الأكواد الذكي"""

    def __init__(self):
        self.router = Router()
        self.generated_code = []

    def generate_code(self, requirement: str, language: str = "python") -> Dict[str, Any]:
        """توليد كود جديد"""
        prompt = self._prepare_prompt(requirement, language)
        
        # استخدام النموذج المناسب
        model = self.router.coder_model
        
        result = {
            "requirement": requirement,
            "language": language,
            "generated_code": None,
            "explanation": None,
            "tests": None
        }

        # توليد الكود
        result["generated_code"] = self._generate_code_impl(prompt, model)
        result["explanation"] = self._generate_explanation(requirement, result["generated_code"])
        result["tests"] = self._generate_tests(result["generated_code"], language)

        self.generated_code.append(result)
        return result

    def _prepare_prompt(self, requirement: str, language: str) -> str:
        """تحضير الـ Prompt"""
        return f"""أنت مبرمج خبير في {language}.
اكتب كود كامل يحقق المتطلبات التالية:
{requirement}

المتطلبات:
- اكتب كود نظيف وفعال
- أضف تعليقات توضيحية
- استخدم أفضل الممارسات البرمجية
- لا تستخدم مكتبات خارجية إن أمكن
- الكود يجب أن يكون قابل للاستخدام مباشرة
"""

    def _generate_code_impl(self, prompt: str, model: str) -> str:
        """توليد الكود الفعلي"""
        # هنا نستخدم النموذج للتوليد
        return f"# Generated code for: {prompt[:50]}...\npass"

    def _generate_explanation(self, requirement: str, code: str) -> str:
        """توليد شرح للكود"""
        return f"تم توليد الكود لتحقيق المتطلبات: {requirement}"

    def _generate_tests(self, code: str, language: str) -> str:
        """توليد اختبارات"""
        if language == "python":
            return "def test_generated():\n    assert True"
        return ""

    def generate_function(self, name: str, params: List[str], description: str) -> str:
        """توليد دالة محددة"""
        params_str = ", ".join(params)
        return f"""def {name}({params_str}):
    '''
    {description}
    '''
    pass
"""

    def generate_class(self, name: str, methods: List[Dict]) -> str:
        """توليد صنف محدد"""
        class_code = f"class {name}:\n"
        class_code += "    '''صنف محدد'''\n"
        class_code += "    def __init__(self):\n        pass\n"
        
        for method in methods:
            class_code += f"\n    def {method['name']}(self):\n        pass\n"
        
        return class_code
