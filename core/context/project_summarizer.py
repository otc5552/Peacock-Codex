class ProjectSummarizer:
    def summarize(self, indexed_files):
        summary = []
        for item in indexed_files or []:
            if not isinstance(item, dict):
                continue
            summary.append(
                f"File:\n{item.get('path', '')}\n\n"
                f"Functions:\n{item.get('functions', [])}\n\n"
                f"Classes:\n{item.get('classes', [])}\n"
            )
        return "\n".join(summary)
