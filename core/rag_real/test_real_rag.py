"""فحص يدوي سريع، ما بيشتغلش عند الاستيراد."""
from core.rag_real import RetrievalPipeline


def main():
    pipeline = RetrievalPipeline()
    print(pipeline.index_project())
    for result in pipeline.retrieve("Runtime Kernel"):
        print(result[:500])


if __name__ == "__main__":
    main()
