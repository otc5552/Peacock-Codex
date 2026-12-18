
import webbrowser


class LivePreview:

    def open(
        self,
        url="http://localhost:5173"
    ):

        webbrowser.open(url)

        return {
            "success": True
        }
