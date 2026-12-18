class AsyncAgentRunner:

    async def run_agent(

        self,

        agent,

        user_input
    ):

        print(

            f"\n🤖 Running Agent: {agent.__class__.__name__}\n"
        )

        result = await agent.run(
            user_input
        )

        return result