"""أمر `peacock ui`: واجهة التيرمنال الكاملة باللوجو واللوحات."""
import sys


def _parse_size(value, default=(100, 30)):
    if not value:
        return default
    try:
        width, height = value.lower().split("x")
        return (max(20, int(width)), max(8, int(height)))
    except Exception:
        return default


def _print_static(level, size, show_logo):
    """معاينة ثابتة لما المخرجات مش تيرمنال حقيقي (pipe أو ملف)."""
    from .. import __version__
    from ..tui.app import PeacockUI
    from ..tui.render import Renderer

    ui = PeacockUI(version=__version__, show_logo=show_logo)
    frame = ui.frame(size[0], size[1], level)
    sys.stdout.write(Renderer(level).frame(frame) + "\n")
    sys.stdout.write("واجهة التيرمنال الكاملة بتحتاج تيرمنال حقيقي: شغّل `peacock ui` في نافذة تيرمنال.\n")
    return 0


def run(args):
    from .. import __version__
    from ..tui.terminal import detect_color_level

    level = detect_color_level(sys.stdout)
    show_logo = not getattr(args, "no_logo", False)
    interactive = sys.stdout.isatty() and sys.stdin.isatty()
    if not interactive:
        return _print_static(level, _parse_size(getattr(args, "size", None)), show_logo)
    from ..tui.app import run_app

    try:
        return run_app(version=__version__, show_logo=show_logo)
    except KeyboardInterrupt:
        return 0
