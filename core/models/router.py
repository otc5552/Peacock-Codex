"""
🧠 Router - العقل المدبر
يقرر أي نموذج يستخدم حسب نوع المهمة
"""
import subprocess
from typing import Optional, List

class Router:
    def __init__(self):
        self.available_models = self._detect_models()
        self.coder_model = self._pick_best_coder()
        self.chat_model = "llama3.2:latest" if "llama3.2:latest" in self.available_models else self.coder_model
        
        print(f"🧠 الرواتر جاهز:")
        print(f"   📝 نموذج الكود: {self.coder_model}")
        print(f"   💬 نموذج الشات: {self.chat_model}")
    
    def _detect_models(self):
        try:
            result = subprocess.run(["ollama", "list"], capture_output=True, text=True, timeout=10)
            models = []
            for line in result.stdout.split("\n")[1:]:
                if line.strip():
                    models.append(line.split()[0])
            return models if models else ["llama3.2:latest"]
        except:
            return ["llama3.2:latest"]
    
    def _pick_best_coder(self):
        preferences = [
            "deepseek-coder-v2:16b",
            "deepseek-coder:latest",
        ]
        for pref in preferences:
            if pref in self.available_models:
                return pref
        return self.available_models[0]
    
    def list_available_models(self) -> List[str]:
        return self.available_models
    
    def _is_code_task(self, prompt: str) -> bool:
        code_keywords = [
            "اكتب كود", "برمج", "كود", "صنع", "html", "css", "javascript",
            "python", "موقع", "تطبيق", "لعبة", "game", "app", "website",
            "دالة", "كلاس", "اعمل", "يبني", "صمم", "أنشئ", "fix", "debug",
            "صلح", "حل", "error", "خطأ", "برنامج", "function", "class"
        ]
        prompt_lower = prompt.lower()
        return any(keyword in prompt_lower for keyword in code_keywords)
    
    def send_message(self, prompt: str, model_name: Optional[str] = None, timeout: int = 180) -> str:
        if model_name is None:
            if self._is_code_task(prompt):
                model_name = self.coder_model
                print(f"🛠️ مهمة برمجية - استخدام: {model_name}")
            else:
                model_name = self.chat_model
                print(f"💬 مهمة عامة - استخدام: {model_name}")
        
        try:
            prompt_bytes = prompt.encode('utf-8')
            result = subprocess.run(
                ["ollama", "run", model_name],
                input=prompt_bytes,
                capture_output=True,
                timeout=timeout
            )
            
            if result.returncode == 0:
                return result.stdout.decode('utf-8', errors='ignore').strip()
            else:
                return f"خطأ: {result.stderr.decode('utf-8', errors='ignore').strip()}"
        
        except subprocess.TimeoutExpired:
            return "انتهى الوقت. جرب طلب أبسط."
        except FileNotFoundError:
            return "برنامج Ollama مش شغال. افتحه الأول."
        except Exception as e:
            return f"خطأ غير متوقع: {str(e)}"
