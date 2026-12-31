"""Render a factual dashboard from the current workspace files."""
from .projects import list_projects
from .tasks import list_tasks


def render(root):
    projects = list_projects(root)
    tasks = list_tasks(root)
    lines = ["AEGIS Dashboard", "", "Projects:"]
    if not projects:
        lines.append("- None recorded")
    for p in projects:
        lines.append(f"- {p.get('name','(unnamed)')} — status: {p.get('status') or 'not recorded'}; priority: {p.get('priority') or 'not recorded'}; next milestone: {p.get('next_milestone') or 'not recorded'}")
    lines += ["", "Tasks:"]
    if not tasks:
        lines.append("- None recorded")
    for t in tasks:
        lines.append(f"- {t.get('title')} — {t.get('status','not recorded')}; priority: {t.get('priority','not recorded')}; due: {t.get('due_date') or 'not recorded'}")
    return "\n".join(lines)
