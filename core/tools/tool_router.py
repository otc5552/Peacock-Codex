
class ToolRouter:

    def detect_environment(
        self,
        user_input
    ):

        text = user_input.lower()

        if any(x in text for x in [
            "android",
            "apk",
            "اندرويد"
        ]):

            return "android"

        if any(x in text for x in [
            "website",
            "html",
            "react",
            "موقع"
        ]):

            return "web"

        return "desktop"
