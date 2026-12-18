from core.ast_engine import *

mapper = DependencyMapper()

graph = mapper.map_project()

indexer = SemanticIndexer()

index = indexer.build_index(
    graph
)

analyzer = StructureAnalyzer()

stats = analyzer.analyze(
    index
)

print("\n🧠 Project AST Analysis\n")

print(stats)

navigator = CodeNavigator()

results = navigator.find_function(

    index,

    "think"
)

print("\n🔎 Found Function:\n")

print(results)