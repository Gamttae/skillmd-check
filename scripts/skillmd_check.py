#!/usr/bin/env python3
"""Validate SKILL.md files (agent skills) for frontmatter and structure. Zero dependencies."""
import argparse, json, os, re, sys

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def parse_frontmatter(text):
    if not text.startswith("---"):
        return None, text
    parts = text.split("\n---", 1)
    if len(parts) < 2:
        return None, text
    head = parts[0][3:].strip("\n")
    body = parts[1].lstrip("-").lstrip("\n")
    data = {}
    for line in head.splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            data[k.strip()] = v.strip().strip('"').strip("'")
    return data, body


def check(path, text):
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
    else:
        folder = os.path.basename(os.path.dirname(os.path.abspath(path)))
        if folder != name and folder not in ("", "."):
            out.append(("SK007", "name '%s' differs from folder '%s'" % (name, folder)))
    desc = fm.get("description", "")
    if not desc:
        out.append(("SK004", "frontmatter has no description"))
    elif len(desc) > 1024:
        out.append(("SK005", "description over 1024 chars"))
    elif len(desc) < 30:
        out.append(("SK006", "description too short to trigger reliably"))
    if len(body.strip()) < 50:
        out.append(("SK008", "body is nearly empty"))
    return out


def find_skills(root):
    for d, _, files in os.walk(root):
        if "SKILL.md" in files:
            yield os.path.join(d, "SKILL.md")


def main(argv=None):
    p = argparse.ArgumentParser(description="Validate SKILL.md files")
    p.add_argument("paths", nargs="*", default=["."])
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    results = {}
    for root in a.paths:
        files = [root] if os.path.isfile(root) else list(find_skills(root))
        for f in files:
            with open(f, encoding="utf-8") as fh:
                results[f] = check(f, fh.read())
    bad = sum(1 for v in results.values() if v)
    if a.json:
        print(json.dumps({"checked": len(results), "failing": bad,
                          "results": {k: [list(x) for x in v] for k, v in results.items()}}, indent=2))
    else:
        for f, v in results.items():
            for rule, msg in v:
                print("%s: %s %s" % (f, rule, msg))
        print("%d checked, %d failing" % (len(results), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
