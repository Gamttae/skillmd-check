---
name: skillmd-check
description: Use when the user wants to validate, audit or lint agent SKILL.md files for frontmatter, name, description length and empty bodies.
---

# skillmd-check

Run `python3 scripts/skillmd_check.py <dir-or-SKILL.md> [--json] [--no-folder-check]`.

Exit code 0 means all passed, 1 means findings, 2 means a bad path or unreadable file.

## Rules and fixes

| ID | Finding | Fix |
|----|---------|-----|
| SK001 | no frontmatter | start the file with a `---` block and close it |
| SK002 | no name | add `name:` |
| SK003 | bad name | lowercase letters, digits, single hyphens, max 64 chars |
| SK004 | no description | say what it does and when to use it |
| SK005 | description over 1024 chars | shorten; trigger first |
| SK006 | description under 30 chars | add the trigger condition |
| SK007 | name differs from folder | rename one; `agent-skill-<name>` folders are accepted; use `--no-folder-check` for other layouts |
| SK008 | body under 50 chars | write the instructions |
| SK009 | description starts with `[` | quote it; YAML reads `[...]` as a list |
| SK010 | unquoted description has `: ` | quote it or use a `>` block |
| SK011 | name equals a Claude Code command | rename it |
| SK012 | description wrapped without `>` or `|` | use a `>` block |

Report each finding with its rule ID and the fix from the table.
