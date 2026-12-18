# core/memory.py
"""
🧩 Memory System - نظام ذاكرة متقدم
يحفظ المحادثات والتفضيلات والمعلومات الدائمة
"""
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

class Memory:
    def __init__(self, memory_file: str = "memory.json"):
        self.memory_file = Path(memory_file)
        self.short_term: List[Dict] = []      # محادثة الجلسة الحالية
        self.long_term: Dict[str, Any] = {}    # معلومات دائمة
        self.session_id = str(datetime.now().timestamp())
        self._init_memory()
    
    def _init_memory(self):
        """تهيئة نظام الذاكرة"""
        self._load_long_term()
    
    def _load_long_term(self):
        """تحميل الذاكرة الدائمة من الملف"""
        if self.memory_file.exists():
            try:
                with open(self.memory_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.long_term = data
            except:
                self._create_default_memory()
        else:
            self._create_default_memory()
    
    def _create_default_memory(self):
        """إنشاء ذاكرة افتراضية"""
        self.long_term = {
            "user_name": "د. مصطفى فرغلي",
            "created_at": str(datetime.now()),
            "sessions": [],
            "preferences": {
                "language": "ar",
                "default_model": "qwen2.5-coder:14b",
                "theme": "light"
            },
            "projects": [],
            "code_history": []
        }
        self._save_long_term()
    
    def _save_long_term(self):
        """حفظ الذاكرة الدائمة للملف"""
        try:
            with open(self.memory_file, "w", encoding="utf-8") as f:
                json.dump(self.long_term, f, indent=2, ensure_ascii=False)
        except:
            pass
    
    def add_to_short_term(self, role: str, content: str):
        """إضافة رسالة للذاكرة القصيرة (الجلسة الحالية)"""
        self.short_term.append({
            "role": role,
            "content": content,
            "timestamp": str(datetime.now())
        })
        # احفظ آخر 50 رسالة فقط في الجلسة الواحدة
        if len(self.short_term) > 50:
            self.short_term = self.short_term[-50:]
    
    def get_short_term(self) -> List[Dict]:
        """استرجاع الذاكرة القصيرة"""
        return self.short_term
    
    def get_conversation_history(self, session_id: str = None, limit: int = 20) -> List[Dict]:
        """استرجاع تاريخ المحادثة"""
        return self.short_term[-limit:] if self.short_term else []
    
    def save_message(self, session_id: str, role: str, content: str):
        """حفظ رسالة في الذاكرة"""
        self.add_to_short_term(role, content)
        
        # حفظ في الـ long term برضه
        if "messages" not in self.long_term:
            self.long_term["messages"] = []
        self.long_term["messages"].append({
            "session_id": session_id,
            "role": role,
            "content": content[:200],  # نحفظ أول 200 حرف
            "timestamp": str(datetime.now())
        })
        # نحتفظ بآخر 200 رسالة فقط
        if len(self.long_term["messages"]) > 200:
            self.long_term["messages"] = self.long_term["messages"][-200:]
        self._save_long_term()
    
    def save_project(self, project_name: str, project_data: Dict):
        """حفظ معلومات مشروع"""
        if "projects" not in self.long_term:
            self.long_term["projects"] = []
        
        self.long_term["projects"].append({
            "name": project_name,
            "data": project_data,
            "created_at": str(datetime.now())
        })
        self._save_long_term()
    
    def get_all_projects(self) -> List[Dict]:
        """استرجاع كل المشاريع"""
        return self.long_term.get("projects", [])
    
    def save_code(self, code_snippet: str, language: str = "python"):
        """حفظ كود في التاريخ"""
        if "code_history" not in self.long_term:
            self.long_term["code_history"] = []
        
        self.long_term["code_history"].append({
            "code": code_snippet[:500],  # نحفظ أول 500 حرف
            "language": language,
            "timestamp": str(datetime.now())
        })
        # نحتفظ بآخر 50 كود فقط
        if len(self.long_term["code_history"]) > 50:
            self.long_term["code_history"] = self.long_term["code_history"][-50:]
        self._save_long_term()
    
    def save_context(self, key: str, value: Any):
        """حفظ سياق في الذاكرة الدائمة"""
        self.long_term[key] = value
        self._save_long_term()
    
    def get_context(self, key: str, default: Any = None) -> Any:
        """استرجاع سياق من الذاكرة الدائمة"""
        return self.long_term.get(key, default)
    
    def clear_session(self):
        """مسح محادثة الجلسة الحالية"""
        self.short_term = []
    
    def get_preference(self, key: str, default: Any = None) -> Any:
        """استرجاع تفضيلات المستخدم"""
        prefs = self.long_term.get("preferences", {})
        return prefs.get(key, default)
    
    def set_preference(self, key: str, value: Any):
        """حفظ تفضيلات المستخدم"""
        if "preferences" not in self.long_term:
            self.long_term["preferences"] = {}
        self.long_term["preferences"][key] = value
        self._save_long_term()
    
    def get_user_name(self) -> str:
        """استرجاع اسم المستخدم"""
        return self.long_term.get("user_name", "د. مصطفى فرغلي")
    
    def get_stats(self) -> Dict:
        """إحصائيات الذاكرة"""
        return {
            "messages": len(self.short_term),
            "sessions": len(self.long_term.get("sessions", [])),
            "projects": len(self.long_term.get("projects", [])),
            "code_snippets": len(self.long_term.get("code_history", [])),
            "contexts": len(self.long_term) - 5  # عدد المفاتيح الإضافية
        }