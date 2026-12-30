"""Local equivalents of supported GitHub Actions steps, derived from committed jobs."""

from dataclasses import dataclass, field
import hashlib
import json
from pathlib import PurePosixPath
import re
import shlex

import yaml


class Hold(RuntimeError):
    """The operation needs a corrected input or coordinator reconciliation.

    The message is for the person at this host. A journal that another host
    may continue keeps ``journal_text`` instead. The two differ when the
    message names a path of this host or repeats a text from outside.
    """

    def __init__(self, message: str, *, journal_text: str | None = None):
        super().__init__(message)
        self.journal_text = message if journal_text is None else journal_text


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


# This specific workflow predicate checks the scope result, all applicable
# dependencies' success, and that every out-of-scope dependency was skipped.
WORKCHORD_AGGREGATE = "b4ff9291d50cc7027fbb731923d4f84dad24ae77bb77ce64e17730afb7be01be"
SHARDED_AGGREGATE = "47f7915737b49f745fa2c5626bb170fc8748f87b986c4e543356c7e16e6ba660"
DATABASE_AGGREGATES = {
    "sqlite": "733f1c1dc944f2f3fe693eeb695d68dbff7da8b77c9870e4ba0f079f9db00aaf",
    "postgresql": "f43d82e7237a2bf39d31e9ebc483dc9852a6820f8a25de26345d854af969a99c",
}
CHECKOUT = "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"
PYTHON = "actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0"
# The second pin is the one of branches that were cut before the first came.
NODE = ("actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce",
        "actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1")
UPLOAD = "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"


@dataclass
class WorkflowJob:
    workflow: str
    job_id: str
    definition: dict
    matrix: dict
    top_level_id: str


@dataclass
class Command:
    argv: list[str]
    timeout: int
    stdout: str | None = None
    capture_scope: bool = False


@dataclass
class JobPlan:
    identity: dict
    timeout: int
    commands: list[Command] = field(default_factory=list)
    uploads: dict[str, int] = field(default_factory=dict)
    native_outputs: dict[str, tuple[str, str]] = field(default_factory=dict)


def aggregate_components(jobs):
    name = "Source and build checks"
    if name not in jobs:
        return {}
    aggregate = jobs[name]
    if (aggregate.workflow, aggregate.job_id) != (".github/workflows/ci.yml", "build"):
        return {}
    policy = digest(aggregate.definition)
    if policy not in (WORKCHORD_AGGREGATE, SHARDED_AGGREGATE):
        raise Hold("WorkChord aggregate policy changed; review its component predicate")
    components = [other for other in jobs if other != name]
    # Mirror the reviewed predicate, including its complete needs inventory.
    scope = {jobs[component].top_level_id for component in components}
    classifiers = [spec for spec in jobs.values() if spec.top_level_id == "changes"]
    if (len(classifiers) != 1 or classifiers[0].workflow != aggregate.workflow
            or classifiers[0].definition.get("outputs") != {"docs_only": "${{ steps.scope.outputs.docs_only }}"}):
        raise Hold("Cannot establish the classifier output required by the aggregate")
    derived = {name: components}
    if scope == {"changes", "docs"}:
        return derived
    if policy == WORKCHORD_AGGREGATE:
        expected = {"changes", "packaging", "backend", "frontend", "clients"}
    else:
        expected = {"changes", "packaging", "frontend", "clients"}
        for database, predicate in DATABASE_AGGREGATES.items():
            summary = f"Backend ({database})"
            group = f"{database}_shards"
            expected.update((database, group))
            gate = jobs.get(summary)
            if not gate or gate.job_id != database or digest(gate.definition) != predicate:
                raise Hold(f"Cannot derive the database aggregate for {database}")
            shards = [f"Backend ({database}, {part})" for part in ("heavy", "rest")]
            if {k for k, v in jobs.items() if v.top_level_id == group} != set(shards):
                raise Hold(f"Missing or unexpected database shard for {database}")
            for part, shard in zip(("heavy", "rest"), shards, strict=True):
                if jobs[shard].matrix.get("scope") != database or jobs[shard].matrix.get("shard") != part:
                    raise Hold(f"Incorrect database shard binding for {shard}")
            derived[summary] = shards
    if scope != expected:
        raise Hold("Cannot derive the workflow aggregate from the selected component jobs")
    return derived


def _disposable_output(script, key):
    args = shlex.split(script)
    try:
        output = args[args.index("--output") + 1]
        scope = "browser" if "--browser-only" in args else args[args.index("--scope") + 1]
    except (ValueError, IndexError) as exc:
        raise Hold(f"Unsupported disposable runner arguments for {key}") from exc
    if scope not in {"frontend", "browser", "sqlite", "postgresql"}:
        raise Hold(f"Unsupported disposable runner selection for {key}")
    return output, (scope, "managed" if "--managed-browser" in args else "trusted-local")


