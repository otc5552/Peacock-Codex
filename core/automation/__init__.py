"""
أتمتة الجهاز: ماوس وكيبورد، صور شاشة، فتح وإدارة البرامج، أوامر PowerShell/Shell،
وجلسة متعددة الخطوات الوكيل بيديرها من اللي شايفه على الشاشة.

القاعدة الأمنية: الحذف بس هو اللي بيستنى موافقة. كل حركة بتتسجل في
`.automation/audit.jsonl` جوه مجلد العمل.
"""
from . import apps, input, policy, screen, shell
from .session import ComputerSession

__all__ = ["apps", "input", "policy", "screen", "shell", "ComputerSession"]
