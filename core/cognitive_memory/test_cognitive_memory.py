from core.cognitive_memory import CognitiveMemorySystem


memory = CognitiveMemorySystem()


memory.remember(

    "المستخدم بيبني AI Operating System"
)

memory.remember(

    "المستخدم بيحب العامية المصرية"
)

memory.remember(

    "المستخدم مهتم بالـ AI والبرمجة"
)


results = memory.recall(

    "الذكاء الاصطناعي"
)

print("\n🧠 Cognitive Recall\n")

for r in results:

    print("\n================\n")

    print(r)