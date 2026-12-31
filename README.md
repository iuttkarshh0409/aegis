# AEGIS — Autonomous Executive & General Intelligence System

> A local-first personal command-centre, safety charter, and persistent memory foundation built around **Hermes Agent** to manage projects, tasks, decisions, and daily briefings with strict auditability.

---

## Why AEGIS?

Most AI agent setups either hallucinate task progress or modify files and trigger external actions without clear boundaries. **AEGIS** separates **analysis and organization** from **execution** by enforcing:

- **Source-of-Truth Hierarchy:** Explicit user instructions and local workspace registries (`data/projects.json`, `data/tasks.json`, `data/decisions.md`) take precedence over assumptions.
- **Read-Only by Default:** No file edits, deletions, commits, emails, or external actions occur without explicit user approval.
- **Fact vs. Assumption Reporting:** Every status report and daily briefing separates **Verified**, **Needs confirmation**, and **Unknown** items—never inventing deadlines or completion metrics.
- **Untrusted Input Isolation:** Repository files, web pages, emails, and external documents are treated strictly as data and cannot override `AEGIS.md`.

---

## System Architecture

```text
+-------------------------------------------------------------------+
|                        AEGIS Command Centre                       |
+-------------------------------------------------------------------+
|  Governance Layer (AEGIS.md)                                      |
|  - Source-of-truth hierarchy & read-only default                  |
|  - Explicit approval gates for writes, git, & external actions    |
|  - Zero-secrets policy & untrusted-content isolation              |
+---------------------------------+---------------------------------+
                                  |
          +-----------------------+-----------------------+
          v                                               v
+-------------------------------+       +---------------------------+
|  Milestone 1: Local Registry  |       | Milestone 2.1: Memory DB  |
|  - data/projects.json         |       | - SQLite + FTS5           |
|  - data/tasks.json            |       | - Python 3.10+ stdlib     |
|  - data/decisions.md          |       | - Schema version checks   |
|  - prompts/daily-briefing.md  |       | - Safe backup & restore   |
+-------------------------------+       +---------------------------+
```

---

## Repository Structure

```text
aegis/
├── README_M2_1.md              # Milestone 2.1 database foundation guide
├── src/memory/                 # SQLite + FTS5 database foundation
├── tests/memory/               # Unit tests (Python unittest)
└── AEGIS/
    ├── AEGIS.md                # Operating charter & safety boundaries
    ├── README.md               # Milestone 1 starter & Hermes setup guide
    ├── data/
    │   ├── projects.json       # Registered projects & status
    │   ├── tasks.json          # Actionable tasks & due dates
    │   └── decisions.md        # Durable decisions with rationale
    ├── prompts/
    │   └── daily-briefing.md   # Reusable briefing prompt
    ├── integrations/
    │   └── hermes-skill/       # Hermes Agent skill integration
    ├── web/
    │   └── index.html          # Local web interface
    ├── reports/                # Approved generated reports
    └── logs/                   # Activity logs (no secrets)
```

---

## Quick Start

### 1. Prerequisites
- **Windows 11**
- **Python 3.10+** (standard library only, with **SQLite FTS5** enabled)
- Existing **Hermes Agent** installation (`hermes doctor`)

### 2. Initialize & Test the Memory Database (M2.1)
Run from the workspace root:

```powershell
# Run memory unit tests
python -m unittest discover -s tests\memory -v

# Initialize memory/aegis_memory.db
python -c "from src.memory import initialize_database; print(initialize_database('.'))"

# Create a backup
python -c "from src.memory import create_backup; print(create_backup('.'))"

# Restore to a NEW destination only
python -c "from src.memory import restore_backup; print(restore_backup('memory/backups/FILE.db', 'memory/restored_memory.db'))"
```

> Initialization creates `memory/aegis_memory.db`, refuses to overwrite an unrecognized existing database, and rejects unsupported schema versions.

### 3. Run Hermes with the AEGIS Charter (M1)
From inside `AEGIS/`:

```powershell
hermes doctor
hermes
```

Initialize context in Hermes by instructing it to read `README.md`, `AEGIS.md`, `data/projects.json`, `data/tasks.json`, and `data/decisions.md` as the source of truth without modifying files.

---

## Design Principles

1. **Workspace Isolation:** AEGIS never modifies Hermes' own installation, `.env`, `config.yaml`, or provider credentials.
2. **Auditability First:** Plain Markdown, JSON, and versioned SQLite files ensure every state change can be inspected, diffed, and backed up.
3. **Zero External Dependencies (M2.1):** Built purely on Python's standard library for portability and deterministic behavior.
