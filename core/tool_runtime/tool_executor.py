class ToolExecutor:

    def execute(

        self,

        chain,

        payload
    ):

        results = []

        for tool in chain:

            try:

                result = tool.run(
                    payload
                )

                results.append({

                    "success": True,

                    "result": result
                })

            except Exception as e:

                results.append({

                    "success": False,

                    "error": str(e)
                })

        return results