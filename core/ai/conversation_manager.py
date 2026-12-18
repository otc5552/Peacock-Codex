"""
Conversation Manager - مدير المحادثة
يدير المحادثات متعددة الأدوار مع الذكاء والسياق
"""
from typing import Dict, List, Any
from datetime import datetime


class ConversationManager:
    """مدير المحادثة الذكي"""

    def __init__(self):
        self.conversations = {}
        self.current_conversation_id = None
        self.message_history = []

    def start_conversation(self, conversation_id: str = None) -> str:
        """بدء محادثة جديدة"""
        if not conversation_id:
            conversation_id = f"conv_{datetime.now().timestamp()}"
        
        self.conversations[conversation_id] = {
            "messages": [],
            "created_at": datetime.now().isoformat(),
            "context": {}
        }
        self.current_conversation_id = conversation_id
        return conversation_id

    def add_message(self, role: str, content: str, conversation_id: str = None) -> Dict:
        """إضافة رسالة للمحادثة"""
        conv_id = conversation_id or self.current_conversation_id
        
        if conv_id not in self.conversations:
            self.start_conversation(conv_id)
        
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "tokens": len(content.split())
        }
        
        self.conversations[conv_id]["messages"].append(message)
        self.message_history.append(message)
        
        return message

    def get_conversation(self, conversation_id: str = None) -> List[Dict]:
        """الحصول على محادثة"""
        conv_id = conversation_id or self.current_conversation_id
        if conv_id in self.conversations:
            return self.conversations[conv_id]["messages"]
        return []

    def get_context(self, conversation_id: str = None) -> Dict:
        """الحصول على سياق المحادثة"""
        conv_id = conversation_id or self.current_conversation_id
        if conv_id in self.conversations:
            return self.conversations[conv_id].get("context", {})
        return {}

    def set_context(self, key: str, value: Any, conversation_id: str = None) -> None:
        """تعيين سياق المحادثة"""
        conv_id = conversation_id or self.current_conversation_id
        if conv_id in self.conversations:
            self.conversations[conv_id]["context"][key] = value

    def get_last_messages(self, count: int = 5, conversation_id: str = None) -> List[Dict]:
        """الحصول على آخر الرسائل"""
        messages = self.get_conversation(conversation_id)
        return messages[-count:]

    def get_summary(self, conversation_id: str = None) -> Dict:
        """الحصول على ملخص المحادثة"""
        conv_id = conversation_id or self.current_conversation_id
        if conv_id not in self.conversations:
            return {}
        
        conv = self.conversations[conv_id]
        messages = conv["messages"]
        
        return {
            "conversation_id": conv_id,
            "message_count": len(messages),
            "user_messages": len([m for m in messages if m["role"] == "user"]),
            "assistant_messages": len([m for m in messages if m["role"] == "assistant"]),
            "total_tokens": sum(m["tokens"] for m in messages),
            "created_at": conv["created_at"]
        }

    def switch_conversation(self, conversation_id: str) -> bool:
        """التبديل بين المحادثات"""
        if conversation_id in self.conversations:
            self.current_conversation_id = conversation_id
            return True
        return False

    def list_conversations(self) -> List[str]:
        """قائمة المحادثات"""
        return list(self.conversations.keys())

    def delete_conversation(self, conversation_id: str) -> bool:
        """حذف محادثة"""
        if conversation_id in self.conversations:
            del self.conversations[conversation_id]
            if self.current_conversation_id == conversation_id:
                self.current_conversation_id = None
            return True
        return False

    def export_conversation(self, conversation_id: str = None) -> str:
        """تصدير المحادثة"""
        conv_id = conversation_id or self.current_conversation_id
        import json
        return json.dumps(self.conversations.get(conv_id, {}), ensure_ascii=False, indent=2)
