from core.sandbox_advanced import SandboxController


sandbox = SandboxController()


result = sandbox.execute(

    "python generated_code.py"
)

print(result)