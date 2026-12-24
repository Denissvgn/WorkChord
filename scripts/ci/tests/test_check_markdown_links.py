"""The documentation job fails on relative links that point nowhere, down to the section."""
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


# Each rule: a document, the fragments GitHub resolves in it and plausible ones it does not.
ANCHOR_RULES = {
    "punctuation": ("## What's new? (v2.0) / more!", ["whats-new-v20--more"], ["what's-new", "whats-new-v2.0--more"]),
    "letter case": ("## Upgrade AND Rollback", ["upgrade-and-rollback"], ["Upgrade-AND-Rollback"]),
    "each space counts": ("##   Two  spaces   here   ", ["two--spaces---here"], ["two-spaces-here"]),
    "tab and no-break space": ("## Tab\there\u00a0too", ["tabheretoo"], ["tab-here-too"]),
    "underscores": ("## snake_case_name, _italic_, __init__ and a_**b**_c",
                    ["snake_case_name-italic-init-and-a_b_c"], ["snakecasename-italic-init-and-abc",
                                                                "snake_case_name-_italic_-__init__-and-a_b_c"]),
    "underscores around punctuation": ("## _(paren)_ x_(y)_ __a__b \\_c\\_ *a _b* d_",
                                       ["paren-x_y_-_a__b-_c_-a-_b-d"], ["paren-xy-ab-c-a-b-d"]),
    "inline code": ("## Run `__init__(x)` for `<name>`", ["run-__init__x-for-name"], ["run-initx-for"]),
    "link": ("## See the [guide](https://example.org/a_(b)) first", ["see-the-guide-first"],
             ["see-the-guidehttpsexampleorga_b-first"]),
    "reference link": ("## A [full][r] and [no][gone]\n\n[r]: https://example.org", ["a-full-and-nogone"],
                       ["a-fullr-and-nogone"]),
    "image": ("## ![badge](https://example.org/b.svg) Badge", ["-badge"], ["badge", "badge-badge"]),
    "linked image": ("## [![badge](b.svg)](https://example.org) Linked", ["-linked"], ["badge-linked"]),
    "inline HTML and entities": ("## <sub>Sub</sub> &amp; &lt;x&gt; <!-- hidden --> end", ["sub--x--end"],
                                 ["subsubsub--amp-ltxgt-end", "sub--x-hidden-end"]),
    "emoji": ("## \U0001f680 Start \U0001f680", ["-start-"], ["start", "-start"]),
    "emoji selectors and names": ("## \u26a0\ufe0f Warn :rocket:", ["\ufe0f-warn-rocket", "%EF%B8%8F-warn-rocket"],
                                  ["-warn-rocket", "\ufe0f-warn"]),
    "Cyrillic": ("## Настройка и Запуск: шаг №2", ["настройка-и-запуск-шаг-2",
                 "%D0%BD%D0%B0%D1%81%D1%82%D1%80%D0%BE%D0%B9%D0%BA%D0%B0-%D0%B8-%D0%B7%D0%B0%D0%BF%D1%83%D1%81%D0%BA"
                 "-%D1%88%D0%B0%D0%B3-2"], ["Настройка-и-Запуск-шаг-2", "настройка-и-запуск-шаг-№2"]),
    "other scripts": ("## Überblick 中文 ½ x² Ⅳ ΟΔΟΣ क्षत्रिय", ["überblick-中文--x-ⅳ-οδοσ-क्षत्रिय"],
                      ["überblick-中文-½-x²-ⅳ-οδοσ-क्षत्रिय", "uberblick"]),
    "repeated headings": ("## Dup\n\n## Dup\n\n## Dup 1\n\n## Dup", ["dup", "dup-1", "dup-1-1", "dup-2"], ["dup-3"]),
    "heading ending in a number": ("## Item-1\n\n## Item\n\n## Item", ["item-1", "item", "item-2"], ["item-3"]),
    "Setext": ("Setext *one*\n===\n\nSetext two\nlines\n---", ["setext-one", "setext-twolines"],
               ["setext-two-lines"]),
    "not Setext": ("| Cell |\n|---|\n| Row |\n---\n\n- List\n---\n\n> Quote\n---\n\nSpaced\n- - -\n\nEquals\n= =", [],
                   ["cell", "row", "-cell-----row-", "list", "quote", "spaced", "equals"]),
    "closing hashes": ("## Closed ##\n\n## Hash#inside#\n\n#NotAHeading", ["closed", "hashinside"],
                       ["closed-", "notaheading"]),
    "HTML heading": ('<h2 align="center">Dup</h2>\n\n## Dup\n\n<h3><code>a_b</code> x</h3>', ["dup", "dup-1", "a_b-x"],
                     ["dup-2"]),
    "explicit anchors": ('<a name="Named-Here"></a>\n<a id=bare></a> <span id=\'span\'>x</span>\n\n'
                         '## Own <a name="inner"></a> anchor', ["Named-Here", "user-content-Named-Here", "bare", "span",
                                                               "inner", "own--anchor"], ["named-here", "own-anchor"]),
    "anchors in code and comments": ('`<a name="in-span"></a>`\n\n<!-- <a name="in-comment"></a> -->\n\n'
                                     '```html\n<a name="in-fence"></a>\n```\n\n<a data-id="data">x</a>', [],
                                     ["in-span", "in-comment", "in-fence", "data"]),
    "code blocks": ("```\n## Fenced\n```\n\n~~~~\n~~~\n## Still fenced\n~~~~\n\n    ## Indented\n\n"
                    "1. item\n\n   ```\n   ## Listed fence\n   ```\n\n> ```\n> ## Quoted fence\n> ```\n\n## After",
                    ["after"], ["fenced", "still-fenced", "indented", "listed-fence", "quoted-fence"]),
    "comments and raw HTML": ("<!--\n## Commented\n-->\n\n<div>\n## Raw\n</div>\n\n<details>\n\n## Folded\n\n</details>",
                              ["folded"], ["commented", "raw"]),
    "containers": ("> ## Quoted\n\n- ## Listed\n\n1. item\n\n   ## Under item\n\n- a\n    - b\n\n      ## Deep",
                   ["quoted", "listed", "under-item", "deep"], ["item"]),
    "front matter": ("---\nname: role\ndescription: text\n---\n\n## Body", ["body"], ["name-roledescription-text"]),
    "page top": ("No headings.", ["", "top"], ["bottom"]),
}


