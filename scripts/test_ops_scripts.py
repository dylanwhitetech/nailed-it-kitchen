import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import import_recipes
import pr_status
import release_verify

RECIPES = """\
recipes:
  - title: Buttered Toast
    ingredients: [1 slice bread]
    instructions: [Toast the bread.]
  - title: Popovers
    ingredients: [1 cup flour]
    instructions: [Bake.]
  - title: Broken
    ingredients: []
    instructions: [x]
"""


def run(main, *args, **kwargs):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(list(args), **kwargs)
    return code, out.getvalue(), err.getvalue()


class ImportRecipesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.source = self.dir / "source.yaml"
        self.source.write_text(RECIPES, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_imports_valid_records_and_reports_invalid_ones(self):
        code, _out, err = run(
            import_recipes.main,
            str(self.source),
            "--exclude",
            "popovers",
            recipes_dir=self.dir,
        )
        self.assertEqual(code, 1)
        self.assertTrue((self.dir / "buttered-toast.yaml").is_file())
        self.assertFalse((self.dir / "popovers.yaml").exists())
        self.assertIn("broken", err)

    def test_existing_file_is_not_overwritten_without_flag(self):
        (self.dir / "buttered-toast.yaml").write_text("keep", encoding="utf-8")
        code, _, err = run(
            import_recipes.main,
            str(self.source),
            "--exclude",
            "popovers",
            "broken",
            recipes_dir=self.dir,
        )
        self.assertEqual(code, 1)
        self.assertIn("already exists", err)
        self.assertEqual((self.dir / "buttered-toast.yaml").read_text(), "keep")

    def test_remove_deletes_named_files_and_reports_missing(self):
        (self.dir / "popovers.yaml").write_text("x", encoding="utf-8")
        code, _out, err = run(
            import_recipes.main, "--remove", "popovers", "nope", recipes_dir=self.dir
        )
        self.assertEqual(code, 1)
        self.assertFalse((self.dir / "popovers.yaml").exists())
        self.assertIn("nope", err)

    def test_removal_rejects_paths_and_dry_run_preserves_file(self):
        target = self.dir / "toast.yaml"
        target.write_text("keep", encoding="utf-8")
        code, out, _ = run(
            import_recipes.main, "--remove", "toast", "--dry-run", recipes_dir=self.dir
        )
        self.assertEqual(code, 0)
        self.assertIn("would remove toast.yaml", out)
        self.assertTrue(target.exists())
        code, _, err = run(
            import_recipes.main,
            "--remove",
            "../toast",
            str(target.with_suffix("")),
            recipes_dir=self.dir,
        )
        self.assertEqual(code, 1)
        self.assertIn("invalid recipe slug", err)
        self.assertTrue(target.exists())

    def test_rejects_yaml_anchors_and_aliases_before_writing(self):
        self.source.write_text(
            "title: Toast\ningredients: &list [bread]\ninstructions: *list\n",
            encoding="utf-8",
        )
        code, _, err = run(import_recipes.main, str(self.source), recipes_dir=self.dir)
        self.assertEqual(code, 1)
        self.assertIn("anchors and aliases", err)
        self.assertFalse((self.dir / "toast.yaml").exists())


def fake_gh(view, threads):
    def runner(args):
        if args[0] == "pr":
            return json.dumps(view)
        return json.dumps(
            {
                "data": {
                    "repository": {
                        "pullRequest": {
                            "reviewThreads": {
                                "nodes": threads,
                                "pageInfo": {"hasNextPage": False, "endCursor": None},
                            }
                        }
                    }
                }
            }
        )

    return runner


VIEW = {
    "number": 7,
    "title": "T",
    "url": "u",
    "state": "OPEN",
    "isDraft": True,
    "headRefName": "b",
    "headRefOid": "a" * 40,
    "mergeable": "MERGEABLE",
    "mergeStateStatus": "BLOCKED",
    "reviewDecision": None,
    "statusCheckRollup": [
        {"name": "ci", "conclusion": "SUCCESS"},
        {"name": "lint", "conclusion": "FAILURE"},
        {"context": "legacy", "state": "PENDING"},
    ],
}


class PrStatusTest(unittest.TestCase):
    def test_snapshot_counts_checks_and_skips_resolved_threads(self):
        threads = [
            {
                "isResolved": False,
                "isOutdated": False,
                "path": "a.py",
                "line": 3,
                "comments": {
                    "nodes": [
                        {"author": {"login": "bot"}, "body": "fix  this", "url": "x"}
                    ]
                },
            },
            {
                "isResolved": True,
                "isOutdated": False,
                "path": "b.py",
                "line": 1,
                "comments": {"nodes": []},
            },
        ]
        snap = pr_status.snapshot(fake_gh(VIEW, threads), "o/r", 7)
        self.assertEqual(
            snap["checks"], {"passed": 1, "failed": ["lint"], "pending": ["legacy"]}
        )
        self.assertEqual(len(snap["unresolved_threads"]), 1)
        self.assertEqual(snap["unresolved_threads"][0]["excerpt"], "fix this")
        text = pr_status.format_snapshot(snap, show_threads=True)
        self.assertIn("draft, checks failing, 1 unresolved thread(s)", text)

    def test_unreadable_pr_returns_failure(self):
        def boom(args):
            raise RuntimeError("nope")

        code, _, err = run(pr_status.main, "9", runner=boom)
        self.assertEqual(code, 1)
        self.assertIn("#9", err)

    def test_fetches_all_pages_including_outdated_unresolved(self):
        calls = []

        def runner(args):
            calls.append(args)
            second = "cursor=next" in args
            page = {
                "nodes": (
                    [
                        {
                            "isResolved": False,
                            "isOutdated": True,
                            "path": "old",
                            "line": None,
                            "comments": {"nodes": []},
                        }
                    ]
                    if second
                    else []
                ),
                "pageInfo": {
                    "hasNextPage": not second,
                    "endCursor": None if second else "next",
                },
            }
            return json.dumps(
                {"data": {"repository": {"pullRequest": {"reviewThreads": page}}}}
            )

        threads = pr_status.unresolved_threads(runner, "o/r", 7)
        self.assertEqual([thread["path"] for thread in threads], ["old"])
        self.assertEqual(len(calls), 2)


class ReleaseVerifyTest(unittest.TestCase):
    def runner(self, conclusion):
        def inner(args):
            if args[0] == "run" and args[1] == "list":
                return json.dumps(
                    [
                        {
                            "databaseId": 5,
                            "status": "completed",
                            "conclusion": conclusion,
                            "headSha": "b" * 40,
                            "url": "u",
                            "createdAt": "t",
                        }
                    ]
                )
            return "l1\nl2\nboom"

        return inner

    def test_success_with_anonymous_pull(self):
        def fetcher(url, headers):
            if "/token?" in url:
                return 200, b'{"token":"anonymous-token"}'
            self.assertEqual(headers["Authorization"], "Bearer anonymous-token")
            return 200, b""

        code, out, _ = run(
            release_verify.main,
            "--version",
            "0.1.0",
            runner=self.runner("success"),
            fetcher=fetcher,
        )
        self.assertEqual(code, 0)
        self.assertIn("result: pass", out)

    def test_failed_run_prints_log_tail_and_private_package_fails(self):
        code, out, _ = run(
            release_verify.main,
            "--version",
            "0.1.0",
            "--log-tail",
            "1",
            runner=self.runner("failure"),
            fetcher=lambda url, headers: (401, b""),
        )
        self.assertEqual(code, 1)
        self.assertIn("| boom", out)
        self.assertNotIn("| l1", out)
        self.assertIn("FAILED", out)


if __name__ == "__main__":
    unittest.main()
