from core.streaming.runtime_events import RuntimeEvents


class AgentStreamer:

    def start_agent(

        self,

        bus,

        agent
    ):

        bus.emit(

            RuntimeEvents.AGENT_START,

            agent
        )

    def end_agent(

        self,

        bus,

        agent
    ):

        bus.emit(

            RuntimeEvents.AGENT_END,

            agent
        )