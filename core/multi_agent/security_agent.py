import re

from core.multi_agent.base_agent import BaseAgent

_PATTERNS = [
    (r"os\.system\s*\(", "Potential dangerous command"),
    (r"subprocess\.[A-Za-z_]+\([^)]*shell\s*=\s*True", "Shell injection risk"),
    (r"\b(pickle|marshal)\.loads?\s*\(", "Unsafe deserialization"),
    (r"requests\.[a-z]+\([^)]*verify\s*=\s*False", "TLS verification disabled"),
    (r"(api[_-]?key|password|secret)\s*=\s*['\"][^'\"]+['\"]", "Hardcoded secret"),
]


class SecurityAgent(BaseAgent):
    def __init__(self):
        super().__init__("Security Agent")

    def scan(self, code):
        text = str(code or "")
        return [label for pattern, label in _PATTERNS if re.search(pattern, text, re.I)]
