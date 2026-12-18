from core.model_execution import ModelExecutionEngine

from core.model_execution.ollama_runtime import OllamaRuntime


engine = ModelExecutionEngine()


engine.pool.register(

    "ollama",

    OllamaRuntime()
)


response = engine.generate(

    "ollama",

    "اشرح الذكاء الاصطناعي",

    "qwen2.5:7b"
)

print("\n🧠 Model Response\n")

print(response)