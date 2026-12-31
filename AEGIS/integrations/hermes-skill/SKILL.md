---
name: aegis
description: "Use for dashboard, project, task, and memory requests."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [aegis, projects, tasks, memory, briefing]
    related_skills: []
---

# AEGIS local command-centre skill

## When to Use

Use when the user asks for an AEGIS dashboard or briefing, project/task listings or changes, or local AEGIS memory retrieval/proposals.

Use the existing local AEGIS CLI. Do not modify its application, registries, database, or Hermes configuration as part of ordinary read-only use.

## Workspace and invocation

The configured workspace is `D:/Side Projects/UD/aegis/AEGIS`. Before invoking a command, verify that it contains `data/projects.json` and `data/tasks.json`. Run CLI commands with this directory as the working directory. Use only this workspace. Do not inspect unrelated folders or access external services.

## Read-only commands

Run these commands with the AEGIS workspace as the terminal working directory. They do not write AEGIS data:

- Dashboard: `python -m src.aegis dashboard`
- Daily briefing: `python -m src.aegis briefing`
- List projects: `python -m src.aegis projects`
- Inspect one project: `python -m src.aegis projects --id PROJECT_ID`
- List tasks: `python -m src.aegis tasks list`

Report actual output, cite registry filenames where useful, and label absent facts as unknown or not recorded. Never invent progress, activity, owners, deadlines, blockers, or completion percentages.

## Explicit project and task writes

Only perform registry writes when the user explicitly requests that specific change. Explain any multi-record changes before proceeding. Supported commands:

- Add project: `python -m src.aegis projects add "Project name" [--priority VALUE] [--summary TEXT]`
- Update project: `python -m src.aegis projects update PROJECT_ID [--status VALUE] [--priority VALUE] [--summary TEXT] [--milestone TEXT] [--blockers TEXT]`
- Add task: `python -m src.aegis tasks add "Task title" [--description TEXT] [--project PROJECT_ID] [--priority High|Medium|Low|Urgent] [--due YYYY-MM-DD]`
- Update task: `python -m src.aegis tasks update TASK_ID [--status Todo|In Progress|Blocked|Done] [--priority High|Medium|Low|Urgent] [--due YYYY-MM-DD] [--title TEXT]`

Do not delete, move, rename, or bulk-edit files. Do not perform external actions.

## Persistent memory approval gate

Never persist memory based on ordinary conversation. For a request to remember something, show category, title, content, and a brief reason, then wait for explicit user approval. Categories are Project, Decision, Personal Context, Activity, and Knowledge. After approval, the CLI's `memory propose "CATEGORY" "TITLE" "CONTENT"` command prompts for `approve`; do not approve on the user's behalf. Memory is stored in `memory/aegis_memory.db` with Markdown copies under `memory/documents/`. Retrieve with `python -m src.aegis memory search "keywords"`.

Memory search initializes the schema if the database does not exist, creating a database file. Under strict read-only constraints, check whether `memory/aegis_memory.db` already exists; if it does not, explain and ask before initializing. `python -m src.aegis db-check` also creates the database and should only be run when requested.

Never store credentials, tokens, passwords, or recovery codes. Do not claim activity or project progress that is absent from the files. Label missing information unknown and cite the AEGIS filenames used. Do not configure schedules or services.
