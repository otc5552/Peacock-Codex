class ConversationCompressor:

    def compress(

        self,

        messages,

        limit=10
    ):

        return messages[-limit:]