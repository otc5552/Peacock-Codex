from core.tool_runtime import ExecutionOrchestrator


class DummyTool:

    def run(

        self,

        payload
    ):

        return f"🔥 {payload}"


runtime = ExecutionOrchestrator()


runtime.registry.register(

    "terminal_tool",

    DummyTool()
)

runtime.registry.register(

    "file_tool",

    DummyTool()
)


result = runtime.execute(

    "نفذ ملف",

    "Hello Runtime"
)

print("\n🧠 Tool Runtime\n")

print(result)