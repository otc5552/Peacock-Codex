from core.code_generation import GenerationOrchestrator


engine = GenerationOrchestrator()


result = engine.generate(

    "اعمل API بواجهة",

    "FastAPI Project",

    "User likes modular architecture",

    """

def hello():

    pritn("🔥")
"""
)

print("\n🧠 Generation Result\n")

print(result)