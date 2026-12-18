class Reflector:
    """المراجع - يراجع نتائج التنفيذ ويقيمها"""

    def reflect(self, result):
        """مراجعة نتائج التنفيذ"""
        print(f"🪞 مراجعة: {result}")
        return {
            "status": "تم المراجعة",
            "result": result
        }

    def evaluate(self, result, goal):
        """تقييم النتيجة مقابل الهدف"""
        success = result is not None and len(str(result)) > 0
        return {
            "goal": goal,
            "result": result,
            "success": success,
            "quality_score": 0.8 if success else 0.2
        }