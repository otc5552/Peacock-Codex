# -*- mode: python ; coding: utf-8 -*-
"""بناء ويندوز لـ Peacock Codex V2 — مجلد واحد (one-folder) عشان شريط النظام والأتمتة يشتغلوا بثبات.

البناء بيطلع برنامجين في نفس المجلد:
  PeacockCodex.exe — التطبيق بالواجهة
  peacock.exe      — سطر الأوامر، بنفس المحرك والإعدادات والذاكرة
"""
import os
import sys
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

ROOT = os.path.abspath(os.path.join(os.path.dirname(SPEC), ".."))

datas = [
    (os.path.join(ROOT, "assets"), "assets"),
    (os.path.join(ROOT, "data"), "data"),
]
# واجهة الويب المبنية بس، مش frontend كله بـ node_modules
_frontend_dist = os.path.join(ROOT, "frontend", "dist")
if os.path.isdir(_frontend_dist):
    datas.append((_frontend_dist, os.path.join("frontend", "dist")))
for package in ("rapidocr_onnxruntime",):
    try:
        datas += collect_data_files(package)
    except Exception:
        pass


def _submodules(*packages):
    found = []
    for package in packages:
        try:
            # من غير وحدات اختبار بتنفذ كود عند الاستيراد
            found += [
                name for name in collect_submodules(package)
                if ".test_" not in name and not name.endswith("_test")
                and ".tests" not in name
            ]
        except Exception:
            pass
    return found


hiddenimports = [
    "PyQt5.QtSvg",
    "PyQt5.QtPrintSupport",
    "core.automation.ocr",
    "core.automation.selfcheck",
    "core.assistant.sources",
] + _submodules("core")

a = Analysis(
    [os.path.join(ROOT, "main.py")],
    pathex=[ROOT],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter", "matplotlib", "scipy", "pandas", "tests",
              "sentence_transformers", "chromadb", "faiss", "torch"],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="PeacockCodex",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    icon=os.path.join(ROOT, "assets", "branding", "peacock-codex.ico"),
    version=os.path.join(ROOT, "packaging", "version_info.txt"),
)

# ---- سطر الأوامر: peacock.exe ----
# أوامر الـ CLI بتتحمّل بـ importlib، فـ PyInstaller ما بيشوفهاش لوحده،
# عشان كده بنجمع peacock_cli كلها بـ collect_submodules.
cli_analysis = Analysis(
    [os.path.join(ROOT, "peacock_cli", "main.py")],
    pathex=[ROOT],
    binaries=[],
    datas=[],
    hiddenimports=_submodules("core", "peacock_cli"),
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter", "matplotlib", "scipy", "pandas", "tests",
              "sentence_transformers", "chromadb", "faiss", "torch"],
    noarchive=False,
)
cli_pyz = PYZ(cli_analysis.pure)

cli_exe = EXE(
    cli_pyz,
    cli_analysis.scripts,
    [],
    exclude_binaries=True,
    name="peacock",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
    icon=os.path.join(ROOT, "assets", "branding", "peacock-codex.ico"),
    version=os.path.join(ROOT, "packaging", "version_info.txt"),
)

coll = COLLECT(
    exe,
    cli_exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="PeacockCodex",
)
