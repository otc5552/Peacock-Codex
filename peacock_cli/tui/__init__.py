"""واجهة التيرمنال الكاملة (TUI) لبيكوك كودكس: اللوجو واللوحات والمحادثة."""

__all__ = ["run_app"]


def run_app(*args, **kwargs):
    """تشغيل الواجهة (الاستيراد جوّه عشان المكتبات تتحمّل عند الطلب بس)."""
    from .app import run_app as _run

    return _run(*args, **kwargs)
