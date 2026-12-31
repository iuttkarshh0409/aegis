# AEGIS Daily Briefing Prompt

Read the current AEGIS registry files before preparing this report:

- `AEGIS.md`
- `data/projects.json`
- `data/tasks.json`
- `data/decisions.md`

Produce a concise daily briefing with these sections:

1. **Overview** — date and a one-paragraph summary of the information actually available.
2. **Active projects** — project name, recorded status, latest verified update, and next milestone if recorded.
3. **Priority tasks** — overdue tasks first, then tasks due soon, then blocked tasks. Do not invent due dates.
4. **Needs attention** — missing owners, stale updates, blocked work, conflicting records, or unrecorded next actions.
5. **Suggested focus** — at most three proposed actions, each with a short reason.
6. **Unknowns** — important information not present in the registry.

Rules:
- Distinguish verified facts from recommendations.
- If a date or status is absent, write "not recorded".
- Do not claim that work happened unless the files or tool output prove it.
- Do not modify files while generating the briefing.
- Do not access external accounts or send notifications.
