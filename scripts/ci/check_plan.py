#!/usr/bin/env python3
"""Write one plan of the checks for a pair of commits.

``plan`` asks the code that decides today: the workflow and its documentation
rule for the hosted jobs, the installed planner for the same jobs in Docker, and
the backend selector and the pre-push list for the machine at hand. It puts the answers
side by side, with a reason for each. It has no rule that makes a run smaller,
and nothing reads the plan to decide what runs.

``compare`` hands a plan and saved evidence to ``check_results.py``, which gives each
required check of the named environments a result. Exit 0: all of them passed.
1: not. 2: the input cannot be used, or the plan is stale.

Run both commands through ``scripts/ci/run_backend_checks.sh``, which prepares the
backend environment. ``backend/tests/README.md`` has the commands.
"""

import argparse
from functools import cache
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "backend"), str(ROOT / "scripts/ci")]
from app import ci_scope
from app.cli import iteration_ci, iteration_ci_jobs
from app.cli.iteration_ci_jobs import Hold, aggregate_components, digest
from classify_change_scope import predecessor_ran_full
from run_backend_checks import present_tools, this_platform
from run_disposable_checks import TEST_FILE
import select_backend_tests as selector

# Hosted and Docker take their platform from the workflow and from the planner. Native is the machine
# that runs the command, whichever that is: its platform is no part of the plan.
HOSTED, DOCKER, NATIVE = "hosted", "docker", "native"
EVENTS = ("pull_request", "push", "workflow_dispatch", "release")
WORKFLOW = ".github/workflows/ci.yml"
SHARED_FILES = "scripts/ci/shared_frontend_files.json"
# A GitHub run is saved under these names.
RUN_RECORD, JOBS_RECORD = "run.json", "jobs.json"
# A refusal code gets its next step here, and the frontend holds the sentences for it.
REFUSAL_FILES = ("backend/app/refusal_next_steps.py",)
# What decides which checks run, and what a check runs.
POLICY = (".github", "backend/app/ci_scope.py", ci_scope.INVENTORY_PATH, "backend/app/cli/iteration_ci.py",
          "backend/app/cli/iteration_ci_jobs.py", "backend/pyproject.toml", "backend/tests/support/database_shards.py",
          "frontend/package.json", "frontend/vite.config.ts", *(f"scripts/ci/{name}" for name in (
              "check_plan.py", "check_results.py", "ci_runtime.py", "classify_change_scope.py", "run_backend_checks.py",
              "run_backend_checks.sh", "run_disposable_checks.py", "run_early_signal.py", "select_backend_tests.py",
              "shared_frontend_files.json")))
OWN_FILES = (Path(__file__), Path(__file__).with_name("check_results.py"), Path(selector.__file__),
             Path(ci_scope.__file__), Path(iteration_ci.__file__), Path(iteration_ci_jobs.__file__))

# Where the result of each check is found, by job and step. This decides nothing: a job or a
# step that is missing here is reported as unclassified, and then no comparison is complete.
GATE = {"Require two successful shards of the same test collection": ["shard agreement"]}
JOB_CHECKS = {
    "changes": {"Classify the changed files": ["change scope"]},
    "docs": {"Validate PostgreSQL operator documentation": ["PostgreSQL documentation"],
             "Check links in the changed Markdown files": ["documentation links"]},
    "packaging": {"Validate native runtime helpers": ["CI helpers"],
                  "Validate the backend wheel boundary": ["wheel"],
                  "Validate Python source and migrations": ["contracts and migrations"],
                  "Validate the PostgreSQL qualification harness contract": ["qualification harness"],
                  "Validate PostgreSQL operator documentation": ["PostgreSQL documentation"],
                  "Validate agent role packages": ["role packages"],
                  "Validate the local Compose profile": ["Compose profile"],
                  "Run the early backend signal": ["early signal"]},
    "sqlite_shards": {"Run the selected database suite": ["backend"]},
    "postgresql_shards": {"Run the selected database suite": ["backend"]},
    "sqlite": GATE,
    "postgresql": GATE,
    "frontend": {"Run frontend checks": ["unit", "lint", "types and build", "node tests"]},
    "delivery": {"Run the pinned native runtimes": ["browser"]},
    "build": {"Require every check to finish successfully": ["gate"]},
}
ALSO = {"lint": "lint", "build": "types and build", "node-tests": "node tests"}
SETUP_STEPS = {"Reserve cleanup and artifact time", "Create the project environment", "Install the backend",
               "Install backend and browser dependencies", "Record the verified partition",
               "Stop the job-owned PostgreSQL cluster", "Write the check plan"}
NATIVE_CHECKS = {"backend": [], "backend on PostgreSQL": ["POSTGRES_ADMIN_URL"], "CI helpers": ["node"],
                 "unit": ["node"], "lint": ["node"], "types and build": ["node"], "node tests": ["node"],
                 "browser trusted-local": ["node"], "browser managed": ["node"]}
