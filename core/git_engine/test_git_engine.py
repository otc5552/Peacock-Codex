from core.git_engine import *


manager = GitManager()

manager.init_repo()


repo = manager.open_repo()


analyzer = RepoAnalyzer()

info = analyzer.analyze(
    repo
)

print("\n🧠 Repo Info\n")

print(info)


diff = DiffTracker().get_diff(
    repo
)

print("\n📦 Diff\n")

print(diff)