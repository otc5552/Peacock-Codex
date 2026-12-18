class UserProfile:

    def __init__(self):

        self.profile = {

            "name": None,

            "style": "friendly",

            "technical_level": "advanced",

            "favorite_topics": [],

            "preferred_language": "arabic",

            "humor": True,

            "motivation": True
        }

    def update(

        self,

        key,

        value
    ):

        self.profile[key] = value

    def get(self):

        return self.profile