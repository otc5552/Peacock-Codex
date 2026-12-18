class AutonomousLoop:

    def run(

        self,

        runtime,

        goal,

        max_iterations=5
    ):

        print("\n🤖 Autonomous Loop Started\n")

        history = []

        for i in range(max_iterations):

            print(f"\n🔁 Iteration {i+1}\n")

            result = runtime.think(
                goal
            )

            history.append(result)

            validation = result.get(
                "validation",
                {}
            )

            if validation.get("valid"):

                print("\n✅ Goal Completed\n")

                break

            print("\n⚠️ Retrying...\n")

        return history