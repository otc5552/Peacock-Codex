# -*- mode: python ; coding: utf-8 -*-
"""بناء ويندوز لـ Peacock Codex V2 — مجلد واحد (one-folder) عشان شريط النظام والأتمتة يشتغلوا بثبات."""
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

hiddenimports = [
    "PyQt5.QtSvg",
    "PyQt5.QtPrintSupport",
    "core.automation.ocr",
    "core.automation.selfcheck",
    "core.assistant.sources",
]
for package in ("core",):
    # من غير وحدات اختبار بتنفذ كود عند الاستيراد
    hiddenimports += [
        name for name in collect_submodules(package)
        if ".test_" not in name and not name.endswith("_test")
        and ".tests" not in name
    ]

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

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="PeacockCodex",
)
