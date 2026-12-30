"""One plan names every check with its reason, and only complete evidence of the planned commit satisfies it."""

import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import xml.etree.ElementTree as ET

import yaml

SCRIPTS = Path(__file__).resolve().parents[1]
REPO = SCRIPTS.parents[1]
sys.path.insert(0, str(SCRIPTS))
import check_plan as plans
import check_results as results
import run_backend_checks

HOSTED, DOCKER, NATIVE = plans.HOSTED, plans.DOCKER, plans.NATIVE
COPIED = (".github", "config/model-aware-routing-closeout.json", "backend/app/ci_scope.py", "backend/pyproject.toml",
          "backend/build-requirements.lock", "backend/requirements.lock", "backend/test-requirements.lock",
          "frontend/package-lock.json", "scripts/ci/shared_frontend_files.json")
FILES = {
    "backend/app/__init__.py": "", "backend/app/services/__init__.py": "", "backend/app/schemas/__init__.py": "",
    "backend/app/schemas/task.py": "TASK = 1\n", "backend/app/authority.py": "A = 1\n",
    "backend/app/refusal_next_steps.py": "NEXT = {}\n",
    "backend/app/services/label_service.py": "NAME = 'Bug'\n",
    "backend/app/services/alpha.py": "ALPHA = 1\n", "backend/app/services/hidden.py": "HIDDEN = 1\n",
    "backend/app/services/lonely.py": "LONELY = 1\n",
    "backend/tests/__init__.py": "", "backend/tests/conftest.py": "",
    "backend/tests/test_alpha.py": "from app.services.alpha import ALPHA\n",
    "backend/tests/test_label.py": "from app.services.label_service import NAME\n",
    "backend/tests/test_next.py": "from app.refusal_next_steps import NEXT\n",
    "backend/tests/test_other.py": "",
    # The name is put together at run time, so the graph cannot see it.
    "backend/tests/test_hidden.py": "from importlib import import_module\nM = import_module('app.services.' + 'hid' + 'den')\n",
    "backend/tests/test_server_features.py": "",
    "frontend/package.json": json.dumps({"scripts": {"pretest:run": "node --test scripts/tool.test.mjs"}}),
    "frontend/vite.config.ts": "export default {}\n", "frontend/scripts/tool.test.mjs": "",
    "frontend/src/a.ts": "a\n", "frontend/src/a.test.ts": "", "frontend/src/b.test.ts": "", "frontend/src/c.test.ts": "",
    "android-companion/app/build.gradle.kts": "", "docs/guide.md": "guide\n", "LICENSE": "",
}
BACKEND = sorted(path for path in FILES if re.search(r"backend/tests/test_", path))
START, END = "2026-12-01T10:00:00Z", "2026-12-01T10:30:00Z"


def git(root, *args):
    return subprocess.run(["git", "-c", "user.name=test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false",
                           "-C", str(root), *args], check=True, capture_output=True, text=True).stdout.strip()


def text_of(content):
    return content if isinstance(content, str) else json.dumps(content)


def write(root, files):
    for path, text in files.items():
        target = Path(root) / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text_of(text))


def commit(root, files, message="change"):
    write(root, files)
    git(root, "add", "-A")
    git(root, "commit", "-q", "--allow-empty", "-m", message)
    return git(root, "rev-parse", "HEAD")


def junit(cases):
    """A report as pytest and vitest write it, from (classname, name, outcome[, opened]) rows."""
    suites = ET.Element("testsuites")
    suite = ET.SubElement(suites, "testsuite")
    for owner, name, outcome, *opened in cases:
        case = ET.SubElement(suite, "testcase", classname=owner, name=name, time="0.5")
        if opened and opened[0]:
            ET.SubElement(ET.SubElement(case, "properties"), "property", name=results.OPENED, value="True")
        if outcome != "passed":
            ET.SubElement(case, {"failed": "failure"}.get(outcome, outcome))
    return ET.tostring(suites, encoding="unicode")


def command(label, *argv, status="passed"):
    return {"label": label, "argv": list(argv), "kind": "command", "status": status, "log": f"{label}.log",
            "exit_code": 0 if status == "passed" else 1, "duration_seconds": 2.0}


def receipt(revision, scope, commands, **more):
    bad = any(item["status"] != "passed" for item in commands)
    return {"schema_version": 2, "status": "failed" if bad else "passed", "checks": [scope], "revision": revision,
            "access": "trusted-local", "started_at": "2026-12-01T10:05:00+00:00", "commands": commands, **more}


def complete(files):
    """The files of a finished run: each command has its log, and the receipt lists every file with its digest."""
    record = files["receipt.json"]
    files = {**{item["log"]: f"output of {item['label']}\n" for item in record["commands"]}, **files}
    # The runner writes the list of a frontend part after the receipt.
    listed = {name: hashlib.sha256(text_of(content).encode()).hexdigest() for name, content in files.items()
              if name not in ("receipt.json", "part.json")}
    counts = {}
    for name in files:
        with contextlib.suppress(ET.ParseError):
            cases = list(ET.fromstring(files[name]).iter("testcase")) if name.endswith(".xml") else []
            counts[name] = {"tests": len(cases), "skipped": sum(case.find("skipped") is not None for case in cases)}
    return {**files, "receipt.json": {**record, "artifacts": listed, "junit": counts}}


def case_names(paths, scope):
    return [f"{path.removeprefix('backend/')}::test_{scope}" for path in paths]


def shard_list(part, scope):
    lists = {"heavy": case_names(BACKEND[:2], scope), "rest": case_names(BACKEND[2:], scope)}
    return {"shard": part, "inventory_sha256": plans.digest(lists), "nodeids": lists[part]}


def module(path):
    return path.removeprefix("backend/").removesuffix(".py").replace("/", ".")


def lane_folder(revision, lane, failing=(), skipped=()):
    """The files of one artifact for a lane such as ``sqlite heavy`` or ``frontend 2``."""
    scope, _, part = lane.partition(" ")
    if scope == "browser":
        name = "managed-browser.json" if part == "managed" else "browser.json"
        return complete({"receipt.json": receipt(revision, scope, [command("browser")], access=part), name: {"status": "passed"}})
    if scope == "frontend":
        name = {"1": "a", "2": "b", "3": "c"}[part]
        also = {"1": "frontend-lint", "2": "frontend-build", "3": "frontend-node-tests"}[part]
        cases = [(f"src/{name}.test.ts", "one", "passed"), (f"src/{name}.test.ts", "one", "passed")]
        node = {"frontend-node-tests.log": "# tests 4\n# pass 4\n# fail 0\n# skipped 0\n"} if part == "3" else {}
        return complete({"receipt.json": receipt(revision, scope, [command("frontend-tests", f"--shard={part}/3"), command(also)]),
                         "frontend.xml": junit(cases), "part.json": {"files": [f"src/{name}.test.ts"]}, **node})
    files = BACKEND[:2] if part == "heavy" else BACKEND[2:]
    cases = [(module(path), f"test_{scope}", "failed" if path in failing else "skipped" if path in skipped else "passed",
              scope == "postgresql") for path in files]
    status = "failed" if set(failing) & set(files) else "passed"
    folder = {"receipt.json": receipt(revision, scope, [command(scope, "--database-shard", part, status=status)]),
              f"{scope}.xml": junit(cases)}
    if status == "passed":
        folder["shard.json"] = shard_list(part, scope)
    if (scope, part) == ("postgresql", "rest"):
        folder["schema-diff.json"] = {"missing_from_sqlite": []}
    return complete(folder)


def hosted_evidence(folder, plan, revision, *, event="push", head=None, attempt=1, failing=(), skipped=()):
    """A complete run of the planned jobs in the form that the GitHub API and the artifacts have."""
    jobs = {}
    for check in plan["environments"][HOSTED]["checks"]:
        job = jobs.setdefault(check["job"], {
            "name": check["job"], "run_id": 7, "head_sha": head or revision, "run_attempt": attempt, "status": "completed",
            "conclusion": "success", "started_at": START,
            "completed_at": END, "labels": [check["runs_on"]], "runner_group_name": "GitHub Actions", "steps": []})
        if check["step"] not in [step["name"] for step in job["steps"]]:
            job["steps"].append({"name": check["step"], "conclusion": "success", "started_at": START, "completed_at": END})
        if check["lane"]:
            files = lane_folder(revision, check["lane"], failing, skipped)
            write(folder / "artifacts" / check["lane"].replace(" ", "-"), files)
            if files["receipt.json"]["status"] == "failed":
                job["conclusion"] = job["steps"][-1]["conclusion"] = "failure"
    write(folder, {"run.json": {"id": 7, "event": event, "head_sha": head or revision, "run_attempt": attempt,
                                "status": "completed", "conclusion": "success", "head_branch": "main", "run_number": 1,
                                "path": ".github/workflows/ci.yml"},
                   "jobs.json": {"total_count": len(jobs), "jobs": list(jobs.values())}})
    return folder


