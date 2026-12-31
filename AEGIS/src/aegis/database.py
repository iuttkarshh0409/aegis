"""SQLite schema bootstrap with non-destructive version checks."""
import sqlite3
from contextlib import closing
from pathlib import Path

SCHEMA_VERSION = 1


def initialize(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as conn, conn:
        existing_tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        user_tables = {name for name in existing_tables if not name.startswith("sqlite_")}
        if user_tables and "schema_version" not in user_tables:
            raise RuntimeError("Refusing to initialize an unrecognized non-empty SQLite database.")
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER NOT NULL)")
        versions = conn.execute("SELECT version FROM schema_version").fetchall()
        if not versions:
            conn.execute("INSERT INTO schema_version(version) VALUES (?)", (SCHEMA_VERSION,))
        elif len(versions) != 1 or versions[0][0] != SCHEMA_VERSION:
            raise RuntimeError(f"Unsupported database schema version: {versions}")
        conn.execute("""CREATE TABLE IF NOT EXISTS memories (
            id TEXT PRIMARY KEY, category TEXT NOT NULL, title TEXT NOT NULL,
            content TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('Proposed','Active','Archived','Superseded')),
            source TEXT, tags TEXT NOT NULL DEFAULT '')""")
        conn.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts USING fts5(
            id UNINDEXED, title, content, category, tags)""")
        conn.execute("PRAGMA user_version=1")


def integrity(path):
    with closing(sqlite3.connect(path)) as conn:
        return conn.execute("PRAGMA integrity_check").fetchone()[0]
