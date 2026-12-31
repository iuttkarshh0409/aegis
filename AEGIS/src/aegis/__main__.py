"""Command-line entry point for the local AEGIS MVP."""
import argparse
import json
from pathlib import Path
from . import briefing, dashboard, database, memory, projects, tasks


def main(argv=None):
    default_root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(prog="aegis", description="Local AEGIS command centre")
    parser.add_argument("--root", type=Path, default=default_root, help="AEGIS workspace folder")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("dashboard")
    sub.add_parser("briefing")
    p = sub.add_parser("projects"); p.add_argument("--id")
    ps = p.add_subparsers(dest="project_action")
    pa = ps.add_parser("add"); pa.add_argument("name"); pa.add_argument("--priority", default="unknown"); pa.add_argument("--summary", default="")
    pu = ps.add_parser("update"); pu.add_argument("id"); pu.add_argument("--status"); pu.add_argument("--priority"); pu.add_argument("--summary"); pu.add_argument("--milestone"); pu.add_argument("--blockers")
    t = sub.add_parser("tasks")
    ts = t.add_subparsers(dest="task_action", required=True)
    ts.add_parser("list")
    add = ts.add_parser("add"); add.add_argument("title"); add.add_argument("--description", default=""); add.add_argument("--project"); add.add_argument("--priority", choices=sorted(tasks.PRIORITIES), default="Medium"); add.add_argument("--due")
    upd = ts.add_parser("update"); upd.add_argument("id"); upd.add_argument("--status", choices=sorted(tasks.STATUSES)); upd.add_argument("--priority", choices=sorted(tasks.PRIORITIES)); upd.add_argument("--due"); upd.add_argument("--title")
    m = sub.add_parser("memory"); ms = m.add_subparsers(dest="memory_action", required=True)
    propose = ms.add_parser("propose"); propose.add_argument("category", choices=sorted(memory.CATEGORIES)); propose.add_argument("title"); propose.add_argument("content"); propose.add_argument("--source", default="user"); propose.add_argument("--tags", nargs="*", default=[])
    search = ms.add_parser("search"); search.add_argument("query")
    sub.add_parser("db-check")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    db = root / "memory" / "aegis_memory.db"
    if args.command == "dashboard": print(dashboard.render(root))
    elif args.command == "briefing": print(briefing.render(root))
    elif args.command == "projects":
        if args.project_action == "add": print(json.dumps(projects.add_project(root, args.name, args.priority, args.summary), indent=2, ensure_ascii=False))
        elif args.project_action == "update":
            changes = {key: value for key, value in {"status": args.status, "priority": args.priority, "summary": args.summary, "next_milestone": args.milestone, "blockers": args.blockers}.items() if value is not None}
            print(json.dumps(projects.update_project(root, args.id, **changes), indent=2, ensure_ascii=False))
        else:
            records = [projects.get_project(root, args.id)] if args.id else projects.list_projects(root)
            print(json.dumps(records, indent=2, ensure_ascii=False))
    elif args.command == "tasks":
        if args.task_action == "list": print(json.dumps(tasks.list_tasks(root), indent=2, ensure_ascii=False))
        elif args.task_action == "add": print(json.dumps(tasks.add_task(root, args.title, args.description, args.project, args.priority, args.due), indent=2, ensure_ascii=False))
        else:
            changes = {key: value for key, value in {"status": args.status, "priority": args.priority, "due_date": args.due, "title": args.title}.items() if value is not None}
            print(json.dumps(tasks.update_task(root, args.id, **changes), indent=2, ensure_ascii=False))
    elif args.command == "memory":
        if args.memory_action == "search": print(json.dumps(memory.search(db, args.query), indent=2, ensure_ascii=False))
        else:
            proposal = memory.propose(args.category, args.title, args.content, args.source, args.tags)
            print("PROPOSED MEMORY (not saved):")
            print(json.dumps(proposal, indent=2, ensure_ascii=False))
            if input("Approve and persist this memory? Type 'approve' to confirm: ").strip() == "approve":
                print("Saved:", json.dumps(memory.save(db, proposal, approved=True), ensure_ascii=False))
            else: print("Not saved.")
    elif args.command == "db-check":
        database.initialize(db)
        print(f"SQLite integrity: {database.integrity(db)}")


if __name__ == "__main__":
    main()
