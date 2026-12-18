class ToolObserver:

    def observe(

        self,

        results
    ):

        success = all(

            r.get("success")

            for r in results
        )

        return {

            "success":
            success,

            "results":
            results
        }