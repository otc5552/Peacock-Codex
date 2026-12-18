class ProviderRouter:

    def route(

        self,

        provider,

        model,

        prompt
    ):

        return provider.generate(

            prompt,

            model=model
        )