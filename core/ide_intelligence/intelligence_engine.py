from core.ide_intelligence.project_scanner import ProjectScanner

from core.ide_intelligence.architecture_mapper import ArchitectureMapper

from core.ide_intelligence.entry_detector import EntryDetector

from core.ide_intelligence.dead_code_detector import DeadCodeDetector

from core.ide_intelligence.dependency_resolver import DependencyResolver


class IntelligenceEngine:

    def __init__(self):

        self.scanner = ProjectScanner()

        self.mapper = ArchitectureMapper()

        self.entries = EntryDetector()

        self.dead = DeadCodeDetector()

        self.resolver = DependencyResolver()

    def analyze(

        self,

        root="."
    ):

        files = self.scanner.scan(
            root
        )

        architecture = self.mapper.map(
            files
        )

        entries = self.entries.detect(
            files
        )

        dead = self.dead.detect(
            files
        )

        dependencies = self.resolver.resolve(
            files
        )

        return {

            "files": files,

            "architecture": architecture,

            "entries": entries,

            "dead_code": dead,

            "dependencies": dependencies
        }