RELEASE_CHECKS = ["Android", "deployment acceptance", "PostgreSQL qualification"]


def git(root, *args):
    result = subprocess.run(["git", "--no-optional-locks", "-C", str(root), *args], capture_output=True, text=True,
                            errors="surrogateescape")
    if result.returncode:
        raise selector.FullSuite(f"missing history: git {args[0]} failed ({result.stderr.strip()[:160] or 'no result'})")
    return result.stdout.strip()


def lane(matrix, job_id):
    """The name that connects a job of the workflow with the receipt of its run."""
    if "scope" in matrix:
        return f"{matrix['scope']} {matrix['shard']}"
    if "access" in matrix:
        return f"browser {matrix['access']}"
    return f"frontend {matrix.get('part', '')}".strip() if job_id == "frontend" else None


def job_checks(name, spec):
    """The checks of one job, and its steps that JOB_CHECKS does not name."""
    table = JOB_CHECKS.get(spec.job_id)
    if table is None:
        return [], [name]
    checks, unknown = [], []
    for step in spec.definition["steps"]:
        condition = re.fullmatch(r"(?:always\(\) && )?matrix\.(\w+) == '([^']+)'", str(step.get("if")))
        if "run" not in step or (condition and str(spec.matrix.get(condition[1])) != condition[2]):
            continue
        label = step.get("name")
        also = spec.matrix.get("also")
        held = [check for check in table.get(label, ()) if not also or check in ("unit", ALSO.get(also))]
        checks += [{"check": check, "job": name, "step": label, "lane": lane(spec.matrix, spec.job_id),
                    "runs_on": spec.definition["runs-on"]} for check in held]
        if not held and label not in SETUP_STEPS:
            unknown.append(f"{name}: {label or step['run'].splitlines()[0][:60]}")
    # A job without any check would be in no list, and nobody would miss it.
    return checks, unknown if checks or unknown else [name]


def saved_run(folder):
    """The saved record of one GitHub run and all its jobs. Jobs of another run and a cut list are refused."""
    run, record = (json.loads((Path(folder) / name).read_text()) for name in (RUN_RECORD, JOBS_RECORD))
    jobs = record["jobs"]
    if any((job["run_id"], job["head_sha"]) != (run["id"], run["head_sha"]) for job in jobs):
        raise ValueError(f"{JOBS_RECORD} holds jobs of another run or commit than {RUN_RECORD}")
    if not jobs or not len(jobs) == record["total_count"] == len({(job["run_attempt"], job["name"]) for job in jobs}):
        raise ValueError(f"{JOBS_RECORD} does not hold each of the {record['total_count']} jobs once")
    return run, jobs


def predecessor_run(folder, base):
    """The id of the saved run of ``base`` when it was a complete, green run on main, else None."""
    try:
        run, jobs = saved_run(folder)
        jobs = [job for job in jobs if job["run_attempt"] == run["run_attempt"]]
        complete = run["head_sha"] == base and predecessor_ran_full([run], lambda _id: jobs, WORKFLOW)
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return run["id"] if complete else None


def documentation_scope(root, changes, base, event, predecessor, read_blob):
    """Whether the hosted jobs are those of a documentation change, why, and the run that this rests on."""
    if event not in ("pull_request", "push"):
        return False, f"{event} runs everything", None
    checked = ci_scope.inventory_documents(read_blob(ci_scope.INVENTORY_PATH)).union(ci_scope.POSTGRESQL_DOCUMENTS)
    if not ci_scope.docs_only(list(changes), checked):
        first = next(path for path in changes if not ci_scope.docs_only([path], checked))
        return False, f"not only documentation: {first}", None
    if read_blob("backend/app/ci_scope.py") != Path(ci_scope.__file__).read_bytes():
        return False, "the documentation rule of this commit differs from the one of this tool", None
    if event == "push":
        run = predecessor_run(predecessor, base) if predecessor else None
        if not run:
            return False, "no record of a complete, successful run of the commit before", None
        return True, f"only documentation, and run {run} covered the commit before", run
    return True, "only documentation", None


def frontend_reason(changes, shared):
    """Why the pre-push list asks for the frontend checks, or None."""
    for path in changes:
        if path.startswith("frontend/"):
            return f"{path} changed"
        if path in shared:
            return f"{path} changed; {SHARED_FILES} lists it as read by frontend tests"
        if path in REFUSAL_FILES:
            return f"{path} changed; `Before you push`, step 4: a refusal code"
        if not selector.is_known(path):
            return f"outside the known areas: {path}"
    return None


