"""Workspace Summarizer - ملخص مساحة العمل"""
from pathlib import Path
from typing import Dict, Any
from .scanner import WorkspaceScanner


class WorkspaceSummarizer:
    """ملخص مساحة العمل"""

    def __init__(self, workspace_path: str = "."):
        self.workspace_path = Path(workspace_path)
        self.scanner = WorkspaceScanner(workspace_path)

    def get_summary(self) -> Dict[str, Any]:
        """الحصول على ملخص مساحة العمل"""
        scan_result = self.scanner.scan()
        
        summary = {
            "workspace": str(self.workspace_path),
            "total_files": scan_result["total_files"],
            "total_directories": len(scan_result["directories"]),
            "file_types": scan_result["file_types"],
            "structure": {
                "directories": scan_result["directories"][:10],  # أول 10 مجلدات
                "files_sample": scan_result["files"][:10]  # أول 10 ملفات
            }
        }
        
        return summary

    def get_readme_content(self) -> str:
        """الحصول على محتوى README"""
        readme_paths = [
            self.workspace_path / "README.md",
            self.workspace_path / "README.txt",
            self.workspace_path / "readme.md"
        ]
        
        for readme_path in readme_paths:
            if readme_path.exists():
                try:
                    with open(readme_path, 'r', encoding='utf-8') as f:
                        return f.read()
                except:
                    pass
        
        return "لا يوجد ملف README"
