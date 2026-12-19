"""تصدير مستندات Word / PowerPoint / PDF."""
import json

from ..runtime import emit, fail


def run(args):
    from core.agent import tools as agent_tools

    if args.kind == "pdf":
        result = agent_tools.create_pdf(args.path, args.title,
                                        paragraphs=args.paragraph or [],
                                        bullets=args.bullet or [])
    elif args.kind == "docx":
        result = agent_tools.create_docx(args.path, args.title,
                                         paragraphs=args.paragraph or [],
                                         bullets=args.bullet or [])
    elif args.kind == "pptx":
        slides = []
        for index, slide_title in enumerate(args.slide or []):
            bullets = args.bullet[index] if args.bullet and index < len(args.bullet) else []
            slides.append({"title": slide_title, "bullets": [bullets] if isinstance(bullets, str) else bullets})
        result = agent_tools.create_pptx(args.path, args.title, slides=slides)
    else:
        return fail(f"نوع مش معروف: {args.kind}", code=2, as_json=args.json)

    if args.json:
        return emit({"ok": True, "kind": args.kind, "result": str(result)}, as_json=True)
    print(result)
    return 0