def coverage_gaps(root, changes):
    modules = [path for path, status in changes.items()
               if status != "D" and path.startswith("backend/app/") and selector.module_name(path)]
    if not modules:
        return []
    try:
        repository = selector.Repository(root)
    except selector.FullSuite as exc:
        return [f"not known which changed modules no test reaches: {exc}"]
    return [f"no test reaches {path}" for path in modules if not repository.affected([path]) & repository.tests]


def build(root, base, candidate=None, event="pull_request", predecessor=None):
    """Return the plan for the commit that ``root`` has checked out."""
    root = Path(root).resolve()
    tested, problem, changes = git(root, "rev-parse", "HEAD"), None, {}
    candidate = candidate or tested

    @cache
    def read_blob(path):
        return subprocess.run(["git", "-C", str(root), "show", f"{tested}:{path}"], check=True, capture_output=True).stdout

    try:
        if candidate != tested:
            candidate = git(root, "rev-parse", "--verify", f"{candidate}^{{commit}}")
        if candidate != tested:
            # A pull request run tests a merge commit, whose first parent is the base it was tested on.
            parents = git(root, "rev-list", "--parents", "-n", "1", "HEAD").split()[1:]
            if parents[1:] != [candidate]:
                raise selector.FullSuite("missing history: the checkout is neither the candidate nor its merge")
            base = parents[0]
        base = git(root, "rev-parse", "--verify", "--end-of-options", f"{base}^{{commit}}")
        base = git(root, "merge-base", base, tested)
        changes = selector.changed_paths(root, base, tested)
        docs, reason, before = documentation_scope(root, changes, base, event, predecessor, read_blob)
    except selector.FullSuite as exc:
        problem = str(exc)
        docs, reason, before = False, problem, None
    selection = {"mode": "full", "reasons": [problem]} if problem else selector.select(root, base, tested)
    selected = selection["tests"] if selection["mode"] == "selected" else None

    jobs = iteration_ci._workflow_checks(read_blob, WORKFLOW, lambda: docs)
    checks, unclassified, planner, runner_says, commands = [], [], {}, {}, {}
    try:
        derived = aggregate_components(jobs)
    except Hold as exc:
        derived, planner = {}, {"Source and build checks": f"planner: {exc}"}
    for name, spec in jobs.items():
        held, unknown = job_checks(name, spec)
        checks += held
        unclassified += unknown
        if name not in derived and name not in planner:
            try:
                planned = iteration_ci_jobs.execution_plan(spec, base, tested, read_blob).commands
                # The first command of a planned job prints the platform that it needs.
                runner_says[name], commands[name] = planned[0].stdout, digest([command.argv for command in planned])
            except Hold as exc:
                planner[name] = f"planner: {exc}"

    tracked = git(root, "ls-tree", "-r", "-z", "--name-only", tested).split("\0")
    backend = [path for path in tracked if selector.is_test_file(path)]
    frontend = [path for path in tracked if path.startswith("frontend/") and TEST_FILE.search(path)]
    try:
        asked = problem or frontend_reason(changes, json.loads(read_blob(SHARED_FILES)))
    except (subprocess.CalledProcessError, ValueError):
        asked = f"{SHARED_FILES} cannot be read in this commit"
    sources = selection.get("sources", {})
    consumers = {path: next((why for source, why in (("changed_tests", "changed"), ("ast", "imports or names a changed module"),
                                                     ("references", "names a changed file")) if path in sources.get(source, ())),
                            "always run") for path in selected or ()}
    if selected is None:
        consumers["backend/tests"] = f"every file: {selection['reasons'][-1]}"
    if asked:
        consumers["frontend"] = asked
    gaps = coverage_gaps(root, changes)
    if any(path.startswith("android-companion/") for path in changes):
        gaps.append("android-companion changed: the Android checks run only when they are started by hand")
    if event == "release":
        gaps += [f"release check that this plan does not cover: {name}" for name in RELEASE_CHECKS]

    native = []
    for check, needs in NATIVE_CHECKS.items():
        required = check.startswith("backend") or check == "CI helpers" or bool(asked and not check.startswith("browser"))
        native.append({"check": check, "job": None, "needs": needs, "required": required})
    listing = git(root, "ls-tree", "-r", tested, "--", *POLICY)
    own = [hashlib.sha256(path.read_bytes()).hexdigest() for path in OWN_FILES]
    files = {"backend": len(backend), "frontend": len(frontend)}
    coverage = {"backend": ("full" if not docs else "none", "full" if selected is None else "selected"),
                "frontend": ("full" if not docs else "none", "full" if asked else "none"),
                "browser": ("full" if not docs else "none", "optional")}
    plan = {
        "plan_version": 1,
        "identity": {"base": base, "candidate": candidate, "tested": tested, "event": event, "predecessor_run": before,
                     "tree": git(root, "rev-parse", f"{tested}^{{tree}}"), "policy_sha256": digest([listing, own])},
        "changes": changes,
        "consumers": consumers,
        "gaps": gaps,
        "environments": {
            HOSTED: {"required_by": "the gate of the CI workflow", "scope": "documentation only" if docs else "full",
                     "reason": reason, "jobs": list(jobs), "checks": checks, "files": files, "unclassified": unclassified},
            DOCKER: {"required_by": "publication with workchord-iteration", "scope": "the jobs of " + HOSTED,
                     "derived": sorted(derived), "unmet": planner, "runner_says": runner_says, "commands_sha256": commands},
            NATIVE: {"required_by": "the pre-push list", "backend": coverage["backend"][1],
                     "reason": selection["reasons"][-1], "backend_files": selected if selected is not None else len(backend),
                     "frontend": asked or "not asked for", "checks": native},
        },
        "disagreements": {name: {HOSTED: there, DOCKER: there, NATIVE: here}
                          for name, (there, here) in coverage.items() if there != here},
        # What the backend jobs would be with the native selection. Only shown.
        "smaller_run": {"applied": False, "backend_files": selected if selected is not None else len(backend)},
    }
    return {**plan, "plan_sha256": digest(plan)}


