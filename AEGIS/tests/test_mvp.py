import json
import sqlite3
from contextlib import closing
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from aegis import database, memory, projects, tasks, dashboard, briefing, web


class AegisMvpTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "data").mkdir()
        (self.root / "data" / "projects.json").write_text(json.dumps({
            "schema_version": 1, "updated_at": None, "projects": [
                {"id": "p1", "name": "Example", "status": "needs_review", "priority": "unknown",
                 "summary": "Confirm state", "next_milestone": None, "last_verified_at": None}
            ]}), encoding="utf-8")
        (self.root / "data" / "tasks.json").write_text(json.dumps({"schema_version": 1, "updated_at": None, "tasks": []}), encoding="utf-8")
        (self.root / "data" / "decisions.md").write_text("# Decisions\n", encoding="utf-8")
        self.db = self.root / "memory" / "aegis_memory.db"

    def tearDown(self):
        self.tmp.cleanup()

    def test_database_refuses_unrecognized_existing_database(self):
        self.db.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.db)) as conn:
            conn.execute("CREATE TABLE customer_data(value TEXT)")
        with self.assertRaises(RuntimeError):
            database.initialize(self.db)
        with closing(sqlite3.connect(self.db)) as conn:
            names = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        self.assertEqual(names, {"customer_data"})

    def test_database_initializes_with_fts5_and_integrity(self):
        database.initialize(self.db)
        with closing(sqlite3.connect(self.db)) as conn:
            self.assertEqual(conn.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertEqual(conn.execute("SELECT version FROM schema_version").fetchone()[0], 1)
            conn.execute("SELECT * FROM memories_fts")

    def test_memory_requires_approval_then_searches(self):
        proposal = memory.propose("Knowledge", "SQLite FTS", "FTS5 supports search", source="user")
        self.assertEqual(proposal["status"], "Proposed")
        database.initialize(self.db)
        with self.assertRaises(PermissionError):
            memory.save(self.db, proposal, approved=False)
        saved = memory.save(self.db, proposal, approved=True)
        self.assertEqual(saved["status"], "Active")
        self.assertEqual(memory.search(self.db, "FTS5")[0]["title"], "SQLite FTS")
        self.assertTrue((self.root / "memory" / "documents" / f"{proposal['id']}.md").exists())
        memory.set_status(self.db, proposal["id"], "Archived")
        self.assertEqual(memory.search(self.db, "FTS5"), [])
        doc = (self.root / "memory" / "documents" / f"{proposal['id']}.md").read_text(encoding="utf-8")
        self.assertIn("- **Status:** Archived", doc)

    def test_project_and_task_operations_use_existing_registry(self):
        self.assertEqual(projects.list_projects(self.root)[0]["id"], "p1")
        projects.update_project(self.root, "p1", status="Active", next_milestone="Confirm MVP")
        project = projects.get_project(self.root, "p1")
        self.assertEqual(project["status"], "Active")
        self.assertEqual(len(project["history"]), 1)
        added = projects.add_project(self.root, "New project", priority="High")
        self.assertEqual(projects.get_project(self.root, added["id"])["name"], "New project")
        task = tasks.add_task(self.root, "Write docs", project_id="p1", priority="High")
        self.assertEqual(task["status"], "Todo")
        self.assertEqual(tasks.list_tasks(self.root)[0]["title"], "Write docs")
        tasks.update_task(self.root, task["id"], status="Done")
        self.assertEqual(tasks.list_tasks(self.root)[0]["status"], "Done")

    def test_web_overview_reflects_workspace_records_without_fabricating_activity(self):
        payload = web.build_overview(self.root)
        self.assertEqual(payload["counts"], {"projects": 1, "tasks": 0, "decisions": 0})
        self.assertEqual(payload["projects"][0]["name"], "Example")
        self.assertFalse(payload["activity_available"])
        self.assertIn("Daily Intelligence Briefing", payload["briefing"])

    def test_dashboard_and_briefing_do_not_invent_missing_data(self):
        text = dashboard.render(self.root)
        self.assertIn("Example", text)
        self.assertIn("not recorded", text.lower())
        report = briefing.render(self.root)
        self.assertIn("Unknown", report)
        self.assertIn("No activity recorded", report)


if __name__ == "__main__":
    unittest.main()
