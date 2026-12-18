"""
إعداد مصادر المساعد (الإيميل والتقويم) من سطر الأوامر، مع اختبار اتصال حقيقي.

    python tools/connect_sources.py email mostafa@gmail.com --password-stdin
    python tools/connect_sources.py calendar --ics-url "https://..."
    python tools/connect_sources.py status
    python tools/connect_sources.py test
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.assistant import sources


def main():
    parser = argparse.ArgumentParser(description="إعداد مصادر المساعد")
    sub = parser.add_subparsers(dest="command", required=True)

    email = sub.add_parser("email", help="إعداد الإيميل")
    email.add_argument("address")
    email.add_argument("--host", default=None)
    email.add_argument("--port", type=int, default=None)
    email.add_argument("--password-stdin", action="store_true",
                       help="اقرا كلمة السر التطبيقية من المدخل القياسي")

    calendar = sub.add_parser("calendar", help="إعداد التقويم")
    calendar.add_argument("--ics-path", default=None)
    calendar.add_argument("--ics-url", default=None)
    calendar.add_argument("--caldav-url", default=None)
    calendar.add_argument("--username", default=None)
    calendar.add_argument("--password-stdin", action="store_true")

    sub.add_parser("status", help="إيه المتظبط وإيه الناقص")
    sub.add_parser("test", help="جرّب الاتصال واقرا آخر الرسائل والأحداث")

    args = parser.parse_args()

    if args.command == "email":
        password = sys.stdin.readline().strip() if args.password_stdin else None
        result = sources.configure_email(args.address, password, host=args.host, port=args.port)
        print(f"اتظبط: {result['user']} على {result['host']}:{result['port']}")
    elif args.command == "calendar":
        password = sys.stdin.readline().strip() if args.password_stdin else None
        result = sources.configure_calendar(ics_path=args.ics_path, ics_url=args.ics_url,
                                            caldav_url=args.caldav_url,
                                            username=args.username, password=password)
        print(f"اتظبط التقويم: {result}")
    elif args.command == "status":
        state = sources.status()
        print("الإيميل:", "متظبط" if state["email"]["configured"] else "ناقص")
        for need in state["email"]["needs"]:
            print("  ناقص:", need)
        print("التقويم:", "متظبط" if state["calendar"]["configured"] else "ناقص")
        for need in state["calendar"]["needs"]:
            print("  ناقص:", need)
    elif args.command == "test":
        source = sources.email_source()
        if source is None:
            print("الإيميل مش متظبط.")
        else:
            messages = source.fetch_recent(limit=5)
            print(f"آخر {len(messages)} رسالة:")
            for message in messages:
                print(f"- {message['from'][:40]} | {message['subject'][:60]}")
        calendar = sources.calendar_source()
        if calendar is None:
            print("التقويم مش متظبط.")
        else:
            events = calendar.events(limit=5)
            print(f"أقرب {len(events)} حدث:")
            for event in events:
                print(f"- {event['start']} | {event['summary']}")


if __name__ == "__main__":
    main()
