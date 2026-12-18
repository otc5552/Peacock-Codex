from core.multi_agent_plus.shared_context import SharedContext

from core.multi_agent_plus.agent_message_bus import AgentMessageBus


class CollaborationManager:

    def __init__(self):

        self.context = SharedContext()

        self.bus = AgentMessageBus()

    def share(

        self,

        key,

        value
    ):

        self.context.set(
            key,
            value
        )

    def message(

        self,

        sender,

        receiver,

        content
    ):

        self.bus.send(

            sender,

            receiver,

            content
        )