from core.patch_engine import PatchEngine


engine = PatchEngine()


new_code = """

def hello():

    print("🔥 Patched")
"""


result = engine.apply_patch(

    "generated_code.py",

    new_code
)

print(result)