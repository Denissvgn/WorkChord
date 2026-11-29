"""Supervise one local process group while the scheduling CLI holds its stdin open."""

import json
import os
import select
import signal
import subprocess
import sys
import time


def remove_container(container, env):
    docker, name = container
    removed = subprocess.run([docker, "rm", "-f", name], env=env, stdin=subprocess.DEVNULL,
                             capture_output=True, timeout=30)
    if removed.returncode and b"No such container" not in removed.stderr:
        raise RuntimeError(f"Container cleanup requires reconciliation for {name}")


def supervise(spec):
    # The parent passes its flock descriptors to this supervisor. Keep them open
    # through child cleanup, even if the scheduling process is killed.
    status = "failed"
    code = None
    deadline = time.monotonic() + spec["timeout"]
    with open(spec["log"], "xb") as log:
        process = subprocess.Popen(spec["argv"], cwd=spec["cwd"], env=spec["env"],
                                   stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                                   start_new_session=True)
        try:
            while True:
                if select.select([sys.stdin], [], [], 0.05)[0]:
                    status = "interrupted"
                    break
                code = process.poll()
                if code is not None:
                    status = "passed" if code == 0 else "failed"
                    break
                if time.monotonic() >= deadline:
                    status = "timed_out"
                    break
        finally:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()
            if spec.get("container"):
                # A disconnected Docker client can leave its container running.
                remove_container(spec["container"], spec["env"])
    return {"status": status, "exit_code": code}


if __name__ == "__main__":
    try:
        result = supervise(json.loads(sys.stdin.buffer.readline()))
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        result = {"status": "failed", "error": str(exc)}
    # The scheduler may already have exited. The result belongs to the attempt.
    from pathlib import Path
    target = Path(sys.argv[1])
    temporary = target.with_suffix(".tmp")
    temporary.write_text(json.dumps(result))
    os.replace(temporary, target)
