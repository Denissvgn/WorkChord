"""A disposable deployment target and its four hooks, driven through one state file.

Run as a hook: ``delivery_target.py <target|maintenance|deploy|acceptance>`` with
TARGET_STATE naming the directory that stands for the target.
"""

import base64
import hashlib
import json
import os
from pathlib import Path
import sys
import time


def read(root):
    return json.loads((root / "state.json").read_text())


def write(root, state):
    path = root / "state.json.new"
    path.write_text(json.dumps(state))
    path.replace(root / "state.json")


def fence_refused(offered, stored):
    """Generations of two PM actors have no order, so another actor's fence is refused like an older one."""
    actor, generation = offered.split(":")
    return stored is not None and (stored.split(":")[0] != actor or int(stored.split(":")[1]) > int(generation))


def main(kind):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    env, root = os.environ, Path(os.environ["TARGET_STATE"])
    faults = json.loads((root / "faults.json").read_text()) if (root / "faults.json").exists() else {}
    fault = faults.get(kind)
    if fault == "exit":
        return 1
    if fault == "hang":
        time.sleep(60)
    if fault in {"child", "detached"}:
        # The hook times out, and the work it started goes on with the files it inherited.
        import subprocess

        subprocess.Popen([sys.executable, "-c", "import time; time.sleep(8)"], close_fds=fault == "detached")
        time.sleep(60)
    state, evidence = read(root), Path(env["WORKCHORD_RELEASE_EVIDENCE"])
    if kind == "target":
        if fault == "silent":
            return 0
        if fault == "garbage":
            evidence.write_text("not json")
        elif fault == "omits":
            evidence.write_text(json.dumps({"idle": True, "healthy": True}))
        elif fault == "omits-version":
            evidence.write_text(json.dumps({key: value for key, value in state.items() if key != "version"}))
        else:
            evidence.write_text(json.dumps(state))
        return 6 if fault == "late-exit" else 0
    with (root / "effects.log").open("a") as log:
        log.write(f"{kind}\n")
    if fence_refused(env["WORKCHORD_RELEASE_FENCE"], state["fence"]):
        return 3
    state["fence"] = env["WORKCHORD_RELEASE_FENCE"]
    result = {"commit": env["WORKCHORD_RELEASE_COMMIT"], "version": env["WORKCHORD_RELEASE_VERSION"],
              "deployment_id": env["WORKCHORD_RELEASE_DEPLOYMENT_ID"]}
    if kind == "maintenance":
        copy = root / f"backup-{result['deployment_id'][:12]}.json"
        copy.write_text(json.dumps({key: state[key] for key in ("commit", "version")}))
        expected = hashlib.sha256(copy.read_bytes()).hexdigest()
        if fault == "corrupt":
            copy.write_text("damaged")
        state["backup"] = {"reference": f"backup:{copy.stem}", "sha256": expected, "deployment_id": result["deployment_id"],
                           "verified": hashlib.sha256(copy.read_bytes()).hexdigest() == expected}
        result["backup"] = state["backup"]
        if fault == "busy":
            state["idle"] = False
    elif kind == "deploy":
        if env["WORKCHORD_RELEASE_PREVIOUS_COMMIT"] != (state["commit"] or ""):
            return 4
        state.update(result, healthy=fault != "unhealthy")
        if fault == "other-build":
            state["commit"] = "9" * 40
    else:
        result.update(accepted=fault != "declined", healthy=state["healthy"] or fault == "optimistic")
    if fault == "leak":
        print("using", env["TARGET_PASSWORD"], "pmag_" + "x" * 43)
    if fault == "leak-path":
        print("using", env["TARGET_STATE"])
    if fault in {"leak-evidence", "leak-and-exit"}:
        result["note"] = env["TARGET_PASSWORD"]
    if fault == "other-deployment":
        result["deployment_id"] = "0" * 64
    if fault == "no-evidence":
        return write(root, state) or 0
    if fault == "directory":
        evidence.mkdir()
        return write(root, state) or 0
    evidence.write_text({"not-json": "not json", "list": "[]"}.get(fault) or json.dumps(result))
    if kind == "acceptance":
        if fault == "unsigned":
            return write(root, state) or 0
        if fault == "damaged-signature":
            evidence.with_name(evidence.name + ".sig").write_text("not base64!")
            return write(root, state) or 0
        key = Ed25519PrivateKey.from_private_bytes(bytes([8 if fault == "wrong-key" else 7]) * 32)
        evidence.with_name(evidence.name + ".sig").write_bytes(base64.b64encode(key.sign(evidence.read_bytes())))
    if fault == "unreadable":
        evidence.chmod(0)
    if fault == "leak-and-exit":
        return 5
    if fault == "no-effect":
        return 0
    write(root, state)
    if fault == "late-exit":
        return 6
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
