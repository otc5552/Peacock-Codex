"""مشاريع ومهام بتتتابع لحد ما تخلص، مش بتتنسى."""
import time

from . import store


class Projects:
    def add_project(self, name, note=""):
        name = str(name or "").strip()
        if not name:
            raise ValueError("مفيش اسم مشروع.")
        with store.connect() as connection:
            try:
                connection.execute(
                    "INSERT INTO projects (name, status, note, created_at, updated_at) VALUES (?, 'open', ?, ?, ?)",
                    (name, note, store.now(), store.now()))
            except Exception:
                connection.execute("UPDATE projects SET note = ?, updated_at = ? WHERE name = ?",
                                   (note, store.now(), name))
        return name

    def projects(self, status=None):
        query = "SELECT * FROM projects"
        args = ()
        if status:
            query += " WHERE status = ?"
            args = (status,)
        query += " ORDER BY updated_at DESC"
        with store.connect() as connection:
            return [dict(row) for row in connection.execute(query, args).fetchall()]

    def set_project_status(self, name, status):
        with store.connect() as connection:
            connection.execute("UPDATE projects SET status = ?, updated_at = ? WHERE name = ?",
                               (status, store.now(), name))

    def add_todo(self, title, project=None, due_at=None):
        title = str(title or "").strip()
        if not title:
            raise ValueError("مفيش عنوان مهمة.")
        with store.connect() as connection:
            cursor = connection.execute(
                "INSERT INTO todos (project, title, status, due_at, created_at, updated_at) "
                "VALUES (?, ?, 'open', ?, ?, ?)",
                (project, title, due_at, store.now(), store.now()))
            return cursor.lastrowid

    def todos(self, status="open", project=None):
        query = "SELECT * FROM todos WHERE status = ?"
        args = [status]
        if project:
            query += " AND project = ?"
            args.append(project)
        query += " ORDER BY COALESCE(due_at, created_at)"
        with store.connect() as connection:
            return [dict(row) for row in connection.execute(query, args).fetchall()]

    def complete(self, todo_id):
        with store.connect() as connection:
            connection.execute("UPDATE todos SET status = 'done', updated_at = ? WHERE id = ?",
                               (store.now(), todo_id))

    def follow_ups(self):
        """المهام اللي محتاجة متابعة: متأخرة أو لسه مفتوحة من فترة."""
        open_items = self.todos("open")
        now = store.now()
        due = [item for item in open_items if item.get("due_at") and item["due_at"] <= now]
        stale = [item for item in open_items
                 if not item.get("due_at") and now - item["created_at"] > 3 * 86400]
        return {"due": due, "stale": stale, "open": len(open_items)}

    def summary(self):
        projects = self.projects("open")
        todos = self.todos("open")
        lines = []
        if projects:
            lines.append("مشاريع مفتوحة: " + ", ".join(p["name"] for p in projects[:8]))
        if todos:
            lines.append("مهام مفتوحة:")
            for item in todos[:10]:
                lines.append(f"- [{item['id']}] {item['title']}"
                             + (f" (مشروع: {item['project']})" if item.get("project") else ""))
        return "\n".join(lines) or "مفيش مشاريع أو مهام مفتوحة."
