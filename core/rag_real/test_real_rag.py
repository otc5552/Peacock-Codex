from core.rag_real import RetrievalPipeline


pipeline = RetrievalPipeline()

pipeline.index_project()


results = pipeline.retrieve(

    "Runtime Kernel"
)

print("\n🧠 RAG Results\n")

for r in results:

    print("\n================\n")

    print(r[:500])