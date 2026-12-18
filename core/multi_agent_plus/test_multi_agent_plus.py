from core.multi_agent_plus import TeamOrchestrator


team = TeamOrchestrator()


code = """

def hello():

    print("🔥")
"""


result = team.process(
    code
)

print(result)