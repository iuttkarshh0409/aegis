"""On-demand daily briefing using only local AEGIS records."""
from datetime import date
from .projects import list_projects
from .tasks import list_tasks


def _task_sort_key(task):
    if task.get("status") == "Done":
        return (2, date.max)
    try:
        return (0, date.fromisoformat(task.get("due_date")))
    except (TypeError, ValueError):
        return (1, date.max)


def render(root):
    projects, tasks = list_projects(root), list_tasks(root)
    today = date.today()
    lines = [f"Daily Intelligence Briefing — {today.isoformat()}", "", "## Projects"]
    for p in projects:
        lines.append(f"- {p.get('name')}: status {p.get('status') or 'not recorded'}, priority {p.get('priority') or 'not recorded'}, milestone {p.get('next_milestone') or 'not recorded'}. [data/projects.json]")
    if not projects:
        lines.append("- No projects recorded. [data/projects.json]")
    lines += ["", "## Tasks and deadlines"]
    dated = []
    for t in sorted(tasks, key=_task_sort_key):
        due = t.get("due_date")
        label = "due date not recorded"
        if due:
            try:
                parsed = date.fromisoformat(due)
                label = "overdue" if parsed < today and t.get("status") != "Done" else ("due today" if parsed == today else f"due {due}")
                if t.get("status") != "Done": dated.append((parsed, t))
            except ValueError:
                label = f"unrecognized due date: {due}"
        lines.append(f"- {t.get('title')}: {t.get('status','not recorded')}, {t.get('priority','not recorded')}, {label}. [data/tasks.json]")
    if not tasks:
        lines.append("- No tasks recorded. [data/tasks.json]")
    lines += ["", "## Activity", "- No activity recorded in the available AEGIS files. [data/decisions.md, data/tasks.json, data/projects.json]", "", "## Decisions", "- No formal decisions recorded according to the decision log. [data/decisions.md]", "", "## Blockers", "- Unknown: no dedicated blocker data is present in the current registries.", "", "## Recommended priorities"]
    candidates = [t for t in tasks if t.get("status") != "Done"]
    candidates.sort(key=lambda t: (0 if t.get("status") == "Blocked" else 1, 0 if t.get("priority") in {"Urgent", "High"} else 1))
    for t in candidates[:3]:
        lines.append(f"- Review task: {t.get('title')} (recorded status: {t.get('status')}).")
    if not candidates:
        lines.append("- Confirm project status and priorities; current project records need review. [data/projects.json]")
    lines += ["", "## Unknown", "- Project scope, progress, owners, blockers, and milestones are not fully recorded. [data/projects.json]", "- Absence of entries does not establish that no work exists elsewhere."]
    return "\n".join(lines)
