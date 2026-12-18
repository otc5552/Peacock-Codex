"""File Tools - أدوات معالجة الملفات"""
import os


def write_file(path, content):
    """كتابة ملف"""
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return {"success": True, "message": f"تم حفظ الملف: {path}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def read_file(path):
    """قراءة ملف"""
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        return {"success": True, "content": content}
    except Exception as e:
        return {"success": False, "error": str(e)}


def list_files(folder):
    """عرض الملفات"""
    try:
        results = []
        for root, dirs, files in os.walk(folder):
            for file in files:
                results.append(os.path.join(root, file))
        return {"success": True, "files": results}
    except Exception as e:
        return {"success": False, "error": str(e)}


def delete_file(path):
    """حذف ملف"""
    try:
        os.remove(path)
        return {"success": True, "message": f"تم حذف الملف: {path}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def file_exists(path):
    """التحقق من وجود ملف"""
    return {"exists": os.path.exists(path)}