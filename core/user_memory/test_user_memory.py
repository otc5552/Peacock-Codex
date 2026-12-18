from core.user_memory import CognitiveMemory


memory = CognitiveMemory()


result = memory.process(

    "أنا بحب الذكاء الاصطناعي والبرمجة وبحب العامية",

    "المشروع ممتاز"
)

print(result)