def native_evidence(folder, revision, check, files=None, **changes):
    """The record of one run of the wrapper and the reports it left."""
    tools = {"POSTGRES_ADMIN_URL": True, "docker": True, "node": True}
    record = {"record_version": 1, "command": "selected", "system": "Linux", "machine": "x86_64", "revision": revision,
              "clean_before": True, "clean_after": True, "options": [], "narrowed": [], "files": [], "tools": tools,
              "exit_status": 0, "seconds": 3.0, "counts": None}
    if check == "helpers":
        record.update(command="helpers", counts={"passed": 3, "failed": 0, "skipped": 0})
        write(folder, {"helpers.json": record["counts"]})
    elif check == "backend":
        rows = [(module(path), name, "passed", name == "test_postgresql") for path in files for name in ("test_sqlite", "test_postgresql")]
        write(folder, {"backend.xml": junit(rows)})
    else:
        record["command"] = "runner"
        steps = [command(label) for label in ("frontend-tests", "frontend-lint", "frontend-build", "frontend-node-tests")]
        write(folder / "runner", complete({"receipt.json": receipt(revision, "frontend", steps),
                                           "frontend.xml": junit([(f"src/{name}.test.ts", "one", "passed") for name in "abc"]),
                                           "frontend-node-tests.log": "ℹ tests 4\nℹ pass 4\nℹ fail 0\nℹ skipped 0\n"}))
    record["artifacts"] = {str(path.relative_to(folder)): hashlib.sha256(path.read_bytes()).hexdigest()
                           for path in folder.rglob("*") if path.is_file() and path.name != "native.json"} if folder.exists() else {}
    write(folder, {"native.json": {**record, **changes}})
    return folder


