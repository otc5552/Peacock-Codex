# core/memory.py
"""
🧩 Memory System - نظام ذاكرة متقدم
يحفظ المحادثات والتفضيلات والمعلومات الدائمة
"""
import json
import os
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional


def default_memory_file() -> Path:
    """مكان ذاكرة المحادثات الدائم، مع باقي بيانات المستخدم.

    قبل V2 كانت الذاكرة بتتكتب في ``memory.json`` في مجلد التشغيل الحالي،
    فكانت بتضيع أو بتفشل في الكتابة لما التطبيق المثبّت يشتغل من مجلد
    مش قابل للكتابة. دلوقتي مكانها ``~/.peacock-codex/memory.json``
    (أو ``$PEACOCK_HOME/memory.json``)، زي ذاكرة المساعد والتذكيرات.
    """
    home = Path(os.environ.get("PEACOCK_HOME") or Path.home() / ".peacock-codex").expanduser()
    return home / "memory.json"


class Memory:
    def __init__(self, memory_file: Optional[str] = None):
        self.memory_file = Path(memory_file).expanduser() if memory_file else default_memory_file()
        self._migrate_legacy_memory_file()
        self.short_term: List[Dict] = []      # محادثة الجلسة الحالية
        self.long_term: Dict[str, Any] = {}    # معلومات دائمة
        self.session_id = str(datetime.now().timestamp())
        self._init_memory()
    
    def _migrate_legacy_memory_file(self):
        """انسخ memory.json القديمة من مجلد التشغيل للمكان الدائم مرة واحدة."""
        legacy = Path.cwd() / "memory.json"
        try:
            if self.memory_file.exists() or not legacy.is_file():
                return
            if legacy.resolve() == self.memory_file.resolve():
                return
            self.memory_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(legacy, self.memory_file)
        except OSError:
            pass

    def _init_memory(self):
        """تهيئة نظام الذاكرة"""
        self._load_long_term()
    
    def _load_long_term(self):
        """تحميل الذاكرة الدائمة من الملف"""
        if self.memory_file.exists():
            try:
                with open(self.memory_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if not isinstance(data, dict):
                        raise ValueError("memory file must contain a JSON object")
                    self.long_term = data
            except Exception:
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
            self.memory_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.memory_file, "w", encoding="utf-8") as f:
                json.dump(self.long_term, f, indent=2, ensure_ascii=False)
        except OSError:
            pass

    def _reload_for_mutation(self):
        """اقرأ أحدث نسخة قبل التعديل.

        الباك إند فيه نسختين من Memory (راوتر الذاكرة وراوتر التشغيل)،
        ومن غير إعادة القراءة كل نسخة ممكن تمسح تعديلات التانية لما تحفظ.
        """
        if self.memory_file.exists():
            self._load_long_term()
    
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
        """استرجاع تاريخ المحادثة: رسائل الجلسة لو اتبعت id، وإلا الجلسة الحالية"""
        if session_id:
            return self._session_messages(session_id)[-limit:]
        return self.short_term[-limit:] if self.short_term else []
    
    def save_message(self, session_id: str, role: str, content: str):
        """حفظ رسالة في الذاكرة"""
        self.add_to_short_term(role, content)
        self._reload_for_mutation()
        if not isinstance(self.long_term.get("messages"), list):
            self.long_term["messages"] = []

        # حفظ في الـ long term برضه، بالنص الكامل عشان تاريخ الجلسة يرجع سليم
        self.long_term["messages"].append({
            "session_id": session_id,
            "role": role,
            "content": content,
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
    
    # ── Sessions ─────────────────────────────────────────────────────────────
    def _sessions(self) -> List[Dict]:
        """قائمة الجلسات المحفوظة، بتتصلح لو الملف قديم أو ناقص"""
        sessions = self.long_term.get("sessions")
        if not isinstance(sessions, list):
            sessions = []
            self.long_term["sessions"] = sessions
        return sessions

    def _session_messages(self, session_id: str) -> List[Dict]:
        """رسائل جلسة معيّنة من الذاكرة الدائمة"""
        return [m for m in self.long_term.get("messages", []) if m.get("session_id") == session_id]

    def ensure_session(self, session_id: str, title: str = "محادثة جديدة") -> Dict:
        """إنشاء جلسة لو مش موجودة، وتحديث وقت آخر استخدام، وإرجاع بياناتها"""
        self._reload_for_mutation()
        sessions = self._sessions()
        now = str(datetime.now())
        for session in sessions:
            if session.get("id") == session_id:
                session["updated_at"] = now
                if title and not session.get("title"):
                    session["title"] = title
                self._save_long_term()
                return session
        session = {
            "id": session_id,
            "title": title or "محادثة جديدة",
            "created_at": now,
            "updated_at": now,
        }
        sessions.append(session)
        self._save_long_term()
        return session

    def list_sessions(self) -> List[Dict]:
        """كل الجلسات من الأحدث، ومعاها عدد الرسائل وأول رسالة من المستخدم كمعاينة"""
        self._reload_for_mutation()
        result = []
        for session in self._sessions():
            messages = self._session_messages(session.get("id"))
            preview = ""
            for message in messages:
                if message.get("role") == "user":
                    preview = (message.get("content") or "").strip()
                    break
            if not preview and messages:
                preview = (messages[0].get("content") or "").strip()
            result.append({
                "id": session.get("id"),
                "title": session.get("title") or "محادثة",
                "preview": preview[:80],
                "message_count": len(messages),
                "updated_at": session.get("updated_at") or session.get("created_at"),
            })
        result.sort(key=lambda item: str(item.get("updated_at") or ""), reverse=True)
        return result

    def rename_session(self, session_id: str, title: str) -> bool:
        """تغيير عنوان جلسة. بيرجع False لو الجلسة مش موجودة أو العنوان فاضي"""
        title = (title or "").strip()
        if not title:
            return False
        self._reload_for_mutation()
        for session in self._sessions():
            if session.get("id") == session_id:
                session["title"] = title
                session["updated_at"] = str(datetime.now())
                self._save_long_term()
                return True
        return False

    def delete_session(self, session_id: str) -> bool:
        """حذف جلسة ورسائلها. بيرجع False لو الجلسة مش موجودة"""
        self._reload_for_mutation()
        sessions = self._sessions()
        remaining = [s for s in sessions if s.get("id") != session_id]
        if len(remaining) == len(sessions):
            return False
        self.long_term["sessions"] = remaining
        self.long_term["messages"] = [
            m for m in self.long_term.get("messages", []) if m.get("session_id") != session_id
        ]
        if session_id == self.session_id:
            self.short_term = []
        self._save_long_term()
        return True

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
            "contexts": max(0, len(self.long_term) - 5)  # عدد المفاتيح الإضافية
        }