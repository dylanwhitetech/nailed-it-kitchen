"""Unit tests for ``check_agentic_structure``."""

import subprocess
import tempfile
import unittest
from pathlib import Path

from check_agentic_structure import check, recommendations

SKILL = """---
name: demo
description: Does a demo.
---

# Demo

## Inputs
x
## Steps
See `docs/run.md` and [guide](../../../docs/run.md).
## Output
x
## Check
x
"""


class CheckAgenticStructureTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.write("AGENTS.md", "# AGENTS\n\nSee `docs/run.md`.\n")
        self.write("docs/run.md", "run\n")
        self.write(".github/skills/demo/SKILL.md", SKILL)
        self.write(".github/agents/a.agent.md", "---\nname: a\ndescription: thin\n---\n\nRole.\n")
        self.write("guidance/0001-x.md", "# 0001\n\n## Status\nAccepted\n")

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_valid_tree_passes(self):
        self.assertEqual(check(self.root), [])

    def test_size_limits_are_recommendations(self):
        self.write("AGENTS.md", "x\n" * 81)
        self.write(".github/agents/a.agent.md", "---\nname: a\ndescription: d\n---\n" + "x\n" * 41)
        self.assertEqual(check(self.root), [])
        notices = " ".join(recommendations(self.root))
        self.assertIn("AGENTS.md: 81 lines (recommended max 80)", notices)
        self.assertIn("a.agent.md: body is 41 lines (recommended max 40)", notices)

    def test_agent_name_is_optional_but_description_is_required(self):
        self.write(".github/agents/a.agent.md", "---\ntools: []\ndescription: role\n---\n\nRole.\n")
        self.assertEqual(check(self.root), [])
        self.write(".github/agents/a.agent.md", "---\ntools: []\n---\n\nRole.\n")
        errors = " ".join(check(self.root))
        self.assertIn("a.agent.md: frontmatter missing `description`", errors)

    def test_agent_body_may_include_concise_steps_or_commands(self):
        for body in ("1. Run tests.\n", "```sh\nmake\n```\n"):
            self.write(".github/agents/a.agent.md", "---\nname: a\ndescription: d\n---\n" + body)
            self.assertEqual(check(self.root), [])

    def test_skill_frontmatter_is_required_and_contract_sections_are_recommended(self):
        self.write(".github/skills/demo/SKILL.md", "---\nname: other\n---\n## Inputs\n")
        errors = " ".join(check(self.root))
        self.assertIn("name `other` does not match its folder", errors)
        self.assertIn("frontmatter missing `description`", errors)
        self.assertNotIn("missing `## Check` section", errors)
        self.assertIn("consider adding `## Check`", " ".join(recommendations(self.root)))

    def test_frontmatter_values_are_yaml_scalars(self):
        self.write(".github/skills/demo/SKILL.md", "---\nname: demo # note\ndescription: 'It''s ok'\n---\n")
        self.assertEqual(check(self.root), [])
        for empty in ("# explain later", "null", "~", "''"):
            self.write(".github/agents/a.agent.md", f"---\ndescription: {empty}\n---\n\nRole.\n")
            self.assertIn("a.agent.md: frontmatter missing `description`", " ".join(check(self.root)))

    def test_nested_instruction_files_are_checked(self):
        self.write(".github/instructions/team/x.instructions.md", "[x](../../../docs/nope.md)\n")
        self.assertIn(
            ".github/instructions/team/x.instructions.md: link does not resolve: ../../../docs/nope.md",
            check(self.root),
        )

    def test_guidance_requires_status(self):
        self.write("guidance/0002-y.md", "# 0002\n\n## Context\n")
        self.assertEqual(check(self.root), ["guidance/0002-y.md: missing `## Status` value"])

    def test_unresolved_paths_and_links(self):
        self.write("AGENTS.md", "`docs/gone.md` and [x](docs/nope.md)\n")
        errors = check(self.root)
        self.assertIn("AGENTS.md: path does not resolve: `docs/gone.md`", errors)
        self.assertIn("AGENTS.md: link does not resolve: docs/nope.md", errors)

    def test_skips_placeholders_fences_and_other_repos(self):
        self.write(
            "AGENTS.md",
            "`docs/<name>.md` `docs/*.md` `other-repo/file.md`\n```\n`docs/fenced.md`\n```\n",
        )
        self.assertEqual(check(self.root), [])


if __name__ == "__main__":
    unittest.main()
