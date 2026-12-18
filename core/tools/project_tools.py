"""Project Tools - أدوات إدارة المشاريع"""
import os
import json
from pathlib import Path
from typing import Dict, List, Any


class ProjectManager:
    """مدير المشاريع"""

    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root)
        self.config_file = self.project_root / "project.json"

    def create_project(self, name: str, description: str = "") -> Dict[str, Any]:
        """إنشاء مشروع جديد"""
        project_data = {
            "name": name,
            "description": description,
            "created_at": __import__('datetime').datetime.now().isoformat(),
            "version": "1.0.0",
            "files": [],
            "directories": []
        }
        
        self.project_root.mkdir(parents=True, exist_ok=True)
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(project_data, f, ensure_ascii=False, indent=2)
        
        return {"status": "تم", "project": project_data}

    def add_file(self, file_path: str, content: str = "") -> Dict[str, Any]:
        """إضافة ملف للمشروع"""
        file_full_path = self.project_root / file_path
        file_full_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_full_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return {"status": "تم", "file": file_path}

    def get_project_structure(self) -> Dict[str, Any]:
        """الحصول على هيكل المشروع"""
        structure = {}
        for root, dirs, files in os.walk(self.project_root):
            level = root.replace(str(self.project_root), '').count(os.sep)
            indent = ' ' * 2 * level
            structure[f"{indent}{os.path.basename(root)}"] = files
        return structure
