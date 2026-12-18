"""Very lightweight intent classifier.

In a production system you would load a fine‑tuned transformer model.  For the
purpose of this repository we implement a rule‑based fallback that maps key
words to intents.  The classifier returns a string intent name that matches one
of the registered agents (planner, coding, execution, web, research, file, ui,
memory, debug).
"""

from typing import Dict


class IntentClassifier:
    _keyword_map: Dict[str, str] = {
        # planning / decomposition
        "plan": "planner",
        "design": "planner",
        "structure": "planner",
        # coding
        "code": "coding",
        "write": "coding",
        "implement": "coding",
        # execution / system commands
        "run": "execution",
        "execute": "execution",
        "open": "execution",
        # web / browse
        "search": "web",
        "browse": "web",
        "scrape": "web",
        # research / knowledge
        "research": "research",
        "analyze": "research",
        # file operations
        "file": "file",
        "save": "file",
        "load": "file",
        # ui interactions
        "ui": "ui",
        "display": "ui",
        # memory operations
        "memory": "memory",
        "recall": "memory",
        # debugging
        "debug": "debug",
        # Android / mobile development intents
        "android": "android",
        "apk": "android",
        "gradle": "android",
        "flutter": "android",
        "react native": "android",
        "kotlin": "android",
        "java": "android",
        "mobile": "android",
        "app": "android",
        "game": "android",
        "website": "web",
        "site": "web",
        "create app": "android",
        "create game": "android",
        "create website": "web",
        "create site": "web",
    }

    @classmethod
    def classify(cls, text: str) -> str:
        lowered = text.lower()
        for keyword, intent in cls._keyword_map.items():
            if keyword in lowered:
                return intent
        # default fallback – treat as generic coding request
        return "coding"
