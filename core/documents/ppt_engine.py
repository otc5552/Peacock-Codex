
from pptx import Presentation


class PPTEngine:

    def create_ppt(
        self,
        title,
        output="output.pptx"
    ):

        prs = Presentation()

        slide_layout = prs.slide_layouts[0]

        slide = prs.slides.add_slide(
            slide_layout
        )

        slide.shapes.title.text = title

        prs.save(output)

        return output
