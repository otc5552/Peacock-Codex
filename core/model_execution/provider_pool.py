class ProviderPool:

    def __init__(self):

        self.providers = {}

    def register(

        self,

        name,

        provider
    ):

        self.providers[name] = provider

    def get(

        self,

        name
    ):

        return self.providers.get(
            name
        )

    def all(self):

        return self.providers