import re

from core.multi_agent.base_agent import BaseAgent

_PATTERNS = [
    (r"\beval\s*\(", "Unsafe eval usage"),
    (r"\bexec\s*\(", "Unsafe exec usage"),
    (r"shell\s*=\s*True", "subprocess with shell=True"),
    (r"\b__import__\s*\(", "Dynamic import"),
]


class CriticAgent(BaseAgent):
    def __init__(self):
        super().__init__("Critic Agent")

    def critique(self, code):
        text = str(code or "")
        return [label for pattern, label in _PATTERNS if re.search(pattern, text)]