class SectionLinks(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.root = Path(self._dir.name)

    def tearDown(self):
        self._dir.cleanup()

    def _write(self, relative: str, text: str) -> str:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return relative

    def _missing(self, *paths):
        return [problem.message() for problem in links._local_sections(self.root, list(paths))]

    def test_every_heading_rule_accepts_good_fragments_and_rejects_bad_ones(self):
        for name, (document, good, bad) in ANCHOR_RULES.items():
            with self.subTest(rule=name):
                self._write("docs/target.md", document + "\n")
                source = self._write("docs/source.md", "".join(f"[good](target.md#{fragment})\n" for fragment in good))
                self.assertEqual(self._missing(source), [])
                self._write("docs/source.md", "".join(f"[bad](target.md#{fragment})\n" for fragment in bad))
                self.assertEqual([problem.target for problem in links._local_sections(self.root, [source])],
                                 [f"target.md#{fragment}" for fragment in bad])

    def test_broken_section_names_source_line_destination_and_fragment(self):
        self._write("docs/runbooks/deploy.md", "## Roll back\n")
        source = self._write("docs/guide.md", (
            "## Start here\n\n[same](#start-here) [other](runbooks/deploy.md#roll-back) "
            "[root](/docs/runbooks/deploy.md#roll-back) [angle](<runbooks/deploy.md#roll-back>)\n"
            "[same gone](#start)\n![gone](runbooks/deploy.md#rollback \"title\")\n"
            "[![badge](b.svg)](runbooks/deploy.md#linked)\n"))
        self.assertEqual(self._missing(source), [
            'docs/guide.md:4: section does not exist: #start (no heading or anchor "start" in docs/guide.md)',
            'docs/guide.md:5: section does not exist: runbooks/deploy.md#rollback '
            '(no heading or anchor "rollback" in docs/runbooks/deploy.md)',
            'docs/guide.md:6: section does not exist: runbooks/deploy.md#linked '
            '(no heading or anchor "linked" in docs/runbooks/deploy.md)',
        ])

    def test_links_in_code_and_comments_are_not_section_links(self):
        source = self._write("docs/guide.md", (
            "`[span](#a)` ``[double ` tick](#b)``\n\n```\n[fence](#c)\n```\n\n    [indented](#d)\n\n"
            "<!-- [comment](#e) -->\n\n<div>\n[raw](#f)\n</div>\n\n\\`[escaped tick](#g)\\`\n"))
        self.assertEqual([problem.fragment for problem in links._local_sections(self.root, [source])], ["g"])

    def test_only_local_markdown_destinations_have_sections(self):
        self._write("docs/run.py", "pass\n")
        self._write("docs/sub/README.md", "# Sub\n")
        source = self._write("docs/guide.md", (
            "[web](https://example.org/x.md#gone) [mail](mailto:a@example.invalid#x) [code](run.py#L1) "
            "[dir](sub/#gone) [absent](absent.md#gone) [plain](sub/README.md)\n"))
        self.assertEqual(self._missing(source), [])
        self.assertEqual(links.broken_links(self.root, [source]),
                         ["docs/guide.md: link target does not exist: absent.md#gone"])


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

    def _main_has(self, files):
        self._git("checkout", "-q", "main")
        for relative, text in files.items():
            self._commit(relative, text, f"Add {relative}")
        self._git("checkout", "-q", "-B", "feature", "main")

    def test_renamed_heading_is_found_through_an_unchanged_link(self):
        self._main_has({"docs/guide.md": "## Install\n",
                        "agent-skills/role/SKILL.md": "[install](../../docs/guide.md#install)\n"})
        self._commit("docs/guide.md", "## Set up\n", "Rename the section")
        expected = ('agent-skills/role/SKILL.md:1: section does not exist: ../../docs/guide.md#install '
                    '(no heading or anchor "install" in docs/guide.md)')
        for caller in (self.repo, self.repo / "docs"):
            with self.subTest(caller=caller):
                os.chdir(caller)
                code, out, err = self._run(["--base", "main"])
                self.assertEqual(code, 1)
                self.assertEqual(err, expected + "\n")
                self.assertIn("Checked links in 1 changed Markdown file(s); 1 broken", out)
        for caller, spelled in ((self.repo, "agent-skills/role/SKILL.md"),
                                (self.repo / "agent-skills", "role/SKILL.md")):
            with self.subTest(explicit=spelled):
                os.chdir(caller)
                code, _, err = self._run([spelled])
                self.assertEqual(code, 1)
                self.assertEqual(err, expected.replace("agent-skills/role/SKILL.md", spelled) + "\n")

    def test_renamed_heading_fails_the_script_the_documentation_job_runs(self):
        self._main_has({"docs/guide.md": "## Install\n", "docs/index.md": "[install](guide.md#install)\n"})
        self._commit("docs/guide.md", "## Set up\n", "Rename the section")
        environment = {**os.environ, "BASE_SHA": "main", "HEAD_SHA": self._git("rev-parse", "HEAD").stdout.strip()}
        result = subprocess.run([sys.executable, links.__file__], cwd=self.repo, env=environment,
                                capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("docs/index.md:1: section does not exist: guide.md#install", result.stderr)
        self.assertIn("1 broken", result.stdout)

    def test_sections_come_from_the_requested_head_not_the_working_copy(self):
        self._main_has({"docs/guide.md": "## Install\n", "docs/index.md": "[install](guide.md#install)\n"})
        self._commit("docs/guide.md", "## Set up\n", "Rename the section")
        (self.repo / "docs/guide.md").write_text("## Install\n")
        (self.repo / "docs/index.md").write_text("[install](guide.md#install) [more](guide.md#more)\n")
        code, _, err = self._run(["--base", "main"])
        self.assertEqual(code, 1)
        self.assertEqual(len(err.splitlines()), 1)
        self.assertIn("guide.md#install", err)
        self._git("checkout", "-q", "--", "docs")
        self._commit("docs/index.md", "[set up](guide.md#set-up)\n", "Follow the rename")
        (self.repo / "docs/guide.md").write_text("## Install\n")
        code, out, err = self._run(["--base", "main"])
        self.assertEqual((code, err), (0, ""), out)

    def test_sections_broken_before_the_change_are_listed_without_failing(self):
        self._main_has({"docs/guide.md": "## Install\n",
                        "agent-skills/role/SKILL.md": "[old](../../docs/guide.md#old)\n",
                        "docs/index.md": "[older](guide.md#older)\n"})
        self._commit("docs/index.md", "# Index\n\n[older](guide.md#older)\n", "Edit around an old link")
        code, out, err = self._run(["--base", "main"])
        self.assertEqual((code, err), (0, ""))
        self.assertIn("Already broken before this change: docs/index.md:3: section does not exist: guide.md#older", out)
        self.assertIn("Already broken before this change: agent-skills/role/SKILL.md:1:", out)
        self.assertIn("Checked links in 1 changed Markdown file(s); 0 broken; "
                      "2 section link(s) already broken before this change", out)

        self._commit("docs/index.md", "[older](guide.md#older)\n[again](guide.md#older)\n[new](guide.md#new)\n",
                     "Add broken links")
        code, out, err = self._run(["--base", "main"])
        self.assertEqual(code, 1)
        self.assertEqual([line.split(": section")[0] for line in err.splitlines()],
                         ["docs/index.md:2", "docs/index.md:3"])
        self.assertIn("2 broken or unreadable; 2 section link(s) already broken before this change", out)

    def test_the_baseline_is_the_merge_base(self):
        self._main_has({"docs/guide.md": "## Install\n", "docs/index.md": "[install](guide.md#install)\n"})
        self._commit("docs/guide.md", "## Set up\n", "Rename the section")
        self._git("checkout", "-q", "main")
        self._commit("docs/guide.md", "## Set up\n\nRenamed upstream as well.\n", "Rename the section on main too")
        code, _, err = self._run(["--base", "main", "--head", "feature"])
        self.assertEqual(code, 1)
        self.assertIn("guide.md#install", err)

    def test_range_skips_wiki_sources_deleted_files_and_documents_out_of_scope(self):
        self._main_has({"docs/guide.md": "## Install\n",
                        "docs/gone.md": "[install](guide.md#install)\n",
                        "docs/llm_wiki/page.md": "[install](../guide.md#install)\n",
                        "docs/points-at-gone.md": "[gone](gone.md#x) [web](https://example.org/#x)\n",
                        "docs/run.py": "pass\n",
                        "docs/code.md": "[code](run.py#L1)\n",
                        "notes/index.md": "[install](../docs/guide.md#install)\n"})
        self._git("rm", "-q", "docs/gone.md")
        self._commit("docs/guide.md", "## Set up\n", "Rename and delete")
        code, out, err = self._run(["--base", "main"])
        self.assertEqual((code, err), (0, ""), out)
        self.assertIn("Checked links in 1 changed Markdown file(s); 0 broken", out)
        self.assertNotIn("Already broken", out)

    def test_changed_documents_outside_the_scanned_folders_have_their_sections_checked(self):
        self._commit("README.md", "# Repo\n\n[top](#repo) [gone](#gone)\n", "Link within the readme")
        code, _, err = self._run(["--base", "main"])
        self.assertEqual(code, 1)
        self.assertEqual(err, 'README.md:3: section does not exist: #gone '
                              '(no heading or anchor "gone" in README.md)\n')

    def test_range_resolves_sections_through_symlinks(self):
        (self.repo / "docs").mkdir()
        (self.repo / "docs/alias.md").symlink_to("guide.md")
        self._git("add", "docs/alias.md")
        self._main_has({"docs/guide.md": "## Install\n", "docs/index.md": "[install](alias.md#install)\n"})
        self._commit("docs/guide.md", "## Set up\n", "Rename the section")
        code, _, err = self._run(["--base", "main"])
        self.assertEqual(code, 1)
        self.assertIn('docs/index.md:1: section does not exist: alias.md#install '
                      '(no heading or anchor "install" in docs/alias.md)', err)

    def test_unreadable_destinations_and_git_failures_fail_the_run(self):
        self._main_has({"docs/guide.md": "## Install\n", "docs/index.md": "[install](guide.md#install)\n"})
        self._commit("docs/guide.md", b"\xff", "Corrupt the guide")
        self._commit("docs/index.md", "[install](guide.md#install)\n\nMore.\n", "Edit the index")
        code, _, err = self._run(["--base", "main"])
        self.assertEqual(code, 1)
        self.assertIn("docs/index.md:1: section does not exist: guide.md#install "
                      "(could not read docs/guide.md to check the section:", err)

        self._commit("docs/guide.md", "## Set up\n", "Restore the guide under a new heading")
        git = links._git
        base = self._git("rev-parse", "main").stdout.strip()
        # An unchanged source and a blob at the base: neither may be skipped when git cannot read it.
        self._commit("docs/index.md", "[install](guide.md#install)\n", "Restore the index")
        unchanged_head = self._git("rev-parse", "HEAD").stdout.strip()
        for blob in (f"{unchanged_head}:docs/index.md", f"{base}:docs/guide.md"):
            with self.subTest(blob=blob.split(":")[1]):
                def unavailable(root, *args, failing=blob):
                    if args[-1] == failing:
                        raise subprocess.CalledProcessError(128, "git")
                    return git(root, *args)

                with mock.patch.object(links, "_git", side_effect=unavailable):
                    code, out, err = self._run(["--base", "main"])
                self.assertEqual((code, out), (1, ""))
                self.assertIn("Could not read the repository tree", err)

    def test_a_document_unreadable_at_the_base_does_not_excuse_a_missing_section(self):
        self._main_has({"docs/guide.md": b"\xff", "docs/index.md": "[install](guide.md#install)\n"})
        self._commit("docs/guide.md", "## Set up\n", "Repair the guide under another heading")
        code, _, err = self._run(["--base", "main"])
        self.assertEqual(code, 1)
        self.assertIn('no heading or anchor "install" in docs/guide.md', err)

    def test_every_spelling_excludes_generated_pages_and_counts_other_documents(self):
        broken = "[gone](#gone)\n"
        for relative in ("docs/llm_wiki/entities/A.md", "docs/guide.md"):
            self._commit(relative, broken, f"Add {relative}")
        (self.repo / "docs/runbooks").mkdir()
        alias = Path(f"{self.repo}-alias")
        alias.symlink_to(self.repo, target_is_directory=True)
        self.addCleanup(alias.unlink)

        def spellings(caller, relative):
            local = os.path.relpath(self.repo / relative, caller)
            return {local, f"./{local}", str(self.repo / relative), str(alias / relative),
                    os.path.join("..", caller.name, local) if caller != self.repo else f"docs/../{relative}"}

        for caller in (self.repo, self.repo / "docs", self.repo / "docs/runbooks"):
            os.chdir(caller)
            for spelled in spellings(caller, "docs/llm_wiki/entities/A.md"):
                with self.subTest(caller=caller.name, generated=spelled):
                    code, out, err = self._run([spelled])
                    self.assertEqual((code, err), (0, ""))
                    self.assertIn("Checked links in 0 changed Markdown file(s); 0 broken", out)
            for spelled in spellings(caller, "docs/guide.md"):
                with self.subTest(caller=caller.name, authored=spelled):
                    code, out, err = self._run([spelled])
                    self.assertEqual(code, 1)
                    self.assertEqual(err, f'{spelled}:1: section does not exist: #gone '
                                          '(no heading or anchor "gone" in docs/guide.md)\n')
                    self.assertIn("Checked links in 1 changed Markdown file(s); 1 broken", out)

    def test_missing_positional_path_exits_nonzero(self):
        code, _, err = self._run(["docs/absent.md"])
        self.assertEqual(code, 1)
        self.assertIn("Path does not exist: docs/absent.md", err)


if __name__ == "__main__":
    unittest.main()
