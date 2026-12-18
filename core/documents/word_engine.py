
from docx import Document


class WordEngine:

    def create_docx(
        self,
        text,
        output="output.docx"
    ):

        doc = Document()

        doc.add_paragraph(text)

        doc.save(output)

        return output
