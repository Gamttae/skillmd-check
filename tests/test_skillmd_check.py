import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import skillmd_check as s

GOOD = "---\nname: demo-skill\ndescription: Use when the user wants to validate agent skill files.\n---\n" + "Body text. " * 10


class T(unittest.TestCase):
    def rules(self, text, path="demo-skill/SKILL.md"):
        return [r for r, _ in s.check(path, text)]

    def test_good(self):
        self.assertEqual(self.rules(GOOD), [])

    def test_no_frontmatter(self):
        self.assertEqual(self.rules("hello"), ["SK001"])

    def test_missing_name(self):
        self.assertIn("SK002", self.rules(GOOD.replace("name: demo-skill\n", "")))

    def test_bad_name(self):
        self.assertIn("SK003", self.rules(GOOD.replace("demo-skill", "Demo_Skill", 1)))

    def test_missing_desc(self):
        self.assertIn("SK004", self.rules("---\nname: demo-skill\n---\n" + "x" * 80))

    def test_long_desc(self):
        self.assertIn("SK005", self.rules(GOOD.replace("Use when", "a" * 1100)))

    def test_short_desc(self):
        self.assertIn("SK006", self.rules("---\nname: demo-skill\ndescription: short\n---\n" + "x" * 80))

    def test_folder_mismatch(self):
        self.assertIn("SK007", self.rules(GOOD, "other/SKILL.md"))

    def test_empty_body(self):
        self.assertIn("SK008", self.rules("---\nname: demo-skill\ndescription: Use when validating agent skill files.\n---\n"))

    def test_main_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "demo-skill"))
            with open(os.path.join(d, "demo-skill", "SKILL.md"), "w") as f:
                f.write(GOOD)
            self.assertEqual(s.main([d]), 0)
            with open(os.path.join(d, "demo-skill", "SKILL.md"), "w") as f:
                f.write("nope")
            self.assertEqual(s.main([d, "--json"]), 1)


if __name__ == "__main__":
    unittest.main()
