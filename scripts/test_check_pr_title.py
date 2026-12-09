"""Unit tests for ``check_pr_title``."""

import unittest

from check_pr_title import check


class CheckPrTitleTest(unittest.TestCase):
    def test_accepts_titles_that_reach_main(self):
        for title, releases in [
            ("feat: add recipe search", True),
            ("fix(api): handle empty recipes", True),
            ("refactor(chart)!: rename values", True),
            ("chore(recipes): add test-bread", False),
            ("chore(main): release 0.1.0", False),
            ("chore(deps-dev): Bump the npm-minor-patch group", False),
            ("ci: add PR title check", False),
        ]:
            with self.subTest(title=title):
                self.assertEqual(check(title), ([], releases))

    def test_rejects_titles_release_please_cannot_parse(self):
        for title in [
            "feat/34-add-recipe-reading-experience",
            "Add recipe: test-bread",
            "feat:missing space",
            "feat(): empty scope",
            "Feat: capitalized type",
            "cicd: branch-only type",
            "feat: trailing space ",
            "",
        ]:
            with self.subTest(title=title):
                problems, releases = check(title)
                self.assertTrue(problems)
                self.assertFalse(releases)


if __name__ == "__main__":
    unittest.main()