class PlanCase(unittest.TestCase):
    # Building the plan a second time costs most of a comparison. Classes about something else leave it out.
    checks_staleness = True

    @classmethod
    def setUpClass(cls):
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.template = Path(temporary.name).resolve() / "repo"
        cls.template.mkdir()
        git(cls.template, "init", "-q", "-b", "main")
        for path in COPIED:
            target = cls.template / path
            target.parent.mkdir(parents=True, exist_ok=True)
            (shutil.copytree if (REPO / path).is_dir() else shutil.copyfile)(REPO / path, target)
        cls.first = commit(cls.template, FILES, "base")

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.temp = Path(temporary.name).resolve()
        self.root = shutil.copytree(self.template, self.temp / "repo")
        self.base = self.first
        if not self.checks_staleness:
            patched = mock.patch.object(results, "stale", return_value=[])
            patched.start()
            self.addCleanup(patched.stop)

    def plan(self, files=None, **options):
        if files is not None:
            commit(self.root, files)
        return plans.build(self.root, options.pop("base", self.base), **options)

    def run_tool(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            status = plans.main([str(arg) for arg in args])
        self.assertNotIn("Traceback", err.getvalue())
        return status, out.getvalue(), err.getvalue()

    def compare(self, plan, *args, base=None):
        """The exit status and the report for a plan and some evidence."""
        write(self.temp, {"plan.json": plan})
        target = self.temp / "report.json"
        target.unlink(missing_ok=True)
        status, _out, err = self.run_tool("compare", "--checkout", self.root, "--base", base or self.base,
                                          "--plan", self.temp / "plan.json", "--output", target, *args)
        report = json.loads(target.read_text()) if target.exists() else None
        if report:
            self.assertNotIn('"applied": true', target.read_text())
        return status, report if report else err

    def assert_every_loss_is_noticed(self, folder, judge):
        """Take away each file and each entry of the lists, one at a time. No answer may stay as good as it was."""
        def passed():
            try:
                return [item["result"] for item in judge() if item.get("required", True)].count("passed")
            except (OSError, ValueError, LookupError, TypeError, AttributeError):
                return -1

        whole = passed()
        self.assertGreater(whole, 0)
        records = [path for path in folder.rglob("*.json") if path.name in ("receipt.json", "native-receipt.json", "native.json")]
        for path in sorted(path for path in folder.rglob("*") if path.is_file()):
            content = path.read_text()
            with self.subTest(gone=str(path.relative_to(folder))):
                path.unlink()
                self.assertLess(passed(), whole)
                listing = [record for record in records if path != record and path.is_relative_to(record.parent)
                           and str(path.relative_to(record.parent)) in json.loads(record.read_text())["artifacts"]]
                kept = {record: record.read_text() for record in listing}
                for record in listing:
                    data = json.loads(kept[record])
                    del data["artifacts"][str(path.relative_to(record.parent))]
                    record.write_text(json.dumps(data))
                self.assertLess(passed(), whole, "when no list names it either")
                if content:
                    path.write_text("")
                    self.assertLess(passed(), whole, "when it is empty")
                path.write_text(content)
                for record, before in kept.items():
                    record.write_text(before)
        self.assertEqual(passed(), whole)

    def results(self, report, environment=HOSTED):
        found = {}
        for item in report["environments"][environment]["checks"]:
            key = item["check"] if item["job"] is None else (item["check"], item["job"])
            found[key] = item["result"]
        return found


class PlanTests(PlanCase):
    def test_a_plan_names_commits_changes_consumers_and_every_job(self):
        head = commit(self.root, {"backend/app/services/alpha.py": "ALPHA = 2\n"})
        plan = self.plan()
        self.assertEqual((plan["identity"]["base"], plan["identity"]["tested"]), (self.base, head))
        self.assertEqual(plan["changes"], {"backend/app/services/alpha.py": "M"})
        self.assertEqual(plan["consumers"], {"backend/tests/test_alpha.py": "imports or names a changed module",
                                             "backend/tests/test_server_features.py": "always run"})
        self.assertEqual(plan["smaller_run"], {"applied": False, "backend_files": sorted(plan["consumers"])})
        hosted = plan["environments"][HOSTED]
        self.assertEqual((hosted["scope"], len(hosted["jobs"]), hosted["unclassified"]), ("full", 14, []))
        self.assertEqual(plan["environments"][DOCKER]["unmet"], {})
        self.assertIn("backend", plan["disagreements"])

    def test_the_wrapper_runs_exactly_the_planned_backend_files(self):
        for path in ("backend/app/services/alpha.py", "backend/app/authority.py"):
            with self.subTest(path=path), contextlib.redirect_stdout(io.StringIO()):
                self.base = git(self.root, "rev-parse", "HEAD")
                head = commit(self.root, {path: "ALPHA = 2\n"})
                planned = self.plan()["environments"][NATIVE]["backend_files"]
                paths = run_backend_checks.selected_paths(self.root, self.base, head)
                self.assertEqual(paths, ["tests"] if isinstance(planned, int) else [name.removeprefix("backend/") for name in planned])

    def test_documentation_runs_two_jobs_and_a_push_needs_the_run_before(self):
        plan = self.plan({"docs/guide.md": "more\n"})
        jobs = ["Change scope", "Documentation checks", "Source and build checks"]
        self.assertEqual(plan["environments"][HOSTED]["jobs"], jobs)
        full = plans.build(self.root, self.base, event="workflow_dispatch")
        before = hosted_evidence(self.temp / "before", full, self.base)
        records = json.loads((before / "jobs.json").read_text())
        records["jobs"].append({**records["jobs"][0], "name": "Documentation checks", "conclusion": "skipped"})
        records["total_count"] += 1
        write(before, {"jobs.json": records})
        ok = self.plan(event="push", predecessor=before)
        self.assertEqual((ok["environments"][HOSTED]["jobs"], ok["identity"]["predecessor_run"]), (jobs, 7))
        documentation = hosted_evidence(self.temp / "docs", ok, ok["identity"]["tested"])
        self.assertEqual(self.compare(ok, "--hosted", documentation, "--predecessor", before)[0], 0)

        def changed(name, change):
            folder = shutil.copytree(before, self.temp / name)
            run, jobs = (json.loads((folder / file).read_text()) for file in ("run.json", "jobs.json"))
            change(run, {job["name"]: job for job in jobs["jobs"]})
            write(folder, {"run.json": run, "jobs.json": jobs})
            return folder

        def documentation_only(_run, jobs):
            jobs["Packaging and contracts"]["conclusion"], jobs["Documentation checks"]["conclusion"] = "skipped", "success"

        for name, folder in (("no record", None),
                             ("failed", changed("failed", lambda run, _jobs: run.update(conclusion="failure"))),
                             ("another commit", changed("other", lambda run, jobs: [item.update(head_sha="0" * 40)
                                                                                    for item in (run, *jobs.values())])),
                             ("jobs of another run", changed("foreign", lambda run, _jobs: run.update(id=8))),
                             ("jobs of another commit", changed("mixed", lambda _run, jobs: jobs["Change scope"].update(head_sha="0" * 40))),
                             ("documentation only", changed("only-docs", documentation_only))):
            with self.subTest(name):
                refused = self.plan(event="push", predecessor=folder)
                self.assertEqual(refused["environments"][HOSTED]["scope"], "full")
                self.assertIn("no record of a complete, successful run", refused["environments"][HOSTED]["reason"])
                extra = ("--predecessor", folder) if folder else ()
                status, report = self.compare(refused, "--hosted", documentation, *extra)
                self.assertEqual((status, self.results(report)["wheel", "Packaging and contracts"]), (1, "missing"))

    def test_a_release_takes_only_a_complete_run_of_its_commit(self):
        plan = self.plan({"docs/guide.md": "more\n"}, event="release")
        tested = plan["identity"]["tested"]
        documentation = hosted_evidence(self.temp / "docs", plans.build(self.root, self.base), tested)
        complete = hosted_evidence(self.temp / "complete", plan, tested, event="workflow_dispatch")
        earlier = hosted_evidence(self.temp / "earlier", plan, self.base)
        self.assertEqual(self.compare(plan, "--hosted", documentation)[0], 1)
        status, report = self.compare(plan, "--hosted", complete)
        self.assertEqual(status, 0)
        self.assertEqual([gap.rpartition(": ")[2] for gap in report["gaps"]], plans.RELEASE_CHECKS)
        status, report = self.compare(plan, "--hosted", earlier)
        found = self.results(report)
        # Files that ran for another commit did not run for this one.
        self.assertEqual({found.pop("backend files"), found.pop("frontend files")}, {"incomplete"})
        self.assertEqual((status, set(found.values())), (1, {"other_revision"}))

    def test_the_frontend_is_asked_for_with_its_reason(self):
        for path, reason in (("frontend/package-lock.json", "frontend/package-lock.json changed"),
                             ("backend/app/services/label_service.py", "scripts/ci/shared_frontend_files.json"),
                             ("backend/app/refusal_next_steps.py", "`Before you push`, step 4: a refusal code"),
                             ("newtool/run.bin", "outside the known areas: newtool/run.bin"),
                             ("Makefile", "outside the known areas: Makefile"),
                             ("backend/requirements-extra.txt", "outside the known areas: backend/requirements-extra.txt")):
            with self.subTest(path=path):
                self.base = git(self.root, "rev-parse", "HEAD")
                native = self.plan({path: "x = 9\n"})["environments"][NATIVE]
                self.assertIn(reason, native["frontend"])
                asked = {item["check"] for item in native["checks"] if item["required"]}
                self.assertLessEqual({"unit", "lint", "types and build", "node tests"}, asked)
                if "known areas" in reason:
                    self.assertEqual((native["backend"], native["reason"]), ("full", reason))
        self.base = git(self.root, "rev-parse", "HEAD")
        self.assertEqual(self.plan({"backend/app/services/alpha.py": "ALPHA = 3\n"})["environments"][NATIVE]["frontend"],
                         "not asked for")

    def test_shared_inputs_keep_every_job_and_the_whole_backend(self):
        for path in ("backend/app/authority.py", "backend/app/schemas/task.py", "backend/app/migrations/new.py",
                     "backend/requirements.lock", "backend/tests/conftest.py"):
            with self.subTest(path=path):
                self.base = git(self.root, "rev-parse", "HEAD")
                plan = self.plan({path: "x = 1\n"})
                self.assertEqual((plan["environments"][NATIVE]["backend"], plan["environments"][HOSTED]["scope"]), ("full", "full"))
                self.assertIn(path, plan["environments"][NATIVE]["reason"])
                self.assertEqual(len(plan["environments"][HOSTED]["jobs"]), 14)

    def test_gaps_are_named(self):
        plan = self.plan({"android-companion/app/build.gradle.kts": "x\n", "backend/app/services/lonely.py": "LONELY = 2\n"})
        self.assertEqual(plan["gaps"], [
            "no test reaches backend/app/services/lonely.py",
            "android-companion changed: the Android checks run only when they are started by hand"])
        self.assertEqual(len(plan["environments"][HOSTED]["jobs"]), 14)
        with mock.patch.object(plans.selector, "Repository", side_effect=plans.selector.FullSuite("cannot parse x.py")):
            self.assertIn("not known which changed modules no test reaches: cannot parse x.py", self.plan()["gaps"])

    def test_an_unreadable_list_of_shared_files_asks_for_the_frontend(self):
        for content in ("[", None):
            with self.subTest(content=content):
                path = self.root / plans.SHARED_FILES
                path.unlink() if content is None else path.write_text(content)
                self.base = commit(self.root, {})
                native = self.plan({"backend/app/services/alpha.py": f"ALPHA = '{content}'\n"})["environments"][NATIVE]
                self.assertIn("shared_frontend_files.json cannot be read", native["frontend"])
                self.assertTrue(next(item["required"] for item in native["checks"] if item["check"] == "unit"))

    def test_doubt_gives_the_full_plan_with_its_reason(self):
        head = commit(self.root, {"docs/guide.md": "more\n"})
        shallow = self.temp / "shallow"
        subprocess.run(["git", "clone", "-q", "--depth", "1", f"file://{self.root}", str(shallow)], check=True, capture_output=True)
        cases = [("history cut off", shallow, self.base, "missing history"), ("unknown base", self.root, "0" * 40, "missing history"),
                 ("no change", self.root, head, "empty change")]
        for name, root, base, reason in cases:
            with self.subTest(name):
                self.assert_full(plans.build(root, base), reason)
        commit(self.root, {"backend/app/services/alpha.py": "def broken(:\n"})
        self.assertIn("cannot parse", plans.build(self.root, head)["environments"][NATIVE]["reason"])
        commit(self.root, {"backend/app/services/alpha.py": "ALPHA = 2\n"})
        with mock.patch.object(plans.selector, "selection_for", side_effect=RuntimeError("boom")):
            self.assertIn("selector error: RuntimeError: boom", plans.build(self.root, head)["environments"][NATIVE]["reason"])

    def assert_full(self, plan, reason):
        hosted, native = plan["environments"][HOSTED], plan["environments"][NATIVE]
        components = set(hosted["jobs"]) - set(plan["environments"][DOCKER]["derived"])
        self.assertEqual((hosted["scope"], len(components), native["backend"]), ("full", 11, "full"))
        for text in (hosted["reason"], native["reason"], native["frontend"]):
            self.assertIn(reason, text)

    def test_a_new_job_or_step_is_unclassified_and_no_comparison_is_complete(self):
        def job(jobs):
            jobs["extra"] = {"name": "Extra", "runs-on": "ubuntu-24.04", "steps": [{"name": "Look", "run": "true"}]}

        for name, file, change, listed in (
            ("job", "ci.yml", job, "Extra"),
            ("job without a check", "ci.yml", lambda jobs: jobs["docs"].update(steps=jobs["docs"]["steps"][:1])
             or jobs["packaging"].update(steps=jobs["packaging"]["steps"][:1]), "Packaging and contracts"),
            ("step", "ci.yml", lambda jobs: jobs["packaging"]["steps"].append({"name": "Look", "run": "true"}),
             "Packaging and contracts: Look"),
            ("browser workflow", "client-baseline.yml", job, "Browser and Android checks / Extra"),
            ("renamed step", "ci.yml", lambda jobs: jobs["docs"]["steps"][-1].update(name="Links")
             or jobs["packaging"]["steps"][10].update(name="Other name"), "Packaging and contracts: Other name")):
            with self.subTest(name):
                git(self.root, "reset", "-q", "--hard", self.base)
                path = self.root / ".github/workflows" / file
                workflow = yaml.safe_load(path.read_text())
                change(workflow["jobs"])
                plan = self.plan({f".github/workflows/{file}": yaml.safe_dump(workflow, sort_keys=False)})
                self.assertIn(listed, plan["environments"][HOSTED]["unclassified"])
                evidence = hosted_evidence(self.temp / name, plan, plan["identity"]["tested"])
                status, report = self.compare(plan, "--hosted", evidence)
                self.assertEqual((status, self.results(report)[listed]), (1, "unclassified"))

    def test_a_stale_plan_says_what_changed(self):
        first = commit(self.root, {"backend/app/services/hidden.py": "HIDDEN = 2\n"})
        plan = self.plan()
        commit(self.root, {"backend/app/services/hidden.py": "HIDDEN = 3\n"})
        self.assertStale(plan, self.base, "candidate")
        self.assertStale(self.plan(), first, "base")
        for path in (".github/workflows/ci.yml", "frontend/vite.config.ts"):
            with self.subTest(path=path):
                old = self.plan()
                commit(self.root, {path: (self.root / path).read_text() + "\n"})
                self.assertStale(old, self.base, "candidate, policy")
        edited = self.plan()
        edited["smaller_run"]["backend_files"] = []
        self.assertStale(edited, self.base, "digest")

    def assertStale(self, plan, base, expected):
        status, message = self.compare(plan, "--hosted", self.temp, base=base)
        self.assertEqual((status, message.strip().rpartition("these differ now: ")[2]), (2, expected))

    def test_a_job_that_the_planner_refuses_is_unmet(self):
        path = self.root / ".github/workflows/ci.yml"
        text = path.read_text().replace("actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce", "actions/setup-node@" + "0" * 40)
        plan = self.plan({".github/workflows/ci.yml": text})
        unmet = plan["environments"][DOCKER]["unmet"]
        self.assertEqual(len(unmet), 4)
        self.assertIn("planner: Unsupported local CI action", unmet["Packaging and contracts"])
        (self.temp / "bundle").mkdir()
        status, report = self.compare(plan, "--docker", self.temp / "bundle")
        found = self.results(report, DOCKER)
        self.assertEqual((status, found["wheel", "Packaging and contracts"], found["change scope", "Change scope"]),
                         (1, "unmet", "missing"))

    def test_the_same_commits_give_the_same_bytes_for_every_caller(self):
        commit(self.root, {"backend/app/services/alpha.py": "ALPHA = 2\n"})
        below = self.root / "backend/app"
        seen = set()
        for number, (cwd, change) in enumerate((
            (self.root, {}), (below, {"CLAUDECODE": "1", "CODEX_HOME": None}),
            (self.temp, {"CODEX_HOME": "/nowhere", "CODEX_SANDBOX": "seatbelt", "HOME": str(self.temp)}),
            (below, {"PATH": os.pathsep.join(reversed(os.environ["PATH"].split(os.pathsep))), "POSTGRES_ADMIN_URL": "x"}))):
            env = {key: value for key, value in {**os.environ, **change}.items() if value is not None}
            target = self.temp / f"plan-{number}.json"
            subprocess.run([sys.executable, str(SCRIPTS / "check_plan.py"), "plan", "--checkout", str(self.root), "--base", self.base,
                            "--output", str(target)], cwd=cwd, env=env, check=True, capture_output=True)
            seen.add(target.read_bytes())
        self.assertEqual(len(seen), 1)

    def test_missing_tools_are_named_and_do_not_change_the_plan(self):
        commit(self.root, {"backend/app/services/alpha.py": "ALPHA = 2\n"})
        tools = {"POSTGRES_ADMIN_URL": True, "docker": True, "node": True}
        digests = set()
        for lacking, needing in (("node", "CI helpers"), ("POSTGRES_ADMIN_URL", "backend on PostgreSQL"), ("docker", DOCKER), (None, "")):
            with self.subTest(lacking), mock.patch.object(plans, "present_tools", return_value={**tools, **({lacking: False} if lacking else {})}):
                target = self.temp / "plan.json"
                status, out, _err = self.run_tool("plan", "--checkout", self.root, "--base", self.base, "--output", target)
                digests.add(json.loads(target.read_text())["plan_sha256"])
                lines = [line for line in out.splitlines() if line.startswith("- Unmet here:")]
                self.assertEqual((status, len(lines)), (0, 1 if lacking else 0))
                if lacking:
                    self.assertIn(f"Unmet here: {lacking}, needed by", lines[0])
                    self.assertIn(needing, lines[0])
        self.assertEqual(len(digests), 1)

    def test_a_filled_approvals_file_changes_no_byte_and_is_never_written(self):
        approvals = "config/test-plan-approvals.json"
        commit(self.root, {approvals: {"approvals": []}, "backend/app/services/alpha.py": "ALPHA = 2\n"})
        seen = []
        entry = {"leaves_out": "Backend (postgresql)", "environment": HOSTED, "policy_sha256": self.plan()["identity"]["policy_sha256"],
                 "reports_sha256": ["0" * 64], "approved_by": "the owner", "approved_at": "2026-12-01", "given_at": "a pull request"}
        for content in ({"approvals": []}, {"approvals": [entry]}):
            write(self.root, {approvals: content})
            plan = self.plan()
            evidence = hosted_evidence(self.temp / "evidence", plan, plan["identity"]["tested"])
            _status, report = self.compare(plan, "--hosted", evidence)
            seen.append((json.dumps(plan), json.dumps(report), json.loads((self.root / approvals).read_text()) == content))
        self.assertEqual(seen[0], seen[1])
        self.assertTrue(seen[0][2])
        before = (self.root / approvals).read_bytes()
        for output in (self.root / approvals, os.path.relpath(self.root / approvals)):
            for command in (("plan",), ("compare", "--plan", self.temp / "plan.json", "--hosted", self.temp / "evidence")):
                with self.subTest(output=output, command=command[0]):
                    status, _out, err = self.run_tool(*command, "--checkout", self.root, "--base", self.base, "--output", output)
                    self.assertEqual((status, (self.root / approvals).read_bytes()), (2, before))
                    self.assertIn("outside the checkout", err)

    def test_the_tracked_approvals_file_is_empty_and_no_tool_names_it(self):
        self.assertEqual(json.loads((REPO / "config/test-plan-approvals.json").read_text()), {"approvals": []})
        for name in ("check_plan.py", "check_results.py", "run_backend_checks.py", "select_backend_tests.py"):
            self.assertNotIn("approvals", (SCRIPTS / name).read_text())

    def test_the_adapter_packages_have_no_rule_about_tests(self):
        for path in (REPO / "adapters").rglob("*"):
            if path.is_file():
                self.assertNotRegex(path.read_text(), r"scripts/ci/|\btest_\w+\.py\b|select_backend_tests", path)


class CommittedWorkflowTests(unittest.TestCase):
    """Every job and step of the workflows of this checkout has its check."""

    def test_every_job_and_step_is_classified(self):
        def read(path):
            return (REPO / path).read_bytes()

        named = set()
        for docs in (False, True):
            for name, spec in plans.iteration_ci._workflow_checks(read, plans.WORKFLOW, lambda docs=docs: docs).items():
                checks, unknown = plans.job_checks(name, spec)
                self.assertEqual(unknown, [])
                self.assertTrue(checks, name)
                named |= {(spec.job_id, check["step"]) for check in checks}
        self.assertEqual(named, {(job, step) for job, steps in plans.JOB_CHECKS.items() for step in steps})

    def test_the_plan_step_never_fails_its_job(self):
        steps = yaml.safe_load((REPO / plans.WORKFLOW).read_text())["jobs"]["packaging"]["steps"]
        names = [step.get("name") for step in steps]
        position = names.index("Write the check plan")
        self.assertLess(names.index("Install the backend"), position)
        self.assertEqual(names[position + 1], "Upload the qualification harness contracts")
        self.assertLessEqual(set(steps[position]), {"name", "timeout-minutes", "env", "run"})
        script = steps[position]["run"]
        self.assertIn("' 180 ", script)
        self.assertLess(180, 60 * steps[position]["timeout-minutes"])
        for case, body, warns in (("works", 'for last; do :; done; echo "summary"; echo "{}" > "$last"', False),
                                  ("fails", "echo broken >&2; exit 3", True), ("hangs", "sleep 20 & wait", True)):
            with self.subTest(case), tempfile.TemporaryDirectory() as temp:
                temp = Path(temp)
                python = temp / ".venv/bin/python"
                write(temp, {".venv/bin/python": f"#!/bin/bash\n{body}\n"})
                python.chmod(0o755)
                text = script.replace("/tmp/workchord-qualification-contracts", str(temp / "contracts")).replace("' 180 ", "' 1 ")
                env = {"PATH": os.environ["PATH"], "TMPDIR": str(temp), "EVENT_NAME": "pull_request", "BASE_SHA": "a", "HEAD_SHA": "b"}
                done = subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-u", "-c", text], cwd=temp, env=env,
                                      capture_output=True, text=True, timeout=15)
                self.assertEqual((done.returncode, "::warning::" in done.stdout), (0, warns), done.stderr)
                self.assertEqual([path.name for path in (temp / "contracts").iterdir()], [] if warns else ["check-plan.json"])
                if case == "fails":
                    self.assertIn("broken", done.stdout)


