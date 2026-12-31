# AEGIS M2.1 — Database Foundation

Additive implementation package for approved M2.1 scope only. It does not
include memory CRUD, approval workflows, Markdown synchronization, retrieval
APIs, Hermes skills, MCP servers, schedulers, or M1 data migration.

## Compatibility
- Windows 11, Python 3.10+
- Python standard library only
- SQLite build must include FTS5

## Install
Copy `src/` and `tests/` into the existing AEGIS workspace. Do not replace
existing M1 files.

Run tests from the workspace root:

```powershell
python -m unittest discover -s tests\memory -v
```

Initialize:

```powershell
python -c "from src.memory import initialize_database; print(initialize_database('.'))"
```

Backup:

```powershell
python -c "from src.memory import create_backup; print(create_backup('.'))"
```

Restore to a NEW destination only:

```powershell
python -c "from src.memory import restore_backup; print(restore_backup('memory/backups/FILE.db', 'memory/restored_memory.db'))"
```

Initialization creates `memory/aegis_memory.db`, refuses to overwrite an
existing unrecognized database, and refuses unsupported schema versions.
No M1 data is imported or modified.