def execution_plan(spec, base, head, read_blob):
    path, key, job, matrix = spec.workflow, spec.job_id, spec.definition, spec.matrix
    variables = {
        "github.event_name": "pull_request",
        "github.event.pull_request.base.sha || github.event.before": base,
        "github.event.pull_request.head.sha || github.sha": head,
        # The plan knows no branch. On main the role package checks are strict and never fall back.
        "github.head_ref || github.ref_name": "main",
        **{f"matrix.{k}": str(v) for k, v in matrix.items()},
    }
    if spec.top_level_id == "changes":
        # The classifier reads earlier workflow runs only for a push. The local
        # run is a pull request and holds no hosted credential.
        variables.update({"github.token": "", "github.workflow_ref": ""})

    def expand(value):
        def value_of(match):
            expression = match[1].strip()
            if expression not in variables:
                raise Hold(f"Unsupported local CI expression in {path}: {expression}")
            return variables[expression]
        return re.sub(r"\$\{\{([^{}]+)\}\}", value_of, str(value))

    if set(job) - {"name", "if", "needs", "runs-on", "timeout-minutes", "steps", "strategy", "outputs",
                      "permissions"}:
        raise Hold(f"Unsupported local CI job configuration in {path} for {key}")
    # A read-only token grant changes nothing a local run can observe. A write
    # grant means the job acts on the hosted repository, which has no local form.
    grants = job.get("permissions", {})
    if not isinstance(grants, dict) or any(level not in ("read", "none") for level in grants.values()):
        raise Hold(f"Unsupported local CI job permissions in {path} for {key}")
    runner = job["runs-on"]
    identity = {"workflow": path, "job": key, "matrix": matrix, "runner": runner, "top_level_job": spec.top_level_id}
    plan = JobPlan(identity, 60 * int(expand(job.get("timeout-minutes", 360))))
    if runner == "ubuntu-24.04":
        plan.commands.append(Command(["bash", "-ec", '. /etc/os-release; echo "$ID $VERSION_ID $(uname -m)"'],
                                     30, "ubuntu 24.04 aarch64"))
    elif runner == "self-hosted":
        plan.commands.append(Command(["uname", "-sm"], 30))
    else:
        raise Hold(f"Unsupported local CI runner {runner}")

    def steps(items, parents=()):
        for step in items:
            if set(step) - {"name", "id", "if", "env", "run", "shell", "uses", "with", "timeout-minutes"}:
                raise Hold(f"Unsupported local CI step in {path} for {key}")
            condition = step.get("if")
            if condition not in (None, "always()", "${{ !cancelled() }}"):
                m = re.fullmatch(r"(?:always\(\) && )?matrix\.(\w+) == '([^']+)'", condition)
                if not m or m[1] not in matrix:
                    raise Hold(f"Unsupported step condition for {key}")
                if matrix[m[1]] != m[2]:
                    continue
            action = step.get("uses")
            options = step.get("with", {})
            timeout = 60 * int(expand(step.get("timeout-minutes", plan.timeout // 60)))
            if action is None:
                if step.get("shell", "bash") != "bash" or options:
                    raise Hold(f"Unsupported local CI shell for {key}")
                env = [f"{k}={expand(v)}" for k, v in sorted(step.get("env", {}).items())]
                script = expand(step["run"])
                if "scripts/ci/run_disposable_checks.py" in script:
                    output, selection = _disposable_output(script, key)
                    plan.native_outputs[output] = selection
                argv = ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", script]
                capture_scope = not parents and step.get("id") == "scope" and spec.top_level_id == "changes"
                plan.commands.append(Command(["env", *env, *argv] if env else argv, timeout,
                                             capture_scope=capture_scope))
            elif step.get("env"):
                raise Hold(f"Unsupported action environment for {key}")
            elif action == CHECKOUT and not set(options) - {"fetch-depth", "filter", "persist-credentials"}:
                # The issuer owns a clean full checkout. Bind its actual HEAD.
                plan.commands.append(Command(["git", "rev-parse", "HEAD"], 30, head))
            elif action in (PYTHON, *NODE):
                tool, prefix = ("python", "Python ") if action == PYTHON else ("node", "v")
                version = options[f"{tool}-version"]
                if set(options) - {f"{tool}-version", "cache", "cache-dependency-path"} or not re.fullmatch(r"\d+\.\d+\.\d+", version):
                    raise Hold(f"Unsupported {tool} runtime profile for {key}")
                plan.commands.append(Command([tool, "--version"], 30, prefix + version))
                for lock in options.get("cache-dependency-path", "").splitlines():
                    if not re.fullmatch(r"[\w./-]+", lock) or lock.startswith(("/", "-")) or ".." in PurePosixPath(lock).parts:
                        raise Hold(f"Unsupported dependency path for {key}")
                    expected = hashlib.sha256(read_blob(lock)).hexdigest()
                    plan.commands.append(Command(["shasum", "-a", "256", lock], 30, f"{expected}  {lock}"))
            elif action == UPLOAD:
                src = PurePosixPath(options["path"])
                if (not src.is_relative_to("/tmp") or ".." in src.parts or len(src.parts) < 3
                        or options.get("if-no-files-found") != "error"
                        or set(options) - {"name", "path", "if-no-files-found", "retention-days"}):
                    raise Hold(f"Unsupported artifact upload for {key}")
                if str(src) in plan.uploads:
                    raise Hold(f"Repeated local artifact destination for {key}")
                plan.uploads[str(src)] = len(plan.commands)
            elif re.fullmatch(r"\./\.github/actions/[\w-]+", action) and not options and action not in parents:
                composite = yaml.safe_load(read_blob(action[2:] + "/action.yml"))["runs"]
                if composite["using"] != "composite":
                    raise Hold(f"Unsupported local action for {key}")
                steps(composite["steps"], (*parents, action))
            else:
                raise Hold(f"Unsupported local CI action {action} for {key}")

    steps(job["steps"])
    if not any("run" in step for step in job["steps"]):
        raise Hold(f"No local workflow run steps for {key}")
    if not plan.native_outputs.keys() <= plan.uploads.keys():
        raise Hold(f"Workflow omits the disposable runner artifacts for {key}")
    return plan
