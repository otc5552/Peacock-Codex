from core.context_intelligence import SmartContextBuilder


builder = SmartContextBuilder()


documents = [

    "Runtime Kernel manages agents and tools",

    "Patch Engine modifies files safely",

    "RAG retrieves semantic context"
]


context = builder.build(

    "tools and runtime",

    documents
)

print("\n🧠 Smart Context\n")

for c in context:

    print("\n================\n")

    print(c)