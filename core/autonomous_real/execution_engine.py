from core.model_execution.provider_pool import ProviderPool

from core.model_execution.streaming_runtime import StreamingRuntime

from core.model_execution.token_manager import TokenManager

from core.model_execution.gpu_manager import GPUManager

from core.model_execution.fallback_manager import FallbackManager


class ExecutionEngine:
    """Execute one autonomous loop step against the active runtime."""

    def execute(self, runtime, user_input):
        if hasattr(runtime, "generate"):
            return runtime.generate(user_input)
        if hasattr(runtime, "think"):
            return runtime.think(user_input)
        if callable(runtime):
            return runtime(user_input)
        raise TypeError("runtime must expose generate(), think(), or be callable")


class ModelExecutionEngine:

    def __init__(self):

        self.pool = ProviderPool()

        self.streaming = StreamingRuntime()

        self.tokens = TokenManager()

        self.gpu = GPUManager()

        self.fallback = FallbackManager()

    def generate(

        self,

        provider_name,

        prompt,

        model
    ):

        provider = self.pool.get(
            provider_name
        )

        if not provider:

            provider = self.fallback.fallback(
                self.pool
            )

        prompt = self.tokens.limit(
            prompt
        )

        response = provider.generate(

            prompt,

            model=model
        )

        return response
