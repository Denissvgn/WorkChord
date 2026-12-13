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

    def test_explicit_absolute_path_works_outside_git(self):
        doc = self.root / self._write("docs/local guide.md", "[security](/SECURITY.md) [deploy](runbooks/deploy.md)\n")
        out, err = io.StringIO(), io.StringIO()
        # A caller outside Git can still use its directory for root-relative links.
        with mock.patch.object(links.Path, "cwd", return_value=self.root), \
             mock.patch.object(links, "_git", side_effect=FileNotFoundError("git")), \
             contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = links.main([str(doc)])
        self.assertEqual(code, 0)
        self.assertEqual(err.getvalue(), "")
        self.assertIn("Checked links in 1 changed Markdown file(s); 0 broken", out.getvalue())


class CommittedBranch(unittest.TestCase):
    """The link check diffs a committed branch against its base, from a real git repository."""

    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.repo = Path(self._dir.name)
        self._cwd = os.getcwd()
        os.chdir(self.repo)
        environment = mock.patch.dict(os.environ)
        environment.start()
        self.addCleanup(environment.stop)
        os.environ.pop("BASE_SHA", None)
        os.environ.pop("HEAD_SHA", None)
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
        path.write_bytes(text.encode("utf-8") if isinstance(text, str) else text)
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

    def test_default_uses_merge_base_with_origin_main(self):
        self._commit("docs/guide with spaces.md", "[gone](missing.md)\n", "Add guide")
        self._git("checkout", "-q", "main")
        self._commit("README.md", "# Upstream change\n", "Advance upstream")
        self._git("update-ref", "refs/remotes/origin/main", "main")
        self._git("checkout", "-q", "feature")

        backend = self.repo / "backend"
        backend.mkdir()
        for caller in (self.repo, backend):
            with self.subTest(caller=caller):
                os.chdir(caller)
                code, out, err = self._run([])
                self.assertEqual(code, 1)
                self.assertIn("docs/guide with spaces.md: link target does not exist: missing.md", err)
                self.assertIn("Checked links in 1 changed Markdown file(s); 1 broken", out)

    def test_missing_upstream_reports_how_to_supply_a_base(self):
        code, out, err = self._run([])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("Fetch origin/main", err)
        self.assertIn("--base", err)

    def test_unrelated_history_reports_how_to_restore_a_merge_base(self):
        orphan = self._git("commit-tree", "HEAD^{tree}", "-m", "Unrelated root").stdout.strip()
        self._git("update-ref", "refs/remotes/origin/main", orphan)

        code, out, err = self._run([])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("Cannot find a merge base", err)
        self.assertIn("deepen shallow history", err)

    def test_environment_base_and_head_are_used_without_origin_main(self):
        self._commit("docs/guide.md", "[readme](../README.md)\n", "Add guide")
        self._commit("docs/later.md", "[gone](missing.md)\n", "Add broken link at current HEAD")
        with mock.patch.dict(os.environ, {"BASE_SHA": "main", "HEAD_SHA": "HEAD^"}):
            code, out, err = self._run([])
            self.assertEqual(code, 0)
            self.assertEqual(err, "")
            self.assertIn("Checked links in 1 changed Markdown file(s); 0 broken", out)

        with mock.patch.dict(os.environ, {"BASE_SHA": "invalid", "HEAD_SHA": "invalid"}):
            code, out, _ = self._run(["--base", "main", "--head", "main"])
        self.assertEqual(code, 0)
        self.assertIn("Checked links in 0 changed Markdown file(s); 0 broken", out)

    def test_paths_with_spaces_ignore_environment_and_git_history(self):
        self._commit("backend/local guide.md", "[gone](missing.md)\n", "Add local guide")
        os.chdir(self.repo / "backend")
        with mock.patch.dict(os.environ, {"BASE_SHA": "invalid", "HEAD_SHA": "invalid"}), \
             mock.patch.object(links, "_git_revision") as git:
            code, _, err = self._run(["local guide.md"])
        git.assert_not_called()
        self.assertEqual(code, 1)
        self.assertIn("local guide.md: link target does not exist: missing.md", err)

    def test_explicit_and_diff_modes_anchor_links_at_checkout_root(self):
        doc = "backend/local guide.md"
        self._commit(doc, "[checkout](/README.md)\n", "Add guide")
        os.chdir(self.repo / "backend")
        for args in (["local guide.md"], [str(self.repo / doc)], ["--base", "main"]):
            with self.subTest(args=args):
                code, out, err = self._run(args)
                self.assertEqual(code, 0, err)
                self.assertEqual(err, "")
                self.assertIn("Checked links in 1 changed Markdown file(s); 0 broken", out)

    def test_requested_head_content_is_used_after_the_guide_is_fixed(self):
        self._commit("docs/guide.md", "[gone](missing.md)\n", "Add broken guide")
        self._commit("docs/guide.md", "[readme](../README.md)\n", "Fix guide")
        code, _, err = self._run(["--base", "main", "--head", "HEAD^"])
        self.assertEqual(code, 1)
        self.assertIn("docs/guide.md: link target does not exist: missing.md", err)

    def test_pull_request_head_checks_targets_from_its_own_tree(self):
        self._commit("docs/guide.md", "[upstream](/upstream.md) [readme](../README.md) [dir](/docs/)\n", "Add guide")
        pull_request_head = self._git("rev-parse", "HEAD").stdout.strip()
        self._git("checkout", "-q", "main")
        self._commit("upstream.md", "# Upstream\n", "Add upstream target")
        self._git("rm", "README.md")
        self._git("commit", "-qm", "Remove README upstream")
        self._git("checkout", "-q", "feature")
        self._git("merge", "-qm", "Merge upstream", "main")

        with mock.patch.dict(os.environ, {"BASE_SHA": "main", "HEAD_SHA": pull_request_head}):
            code, _, err = self._run([])
        self.assertEqual(code, 1)
        self.assertEqual(err, "docs/guide.md: link target does not exist: /upstream.md\n")

    def test_requested_tree_resolves_file_and_directory_symlinks(self):
        self._commit("assets/real dir/real file.txt", "target\n", "Add target")
        aliases = self.repo / "aliases"
        aliases.mkdir()
        for name, target in (
            ("file alias", "dir alias/real file.txt"),
            ("dir alias", "../assets/real dir"),
            ("missing file", "../assets/missing.txt"),
            ("missing dir", "../assets/missing dir"),
            ("loop", "loop"),
        ):
            (aliases / name).symlink_to(target)
        self._git("add", "aliases")
        self._commit("docs/guide with spaces.md", (
            "[file](</aliases/file alias>) [dir](</aliases/dir alias/>) "
            "[nested](<../aliases/dir alias/real file.txt>) "
            "[missing file](</aliases/missing file>) [missing dir](</aliases/missing dir/>) "
            "[missing child](</aliases/missing dir/item.txt>) "
            "[loop](/aliases/loop)\n"
        ), "Add links to aliases")
        self._git("rm", "assets/real dir/real file.txt")
        self._commit("assets/missing.txt", "later target\n", "Change targets")

        code, out, err = self._run(["--base", "main", "--head", "HEAD^"])
        self.assertEqual(code, 1)
        self.assertEqual(err.splitlines(), [
            "docs/guide with spaces.md: link target does not exist: /aliases/missing file",
            "docs/guide with spaces.md: link target does not exist: /aliases/missing dir/",
            "docs/guide with spaces.md: link target does not exist: /aliases/missing dir/item.txt",
            "docs/guide with spaces.md: link target does not exist: /aliases/loop",
        ])
        self.assertIn("Checked links in 1 changed Markdown file(s); 4 broken", out)

    def test_diff_reads_markdown_through_a_file_symlink(self):
        self._commit("docs/original.md", "[gone](missing.md)\n", "Add guide")
        (self.repo / "docs/alias.md").symlink_to("original.md")
        self._git("add", "docs/alias.md")
        self._git("commit", "-qm", "Link to guide")

        code, _, err = self._run(["--base", "HEAD^"])
        self.assertEqual(code, 1)
        self.assertEqual(err, "docs/alias.md: link target does not exist: missing.md\n")

    def test_unreadable_selected_document_fails(self):
        self._commit("docs/guide.md", b"\xff", "Add invalid Markdown")
        code, _, err = self._run(["--base", "main"])
        self.assertEqual(code, 1)
        self.assertIn("docs/guide.md: could not read Markdown", err)
        self.assertIn("UTF-8 encoded", err)

    def test_diff_ignores_deleted_documents_wiki_and_non_markdown(self):
        self._commit("docs/deleted.md", "[gone](missing.md)\n", "Add guide")
        base = self._git("rev-parse", "HEAD").stdout.strip()
        self._git("rm", "docs/deleted.md")
        self._commit("docs/llm_wiki/entities/A.md", "[gone](missing.md)\n", "Delete guide and add a wiki page")
        self._commit("docs/data.json", "{}\n", "Add data")
        code, out, err = self._run(["--base", base])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("Checked links in 0 changed Markdown file(s); 0 broken", out)

    def test_missing_positional_path_exits_nonzero(self):
        code, _, err = self._run(["docs/absent.md"])
        self.assertEqual(code, 1)
        self.assertIn("Path does not exist: docs/absent.md", err)


if __name__ == "__main__":
    unittest.main()
