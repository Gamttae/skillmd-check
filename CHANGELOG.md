# Changelog

## 0.3.0 (2026-12-07)
- Fix: `>` and `|` block descriptions (and wrapped plain scalars) are now read in full. They no longer trigger a false SK006, and SK005 now sees long blocks.
- Add SK009 (description starts with `[`), SK010 (unquoted `: ` in description), SK011 (name equals a Claude Code command or reserved name), SK012 (description wrapped without `>` or `|`).
- SK011 follows the clash table in the skills docs and leaves out commands the docs mark Removed.
- An empty directory (no SKILL.md found) now exits 2 instead of passing.
- Add SK013 (frontmatter keys outside the spec's six), only with `--portable`.
- `requires-python` is now 3.11, the oldest version CI tests.

## 0.2.0
- Rules SK001-SK008, JSON output, CRLF and BOM handling.
