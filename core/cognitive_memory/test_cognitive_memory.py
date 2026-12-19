"""فحص يدوي، ما بيشتغلش عند الاستيراد."""
from core.cognitive_memory import CognitiveMemorySystem


def main():
    memory = CognitiveMemorySystem()
    memory.remember("المستخدم بيبني AI Operating System")
    memory.remember("المستخدم بيحب العامية المصرية")
    memory.remember("المستخدم مهتم بالـ AI والبرمجة")
    for result in memory.recall("الذكاء الاصطناعي والبرمجة"):
        print(result)


if __name__ == "__main__":
    main()
