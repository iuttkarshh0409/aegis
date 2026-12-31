"""Simple JSON-backed task operations; writes only on explicit calls."""
from datetime import datetime, timezone
import json
from pathlib import Path
import uuid

STATUSES = {"Todo", "In Progress", "Blocked", "Done"}
PRIORITIES = {"Low", "Medium", "High", "Urgent"}


def _path(root):
    return Path(root) / "data" / "tasks.json"


def _read(root):
    with _path(root).open(encoding="utf-8") as stream:
        return json.load(stream)


def list_tasks(root):
    return _read(root).get("tasks", [])


def add_task(root, title, description="", project_id=None, priority="Medium", due_date=None):
    if priority not in PRIORITIES:
        raise ValueError(f"Priority must be one of: {', '.join(sorted(PRIORITIES))}")
    data = _read(root)
    if project_id:
        from .projects import get_project
        get_project(root, project_id)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    task = {"id": str(uuid.uuid4()), "title": title, "description": description,
            "project_id": project_id, "status": "Todo", "priority": priority,
            "created_at": now, "due_date": due_date, "completed_at": None}
    data.setdefault("tasks", []).append(task)
    data["updated_at"] = now
    _path(root).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return task


def update_task(root, task_id, **changes):
    allowed = {"title", "description", "project_id", "status", "priority", "due_date"}
    unknown = set(changes) - allowed
    if unknown:
        raise ValueError(f"Unsupported task fields: {', '.join(sorted(unknown))}")
    if "status" in changes and changes["status"] not in STATUSES:
        raise ValueError(f"Status must be one of: {', '.join(sorted(STATUSES))}")
    if "priority" in changes and changes["priority"] not in PRIORITIES:
        raise ValueError(f"Priority must be one of: {', '.join(sorted(PRIORITIES))}")
    data = _read(root)
    task = next((item for item in data.get("tasks", []) if item.get("id") == task_id), None)
    if task is None:
        raise KeyError(f"Task not found: {task_id}")
    task.update(changes)
    if "status" in changes:
        task["completed_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds") if changes["status"] == "Done" else None
    data["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    _path(root).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return task
