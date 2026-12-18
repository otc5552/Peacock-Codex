from core.tool_runtime.tool_registry import ToolRegistry

from core.tool_runtime.tool_selector import ToolSelector

from core.tool_runtime.tool_chain_builder import ToolChainBuilder

from core.tool_runtime.tool_executor import ToolExecutor

from core.tool_runtime.tool_observer import ToolObserver

from core.tool_runtime.tool_recovery import ToolRecovery


class ExecutionOrchestrator:

    def __init__(self):

        self.registry = ToolRegistry()

        self.selector = ToolSelector()

        self.builder = ToolChainBuilder()

        self.executor = ToolExecutor()

        self.observer = ToolObserver()

        self.recovery = ToolRecovery()

    def execute(

        self,

        user_input,

        payload
    ):

        tools = self.selector.select(

            user_input,

            self.registry
        )

        chain = self.builder.build(
            tools
        )

        results = self.executor.execute(

            chain,

            payload
        )

        observation = self.observer.observe(
            results
        )

        recovery = self.recovery.recover(
            observation
        )

        return {

            "tools":
            tools,

            "results":
            results,

            "observation":
            observation,

            "recovery":
            recovery
        }