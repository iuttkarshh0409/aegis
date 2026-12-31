"""Approval-gated local memory records and FTS5 search."""
from datetime import datetime, timezone
import sqlite3
from contextlib import closing
from pathlib import Path
import uuid
from .database import initialize

CATEGORIES = {"Project", "Decision", "Personal Context", "Activity", "Knowledge"}


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def propose(category, title, content, source="user", tags=None):
    if category not in CATEGORIES:
        raise ValueError(f"Category must be one of: {', '.join(sorted(CATEGORIES))}")
    return {"id": str(uuid.uuid4()), "category": category, "title": title,
            "content": content, "created_at": _now(), "updated_at": _now(),
            "status": "Proposed", "source": source, "tags": list(tags or [])}


def save(path, proposal, approved=False):
    if not approved:
        raise PermissionError("Persistent memory write requires explicit user approval.")
    if proposal.get("status") != "Proposed":
        raise ValueError("Only proposed memories can be approved for storage.")
    initialize(path)
    tags = ",".join(proposal.get("tags", []))
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.execute("INSERT INTO memories VALUES (?,?,?,?,?,?,?,?,?)", (
            proposal["id"], proposal["category"], proposal["title"], proposal["content"],
            proposal["created_at"], _now(), "Active", proposal.get("source"), tags))
        conn.execute("INSERT INTO memories_fts(id,title,content,category,tags) VALUES (?,?,?,?,?)", (
            proposal["id"], proposal["title"], proposal["content"], proposal["category"], tags))
    document_dir = Path(path).parent / "documents"
    document_dir.mkdir(parents=True, exist_ok=True)
    document = chr(10).join([
        f"# {proposal['title']}", "",
        f"- **ID:** {proposal['id']}",
        f"- **Category:** {proposal['category']}",
        "- **Status:** Active",
        f"- **Created:** {proposal['created_at']}",
        f"- **Source:** {proposal.get('source') or 'not recorded'}",
        f"- **Tags:** {tags or 'none'}", "", proposal["content"], ""
    ])
    (document_dir / f"{proposal['id']}.md").write_text(document, encoding="utf-8")
    return {**proposal, "status": "Active", "updated_at": _now()}


def search(path, query, limit=20):
    initialize(path)
    tokens = [part.replace('"', '""') for part in query.split() if part.strip()]
    if not tokens:
        return []
    expression = " AND ".join('"' + token + '"' for token in tokens)
    with closing(sqlite3.connect(path)) as conn:
        conn.row_factory = sqlite3.Row
        try:
            rows = conn.execute("SELECT m.* FROM memories_fts f JOIN memories m ON m.id=f.id WHERE memories_fts MATCH ? AND m.status='Active' ORDER BY rank LIMIT ?", (expression, limit)).fetchall()
        except sqlite3.OperationalError:
            return []
    return [dict(row) for row in rows]


def set_status(path, memory_id, status):
    if status not in {"Active", "Archived", "Superseded"}:
        raise ValueError("Status must be Active, Archived, or Superseded.")
    initialize(path)
    with closing(sqlite3.connect(path)) as conn, conn:
        result = conn.execute("UPDATE memories SET status=?, updated_at=? WHERE id=?", (status, _now(), memory_id))
        if result.rowcount != 1:
            raise KeyError(f"Memory not found: {memory_id}")
    document = Path(path).parent / "documents" / f"{memory_id}.md"
    if document.exists():
        text = document.read_text(encoding="utf-8")
        import re
        text = re.sub(r"(?m)^- \*\*Status:\*\* .*?$", f"- **Status:** {status}", text, count=1)
        document.write_text(text, encoding="utf-8")

