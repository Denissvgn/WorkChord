#!/usr/bin/env python3
"""Issue one selected workflow job receipt in a coordinator-owned disposable runner."""

import argparse
from pathlib import Path
import shutil
import tempfile

from app.cli.iteration_ci import Hold, _git_bytes, committed_source_digest, digest, project_ci_jobs
from app.cli.iteration_ci_jobs import aggregate_components, execution_plan
from ci_runtime import RunReceipt
from run_disposable_checks import runtime_environment, source_digest


def issue_job(root, bundle, base, head, job_name):
    root = root.resolve()
    bundle = bundle.resolve()
    if bundle.is_relative_to(root):
        raise Hold("Keep qualification evidence outside the candidate checkout")
    _, jobs = project_ci_jobs(root, head, base)
    if job_name not in jobs or job_name in aggregate_components(jobs):
        raise Hold("Select a component job from the candidate PR policy")
    plan = execution_plan(jobs[job_name], base, head, lambda p: _git_bytes(root, "show", f"{head}:{p}"))
    output = bundle / "jobs" / digest(job_name)
    run = RunReceipt(output, checks=[job_name], timeout_seconds=plan.timeout)
    source_hash = committed_source_digest(root, head)

    def check_source():
        if (_git_bytes(root, "rev-parse", "HEAD").decode().strip() != head
                or _git_bytes(root, "status", "--porcelain", "--untracked-files=all")
                or source_digest(root=root) != source_hash):
            raise Hold("Use a clean disposable checkout of the exact committed candidate")
        return source_hash

    with run, tempfile.TemporaryDirectory(prefix="workchord-job-") as temp:
        scratch = Path(temp)
        if _git_bytes(root, "ls-files", "--others", "--ignored", "--exclude-standard", "-z"):
            raise Hold("Use a fresh candidate checkout without pre-existing ignored dependencies or outputs")
        run.data.update(revision=head, base_revision=base, workflow_job=plan.identity, source_sha256=check_source())
        env_file = scratch / "env"
        env_file.touch()
        env = {**runtime_environment(), "CI": "true", "PYTHONDONTWRITEBYTECODE": "1", "GITHUB_ENV": str(env_file),
               "RUNNER_TEMP": temp}
        if any(Path(src).exists() for src in plan.uploads):
            raise Hold("Workflow artifact destination already exists; use a fresh job environment")
        for index, cmd in enumerate(plan.commands, 1):
            label = f"step-{index}"
            outputs = scratch / f"{label}-outputs"
            env["GITHUB_OUTPUT"] = str(outputs)
            run.run(label, cmd.argv, env=env, cwd=root, timeout=cmd.timeout)
            if cmd.capture_scope:
                shutil.copyfile(outputs, output / "job-outputs.txt")
            if cmd.stdout is not None and (output / f"{label}.log").read_text().strip() != cmd.stdout:
                raise Hold(f"Runtime, dependency or checkout differs at {label}")
            for line in env_file.read_text().splitlines():
                key, sep, value = line.partition("=")
                if not sep or not key.isidentifier():
                    raise Hold("Unsupported workflow environment file entry")
                env[key] = value
            env_file.write_text("")
            for upload_index, (src, after) in enumerate(plan.uploads.items(), 1):
                if after == index:
                    destination = output / f"upload-{upload_index}"
                    shutil.copytree(src, destination)
                    if src in plan.native_outputs:
                        (destination / "receipt.json").rename(destination / "native-receipt.json")
        run.data["source_sha256_after"] = check_source()
    return run.exit_code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository-root", type=Path, required=True)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--base-head", required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--job", required=True)
    args = parser.parse_args()
    return issue_job(args.repository_root, args.bundle, args.base_head, args.head, args.job)


if __name__ == "__main__":
    raise SystemExit(main())