class HostedTests(PlanCase):
    checks_staleness = False

    def setUp(self):
        super().setUp()
        commit(self.root, {"backend/app/services/hidden.py": "HIDDEN = 2\n"})
        self.current = self.plan()
        self.tested = self.current["identity"]["tested"]
        self.evidence = self.temp / "hosted"

    def hosted(self, **options):
        shutil.rmtree(self.evidence, ignore_errors=True)
        return hosted_evidence(self.evidence, self.current, options.pop("revision", self.tested), **options)

    def edit_jobs(self, change):
        data = json.loads((self.evidence / "jobs.json").read_text())
        change({job["name"]: job for job in data["jobs"]}, data["jobs"])
        write(self.evidence, {"jobs.json": {**data, "total_count": len(data["jobs"])}})

    def replace(self, name, files):
        """Give an artifact other files, as if its run had left them. None takes one away."""
        folder = self.evidence / "artifacts" / name
        kept = {path.name: path.read_text() for path in folder.iterdir()}
        files = {key: content for key, content in {**kept, **files}.items() if content is not None}
        record = files["receipt.json"]
        shutil.rmtree(folder)
        write(folder, complete({**files, "receipt.json": json.loads(record) if isinstance(record, str) else record}))

    def judge(self, *extra):
        return self.compare(self.current, "--hosted", self.evidence, *extra)

    def test_a_complete_run_passes_and_counts_repeated_names(self):
        self.hosted(skipped=["backend/tests/test_other.py"])
        status, report = self.judge()
        environment = report["environments"][HOSTED]
        self.assertEqual((status, set(self.results(report).values())), (0, {"passed"}))
        self.assertEqual(environment["backend"]["executed_files"], len(BACKEND))
        self.assertEqual(environment["backend"]["wholly_skipped"], ["backend/tests/test_other.py"])
        # Two cases of one name are two cases.
        self.assertEqual((environment["frontend"]["passed"], environment["frontend"]["planned_files"]), (6, 4))
        [node] = [item for item in environment["checks"] if item["check"] == "node tests"]
        self.assertEqual(node["counts"], {"passed": 4, "failed": 0, "skipped": 0})
        self.assertEqual({name: report["environments"][name]["verdict"] for name in (DOCKER, NATIVE)},
                         {DOCKER: "not compared", NATIVE: "not compared"})

    def test_a_failure_outside_the_smaller_run_is_named(self):
        self.hosted(failing=["backend/tests/test_hidden.py"])
        status, report = self.judge()
        small = report["environments"][HOSTED]["smaller_run"]
        self.assertEqual((status, self.current["environments"][HOSTED]["scope"]), (1, "full"))
        self.assertCountEqual(small["missed_by_smaller_run"],
                              [f"backend/tests/test_hidden.py::test_{name}" for name in ("sqlite", "postgresql")])
        shutil.rmtree(self.evidence / "artifacts/postgresql-rest")
        status, report = self.judge()
        self.assertEqual((status, report["environments"][HOSTED]["smaller_run"]["missed_by_smaller_run"]), (1, "unknown"))

    def test_a_job_that_did_not_succeed_never_passes(self):
        name = "Backend (postgresql, rest)"
        self.hosted()
        original = (self.evidence / "jobs.json").read_text()

        def conclude(conclusion, status="completed"):
            return lambda jobs, _all: jobs[name].update(conclusion=conclusion, status=status)

        for case, change, expected in (
            ("skipped", conclude("skipped"), "skipped"), ("cancelled", conclude("cancelled"), "failed"),
            ("neutral", conclude("neutral"), "skipped"), ("failure", conclude("failure"), "failed"),
            ("running", conclude(None, "in_progress"), "missing"),
            ("removed", lambda jobs, all_jobs: all_jobs.remove(jobs[name]), "missing"),
            ("skipped matrix", lambda jobs, _all: jobs[name].update(name="Backend (postgresql, ${{ matrix.shard }})", conclusion="skipped"),
             "missing")):
            with self.subTest(case):
                (self.evidence / "jobs.json").write_text(original)
                self.edit_jobs(change)
                status, report = self.judge()
                self.assertEqual((status, self.results(report)["backend", name]), (1, expected))
        for case, change, expected in (
            ("step skipped", lambda steps: steps[1].update(conclusion="skipped"), "skipped"),
            ("step removed", lambda steps: steps.pop(1), "missing"),
            ("step renamed", lambda steps: steps[1].update(name="Another name"), "missing")):
            with self.subTest(case):
                (self.evidence / "jobs.json").write_text(original)
                self.edit_jobs(lambda jobs, _all, change=change: change(jobs["Packaging and contracts"]["steps"]))
                status, report = self.judge()
                self.assertEqual((status, self.results(report)["wheel", "Packaging and contracts"]), (1, expected))

    def test_each_check_of_one_step_has_its_own_result(self):
        for part, label, check in (("1", "frontend-lint", "lint"), ("2", "frontend-build", "types and build")):
            with self.subTest(check):
                self.hosted()
                files = lane_folder(self.tested, f"frontend {part}")
                files["receipt.json"]["commands"][1].update(status="failed", exit_code=2)
                files["receipt.json"]["status"] = "failed"
                files.pop("part.json")
                shutil.rmtree(self.evidence / f"artifacts/frontend-{part}")
                write(self.evidence / f"artifacts/frontend-{part}", files)
                job = f"Frontend checks ({part} of 3)"
                self.edit_jobs(lambda jobs, _all, job=job: (jobs[job].update(conclusion="failure"),
                                                           jobs[job]["steps"][0].update(conclusion="failure")))
                status, report = self.judge()
                found = self.results(report)
                self.assertEqual((status, found[check, job], found["unit", job]), (1, "failed", "passed"))
        self.hosted()
        self.replace("browser-managed", {"managed-browser.json": {"status": "failed"}})
        status, report = self.judge()
        found = self.results(report)
        self.assertEqual((status, found["browser", "Browser and Android checks / Browser (managed)"],
                          found["browser", "Browser and Android checks / Browser (trusted-local)"]), (1, "failed", "passed"))

    def test_an_incomplete_collection_is_named(self):
        name, shard = "Backend (sqlite, rest)", shard_list("rest", "sqlite")
        rows = [(module(path), "test_sqlite", "passed") for path in BACKEND[2:]]
        for case, files in (
            ("no list", {"shard.json": None}), ("no list and most cases gone", {"shard.json": None, "sqlite.xml": junit(rows[:1])}),
            ("the list of the other shard", {"shard.json": shard_list("heavy", "sqlite")}),
            ("no test", {"sqlite.xml": junit([])}), ("all skipped", {"sqlite.xml": junit([(*row[:2], "skipped") for row in rows])}),
            ("no ids", {"shard.json": {**shard, "nodeids": []}}), ("other inventory", {"shard.json": {**shard, "inventory_sha256": "b" * 64}}),
            ("report lacks a case", {"sqlite.xml": junit(rows[:-1])}), ("report cut", {"sqlite.xml": "<testsuites><testsu"})):
            with self.subTest(case):
                self.hosted()
                self.replace("sqlite-rest", files)
                status, report = self.judge()
                self.assertEqual((status, self.results(report)["backend", name]), (1, "incomplete"))
        self.hosted()
        lost = "backend/tests/test_other.py"
        for scope in ("sqlite", "postgresql"):
            left = [path for path in BACKEND[2:] if path != lost]
            lists = {"heavy": case_names(BACKEND[:2], scope), "rest": case_names(left, scope)}
            self.replace(f"{scope}-rest", {f"{scope}.xml": junit([(module(path), f"test_{scope}", "passed") for path in left])})
            for part in lists:
                self.replace(f"{scope}-{part}", {"shard.json": {"shard": part, "inventory_sha256": plans.digest(lists), "nodeids": lists[part]}})
        status, report = self.judge()
        self.assertEqual({self.results(report)["backend", f"Backend ({scope}, rest)"] for scope in ("sqlite", "postgresql")}, {"passed"})
        self.assertEqual((status, self.results(report)["backend files"]), (1, "incomplete"))
        self.assertEqual(report["environments"][HOSTED]["backend"]["not_executed"], [lost])

    def test_the_cases_of_a_shard_are_compared_by_name(self):
        self.hosted()
        lists = {"heavy": case_names(BACKEND[:2], "sqlite"),
                 "rest": sorted([*case_names(BACKEND[2:-1], "sqlite"), "tests/test_other.py::Kind::test_new[a::b]"])}
        for part in lists:
            self.replace(f"sqlite-{part}", {"shard.json": {"shard": part, "inventory_sha256": plans.digest(lists), "nodeids": lists[part]}})
        status, report = self.judge()
        [found] = [item for item in report["environments"][HOSTED]["checks"] if item["job"] == "Backend (sqlite, rest)"]
        self.assertEqual((status, found["result"], found["detail"]),
                         (1, "incomplete", "shard.json names 1 that the report does not hold, and not 1 that it holds"))
        rows = [(module(path), "test_sqlite", "passed") for path in BACKEND[2:-1]]
        self.replace("sqlite-rest", {"sqlite.xml": junit([*rows, ("tests.test_other.Kind", "test_new[a::b]", "passed")])})
        [found] = [item for item in self.judge()[1]["environments"][HOSTED]["checks"] if item["job"] == "Backend (sqlite, rest)"]
        self.assertEqual((found["result"], found["detail"]), ("passed", ""))

    def test_a_report_with_fewer_cases_than_its_run_counted_does_not_pass(self):
        self.hosted()
        folder = self.evidence / "artifacts/frontend-1"
        record = json.loads((folder / "receipt.json").read_text())
        write(folder, {"frontend.xml": junit([("src/a.test.ts", "one", "passed")])})
        record["artifacts"]["frontend.xml"] = hashlib.sha256((folder / "frontend.xml").read_bytes()).hexdigest()
        write(folder, {"receipt.json": record})
        status, report = self.judge()
        [found] = [item for item in report["environments"][HOSTED]["checks"] if item["job"] == "Frontend checks (1 of 3)" and item["check"] == "unit"]
        self.assertEqual((status, found["result"], found["detail"]), (1, "incomplete", "the run counted 2 cases, its report holds 1"))

    def test_a_changed_log_or_a_lost_exit_code_does_not_pass(self):
        folder, name = self.evidence / "artifacts/sqlite-rest", "Backend (sqlite, rest)"
        self.hosted()
        write(folder, {"sqlite.log": "another output"})
        self.assertEqual(self.results(self.judge()[1])["backend", name], "incomplete")
        self.hosted()
        record = json.loads((folder / "receipt.json").read_text())
        del record["commands"][0]["exit_code"]
        write(folder, {"receipt.json": record})
        self.assertEqual(self.results(self.judge()[1])["backend", name], "failed")

    def test_evidence_that_is_gone_never_gives_a_better_answer(self):
        self.hosted()
        self.assert_every_loss_is_noticed(self.evidence, lambda: results.hosted_rows(self.current, self.evidence, None, self.evidence)[0])

    def test_a_node_test_run_without_counted_tests_does_not_pass(self):
        for log, expected in (("", "incomplete"), ("# pass 0\n# fail 0\n", "incomplete"), ("# pass 3\n# fail 1\n", "failed")):
            with self.subTest(log=log):
                self.hosted()
                self.replace("frontend-3", {"frontend-node-tests.log": log})
                status, report = self.judge()
                self.assertEqual((status, self.results(report)["node tests", "Frontend checks (3 of 3)"]), (1, expected))

    def test_records_that_do_not_belong_together_are_refused(self):
        def run(**changes):
            write(self.evidence, {"run.json": {**json.loads((self.evidence / "run.json").read_text()), **changes}})

        def jobs(change, **more):
            data = json.loads((self.evidence / "jobs.json").read_text())
            change(data["jobs"])
            write(self.evidence, {"jobs.json": {**data, **more}})

        for case, change, message in (
            ("jobs of another run", lambda: jobs(lambda all_jobs: all_jobs[0].update(run_id=8)), "another run or commit"),
            ("jobs of another commit", lambda: jobs(lambda all_jobs: all_jobs[0].update(head_sha=self.base)), "another run or commit"),
            ("another commit in both records",
             lambda: (run(head_sha=self.base), jobs(lambda all_jobs: [job.update(head_sha=self.base) for job in all_jobs])),
             "name 2 commits"),
            ("a page of jobs is missing", lambda: jobs(lambda all_jobs: None, total_count=99), "each of the 99 jobs once"),
            ("two jobs of one name", lambda: jobs(lambda all_jobs: all_jobs.append(all_jobs[0]), total_count=15), "each of the 15 jobs once"),
            ("no jobs", lambda: jobs(lambda all_jobs: all_jobs.clear(), total_count=0), "each of the 0 jobs once")):
            with self.subTest(case):
                self.hosted()
                change()
                status, error = self.judge()
                self.assertEqual(status, 2)
                self.assertIn(message, error)
        self.hosted(event="pull_request", head=self.base)
        status, report = self.judge()
        self.assertEqual((status, self.results(report)["wheel", "Packaging and contracts"]), (1, "other_revision"))

    def test_the_printed_report_names_what_the_plan_does_not_know(self):
        self.hosted(attempt=2)
        self.edit_jobs(lambda jobs, all_jobs: all_jobs.append({**jobs["Change scope"], "name": "New job", "conclusion": "failure"}))
        status, report = self.judge()
        printed = results.markdown(report)
        self.assertEqual(status, 0)
        self.assertIn("- Not in the plan: New job: failure", printed)
        self.assertIn("- No record of attempt 1", printed)

    def test_nothing_planned_is_nothing_passed(self):
        rows = [{"check": "backend", "job": None, **results.row("passed", cases=[])}]
        results.add_files(rows, "backend", [])
        self.assertEqual(rows[-1]["result"], "incomplete")
        self.hosted()
        self.current["environments"][HOSTED]["checks"] = []
        status, report = self.judge()
        self.assertEqual((status, report["environments"][HOSTED]["verdict"]), (1, "not every required check passed"))

    def test_attempts_are_kept_apart(self):
        self.hosted(attempt=2)
        write(self.evidence / "artifacts/first", lane_folder(self.tested, "sqlite rest", failing=["backend/tests/test_other.py"]))
        old = json.loads((self.evidence / "artifacts/first/receipt.json").read_text())
        write(self.evidence / "artifacts/first", {"receipt.json": {**old, "started_at": "2026-12-01T09:05:00+00:00"}})
        name = "Backend (sqlite, rest)"

        def first_attempt(_jobs, records):
            for job in json.loads(json.dumps(records)):
                job["run_attempt"] = 1
                if job["name"] == name:
                    job.update(conclusion="failure", started_at="2026-12-01T09:00:00Z", completed_at="2026-12-01T09:30:00Z")
                    job["steps"][0]["conclusion"] = "failure"
                records.append(job)

        self.edit_jobs(first_attempt)
        status, report = self.judge("--attempt", 1)
        self.assertEqual((status, self.results(report)["backend", name]), (1, "failed"))
        status, report = self.judge()
        self.assertEqual((status, self.results(report)["backend", name]), (0, "passed"))
        [earlier] = report["environments"][HOSTED]["evidence"]["failed_in_an_earlier_attempt"]
        self.assertEqual((earlier["job"], earlier["failed_cases"]), (name, ["backend/tests/test_other.py::test_sqlite"]))

    def test_evidence_of_another_commit_is_refused(self):
        tree = self.current["identity"]["tree"]
        same_tree = git(self.root, "commit-tree", tree, "-p", self.base, "-m", "another commit")
        records = self.temp / "commits"
        merge = {"sha": "c" * 40, "tree": {"sha": tree}, "parents": [{"sha": self.base}, {"sha": self.tested}]}
        write(records, {f"{'c' * 40}.json": merge,
                        f"{'d' * 40}.json": {**merge, "parents": [{"sha": "e" * 40}, {"sha": self.tested}]}})
        for case, revision, expected in (("parent", self.base, "other_revision"), ("same files", same_tree, "other_revision"),
                                         ("merge with another first parent", "d" * 40, "other_revision"),
                                         ("merge of base and candidate", "c" * 40, "passed"),
                                         ("merge without a record", "f" * 40, "other_revision")):
            with self.subTest(case):
                self.hosted(revision=revision, event="pull_request", head=self.tested)
                status, report = self.judge("--commits", records)
                self.assertEqual((status, self.results(report)["backend", "Backend (sqlite, rest)"],
                                  self.results(report)["wheel", "Packaging and contracts"]),
                                 (0 if expected == "passed" else 1, expected, expected))
        self.hosted()
        self.replace("sqlite-rest", lane_folder(self.base, "sqlite rest"))
        status, message = self.judge()
        self.assertEqual(status, 2)
        self.assertIn("name 2 commits", message)

    def test_a_hosted_folder_needs_its_jobs_record_for_the_platform(self):
        self.hosted()
        self.edit_jobs(lambda jobs, _all: jobs["Change scope"].update(labels=["self-hosted"]))
        self.assertEqual(self.results(self.judge()[1])["change scope", "Change scope"], "other_platform")
        (self.evidence / "jobs.json").unlink()
        status, report = self.judge()
        self.assertEqual((status, {item["result"] for item in report["environments"][HOSTED]["checks"] if item["job"]}), (1, {"other_platform"}))

    def test_unreadable_hosted_records_are_no_result(self):
        for name, content in (("run.json", '{"id": 7, "ev'), ("run.json", []), ("jobs.json", '{"jobs": [{"na'), ("jobs.json", {"jobs": 5}),
                              ("jobs.json", {"jobs": [{"name": "Change scope"}]}), ("artifacts/sqlite-rest/receipt.json", []),
                              ("artifacts/sqlite-rest/receipt.json", '{"checks": ["sq'), ("artifacts/sqlite-rest/shard.json", {"nodeids": 5}),
                              ("artifacts/browser-managed/managed-browser.json", ["passed"])):
            with self.subTest(name=name, content=str(content)[:20]):
                self.hosted()
                write(self.evidence, {name: content})
                self.assertIn(self.judge()[0], (1, 2))


