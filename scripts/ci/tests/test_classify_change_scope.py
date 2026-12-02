"""Documentation-only classification skips CI only for unchecked documentation."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import classify_change_scope as scope


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.name=test", "-c", "user.email=test@example.invalid",
         "-c", "init.defaultBranch=main", "-C", str(cwd), *args],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


class PathRules(unittest.TestCase):
    def test_wiki_and_general_docs_are_documentation(self):
        self.assertTrue(scope.is_documentation("docs/llm_wiki/entities/Task.md"))
        self.assertTrue(scope.is_documentation("docs/llm_wiki/.llm-wiki-manifest.json"))
        self.assertTrue(scope.is_documentation("docs/local-development.md"))
        self.assertTrue(scope.is_documentation("SECURITY.md"))

    def test_documents_read_by_full_pipeline_checks_run_everything(self):
        self.assertFalse(scope.is_documentation("README.md"))
        self.assertFalse(scope.is_documentation("docs/database-runtime-policy.md"))
        self.assertFalse(scope.is_documentation("docs/agent-team-setup.md"))
        self.assertFalse(scope.is_documentation("docs/runbooks/model-aware-routing.md"))

    def test_closeout_inventory_documents_are_derived(self):
        documents = scope._inventory_documents(scope.CLOSEOUT_INVENTORY)
        self.assertIn("docs/agent-team-setup.md", documents)
        self.assertTrue(documents <= scope.CHECKED_DOCUMENTS)
        self.assertFalse(scope.is_documentation("docs/runbooks/postgresql-operations.md"))

    def test_code_and_nested_markdown_are_not_documentation(self):
        self.assertFalse(scope.is_documentation("backend/app/main.py"))
        self.assertFalse(scope.is_documentation(".github/workflows/ci.yml"))
        self.assertFalse(scope.is_documentation("agent-skills/workchord-pm/SKILL.md"))
        self.assertFalse(scope.is_documentation("frontend/README.md"))
        self.assertFalse(scope.is_documentation("docs"))

    def test_mixed_or_empty_changes_run_everything(self):
        self.assertTrue(scope.docs_only(["docs/a.md", "SECURITY.md"]))
        self.assertFalse(scope.docs_only(["docs/a.md", "backend/app/main.py"]))
        self.assertFalse(scope.docs_only([]))


class GitClassification(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.repo = Path(self._dir.name)
        _git(self.repo, "init")
        (self.repo / "docs").mkdir()
        (self.repo / "docs" / "guide.md").write_text("one\n")
        (self.repo / "app.py").write_text("x = 1\n")
        _git(self.repo, "add", "-A")
        _git(self.repo, "commit", "-m", "base")
        self.base = _git(self.repo, "rev-parse", "HEAD")
        self._cwd = Path.cwd()

    def tearDown(self):
        self._dir.cleanup()

    def _commit(self, relative: str, text: str) -> str:
        path = self.repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        _git(self.repo, "add", "-A")
        _git(self.repo, "commit", "-m", "change")
        return _git(self.repo, "rev-parse", "HEAD")

    def _classify(self, event: str, base: str, head: str, predecessor_ok=lambda _sha: True) -> bool:
        import os
        os.chdir(self.repo)
        try:
            return scope.classify(event, base, head, predecessor_ok)
        finally:
            os.chdir(self._cwd)

    def test_docs_change_is_docs_only_for_pull_requests_and_pushes(self):
        head = self._commit("docs/guide.md", "two\n")
        self.assertTrue(self._classify("pull_request", self.base, head))
        self.assertTrue(self._classify("push", self.base, head))

    def test_code_change_runs_everything(self):
        head = self._commit("app.py", "x = 2\n")
        self.assertFalse(self._classify("pull_request", self.base, head))

    def test_unknown_event_or_base_runs_everything(self):
        head = self._commit("docs/guide.md", "two\n")
        self.assertFalse(self._classify("workflow_dispatch", self.base, head))
        self.assertFalse(self._classify("push", scope.ZERO_SHA, head))
        self.assertFalse(self._classify("push", "", head))
        self.assertFalse(self._classify("push", "f" * 40, head))

    def test_docs_push_needs_a_full_predecessor_but_pull_requests_do_not(self):
        head = self._commit("docs/guide.md", "two\n")
        seen = []

        def refused(sha):
            seen.append(sha)
            return False

        self.assertFalse(self._classify("push", self.base, head, refused))
        self.assertEqual(seen, [self.base])
        self.assertTrue(self._classify("pull_request", self.base, head, refused))
        self.assertEqual(seen, [self.base])

    def test_code_push_runs_everything_without_asking_for_evidence(self):
        head = self._commit("app.py", "x = 2\n")
        self.assertFalse(self._classify("push", self.base, head, lambda _sha: self.fail("not needed")))


WORKFLOW = ".github/workflows/ci.yml"


def _run(run_id=1, **overrides):
    run = {"id": run_id, "run_number": run_id, "event": "push", "head_branch": "main",
           "path": WORKFLOW, "status": "completed", "conclusion": "success"}
    return {**run, **overrides}


def _jobs(gate="success", full="success", docs="skipped"):
    return [{"name": scope.GATE_JOB, "conclusion": gate}, {"name": scope.FULL_JOB, "conclusion": full},
            {"name": scope.DOCS_JOB, "conclusion": docs}, {"name": "Unit tests", "conclusion": "success"}]


class PredecessorEvidence(unittest.TestCase):
    def check(self, runs, jobs=None, path=WORKFLOW):
        return scope.predecessor_ran_full(runs, lambda _id: jobs, path)

    def test_completed_full_success_allows_the_shortcut(self):
        self.assertTrue(self.check([_run()], _jobs()))
        self.assertTrue(self.check([_run(path=WORKFLOW + "@refs/heads/main")], _jobs()))

    def test_documentation_only_predecessor_with_green_gate_is_refused(self):
        self.assertFalse(self.check([_run()], _jobs(full="skipped", docs="success")))

    def test_unfinished_or_unsuccessful_runs_are_refused(self):
        for status, conclusion in (("in_progress", None), ("queued", None), ("pending", None),
                                   ("completed", "failure"), ("completed", "cancelled"),
                                   ("completed", "skipped"), ("completed", "timed_out"),
                                   ("completed", "action_required"), ("completed", None)):
            with self.subTest(status=status, conclusion=conclusion):
                self.assertFalse(self.check([_run(status=status, conclusion=conclusion)], _jobs()))

    def test_gate_or_full_job_results_must_be_green_and_docs_job_skipped(self):
        for kwargs in ({"gate": "failure"}, {"gate": "cancelled"}, {"gate": None}, {"full": "failure"},
                       {"full": "cancelled"}, {"full": None}, {"docs": "success"}, {"docs": None}):
            with self.subTest(**kwargs):
                self.assertFalse(self.check([_run()], _jobs(**kwargs)))
        self.assertFalse(self.check([_run()], [{"name": scope.GATE_JOB, "conclusion": "success"}]))
        self.assertFalse(self.check([_run()], []))

    def test_missing_or_unreadable_evidence_is_refused(self):
        self.assertFalse(self.check([], _jobs()))
        self.assertFalse(self.check(None, _jobs()))
        self.assertFalse(self.check({"workflow_runs": []}, _jobs()))
        self.assertFalse(self.check([_run()], None))
        self.assertFalse(self.check(["junk", None], _jobs()))
        self.assertFalse(self.check([_run()], _jobs(), path=""))

    def test_only_push_runs_of_this_workflow_on_main_count(self):
        for override in ({"event": "workflow_dispatch"}, {"event": "pull_request"}, {"head_branch": "topic"},
                         {"path": ".github/workflows/other.yml"}, {"id": "7"}):
            with self.subTest(**override):
                self.assertFalse(self.check([_run(**override)], _jobs()))

    def test_newest_run_decides_after_a_replaced_or_repeated_run(self):
        replaced = _run(1, conclusion="cancelled")
        self.assertFalse(self.check([_run(2, conclusion="success"), _run(3, status="in_progress", conclusion=None)], _jobs()))
        self.assertFalse(self.check([_run(1), _run(2, conclusion="cancelled")], _jobs()))
        self.assertTrue(self.check([replaced, _run(2)], _jobs()))

    def test_workflow_path_comes_from_the_workflow_ref(self):
        self.assertEqual(scope._workflow_path("owner/repo/.github/workflows/ci.yml@refs/heads/main"), WORKFLOW)
        self.assertEqual(scope._workflow_path(""), "")
        self.assertEqual(scope._workflow_path("owner/repo"), "")

    def test_lookup_without_credentials_or_api_access_is_refused(self):
        import os
        from unittest import mock
        with mock.patch.dict(os.environ, {"GITHUB_TOKEN": "", "GITHUB_REPOSITORY": "o/r",
                                          "GITHUB_WORKFLOW_REF": "o/r/" + WORKFLOW + "@refs/heads/main"}):
            self.assertFalse(scope.predecessor_is_full_success("a" * 40))
        env = {"GITHUB_TOKEN": "t", "GITHUB_REPOSITORY": "o/r", "GITHUB_WORKFLOW_REF": "o/r/" + WORKFLOW + "@refs/heads/main"}
        with mock.patch.dict(os.environ, env), mock.patch.object(scope, "_api_get", side_effect=OSError("offline")):
            self.assertFalse(scope.predecessor_is_full_success("a" * 40))
            self.assertFalse(scope.predecessor_is_full_success(scope.ZERO_SHA))

    def test_lookup_reads_runs_then_jobs_for_the_exact_commit(self):
        import os
        from unittest import mock
        calls = []

        def api(url, token):
            calls.append(url)
            if "/jobs" in url:
                return {"jobs": _jobs()}
            return {"workflow_runs": [_run(5)]}

        env = {"GITHUB_TOKEN": "t", "GITHUB_REPOSITORY": "o/r", "GITHUB_WORKFLOW_REF": "o/r/" + WORKFLOW + "@refs/heads/main"}
        with mock.patch.dict(os.environ, env), mock.patch.object(scope, "_api_get", side_effect=api):
            self.assertTrue(scope.predecessor_is_full_success("a" * 40))
        self.assertIn("head_sha=" + "a" * 40, calls[0])
        self.assertIn("event=push", calls[0])
        self.assertIn("/runs/5/jobs", calls[1])


if __name__ == "__main__":
    unittest.main()
