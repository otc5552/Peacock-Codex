from core.semantic_ide import SemanticIDEEngine


engine = SemanticIDEEngine()


result = engine.rename_symbol(

    ".",

    "hello",

    "hello_world"
)

print("\n🧠 Semantic IDE\n")

print(result)