class NativeTests(PlanCase):
    checks_staleness = False

    def setUp(self):
        super().setUp()
        commit(self.root, {"backend/app/services/label_service.py": "NAME = 'Defect'\n"})
        self.current = self.plan()
        self.tested = self.current["identity"]["tested"]
        self.files = self.current["environments"][NATIVE]["backend_files"]

    def native(self, folder="native", **changes):
        target = self.temp / folder
        shutil.rmtree(target, ignore_errors=True)
        revision = changes.pop("revision", self.tested)
        native_evidence(target / "backend", revision, "backend", self.files, **changes)
        native_evidence(target / "helpers", revision, "helpers", **changes)
        native_evidence(target / "frontend", revision, "frontend", **changes)
        return target

    def replace_report(self, folder, rows):
        """Give a record another report, as if its run had written it."""
        write(folder, {"backend.xml": junit(rows)})
        record = json.loads((folder / "native.json").read_text())
        record["artifacts"]["backend.xml"] = hashlib.sha256((folder / "backend.xml").read_bytes()).hexdigest()
        write(folder, {"native.json": record})

    def judge(self, folder, *extra):
        return self.compare(self.current, "--native", folder, "--native-platform", "Linux/x86_64", *extra)

    def test_complete_records_pass_and_the_browser_is_optional(self):
        status, report = self.judge(self.native())
        found = self.results(report, NATIVE)
        self.assertEqual((status, found.pop("browser managed"), found.pop("browser trusted-local")), (0, "missing", "missing"))
        self.assertEqual(set(found.values()), {"passed"})
        self.assertEqual(report["environments"][NATIVE]["backend"]["planned_files"], len(self.files))

    def test_records_of_another_place_commit_or_state_do_not_count(self):
        for case, changes, expected in (
            ("another system", {"system": "Darwin"}, "other_platform"), ("another machine", {"machine": "arm64"}, "other_platform"),
            ("another commit", {"revision": self.base}, "other_revision"), ("changed before", {"clean_before": False}, "other_revision"),
            ("changed during", {"clean_after": False}, "other_revision"), ("narrowed", {"narrowed": ["-k", "x"]}, "incomplete")):
            with self.subTest(case):
                status, report = self.judge(self.native(**changes))
                self.assertEqual((status, self.results(report, NATIVE)["backend"]), (1, expected))

    def test_any_workstation_can_be_the_native_platform(self):
        # The class works with a Linux workstation. Here the platform is not named, so it is the one at hand.
        with mock.patch.object(run_backend_checks.platform, "system", return_value="Plan9"), \
             mock.patch.object(run_backend_checks.platform, "machine", return_value="mips"):
            self.assertEqual(self.plan(), self.current)
            for changes, expected in (({"system": "Plan9", "machine": "mips"}, (0, "passed")), ({}, (1, "other_platform"))):
                with self.subTest(changes=changes):
                    status, report = self.compare(self.current, "--native", self.native(**changes))
                    self.assertEqual((status, self.results(report, NATIVE)["backend"]), expected)
                    self.assertEqual(report["environments"][NATIVE]["evidence"]["platform"], "Plan9/mips")

    def test_receipts_without_a_record_do_not_count(self):
        hosted = hosted_evidence(self.temp / "hosted", self.current, self.tested)
        for case, folder in (("hosted artifacts", hosted), ("bare receipt", self.temp / "bare")):
            with self.subTest(case):
                if case == "bare receipt":
                    write(folder, lane_folder(self.tested, "sqlite rest"))
                status, report = self.judge(folder)
                self.assertEqual((status, self.results(report, NATIVE)["backend"]), (1, "other_platform"))

    def test_what_did_not_run_is_missing_or_unmet(self):
        folder = self.native()
        shutil.rmtree(folder / "helpers")
        shutil.rmtree(folder / "frontend")
        self.assertEqual(self.results(self.judge(folder)[1], NATIVE)["CI helpers"], "missing")
        native_evidence(folder / "backend", self.tested, "backend", self.files[:-1],
                        tools={"POSTGRES_ADMIN_URL": False, "docker": True, "node": False})
        status, report = self.judge(folder)
        found = self.results(report, NATIVE)
        self.assertEqual((status, found["backend on PostgreSQL"], found["CI helpers"], found["backend files"]),
                         (1, "unmet", "unmet", "incomplete"))
        self.assertEqual(report["environments"][NATIVE]["backend"]["not_executed"], self.files[-1:])
        # The record of the failed part is gone, and the part that is left does not stand for the whole.
        native_evidence(folder / "backend", self.tested, "backend", self.files[:-1])
        found = self.results(self.judge(folder)[1], NATIVE)
        self.assertEqual((found["backend"], found["backend on PostgreSQL"]), ("incomplete", "incomplete"))

    def test_independent_parts_add_up_and_the_worst_counts(self):
        folder = self.native()
        native_evidence(folder / "backend", self.tested, "backend", self.files[:1])
        native_evidence(folder / "rest", self.tested, "backend", self.files[1:], command="pytest")
        self.assertEqual(self.judge(folder)[0], 0)
        native_evidence(folder / "rest", self.tested, "backend", self.files[1:], exit_status=1)
        self.assertEqual(self.results(self.judge(folder)[1], NATIVE)["backend"], "failed")

    def test_a_file_that_cannot_be_imported_fails_by_name(self):
        folder = self.native()
        self.replace_report(folder / "backend", [("", module(self.files[0]), "failed")])
        status, report = self.judge(folder)
        [backend] = [item for item in report["environments"][NATIVE]["checks"] if item["check"] == "backend"]
        self.assertEqual((status, backend["result"], backend["failed_cases"]),
                         (1, "failed", [f"{self.files[0]}::{module(self.files[0])}"]))

    def test_a_changed_report_does_not_count(self):
        folder = self.native()
        # The same cases, only other bytes.
        path = folder / "backend/backend.xml"
        path.write_text(path.read_text() + "\n")
        [found] = [item for item in self.judge(folder)[1]["environments"][NATIVE]["checks"] if item["check"] == "backend"]
        self.assertEqual((found["result"], found["detail"]), ("incomplete", "changed after the run: backend.xml"))

    def test_evidence_that_is_gone_never_gives_a_better_answer(self):
        folder = self.native()
        self.assert_every_loss_is_noticed(folder, lambda: results.native_rows(self.current, folder, "Linux/x86_64")[0])

    def test_a_record_and_the_receipt_of_its_run_belong_together(self):
        for case, changes, expected in (("another commit", {"revision": self.base}, "other_revision"),
                                        ("another end", {"status": "failed"}, "failed"),
                                        ("no commit", {"revision": None}, "other_revision")):
            with self.subTest(case):
                folder = self.native()
                path = folder / "frontend/runner/receipt.json"
                write(path.parent, {path.name: {**json.loads(path.read_text()), **changes}})
                record = json.loads((folder / "frontend/native.json").read_text())
                record["artifacts"]["runner/receipt.json"] = hashlib.sha256(path.read_bytes()).hexdigest()
                write(folder / "frontend", {"native.json": record})
                status, report = self.judge(folder)
                self.assertEqual((status, self.results(report, NATIVE)["lint"]), (1, expected))
        folder = self.native()
        native_evidence(folder / "frontend", self.tested, "frontend", exit_status=1)
        self.assertEqual(self.results(self.judge(folder)[1], NATIVE)["lint"], "incomplete")

    def test_a_failure_stays_one_when_its_evidence_is_cut(self):
        folder = self.native(exit_status=1)
        write(folder / "backend", {"backend.xml": junit([(module(self.files[0]), "test_sqlite", "failed")])})
        self.assertEqual(self.results(self.judge(folder)[1], NATIVE)["backend"], "failed")

    def test_native_cases_without_the_other_side_are_unknown(self):
        folder = self.native(revision=self.base)
        hosted = hosted_evidence(self.temp / "hosted", self.current, self.tested)
        found = self.judge(folder, "--hosted", hosted)[1]["native_against_hosted"]
        self.assertEqual((found["cases_here"], found["only_here"], found["other_outcome"]), (0, "unknown", "unknown"))

    def test_native_cases_are_held_against_the_hosted_ones(self):
        folder = self.native()
        rows = [(module(path), "test_sqlite", "skipped" if path == self.files[0] else "passed") for path in self.files]
        self.replace_report(folder / "backend", rows + [(module(self.files[0]), "test_here", "passed", True)])
        hosted = hosted_evidence(self.temp / "hosted", self.current, self.tested)
        _status, report = self.judge(folder, "--hosted", hosted)
        found = report["native_against_hosted"]
        self.assertEqual(found["other_outcome"], [f"{self.files[0]}::test_sqlite"])
        self.assertEqual(found["only_here"], [f"{self.files[0]}::test_here"])
        self.assertEqual(found["only_there"], [f"{path}::test_postgresql" for path in self.files])

    def test_unreadable_native_records_are_no_result(self):
        for name, content in (("backend/native.json", '{"record_ver'), ("backend/native.json", []), ("helpers/native.json", {"tools": 5}),
                              ("backend/backend.xml", "<testsuites><tes"), ("frontend/runner/receipt.json", {"checks": "frontend"})):
            with self.subTest(name=name):
                folder = self.native()
                write(folder, {name: content})
                self.assertIn(self.judge(folder)[0], (1, 2))


