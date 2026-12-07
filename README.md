# skillmd-check

Zero-dependency Python linter for agent `SKILL.md` files (Claude Code, Codex, Gemini CLI style skills).

## Usage

```
python3 scripts/skillmd_check.py ~/.claude/skills
python3 scripts/skillmd_check.py path/to/SKILL.md --json
```

Exit code is 1 if any skill fails.

## Rules

| ID | Check |
|----|-------|
| SK001 | frontmatter missing |
| SK002 | `name` missing |
| SK003 | `name` not lowercase-hyphen or over 64 chars |
| SK004 | `description` missing |
| SK005 | `description` over 1024 chars |
| SK006 | `description` too short to trigger reliably |
| SK007 | `name` differs from folder name |
| SK008 | body nearly empty |

## Install as a skill

Copy this folder to `~/.claude/skills/`, `~/.codex/skills/` or `~/.gemini/skills/`.

## Tests

```
python3 -m unittest discover tests
```

MIT licensed.
