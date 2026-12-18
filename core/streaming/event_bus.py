class EventBus:

    def __init__(self):

        self.listeners = []

    def subscribe(

        self,

        callback
    ):

        self.listeners.append(
            callback
        )

    def emit(

        self,

        event_type,

        data
    ):

        for listener in self.listeners:

            listener(

                event_type,

                data
            )