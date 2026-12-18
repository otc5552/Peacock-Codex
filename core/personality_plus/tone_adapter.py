class ToneAdapter:

    def adapt(

        self,

        text,

        emotion
    ):

        if emotion == "sad":

            return (

                "أنا شايف إنك مضغوط شوية 😄🔥\n\n"

                + text
            )

        if emotion == "happy":

            return (

                "جامد جدًا 😄🔥\n\n"

                + text
            )

        if emotion == "anxious":

            return (

                "ركز معايا بس وهتتحل 😄🔥\n\n"

                + text
            )

        return text