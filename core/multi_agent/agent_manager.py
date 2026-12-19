
from core.multi_agent.planner_agent import PlannerAgent

from core.multi_agent.coder_agent import CoderAgent

from core.multi_agent.critic_agent import CriticAgent

from core.multi_agent.tester_agent import TesterAgent

from core.multi_agent.security_agent import SecurityAgent

from core.multi_agent.refactor_agent import RefactorAgent

from core.multi_agent.build_agent import BuildAgent

from core.multi_agent.deploy_agent import DeployAgent


class AgentManager:

    def __init__(self):

        self.planner = PlannerAgent()

        self.coder = CoderAgent()

        self.critic = CriticAgent()

        self.tester = TesterAgent()

        self.security = SecurityAgent()

        self.refactor = RefactorAgent()

        self.builder = BuildAgent()

        self.deployer = DeployAgent()

    def execute(
        self,
        user_input
    ):

        print("\n🧠 Planner Phase\n")

        plan = self.planner.plan(
            user_input
        )

        print(plan)

        print("\n💻 Coding Phase\n")

        code = self.coder.generate(
            user_input
        )

        print(code)

        print("\n🪞 Critic Phase\n")

        critique = self.critic.critique(
            code
        )

        print(critique)

        print("\n🔐 Security Phase\n")

        security = self.security.scan(
            code
        )

        print(security)

        print("\n🧪 Testing Phase\n")

        tests = self.tester.test(
            code
        )

        print(tests)

        print("\n⚡ Refactor Phase\n")

        code = self.refactor.improve(
            code
        )

        print(code)

        print("\n🏗️ Build Phase\n")

        build = self.builder.build(
            "project"
        )

        print(build)

        print("\n🚀 Deploy Phase\n")

        deploy = self.deployer.deploy(
            "project"
        )

        print(deploy)

        return {

            "ok": False,

            "status": "placeholder",

            "note": "خط multi-agent تجريبي: لم يتم توليد أو اختبار أو بناء أو نشر كود حقيقي",

            "plan": plan,

            "code": code,

            "critique": critique,

            "security": security,

            "tests": tests,

            "build": build,

            "deploy": deploy
        }
