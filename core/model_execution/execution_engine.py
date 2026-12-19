from core.model_execution.provider_pool import ProviderPool

from core.model_execution.streaming_runtime import StreamingRuntime

from core.model_execution.token_manager import TokenManager

from core.model_execution.gpu_manager import GPUManager

from core.model_execution.fallback_manager import FallbackManager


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

        if not provider:
            raise RuntimeError("مفيش مزود نموذج متسجل")

        prompt = self.tokens.limit(
            prompt
        )

        response = provider.generate(

            prompt,

            model=model
        )

        return response