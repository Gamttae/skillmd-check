# skillmd-check

Zero-dependency Python linter for agent `SKILL.md` files (Claude Code, Codex, Gemini CLI style skills).
## Install

```bash
pip install skillmd-check
# or, without pip (needs Python 3.11+ on PATH):
npx skillmd-check
```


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
| SK011 | `name` equals a Claude Code command listed in the [commands docs](https://code.claude.com/docs/en/commands) (read 2026-12-07; commands the docs mark "Removed" are left out) | in a local terminal session your skill replaces the built-in command but not its aliases, and `ship`, `ship-local`, `steward` are reserved so yours is not loaded ([skills docs](https://code.claude.com/docs/en/skills), "Resolve skills that share a name"). Rename it unless you mean to shadow it |
| SK012 | `description` wraps onto indented lines without `\|` or `>` (what Prettier does) | use a `>` block. Reported as not loaded in [anthropics/claude-code#11322](https://github.com/anthropics/claude-code/issues/11322) (closed as not planned, not re-tested on current versions) |
| SK013 | with `--portable`: frontmatter keys outside the spec's six (`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`) | remove them or move data such as author/version under `metadata`. Off by default because Claude Code documents extra fields such as `argument-hint` and `disable-model-invocation`. Strict loaders reject extras: [anthropics/skills quick_validate.py](https://github.com/anthropics/skills/blob/main/skills/skill-creator/scripts/quick_validate.py) (`ALLOWED_PROPERTIES`), [anthropics/claude-code#83981](https://github.com/anthropics/claude-code/issues/83981) (packaging fails), [google/adk-go#1957](https://github.com/google/adk-go/issues/1957) (open) |

SK006 (30 chars) and SK008 (50 chars) are this tool's own heuristics, not spec limits. The spec requires only a non-empty
description and a 1024 character cap (SK005). SK003 follows the name rules in the spec.

SK009 and SK010 look only at a plain one-line value. Inside a `>` or `|` block, a leading `[` or a `: ` is valid YAML, so they are deliberately not flagged there.

Regression tests cover two failures other validators were reported to have: a name or description that is empty after strip ([openai/skills#535](https://github.com/openai/skills/issues/535)) and a UTF-8 file read under a non-UTF-8 locale ([openai/skills#519](https://github.com/openai/skills/issues/519)). It uses no PyYAML, which [openai/skills#518](https://github.com/openai/skills/issues/518) reports missing. Those issues describe a different tool (skill-creator's quick_validate.py); I did not run that tool.

SK007 layout caveat: the folder may also be `agent-skill-<name>` (a source checkout of a skill repo). Other layouts
need `--no-folder-check`.

## JSON output

```
{"checked": 2, "failing": 1, "errors": [], "results": {"path/SKILL.md": [["SK006", "description too short to trigger reliably"]]}}
```

## Related tools

Other SKILL.md linters exist, for example [claudelint](https://claudelint.dev/) [claude-skills-doctor](https://github.com/gulmezeren2-byte/claude-skills-doctor) and [google/skill-reach](https://github.com/google/skill-reach) (described on its repo page as an evaluation suite for skill triggering and collision detection; I did not check what it lints). skillmd-check is a minimal zero-dependency alternative: one file, stdlib only, works on any `SKILL.md` layout.

## Install as a skill

Copy this folder to `~/.claude/skills/`, `~/.codex/skills/` or `~/.gemini/skills/`.

## Tests

```
python3 -m unittest discover tests
```

MIT licensed.
