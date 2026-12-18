from core.streaming.event_bus import EventBus

from core.streaming.live_logger import LiveLogger

from core.streaming.console_stream import ConsoleStream

from core.streaming.agent_streamer import AgentStreamer


class StreamManager:

    def __init__(self):

        self.bus = EventBus()

        self.logger = LiveLogger()

        self.console = ConsoleStream()

        self.agent_streamer = AgentStreamer()

        self.bus.subscribe(
            self.logger.log
        )

    def emit(

        self,

        event,

        data
    ):

        self.bus.emit(
            event,
            data
        )

    def stream_text(

        self,

        text
    ):

        self.console.stream(
            text
        )