def summary(plan, tools):
    identity, native = plan["identity"], plan["environments"][NATIVE]
    hosted = plan["environments"][HOSTED]
    count = native["backend_files"] if isinstance(native["backend_files"], int) else len(native["backend_files"])
    lines = ["### Check plan", "", f"Base `{identity['base']}`, tested `{identity['tested']}`, event {identity['event']}, "
             f"{len(plan['changes'])} changed paths, plan `{plan['plan_sha256'][:12]}`. It reports; it changes nothing that runs.",
             "", "| Environment | Backend | Reason |", "| --- | --- | --- |",
             f"| {HOSTED} and {DOCKER} | {hosted['scope']}, {len(hosted['jobs'])} jobs | {hosted['reason']} |",
             f"| {NATIVE} | {native['backend']}, {count} of {hosted['files']['backend']} files | {native['reason']} |",
             "", f"Native frontend checks: {native['frontend']}.", f"Native platform here: {this_platform()}."]
    lines += [f"- Differs between environments: {name}" for name in plan["disagreements"]]
    lines += [f"- Gap: {gap}" for gap in plan["gaps"]]
    lines += [f"- Unclassified: {name}" for name in hosted["unclassified"]]
    lines += [f"- Unmet in {DOCKER}: {name}: {why}" for name, why in plan["environments"][DOCKER]["unmet"].items()]
    for tool in (name for name, present in tools.items() if not present):
        needing = [check["check"] for check in native["checks"] if tool in check["needs"]]
        lines.append(f"- Unmet here: {tool}, needed by {', '.join(needing) or DOCKER}")
    return "\n".join(lines) + "\n"


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("plan", "compare"):
        command = commands.add_parser(name)
        command.add_argument("--checkout", type=Path, default=ROOT, help="checkout of the tested commit")
        command.add_argument("--base", default="refs/remotes/origin/main", help="comparison ref (default: origin/main)")
        command.add_argument("--predecessor", type=Path, help="saved run of the commit before, for a push of documentation")
        command.add_argument("--output", type=Path, required=name == "plan", help="JSON file outside the checkout")
    commands.choices["plan"].add_argument("--candidate", help="head of the pull request when its merge is checked out")
    commands.choices["plan"].add_argument("--event", choices=EVENTS, default="pull_request")
    compare = commands.choices["compare"]
    compare.add_argument("--plan", type=Path, required=True)
    compare.add_argument("--hosted", type=Path, help="folder with run.json, jobs.json and the artifacts of one run")
    compare.add_argument("--attempt", type=int, help="attempt of the hosted run (default: the latest)")
    compare.add_argument("--commits", type=Path, help="folder with commit records, for merges that are not in this repository")
    compare.add_argument("--docker", type=Path, help="qualification bundle")
    compare.add_argument("--native", type=Path, help="folder with the records of local runs")
    compare.add_argument("--native-platform", default=this_platform(), metavar="SYSTEM/MACHINE",
                         help="platform that the local runs must come from (default: this machine, %(default)s)")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        if args.output and any(args.output.resolve().is_relative_to(Path(root).resolve()) for root in (ROOT, args.checkout)):
            raise ValueError("Write plans and reports outside the checkout")
        if args.command == "compare":
            from check_results import compare
            return compare(args)
        plan = build(args.checkout, args.base, args.candidate, args.event, args.predecessor)
        args.output.write_text(json.dumps(plan, indent=1, sort_keys=True) + "\n")
        print(summary(plan, present_tools(os.environ)), end="")
        return 0
    except (OSError, ValueError, LookupError, TypeError, AttributeError, SyntaxError, Hold, selector.FullSuite,
            subprocess.SubprocessError) as exc:
        print(f"{type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
