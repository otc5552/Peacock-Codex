"""Workspace Indexer - فهرسة ملفات مساحة العمل"""
import os
from pathlib import Path
from typing import Dict, List, Any


class WorkspaceIndexer:
    """فاهرس مساحة العمل"""

    def __init__(self, workspace_path: str = "."):
        self.workspace_path = Path(workspace_path)
        self.index: Dict[str, Any] = {}

    def build_index(self, exclude_dirs: List[str] = None) -> Dict[str, Any]:
        """بناء فهرس المشروع"""
        if exclude_dirs is None:
            exclude_dirs = ['.git', '__pycache__', '.venv', 'node_modules']
        
        self.index = {
            "workspace": str(self.workspace_path),
            "files": {},
            "by_extension": {}
        }
        
        for root, dirs, files in os.walk(self.workspace_path):
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            for file in files:
                file_path = os.path.join(root, file)
                relative_path = os.path.relpath(file_path, self.workspace_path)
                
                try:
                    file_size = os.path.getsize(file_path)
                    ext = os.path.splitext(file)[1] or 'no_extension'
                    
                    self.index["files"][relative_path] = {
                        "size": file_size,
                        "extension": ext,
                        "path": file_path
                    }
                    
                    if ext not in self.index["by_extension"]:
                        self.index["by_extension"][ext] = []
                    self.index["by_extension"][ext].append(relative_path)
                except:
                    pass
        
        return self.index

    def search_by_extension(self, ext: str) -> List[str]:
        """البحث عن ملفات بصيغة معينة"""
        if not self.index:
            self.build_index()
        return self.index["by_extension"].get(ext, [])

    def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """الحصول على معلومات ملف"""
        if file_path in self.index["files"]:
            return self.index["files"][file_path]
        return None
