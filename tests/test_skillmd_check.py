import io, json, os, sys, tempfile, unittest
from contextlib import redirect_stdout, redirect_stderr
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import skillmd_check as s

DESC = "Use when the user wants to validate agent skill files."
BODY = "Body text. " * 10


def doc(name="demo-skill", desc=DESC, body=BODY, nl="\n"):
    return nl.join(["---", "name: " + name, "description: " + desc, "---", body])


class T(unittest.TestCase):
    def rules(self, text, path="demo-skill/SKILL.md", **kw):
        return [r for r, _ in s.check(path, text, **kw)]

    def test_good(self):
        self.assertEqual(self.rules(doc()), [])

    def test_no_frontmatter(self):
        self.assertEqual(self.rules("hello"), ["SK001"])

    def test_unclosed_frontmatter(self):
        self.assertEqual(self.rules("---\nname: x\n"), ["SK001"])

    def test_missing_name(self):
        self.assertIn("SK002", self.rules("---\ndescription: %s\n---\n%s" % (DESC, BODY)))

    def test_name_length_boundary(self):
        n64 = "a" * 64
        self.assertNotIn("SK003", self.rules(doc(n64), n64 + "/SKILL.md"))
        n65 = "a" * 65
        self.assertIn("SK003", self.rules(doc(n65), n65 + "/SKILL.md"))

    def test_bad_name_is_sk003_not_sk007(self):
        r = self.rules(doc("Demo_Skill"))
        self.assertIn("SK003", r)
        self.assertNotIn("SK007", r)

    def test_missing_desc(self):
        self.assertIn("SK004", self.rules("---\nname: demo-skill\n---\n" + BODY))

    def test_description_boundaries(self):
        self.assertIn("SK006", self.rules(doc(desc="x" * 29)))
        self.assertNotIn("SK006", self.rules(doc(desc="x" * 30)))
        self.assertNotIn("SK005", self.rules(doc(desc="x" * 1024)))
        self.assertIn("SK005", self.rules(doc(desc="x" * 1025)))

    def test_body_boundaries(self):
        self.assertIn("SK008", self.rules(doc(body="x" * 49)))
        self.assertNotIn("SK008", self.rules(doc(body="x" * 50)))

    def test_folder_mismatch_and_exemptions(self):
        self.assertIn("SK007", self.rules(doc(), "other/SKILL.md"))
        self.assertNotIn("SK007", self.rules(doc(), "agent-skill-demo-skill/SKILL.md"))
        self.assertNotIn("SK007", self.rules(doc(), "other/SKILL.md", folder_check=False))

    def test_quotes_only_matching_pair(self):
        fm, _ = s.parse_frontmatter('---\nname: x\ndescription: "say \'hi\'"\n---\nb')
        self.assertEqual(fm["description"], "say 'hi'")
        fm, _ = s.parse_frontmatter("---\nname: x\ndescription: it's fine'\n---\nb")
        self.assertEqual(fm["description"], "it's fine'")

    def test_body_leading_dash_kept(self):
        _, body = s.parse_frontmatter("---\nname: x\n---\n- item one\n")
        self.assertTrue(body.startswith("- item"))

    def test_description_starting_with_bracket(self):
        text = "---\nname: demo-skill\ndescription: [TODO: Complete and informative explanation of what the skill does]\n---\n" + BODY
        self.assertIn("SK009", self.rules(text))
        quoted = "---\nname: demo-skill\ndescription: \"[TODO] explain what the skill does and when\"\n---\n" + BODY
        self.assertNotIn("SK009", self.rules(quoted))

    def test_unquoted_colon_in_description(self):
        text = "---\nname: demo-skill\ndescription: Use when linting: files and folders for problems\n---\n" + BODY
        self.assertIn("SK010", self.rules(text))
        for ok in ('"Use when linting: files and folders"', "'Use when linting: files and folders'", "Use when linting files, folders; colons:here are fine"):
            t = "---\nname: demo-skill\ndescription: %s\n---\n%s" % (ok, BODY)
            self.assertNotIn("SK010", self.rules(t))

    def test_builtin_command_name(self):
        text = "---\nname: review\ndescription: Review a pull request for bugs and style problems before merge\n---\n" + BODY
        self.assertIn("SK011", self.rules(text, path="review/SKILL.md"))
        self.assertNotIn("SK011", self.rules(doc()))

    def test_wrapped_description(self):
        text = "---\nname: demo-skill\ndescription:\n  Use when you need to lint files and folders for problems and report them clearly\n---\n" + BODY
        r = self.rules(text)
        self.assertIn("SK012", r)
        self.assertNotIn("SK004", r)
        text2 = "---\nname: demo-skill\ndescription: Use when you lint files and folders for\n\n  problems and report them clearly\n---\n" + BODY
        self.assertEqual(self.rules(text2), ["SK012"])
        short = "---\nname: demo-skill\ndescription: Lint files\n  and folders for problems\n---\n" + BODY
        self.assertEqual(self.rules(short), ["SK012"])

    def test_block_scalar_descriptions_are_clean(self):
        line = "Use when you need to lint files and folders for problems and report them. "
        for mark in (">", "|", ">-", "|-"):
            t = "---\nname: demo-skill\ndescription: %s\n  %s\n  %s\n---\n%s" % (mark, line, line, BODY)
            self.assertEqual(self.rules(t), [], mark)
        fm, _ = s.parse_frontmatter("---\nname: x\ndescription: >\n  one\n  two\n---\nb")
        self.assertEqual(fm["description"], "one two")
        fm, _ = s.parse_frontmatter("---\nname: x\ndescription: |\n  one\n  two\n---\nb")
        self.assertEqual(fm["description"], "one\ntwo")

    def test_long_block_description_hits_sk005(self):
        t = "---\nname: demo-skill\ndescription: >\n  " + "\n  ".join(["Use when you lint files and folders."] * 40) + "\n---\n" + BODY
        self.assertIn("SK005", self.rules(t))

    def test_block_description_may_start_with_bracket_or_colon(self):
        t = "---\nname: demo-skill\ndescription: >\n  [TODO] Use when linting: files and folders for problems\n---\n" + BODY
        self.assertEqual(self.rules(t), [])

    def test_bom(self):
        self.assertEqual(self.rules("\ufeff" + doc()), [])
        self.assertEqual(self.rules("\ufeff" + doc(desc="[TODO] explain what the skill does and when")), ["SK009"])

    def test_removed_commands_and_reserved_names(self):
        for n in ("vim", "pr-comments", "ultraplan"):
            self.assertNotIn("SK011", self.rules(doc(name=n), path=n + "/SKILL.md"))
        r = s.check("ship/SKILL.md", doc(name="ship"))
        self.assertTrue(any(k == "SK011" and "reserved" in m for k, m in r))

    def test_empty_directory_is_an_error(self):
        with tempfile.TemporaryDirectory() as d:
            code, _, err = self.run_main([d])
            self.assertEqual(code, 2)
            self.assertIn("no SKILL.md found", err)

    def test_portable_flag_reports_keys_outside_the_spec(self):
        text = "---\nname: demo-skill\ndescription: " + DESC + "\nversion: 1.0\nargument-hint: <file>\nmetadata:\n  author: me\n---\n" + BODY
        self.assertNotIn("SK013", self.rules(text))
        r = s.check("demo-skill/SKILL.md", text, portable=True)
        msg = [m for k, m in r if k == "SK013"][0]
        self.assertIn("argument-hint (Claude Code only)", msg)
        self.assertIn("version (not in the spec or the Claude Code docs)", msg)
        self.assertNotIn("metadata (", msg)
        self.assertNotIn("SK013", [k for k, _ in s.check("demo-skill/SKILL.md", doc(), portable=True)])

    def test_empty_or_blank_name_and_description(self):
        # openai/skills#535: a validator accepted name/description that are empty after strip()
        for v in ('""', '" "', ""):
            t = "---\nname: %s\ndescription: %s\n---\n%s" % (v, v, BODY)
            r = self.rules(t)
            self.assertIn("SK002", r)
            self.assertIn("SK004", r)

    def test_utf8_file_under_ascii_locale(self):
        # openai/skills#519: a validator read UTF-8 SKILL.md with the locale encoding and crashed
        import subprocess
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "ko-skill"))
            text = doc("ko-skill", "한국어 설명 \u2014 파일을 점검할 때 사용하세요. Use when checking files.")
            with open(os.path.join(d, "ko-skill", "SKILL.md"), "w", encoding="utf-8") as f:
                f.write(text)
            env = dict(os.environ, LC_ALL="C", PYTHONUTF8="0", PYTHONIOENCODING="utf-8")
            p = subprocess.run([sys.executable, s.__file__, d], capture_output=True, text=True, env=env)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_crlf(self):
        self.assertEqual(self.rules(doc(nl="\r\n")), [])

    def test_find_skills_sorted_and_skips_hidden(self):
        with tempfile.TemporaryDirectory() as d:
            for n in ("b", "a", ".git", "node_modules"):
                os.makedirs(os.path.join(d, n))
                open(os.path.join(d, n, "SKILL.md"), "w").write(doc(n))
            found = [os.path.basename(os.path.dirname(p)) for p in s.find_skills(d)]
            self.assertEqual(found, ["a", "b"])

    def run_main(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = s.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_main_codes_and_json_shape(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "demo-skill"))
            p = os.path.join(d, "demo-skill", "SKILL.md")
            open(p, "w").write(doc())
            self.assertEqual(self.run_main([d])[0], 0)
            open(p, "w").write("nope")
            code, out, _ = self.run_main([d, "--json"])
            self.assertEqual(code, 1)
            data = json.loads(out)
            self.assertEqual(set(data), {"checked", "failing", "errors", "results"})
            self.assertEqual(data["failing"], 1)

    def test_nonexistent_path_exit_2(self):
        code, _, err = self.run_main(["/no/such/path"])
        self.assertEqual(code, 2)
        self.assertIn("no such file", err)


if __name__ == "__main__":
    unittest.main()
