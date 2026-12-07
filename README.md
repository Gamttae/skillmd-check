# skillmd-check

Zero-dependency Python linter for agent `SKILL.md` files (Claude Code, Codex, Gemini CLI style skills).

## Usage

```
python3 scripts/skillmd_check.py ~/.claude/skills
python3 scripts/skillmd_check.py path/to/SKILL.md --json
python3 scripts/skillmd_check.py . --no-folder-check
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | every skill passed |
| 1 | at least one skill has findings |
| 2 | a path does not exist or a file could not be read |

## Rules

| ID | Check | Fix |
|----|-------|-----|
| SK001 | frontmatter missing or not closed | start the file with `---`, end the block with `---` |
| SK002 | `name` missing | add `name: my-skill` |
| SK003 | `name` not lowercase-hyphen or over 64 chars | use `a-z`, `0-9` and single hyphens |
| SK004 | `description` missing | say what the skill does and when to use it |
| SK005 | `description` over 1024 chars | cut it; put the trigger in the first sentence |
| SK006 | `description` under 30 chars | add when to use it |
| SK007 | `name` differs from folder name | rename the folder or the name |
| SK008 | body under 50 chars | write the instructions |
| SK009 | `description` starts with `[` (YAML parses a list) | quote it; the official skill-creator template emits `[TODO: ...]` ([anthropics/skills#239](https://github.com/anthropics/skills/issues/239), [#1957](https://github.com/anthropics/skills/issues/1957), [openai/codex#37052](https://github.com/openai/codex/issues/37052)) |
| SK010 | unquoted `description` contains `: ` (invalid YAML) | quote it or use a `>` block ([anthropics/skills#338](https://github.com/anthropics/skills/issues/338)) |

SK007 layout caveat: the folder may also be `agent-skill-<name>` (a source checkout of a skill repo). Other layouts
need `--no-folder-check`.

## JSON output

```
{"checked": 2, "failing": 1, "errors": [], "results": {"path/SKILL.md": [["SK006", "description too short to trigger reliably"]]}}
```

## Related tools

Other SKILL.md linters exist, for example [claudelint](https://claudelint.dev/) and [claude-skills-doctor](https://github.com/gulmezeren2-byte/claude-skills-doctor). skillmd-check is a minimal zero-dependency alternative: one file, stdlib only, works on any `SKILL.md` layout.

## Install as a skill

Copy this folder to `~/.claude/skills/`, `~/.codex/skills/` or `~/.gemini/skills/`.

## Tests

```
python3 -m unittest discover tests
```

MIT licensed.
