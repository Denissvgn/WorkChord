"""The documentation job fails on relative links that point nowhere."""
import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_markdown_links as links


class BrokenLinks(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.root = Path(self._dir.name)
        (self.root / "docs" / "runbooks").mkdir(parents=True)
        (self.root / "docs" / "runbooks" / "deploy.md").write_text("# Deploy\n")
        (self.root / "SECURITY.md").write_text("# Security\n")

    def tearDown(self):
        self._dir.cleanup()

    def _write(self, relative: str, text: str) -> str:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return relative

    def test_existing_relative_and_external_links_pass(self):
        doc = self._write("docs/guide.md", (
            "[deploy](runbooks/deploy.md) [anchor](runbooks/deploy.md#steps) "
            "[root](../SECURITY.md) [web](https://example.org/x) [top](#intro) "
            "[mail](mailto:a@example.invalid) ![img](/SECURITY.md)\n"))
        self.assertEqual(links.broken_links(self.root, [doc]), [])

    def test_missing_target_is_reported(self):
        doc = self._write("docs/guide.md", "[gone](runbooks/missing.md)\n")
        self.assertEqual(
            links.broken_links(self.root, [doc]),
            ["docs/guide.md: link target does not exist: runbooks/missing.md"],
        )

    def test_wiki_pages_deleted_files_and_non_markdown_are_skipped(self):
        wiki = self._write("docs/llm_wiki/entities/A.md", "[gone](missing.md)\n")
        self.assertEqual(
            links.broken_links(self.root, [wiki, "docs/deleted.md", "docs/data.json"]),
            [],
        )


class CommittedBranch(unittest.TestCase):
    """The link check diffs a committed branch against its base, from a real git repository."""

    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.repo = Path(self._dir.name)
        self._cwd = os.getcwd()
        os.chdir(self.repo)
        self._git("init", "-q")
        self._git("symbolic-ref", "HEAD", "refs/heads/main")
        self._commit("README.md", "# Repo\n", "Initial commit")
        self._git("checkout", "-q", "-b", "feature")

    def tearDown(self):
        os.chdir(self._cwd)
        self._dir.cleanup()

    def _git(self, *args):
        return subprocess.run(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
             "-c", "commit.gpgsign=false", *args],
            cwd=self.repo, check=True, capture_output=True, text=True)

    def _commit(self, relative, text, message):
        path = self.repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        self._git("add", relative)
        self._git("commit", "-q", "-m", message)

    def _run(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = links.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_base_option_checks_markdown_committed_on_branch(self):
        self._commit("docs/guide.md", "[gone](missing.md)\n", "Add guide")
        code, out, err = self._run(["--base", "main"])
        self.assertEqual(code, 1)
        self.assertIn("docs/guide.md: link target does not exist: missing.md", err)
        self.assertIn("Checked links in 1 changed Markdown file(s); 1 broken", out)

        self._commit("docs/guide.md", "[readme](../README.md)\n", "Fix link")
        code, out, err = self._run(["--base", "main"])
        self.assertEqual(code, 0)
        self.assertIn("Checked links in 1 changed Markdown file(s); 0 broken", out)

    def test_unknown_flag_exits_with_usage_error(self):
        with self.assertRaises(SystemExit) as raised:
            self._run(["--bogus"])
        self.assertEqual(raised.exception.code, 2)

    def test_unresolvable_base_exits_nonzero(self):
        code, _, err = self._run(["--base", "origin/does-not-exist"])
        self.assertEqual(code, 1)
        self.assertIn("Cannot resolve base 'origin/does-not-exist'", err)

    def test_missing_base_without_environment_exits_nonzero(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("BASE_SHA", None)
            code, _, err = self._run([])
        self.assertEqual(code, 1)
        self.assertIn("No base commit", err)

    def test_missing_positional_path_exits_nonzero(self):
        code, _, err = self._run(["docs/absent.md"])
        self.assertEqual(code, 1)
        self.assertIn("Path does not exist: docs/absent.md", err)


if __name__ == "__main__":
    unittest.main()
