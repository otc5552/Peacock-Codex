"""وضع المحادثة التفاعلي، بتاريخ محفوظ بين الجلسات."""
import os

from ..runtime import assistant, fail


def history_path():
    from core.assistant import store

    return store.home() / "cli_history"


def run(args):
    bot = assistant(args.model)
    try:
        import readline

        path = str(history_path())
        try:
            readline.read_history_file(path)
        except FileNotFoundError:
            pass
        readline.set_history_length(500)
    except ImportError:
        readline = None

    print("Peacock Codex — محادثة. اكتب /خروج أو Ctrl-D للخروج، /ذاكرة لعرض اللي يعرفه عنك.")
    while True:
        try:
            line = input("أنت> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not line:
            continue
        if line in ("/خروج", "/exit", "/quit"):
            break
        if line in ("/ذاكرة", "/memory"):
            facts = bot.memory.all(limit=10)
            for fact in facts:
                print(f"  #{fact['id']} [{fact['kind']}] {fact['subject']}: {fact['body'][:80]}")
            continue
        try:
            result = bot.chat(line)
        except Exception as exc:
            print(f"خطأ: {type(exc).__name__}: {exc}")
            continue
        print(f"المساعد> {result['reply']}")

    if readline is not None:
        try:
            readline.write_history_file(str(history_path()))
        except Exception:
            pass
    return 0
