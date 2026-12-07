#!/usr/bin/env python3
"""Validate SKILL.md files (agent skills) for frontmatter and structure. Zero dependencies."""
import argparse, json, os, re, sys

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# Commands listed on https://code.claude.com/docs/en/commands as read on 2026-12-07. Some need a feature or plan,
# and the list changes between versions. The docs do not say what happens when a skill uses one of these names.
BUILTIN_COMMANDS = {
    "access", "add-dir", "advisor", "agents", "artifact-capabilities", "artifact-diagramming",
    "artifacts", "auto-mode-setup", "autocompact", "autofix-pr", "background", "batch", "branch", "btw",
    "bug", "cd", "chrome", "claude-api", "claude-approvals", "claude-in-chrome", "clear", "code-review",
    "color", "compact", "config", "context", "copy", "cost", "dataviz", "debug", "deep-research",
    "design", "design-login", "design-sync", "desktop", "diff", "doctor", "effort", "exit", "export",
    "fast", "feedback", "fewer-permission-prompts", "focus", "fork", "goal", "heapdump", "help",
    "hooks", "ide", "import", "init", "insights", "install-github-app", "install-slack-app",
    "keybindings", "list-agents", "login", "logout", "loop", "mcp", "memory", "mobile", "model",
    "motion", "output-style", "passes", "permissions", "plan", "plugin", "plugin-authoring", "powerup",
    "pr-comments", "privacy-settings", "radio", "rate-limit-options", "recap", "release-notes",
    "reload-plugins", "reload-skills", "remote-control", "remote-env", "rename", "restart", "resume",
    "review", "rewind", "run", "run-skill-generator", "sandbox", "schedule", "scroll-speed",
    "security-review", "setup-bedrock", "setup-vertex", "ship", "simplify", "skill-doctor", "skills",
    "slides", "stats", "status", "statusline", "steward", "stickers", "stop", "subtask", "tasks",
    "team-onboarding", "teleport", "terminal-setup", "theme", "tui", "ultraplan", "ultrareview",
    "update-config", "upgrade", "usage", "usage-credits", "verify", "vim", "voice", "web-setup",
    "whiteboard", "workflow-authoring", "workflows"
}


def _unquote(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return v


def parse_frontmatter(text):
    """Return (data, body). data is None when there is no frontmatter."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if text.startswith("\ufeff"):
        text = text[1:]
    if not text.startswith("---"):
        return None, text
    parts = text[3:].split("\n---", 1)
    if len(parts) < 2:
        return None, text
    head = parts[0].strip("\n")
    rest = parts[1]
    body = rest.split("\n", 1)[1] if "\n" in rest else ""
    data = {}
    for line in head.splitlines():
        if ":" in line and not line.startswith((" ", "\t")):
            k, v = line.split(":", 1)
            data[k.strip()] = _unquote(v)
    return data, body.lstrip("\n")


def raw_description(text):
    """Return the raw (unparsed) value after 'description:' in the frontmatter, or None."""
    text = text.replace("\r\n", "\n").lstrip("\ufeff")
    if not text.startswith("---"):
        return None
    head = text[3:].split("\n---", 1)[0]
    for line in head.splitlines():
        if line.startswith("description:"):
            return line.split(":", 1)[1].strip()
    return None


def wrapped_description(text):
    """True when description is a plain (unquoted, no | or >) scalar continued on indented lines."""
    text = text.replace("\r\n", "\n").lstrip("\ufeff")
    if not text.startswith("---"):
        return False
    lines = text[3:].split("\n---", 1)[0].splitlines()
    for i, line in enumerate(lines):
        if line.startswith("description:"):
            first = line.split(":", 1)[1].strip()
            if first[:1] in ("|", ">", '"', "'"):
                return False
            nxt = lines[i + 1] if i + 1 < len(lines) else ""
            return nxt.startswith((" ", "\t")) and nxt.strip() != "" and not nxt.strip().startswith("- ")
    return False


def check(path, text, folder_check=True):
    """Return a list of (rule, message)."""
    out = []
    fm, body = parse_frontmatter(text)
    if fm is None:
        return [("SK001", "missing YAML frontmatter")]
    name = fm.get("name", "")
    if not name:
        out.append(("SK002", "frontmatter has no name"))
    elif not NAME_RE.match(name) or len(name) > 64:
        out.append(("SK003", "name must be lowercase-hyphen, max 64 chars"))
    elif folder_check:
        folder = os.path.basename(os.path.dirname(os.path.abspath(path)))
        if folder not in (name, "agent-skill-" + name):
            out.append(("SK007", "name '%s' differs from folder '%s'" % (name, folder)))
    if name in BUILTIN_COMMANDS:
        out.append(("SK011", "name '%s' is also a Claude Code command in the docs (read 2026-12-07); the docs do not say which wins, so rename to be safe" % name))
    desc = fm.get("description", "")
    wrapped = wrapped_description(text)
    if not desc and wrapped:
        pass  # SK012 explains this case
    elif not desc:
        out.append(("SK004", "frontmatter has no description"))
    elif len(desc) > 1024:
        out.append(("SK005", "description over 1024 chars"))
    elif len(desc) < 30:
        out.append(("SK006", "description too short to trigger reliably"))
    raw = raw_description(text)
    if raw and raw[0] == "[":
        out.append(("SK009", "description starts with '[': YAML parses it as a list, not text (quote it)"))
    elif raw and raw[0] not in "\"'|>" and ": " in raw:
        out.append(("SK010", "unquoted description contains ': ': invalid YAML (quote it or use a > block)"))
    if wrapped:
        out.append(("SK012", "description wraps onto indented lines without | or >: valid YAML, but reported as not loaded by Claude Code (anthropics/claude-code#11322, closed unfixed, not re-tested on current versions); use a > block"))
    if len(body.strip()) < 50:
        out.append(("SK008", "body is nearly empty"))
    return out


def find_skills(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if not x.startswith(".") and x != "node_modules")
        if "SKILL.md" in files:
            yield os.path.join(d, "SKILL.md")


def main(argv=None):
    p = argparse.ArgumentParser(description="Validate SKILL.md files")
    p.add_argument("paths", nargs="*", default=["."])
    p.add_argument("--json", action="store_true")
    p.add_argument("--no-folder-check", action="store_true", help="skip SK007 (name vs folder)")
    a = p.parse_args(argv)
    results, errors = {}, []
    for root in a.paths:
        if not os.path.exists(root):
            errors.append("%s: no such file or directory" % root)
            continue
        files = [root] if os.path.isfile(root) else list(find_skills(root))
        for f in files:
            try:
                with open(f, encoding="utf-8") as fh:
                    results[f] = check(f, fh.read(), not a.no_folder_check)
            except (OSError, UnicodeDecodeError) as e:
                errors.append("%s: %s" % (f, e))
    bad = sum(1 for v in results.values() if v)
    if a.json:
        print(json.dumps({"checked": len(results), "failing": bad, "errors": errors,
                          "results": {k: [list(x) for x in v] for k, v in results.items()}}, indent=2))
    else:
        for e in errors:
            print("error: " + e, file=sys.stderr)
        for f, v in results.items():
            for rule, msg in v:
                print("%s: %s %s" % (f, rule, msg))
        print("%d checked, %d failing" % (len(results), bad))
    if errors:
        return 2
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
