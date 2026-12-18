class AgentMessageBus:

    def __init__(self):

        self.messages = []

    def send(

        self,

        sender,

        receiver,

        content
    ):

        self.messages.append({

            "sender": sender,

            "receiver": receiver,

            "content": content
        })

    def get_messages(

        self,

        receiver
    ):

        return [

            m

            for m in self.messages

            if m["receiver"] == receiver
        ]