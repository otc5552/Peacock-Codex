
class ToolRegistry:

    def __init__(self):

        self.tools = {

            "python": "Execute Python Files",

            "android_builder": "Build Android Apps",

            "web_builder": "Build Websites",

            "pdf_engine": "Generate PDF",

            "word_engine": "Generate Word",

            "ppt_engine": "Generate PowerPoint",

            "terminal": "Execute Commands"
        }

    def get_tools(self):

        return self.tools
