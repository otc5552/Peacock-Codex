class FallbackManager:

    def fallback(

        self,

        provider_pool
    ):

        providers = provider_pool.all()

        for name, provider in providers.items():

            return provider

        return None