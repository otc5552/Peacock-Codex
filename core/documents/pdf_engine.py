
from reportlab.pdfgen import canvas


class PDFEngine:

    def create_pdf(
        self,
        text,
        output="output.pdf"
    ):

        c = canvas.Canvas(output)

        c.drawString(
            100,
            750,
            text
        )

        c.save()

        return output
