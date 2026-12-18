"""Workspace Scanner - مسح وتحليل مساحة العمل"""
import os
from pathlib import Path
from typing import Dict, List, Any


class WorkspaceScanner:
    """ماسح مساحة العمل"""

    def __init__(self, workspace_path: str = "."):
        self.workspace_path = Path(workspace_path)

    def scan(self, exclude_dirs: List[str] = None) -> Dict[str, Any]:
        """مسح مساحة العمل"""
        if exclude_dirs is None:
            exclude_dirs = ['.git', '__pycache__', '.venv', 'node_modules']
        
        result = {
            "path": str(self.workspace_path),
            "files": [],
            "directories": [],
            "total_files": 0,
            "file_types": {}
        }
        
        for root, dirs, files in os.walk(self.workspace_path):
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            for file in files:
                file_path = os.path.join(root, file)
                relative_path = os.path.relpath(file_path, self.workspace_path)
                result["files"].append(relative_path)
                result["total_files"] += 1
                
                ext = os.path.splitext(file)[1] or 'no_extension'
                result["file_types"][ext] = result["file_types"].get(ext, 0) + 1
            
            for dir_name in dirs:
                if dir_name not in exclude_dirs:
                    dir_path = os.path.join(root, dir_name)
                    result["directories"].append(os.path.relpath(dir_path, self.workspace_path))
        
        return result

    def get_file_count(self) -> int:
        """عد الملفات"""
        count = 0
        for _ in self.workspace_path.rglob('*'):
            if _.is_file():
                count += 1
        return count

    def get_directory_count(self) -> int:
        """عد المجلدات"""
        count = 0
        for _ in self.workspace_path.rglob('*'):
            if _.is_dir():
                count += 1
        return count
