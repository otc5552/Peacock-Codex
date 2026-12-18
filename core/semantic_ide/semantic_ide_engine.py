from core.semantic_ide.semantic_indexer import SemanticIndexer

from core.semantic_ide.reference_finder import ReferenceFinder

from core.semantic_ide.cross_file_editor import CrossFileEditor


class SemanticIDEEngine:

    def __init__(self):

        self.indexer = SemanticIndexer()

        self.finder = ReferenceFinder()

        self.editor = CrossFileEditor()

    def rename_symbol(

        self,

        root,

        old,

        new
    ):

        refs = self.finder.find(
            root,
            old
        )

        updated = self.editor.apply(

            refs,

            old,

            new
        )

        return {

            "references":
            refs,

            "updated":
            updated
        }