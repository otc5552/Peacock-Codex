from core.personality_plus import PersonalityIntelligence


engine = PersonalityIntelligence()


result = engine.enhance(

    "أنا محبط شوية",

    "المشروع محتاج تطوير بسيط"
)

print(result)