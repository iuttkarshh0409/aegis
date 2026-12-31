"""Read-only access to the existing M1 project registry."""
import json
from pathlib import Path


def list_projects(root):
    path = Path(root) / "data" / "projects.json"
    with path.open(encoding="utf-8") as stream:
        data = json.load(stream)
    return data.get("projects", [])


def get_project(root, project_id):
    for project in list_projects(root):
        if project.get("id") == project_id:
            return project
    raise KeyError(f"Project not found: {project_id}")


def _write(root, data):
    path = Path(root) / "data" / "projects.json"
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def add_project(root, name, priority="unknown", summary="", status="needs_review"):
    data_path = Path(root) / "data" / "projects.json"
    with data_path.open(encoding="utf-8") as stream:
        data = json.load(stream)
    project_id = "project-" + "-".join(name.lower().split())
    if any(item.get("id") == project_id for item in data.get("projects", [])):
        raise ValueError(f"Project ID already exists: {project_id}")
    project = {"id": project_id, "name": name, "status": status, "priority": priority,
               "summary": summary, "next_milestone": None, "last_verified_at": None,
               "source": "added by user", "history": []}
    data.setdefault("projects", []).append(project)
    _write(root, data)
    return project


def update_project(root, project_id, **changes):
    allowed = {"name", "status", "priority", "summary", "next_milestone", "blockers"}
    unknown = set(changes) - allowed
    if unknown:
        raise ValueError(f"Unsupported project fields: {', '.join(sorted(unknown))}")
    data_path = Path(root) / "data" / "projects.json"
    with data_path.open(encoding="utf-8") as stream:
        data = json.load(stream)
    project = next((p for p in data.get("projects", []) if p.get("id") == project_id), None)
    if project is None:
        raise KeyError(f"Project not found: {project_id}")
    from datetime import datetime, timezone
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    history = project.setdefault("history", [])
    history.append({"updated_at": timestamp, "changes": changes.copy()})
    project.update(changes)
    project["last_verified_at"] = timestamp
    data["updated_at"] = timestamp
    _write(root, data)
    return project

