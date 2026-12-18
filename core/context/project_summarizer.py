
class ProjectSummarizer:

    def summarize(
        self,
        indexed_files
    ):

        summary = []

        for item in indexed_files:

            summary.append(

                f"""
                File:
                {item['path']}

                Functions:
                {item.get('functions', [])}

                Classes:
                {item.get('classes', [])}
                """
            )

        return "\\n".join(summary)
