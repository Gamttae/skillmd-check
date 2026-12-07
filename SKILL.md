---
name: skillmd-check
description: Use when the user wants to validate, audit or lint agent SKILL.md files for frontmatter, name, description length and empty bodies.
---

# skillmd-check

Run `python3 scripts/skillmd_check.py <dir-or-SKILL.md> [--json]`. Report each finding with its rule ID (SK001 to SK008) and suggest the fix. Exit code 1 means at least one skill failed.
