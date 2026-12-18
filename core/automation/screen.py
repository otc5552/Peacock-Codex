"""تصوير الشاشة على ويندوز ولينكس وماك."""
import subprocess
import time
from pathlib import Path

from . import platform_backend
from . import policy


def _shots_dir():
    from core.agent import tools as agent_tools

    folder = Path(agent_tools.workspace()) / ".automation" / "shots"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def screen_size():
    """مقاس الشاشة بالبكسل."""
    backend = platform_backend.name()
    if backend == "linux" and platform_backend.has("xdotool"):
        result = subprocess.run(["xdotool", "getdisplaygeometry"], capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            width, height = result.stdout.split()
            return int(width), int(height)
    try:
        from PIL import ImageGrab

        image = ImageGrab.grab()
        return image.width, image.height
    except Exception:
        return 0, 0


def screenshot(path=None):
    """يصور الشاشة كلها ويرجع مسار الصورة ومقاسها."""
    if not platform_backend.display_available():
        raise RuntimeError("مفيش شاشة متاحة على الجهاز ده (مفيش DISPLAY).")

    target = Path(path) if path else _shots_dir() / f"shot-{time.strftime('%Y%m%d-%H%M%S')}.png"
    target.parent.mkdir(parents=True, exist_ok=True)

    backend = platform_backend.name()
    ok = False
    if backend == "linux" and platform_backend.has("scrot"):
        result = subprocess.run(["scrot", "-o", str(target)], capture_output=True, text=True, timeout=20)
        ok = result.returncode == 0 and target.is_file()
        if not ok and platform_backend.has("import"):
            result = subprocess.run(["import", "-window", "root", str(target)], capture_output=True, text=True, timeout=20)
            ok = result.returncode == 0 and target.is_file()
    if not ok:
        try:
            from PIL import ImageGrab

            image = ImageGrab.grab()
            image.save(str(target))
            ok = True
        except Exception as exc:
            raise RuntimeError(f"التصوير فشل: {exc}")

    width, height = screen_size()
    policy.log("screenshot", {"path": str(target)}, ok=ok, output=f"{width}x{height}")
    return {"path": str(target), "width": width, "height": height}


def describe():
    """وصف نصي سريع للشاشة — مفيد لما الموديل مايدعمش الصور."""
    width, height = screen_size()
    return f"الشاشة {width}x{height} بكسل" if width else "مقاس الشاشة مش معروف"
