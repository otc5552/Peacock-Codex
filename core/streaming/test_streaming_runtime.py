from core.streaming import StreamManager

from core.streaming.runtime_events import RuntimeEvents


stream = StreamManager()


stream.emit(

    RuntimeEvents.MESSAGE,

    "Runtime Started"
)

stream.emit(

    RuntimeEvents.AGENT_START,

    "CoderAgent"
)

stream.stream_text(

    "🔥 Peacock Streaming Runtime"
)

stream.emit(

    RuntimeEvents.AGENT_END,

    "CoderAgent"
)