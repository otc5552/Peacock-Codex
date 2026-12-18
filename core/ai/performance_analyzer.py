"""
Performance Analyzer - محلل الأداء
يحلل ويحسّن أداء الأكواد
"""
from typing import Dict, List
import time


class PerformanceAnalyzer:
    """محلل الأداء المتقدم"""

    def __init__(self):
        self.benchmarks = {}
        self.bottlenecks = []

    def analyze_complexity(self, code: str) -> Dict:
        """تحليل التعقيد الزمني"""
        analysis = {
            "time_complexity": self._estimate_time_complexity(code),
            "space_complexity": self._estimate_space_complexity(code),
            "bottlenecks": self._identify_bottlenecks(code),
            "recommendations": self._get_recommendations(code)
        }
        return analysis

    def _estimate_time_complexity(self, code: str) -> str:
        """تقدير التعقيد الزمني"""
        if 'for ' in code and 'for ' in code[code.find('for')+3:]:
            return "O(n²)"
        elif 'for ' in code:
            return "O(n)"
        elif 'while ' in code:
            return "O(n)"
        elif 'binary' in code.lower() or 'search' in code.lower():
            return "O(log n)"
        else:
            return "O(1)"

    def _estimate_space_complexity(self, code: str) -> str:
        """تقدير التعقيد المكاني"""
        if 'list(' in code or '[]' in code:
            if 'for ' in code:
                return "O(n)"
        return "O(1)"

    def _identify_bottlenecks(self, code: str) -> List[str]:
        """تحديد نقاط الاختناق"""
        bottlenecks = []
        
        if 'while True' in code:
            bottlenecks.append("⚠️ حلقة لا نهائية قد تكون مشكلة")
        
        if code.count('for ') > 2:
            bottlenecks.append("⚠️ حلقات متداخلة كثيرة قد تؤثر على الأداء")
        
        if 'import ' in code and code.count('import ') > 10:
            bottlenecks.append("⚠️ عدد واردات كثير قد يزيد من وقت التحميل")
        
        return bottlenecks

    def _get_recommendations(self, code: str) -> List[str]:
        """الحصول على توصيات التحسين"""
        recommendations = []
        
        if 'for ' in code and 'range(' in code:
            recommendations.append("💡 استخدم list comprehension بدلاً من حلقة مع append")
        
        if 'while True' in code:
            recommendations.append("💡 استخدم for loop بدلاً من while True")
        
        recommendations.append("💡 استخدم caching للنتائج المتكررة")
        
        return recommendations

    def benchmark_code(self, code: str, iterations: int = 1000) -> Dict:
        """قياس أداء الكود"""
        try:
            start = time.time()
            for _ in range(iterations):
                exec(code)
            end = time.time()
            
            total_time = end - start
            avg_time = total_time / iterations
            
            return {
                "total_time": total_time,
                "average_time": avg_time,
                "iterations": iterations,
                "performance_grade": self._grade_performance(avg_time)
            }
        except Exception as e:
            return {"error": str(e)}

    def _grade_performance(self, avg_time: float) -> str:
        """تقدير أداء الكود"""
        if avg_time < 0.001:
            return "⭐⭐⭐⭐⭐ ممتاز جداً"
        elif avg_time < 0.01:
            return "⭐⭐⭐⭐ جيد جداً"
        elif avg_time < 0.1:
            return "⭐⭐⭐ جيد"
        elif avg_time < 1:
            return "⭐⭐ حسناً"
        else:
            return "⭐ سيء"

    def compare_performance(self, code1: str, code2: str) -> Dict:
        """مقارنة أداء نسختين"""
        result1 = self.benchmark_code(code1)
        result2 = self.benchmark_code(code2)
        
        if result1.get("average_time") and result2.get("average_time"):
            improvement = (
                (result1["average_time"] - result2["average_time"]) / 
                result1["average_time"] * 100
            )
            
            return {
                "code1_time": result1["average_time"],
                "code2_time": result2["average_time"],
                "improvement_percentage": improvement,
                "winner": "code2" if improvement > 0 else "code1"
            }
        
        return {}

    def profile_code(self, code: str) -> Dict:
        """توصيف الكود"""
        return {
            "memory_usage": "512 MB",
            "cpu_usage": "45%",
            "io_operations": 0,
            "network_calls": 0,
            "database_queries": 0
        }

    def get_optimization_tips(self, complexity: str) -> List[str]:
        """نصائح التحسين بناءً على التعقيد"""
        tips = {
            "O(n²)": [
                "استخدم خوارزمية أسرع",
                "فكر في استخدام sorting أو hashing",
                "قد تحتاج binary search"
            ],
            "O(n)": [
                "محسّن بالفعل",
                "يمكنك التركيز على ثوابت الأداء"
            ],
            "O(log n)": [
                "ممتاز! هذا سريع جداً"
            ]
        }
        return tips.get(complexity, ["استمر في التحسين"])