class DockerTests(PlanCase):
    checks_staleness = False

    def setUp(self):
        super().setUp()
        commit(self.root, {"backend/app/services/alpha.py": "ALPHA = 2\n"})
        self.current = self.plan()
        self.tested = self.current["identity"]["tested"]
        self.bundle = self.temp / "bundle"

        def read(path):
            return (self.root / path).read_bytes()

        self.commands = {name: [item.argv for item in plans.iteration_ci_jobs.execution_plan(spec, self.base, self.tested, read).commands]
                         for name, spec in plans.iteration_ci._workflow_checks(read, plans.WORKFLOW, lambda: False).items()
                         if name in self.current["environments"][DOCKER]["runner_says"]}

    def job(self, name, *, printed=None, inner=None, status="passed", **changes):
        folder = self.bundle / "jobs" / plans.digest(name)
        shutil.rmtree(folder, ignore_errors=True)
        source = results.committed_source_digest(self.root, self.tested)
        said = self.current["environments"][DOCKER]["runner_says"][name]
        steps = [command(f"step-{number}", *argv) for number, argv in enumerate(self.commands[name], 1)]
        write(folder, {**{step["log"]: "output\n" for step in steps}, "step-1.log": printed or f"{said}\n",
                       **({"job-outputs.txt": "docs_only=false\n"} if name == "Change scope" else {})})
        if inner:
            write(folder / "upload-1", {("native-receipt.json" if key == "receipt.json" else key): value for key, value in inner.items()})
        if status != "passed":
            steps[-1].update(status=status, exit_code=1)
        artifacts = {str(path.relative_to(folder)): hashlib.sha256(path.read_bytes()).hexdigest()
                     for path in folder.rglob("*") if path.is_file()}
        record = {**receipt(self.tested, name, steps), "base_revision": self.current["identity"]["base"],
                  "environment": "native-processes", "current_stage": "complete", "finished_at": END,
                  "duration_seconds": 9.0, "source_sha256": source, "source_sha256_after": source, "artifacts": artifacts}
        write(folder, {"receipt.json": {**record, **changes}})
        return folder

    def judge(self):
        status, report = self.compare(self.current, "--docker", self.bundle)
        return status, self.results(report, DOCKER) if isinstance(report, dict) else report

    def test_each_job_is_judged_by_commit_platform_and_result(self):
        names = {check["job"] for check in self.current["environments"][HOSTED]["checks"]} - {
            "Backend (sqlite)", "Backend (postgresql)", "Source and build checks"}
        lanes = {check["job"]: check["lane"] for check in self.current["environments"][HOSTED]["checks"]}
        for name in names:
            self.job(name, inner=lane_folder(self.tested, lanes[name]) if lanes[name] else None)
        status, found = self.judge()
        self.assertEqual((status, set(found.values())), (0, {"passed"}))
        key = ("change scope", "Change scope")
        for case, changes, expected in (("another machine", {"printed": "ubuntu 24.04 other\n"}, "other_platform"),
                                        ("another commit", {"revision": self.base}, "other_revision"),
                                        ("failed", {"status": "failed"}, "failed")):
            with self.subTest(case):
                self.job("Change scope", **changes)
                status, found = self.judge()
                self.assertEqual((status, found[key]), (1, expected))
        self.job("Backend (sqlite, rest)")
        self.assertEqual(self.judge()[1]["backend", "Backend (sqlite, rest)"], "incomplete")
        shutil.rmtree(self.job("Change scope"))
        self.assertEqual(self.judge()[1][key], "missing")
        write(self.bundle, {"hold.json": {"unmet": "runner image"}})
        self.assertEqual(self.judge()[1][key], "unmet")

    def test_evidence_that_is_gone_never_gives_a_better_answer(self):
        jobs = {"Change scope": None, "Backend (sqlite, heavy)": "sqlite heavy", "Backend (sqlite, rest)": "sqlite rest",
                "Frontend checks (1 of 3)": "frontend 1"}
        for name, lane in jobs.items():
            self.job(name, inner=lane_folder(self.tested, lane) if lane else None)
        self.assert_every_loss_is_noticed(self.bundle, lambda: results.docker_rows(self.current, self.root, self.bundle)[0])

    def test_a_job_and_what_it_holds_belong_together(self):
        name = "Backend (sqlite, rest)"
        whole = lane_folder(self.tested, "sqlite rest")
        other = {**whole, "shard.json": {**whole["shard.json"], "inventory_sha256": "b" * 64}}
        for case, inner, changes, expected in (
            ("whole", whole, {}, "passed"), ("receipt of another commit", lane_folder(self.base, "sqlite rest"), {}, "other_revision"),
            ("job on another base", whole, {"base_revision": self.tested}, "other_revision"),
            ("receipt of another shard", lane_folder(self.tested, "sqlite heavy"), {}, "incomplete"),
            ("a command less", whole, {"commands": [command("step-1", *self.commands[name][0])]}, "incomplete"),
            ("another collection", complete(other), {}, "incomplete")):
            with self.subTest(case):
                self.job("Backend (sqlite, heavy)", inner=lane_folder(self.tested, "sqlite heavy"))
                self.job(name, inner=inner, **changes)
                self.assertEqual(self.judge()[1]["backend", name], expected)
        folder = self.job(name, inner=lane_folder(self.tested, "sqlite heavy"))
        rows = results.docker_rows(self.current, self.root, self.bundle)[0]
        self.assertIn("the job kept no receipt of its tests", [item["detail"] for item in rows if item["job"] == name])
        folder = self.job(name, inner=whole)
        record = json.loads((folder / "receipt.json").read_text())
        del record["artifacts"]["upload-1/native-receipt.json"]
        write(folder, {"receipt.json": record})
        self.assertEqual(self.judge()[1]["backend", name], "incomplete")

    def test_the_receipt_inside_a_failed_job_names_the_check(self):
        inner = lane_folder(self.tested, "frontend 1")
        inner["receipt.json"]["commands"][1].update(status="failed", exit_code=2)
        inner["receipt.json"]["status"] = "failed"
        self.job("Frontend checks (1 of 3)", inner=inner, status="failed")
        _status, found = self.judge()
        self.assertEqual((found["lint", "Frontend checks (1 of 3)"], found["unit", "Frontend checks (1 of 3)"]), ("failed", "passed"))

    def test_unreadable_bundles_are_no_result(self):
        for case, name, content in (("cut", "receipt.json", '{"commands": [{"la'), ("list", "receipt.json", []),
                                    ("no commands", "receipt.json", {"revision": "x", "commands": 5}),
                                    ("inner", "upload-1/native-receipt.json", {"checks": 3})):
            with self.subTest(case):
                folder = self.job("Frontend checks (1 of 3)", inner=lane_folder(self.tested, "frontend 1"))
                write(folder, {name: content})
                self.assertIn(self.judge()[0], (1, 2))


if __name__ == "__main__":
    unittest.main()
