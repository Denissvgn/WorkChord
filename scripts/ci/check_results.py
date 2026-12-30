"""Read the evidence of finished checks and hold it against a plan of ``check_plan.py``.

Only files are read. A result is ``passed`` only when the evidence is there, names the
planned commit and platform, and holds what was planned. Everything else has its own word.
"""

from collections import Counter
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from app.cli.iteration_ci import _completed_run, committed_source_digest
from check_plan import DOCKER, HOSTED, JOBS_RECORD, NATIVE, build, digest, git, Hold, saved_run, selector, TEST_FILE
from session_plugins.postgresql_usage import OPENED
from run_disposable_checks import pretest_files

# From best to worst. Only the first satisfies a required check.
RESULTS = ("passed", "skipped", "unmet", "missing", "incomplete", "other_platform", "other_revision", "failed")
# The runner group of GitHub's own machines, which a label such as the one in ci.yml stands for.
GITHUB_MACHINES = "GitHub Actions"
FAILED = {"failure", "timed_out", "cancelled", "startup_failure", "action_required"}
COUNT = re.compile(r"^(?:#|ℹ) (pass|fail|skipped) (\d+)$", re.M)

# The names under which the runners leave their evidence. Logs have the name of their command.
RECEIPT, JOB_RECEIPT, LOCAL_RECORD = "receipt.json", "native-receipt.json", "native.json"
SHARD_LIST, PART_LIST, SCHEMA_DIFFERENCE, JOB_OUTPUTS = "shard.json", "part.json", "schema-diff.json", "job-outputs.txt"
BROWSER_REPORTS = {"managed": "managed-browser.json", "trusted-local": "browser.json"}
LOCAL_REPORTS = {"helpers": "helpers.json", "runner": f"runner/{RECEIPT}", "pytest": "backend.xml", "selected": "backend.xml"}


def read_json(path):
    return json.loads(Path(path).read_text())


def moment(text):
    return datetime.fromisoformat(text)


def row(result, detail="", seconds=None, cases=None, counts=None):
    """One result. ``cases`` holds (file, name, outcome, seconds, opened PostgreSQL) tuples."""
    if cases is not None:
        counts = {name: sum(case[2] == name for case in cases) for name in ("passed", "failed", "skipped")}
    return {"result": result, "detail": detail, "seconds": seconds, "counts": counts, "cases": cases or []}


def faulted(item, result, detail):
    """The same check with a fault of its evidence. Its cases no longer count as run."""
    return {**item, "result": result, "detail": detail, "cases": []}


def lost_evidence(folder, listed, needed):
    """What is not there of the evidence of a run, or an empty text. This is the only rule about absent evidence.

    Every run lists the files that it left, each with its digest. A passed check needs its own files (``needed``)
    in that list, and each listed file as the run left it. Only the list of a frontend part is written later.
    """
    listed = listed if isinstance(listed, dict) else {}
    absent = {name for name in {*listed, *needed} if name not in {*listed, PART_LIST} or not (folder / name).is_file()}
    changed = {name for name in {*listed} - absent if hashlib.sha256((folder / name).read_bytes()).hexdigest() != listed[name]}
    return "; ".join(f"{what}: {', '.join(sorted(names)[:5])}" for what, names in (
        ("not there or not listed by the run", absent), ("changed after the run", changed)) if names)


def worse(left, right):
    return max(left, right, key=lambda item: RESULTS.index(item["result"]))


def junit_cases(path, backend):
    cases = []
    for case in ET.parse(path).getroot().iter("testcase"):
        # A file that cannot be imported has one case, with its module as the name.
        owner = case.get("classname") or case.get("name", "")
        if backend:
            # A test class adds its own name after the module path.
            owner = "backend/" + "/".join(part for part in owner.split(".") if not part[:1].isupper()) + ".py"
        bad = case.find("failure") is not None or case.find("error") is not None
        outcome = "failed" if bad else "skipped" if case.find("skipped") is not None else "passed"
        opened = case.find(f"properties/property[@name='{OPENED}']") is not None
        cases.append((owner, case.get("name"), outcome, float(case.get("time") or 0), opened))
    return cases


def ended_well(command):
    return command["status"] == "passed" and command.get("exit_code") == 0


def judged(cases, well, seconds=None):
    if not any(case[2] != "skipped" for case in cases):
        return row("incomplete", "no test ran", seconds, cases)
    failed = any(case[2] == "failed" for case in cases)
    ended_badly = not failed and not well
    return row("failed" if failed or ended_badly else "passed", "the command failed" if ended_badly else "", seconds, cases)


def test_command(path, command, backend):
    if command is None:
        return row("missing", "the command did not run")
    try:
        cases = junit_cases(path, backend)
    except (OSError, ET.ParseError) as exc:
        return row("failed" if command["status"] == "failed" else "incomplete", f"no readable test report ({type(exc).__name__})")
    return judged(cases, ended_well(command), command["duration_seconds"])


def plain_command(command):
    if command is None:
        return row("missing", "the command did not run")
    return row("passed" if ended_well(command) else "failed", "no case count", command["duration_seconds"])


def receipt_lane(receipt):
    scope = receipt["checks"][0]
    if scope == "browser":
        return f"browser {receipt.get('access')}"
    argv = " ".join(word for command in receipt["commands"] if command["label"] in (scope, "frontend-tests")
                    for word in command["argv"])
    part = re.search(r"--database-shard (\w+)|--shard=(\d+)/", argv)
    return f"{scope} {part[1] or part[2]}" if part else scope


def other_cases(folder, name, cases):
    """How the cases of a report differ from the list that its shard or frontend part wrote, or an empty text."""
    if name == PART_LIST:
        listed, ran = Counter(read_json(folder / name)["files"]), Counter({case[0] for case in cases})
    else:
        listed, ran = Counter(), Counter(case[:2] for case in cases)
        for node in read_json(folder / name)["nodeids"]:
            address, bracket, parameters = node.partition("[")
            path, *_classes, test = address.split("::")
            listed[f"backend/{path}", test + bracket + parameters] += 1
    differ = [(listed - ran).total(), (ran - listed).total()]
    return f"{name} names {differ[0]} that the report does not hold, and not {differ[1]} that it holds" if any(differ) else ""


def receipt_rows(folder, receipt):
    """The result of each check that one run of ``run_disposable_checks.py`` holds."""
    commands, scope = {command["label"]: command for command in receipt["commands"]}, receipt["checks"][0]
    lane, needed = receipt_lane(receipt), {}
    part = " " in lane
    if scope in ("sqlite", "postgresql"):
        # The heavy shard does not compare the two database schemas.
        needed["backend"] = [f"{scope}.xml", *[SHARD_LIST] * part, *[SCHEMA_DIFFERENCE] * (lane in ("postgresql", "postgresql rest"))]
        rows = {"backend": test_command(folder / f"{scope}.xml", commands.get(scope), True)}
    elif scope == "browser":
        needed["browser"] = [BROWSER_REPORTS[receipt["access"]]]
        rows = {"browser": plain_command(commands.get("browser"))}
        [report] = needed["browser"]
        if (folder / report).is_file() and read_json(folder / report).get("status") != "passed":
            rows["browser"] = worse(rows["browser"], row("failed", f"{report} does not say passed"))
    else:
        # Only a part of a run that passed writes the list of its files.
        needed["unit"] = ["frontend.xml", *[PART_LIST] * (part and receipt["status"] == "passed")]
        # Before 2026-12-28 the node tests had no command of their own.
        own = commands.get("frontend-node-tests")
        log, counts = folder / (own or commands.get("frontend-tests", {"log": ""}))["log"], Counter()
        for name, number in COUNT.findall(log.read_text(errors="replace") if log.is_file() else ""):
            counts[{"pass": "passed", "fail": "failed", "skipped": "skipped"}[name]] += int(number)
        node = {**plain_command(own), "detail": ""} if own else row("passed", "ran inside the unit tests, no own time")
        if counts["failed"] or not counts["passed"]:
            node = worse(node, row("failed" if counts["failed"] else "incomplete" if own else "missing", "no passed test is counted"))
        rows = {"unit": test_command(folder / "frontend.xml", commands.get("frontend-tests"), False),
                "node tests": {**node, "counts": {name: counts[name] for name in ("passed", "failed", "skipped")} if counts else None},
                "lint": plain_command(commands.get("frontend-lint")),
                "types and build": plain_command(commands.get("frontend-build"))}
    for check in [check for check, result in rows.items() if result["result"] == "passed"]:
        files = [command["log"] for command in receipt["commands"]] + needed.get(check, [])
        why = lost_evidence(folder, receipt.get("artifacts"), files)
        lists = [name for name in files if name in (SHARD_LIST, PART_LIST)]
        why = why or "".join(other_cases(folder, name, rows[check]["cases"]) for name in lists)
        if rows[check]["cases"] and receipt["status"] == "passed" and not why:
            counted = receipt["junit"][needed[check][0]]
            here = (len(rows[check]["cases"]), rows[check]["counts"]["skipped"])
            why = "" if here == (counted["tests"], counted["skipped"]) else f"the run counted {counted['tests']} cases, its report holds {here[0]}"
        if why:
            rows[check] = {**rows[check], "result": "incomplete", "detail": why}
        elif SHARD_LIST in lists:
            rows[check]["shard"] = read_json(folder / SHARD_LIST)
    if receipt["status"] != "passed" and all(result["result"] in ("passed", "missing") for result in rows.values()):
        why = receipt.get("artifact_errors") or receipt.get("cleanup_errors") or receipt.get("error") or receipt["status"]
        rows = {check: worse(result, {**result, "result": "failed", "detail": f"the run ended {receipt['status']}: {why}"})
                for check, result in rows.items()}
    return rows


def receipts(folder, name):
    """Every receipt below ``folder`` once, also when two artifacts have one name."""
    found = {}
    for path in sorted(Path(folder).rglob(name)):
        found.setdefault(hashlib.sha256(path.read_bytes()).hexdigest(), path)
    return [(path.parent, read_json(path)) for path in found.values()]


def join_shards(rows):
    """Two passed shards count only when their lists together are the collection that each of them names."""
    for scope in ("sqlite", "postgresql"):
        parts = [item for item in rows if item["check"] == "backend" and item["lane"].startswith(f"{scope} ")]
        if parts and all(item["result"] == "passed" for item in parts):
            whole = digest({item["shard"]["shard"]: sorted(item["shard"]["nodeids"]) for item in parts})
            for item in parts:
                if item["shard"]["inventory_sha256"] != whole:
                    item.update(result="incomplete", detail="the shards together are not the tests that were collected")
    return rows


def is_tested(plan, commit, commits):
    """Whether ``commit`` is the planned one, or a merge of exactly base and candidate with the planned files."""
    identity = plan["identity"]
    if commit == identity["tested"]:
        return True
    try:
        record = read_json(Path(commits) / f"{commit}.json")
        tree = record.get("commit", record)["tree"]["sha"]
        return [parent["sha"] for parent in record["parents"]] == [identity["base"], identity["candidate"]] and tree == identity["tree"]
    except (OSError, ValueError, KeyError, TypeError):
        return False


def step_row(job, step):
    """What the jobs record says about one step. A job that did not succeed for a reason of its own decides."""
    if job is None:
        return row("missing", "the run has no such job")
    if job["status"] != "completed":
        return row("missing", f"the job is {job['status']}")
    steps = {item["name"]: item for item in job["steps"]}
    unexplained = job["conclusion"] != "success" and all(item["conclusion"] in ("success", "skipped") for item in job["steps"])
    source = job if unexplained else steps.get(step)
    if source is None:
        return row("missing", f"the job has no step {step!r}")
    conclusion = source["conclusion"]
    result = "passed" if conclusion == "success" else "failed" if conclusion in FAILED else "skipped"
    seconds = (moment(source["completed_at"]) - moment(source["started_at"])).total_seconds() if result == "passed" else None
    return row(result, "by its step in the jobs record, no case count" if result == "passed" else str(conclusion), seconds)


def hosted_rows(plan, folder, attempt, commits):
    """Results of one GitHub run.

    The jobs record says first whether a check ran and ended well. A receipt then says which
    of several checks in one step failed. Whatever they say, a run of another commit proves
    nothing about this one, so that fault wins over the platform and over any result.
    """
    checks = plan["environments"][HOSTED]["checks"]
    if not (folder / JOBS_RECORD).exists():
        return [{**check, **row("other_platform", "no jobs record names the platform")} for check in checks], {}
    run, records = saved_run(folder)
    attempt = attempt or run["run_attempt"]
    jobs = {job["name"]: job for job in records if job["run_attempt"] == attempt}
    found = receipts(folder, RECEIPT)
    # A pull request runs a merge that only its receipts name. Its record names the head of the branch.
    of_branch = run["event"] == "pull_request"
    revisions = {receipt["revision"] for _folder, receipt in found} | (set() if of_branch else {run["head_sha"]})
    if len(revisions) > 1:
        raise ValueError(f"The record and the artifacts of the hosted run name {len(revisions)} commits")
    commit, other = next(iter(revisions), None), None
    if commit is None or not is_tested(plan, commit, commits):
        other = f"evidence of {commit or 'an unnamed merge commit'}"
    elif of_branch and run["head_sha"] != plan["identity"]["candidate"]:
        other = f"a run of the pull request at {run['head_sha']}, which is not the candidate of the plan"
    rows = []
    for check in checks:
        job = jobs.get(check["job"])
        result = step_row(job, check["step"])
        if job and job["status"] == "completed" and check["lane"]:
            own = [(where, receipt) for where, receipt in found if receipt_lane(receipt) == check["lane"] and
                   moment(job["started_at"]) <= moment(receipt["started_at"]) <= moment(job["completed_at"])]
            for where, receipt in own:
                held = receipt_rows(where, receipt)
                explained = any(item["result"] == "failed" for item in held.values())
                result = held[check["check"]] if result["result"] == "passed" or explained else result
            if not own and result["result"] == "passed":
                result = row("incomplete", "no artifact of this job")
        wanted = {check["runs_on"]} if isinstance(check["runs_on"], str) else set(check["runs_on"])
        if job and result["result"] == "passed" and (not wanted <= set(list(job["labels"])) or (
                "self-hosted" not in wanted and job.get("runner_group_name") != GITHUB_MACHINES)):
            result = faulted(result, "other_platform", f"ran on {job['labels']}")
        if other and result["result"] not in ("missing", "skipped"):
            result = faulted(result, "other_revision", other)
        rows.append({**check, **result})
    join_shards(rows)
    planned = set(plan["environments"][HOSTED]["jobs"])
    ran = {name: job["conclusion"] for name, job in jobs.items() if name not in planned and job["conclusion"] != "skipped"}
    about = {"run": run["id"], "event": run["event"], "attempt": attempt, "commit": commit, "ran_but_not_planned": ran}
    if attempt > 1:
        earlier = [item for number in range(1, attempt) for item in hosted_rows(plan, folder, number, commits)[0]
                   if item["result"] == "failed"]
        about["failed_in_an_earlier_attempt"] = [public(item) for item in earlier]
        about["attempts_without_a_record"] = sorted({*range(1, attempt)} - {job["run_attempt"] for job in records})
    return rows, about


def docker_rows(plan, root, folder):
    """Results of a qualification bundle.

    The commit is judged first, then the platform, then whether the job as a whole holds:
    without the first two its result says nothing about the plan. Only then may the receipt
    inside the job name the check that failed.
    """
    environment, identity = plan["environments"][DOCKER], plan["identity"]
    lanes = {check["job"]: check["lane"] for check in plan["environments"][HOSTED]["checks"]}
    outputs = {check["job"]: [JOB_OUTPUTS] for check in plan["environments"][HOSTED]["checks"] if check["check"] == "change scope"}
    hold = read_json(folder / "hold.json")["unmet"] if (folder / "hold.json").is_file() else None
    source, results = None, {}
    for name in set(lanes) - set(environment["derived"]):
        path = folder / "jobs" / digest(name) / RECEIPT
        if not path.is_file():
            why = environment["unmet"].get(name) or hold
            results[name] = (row("unmet", why) if why else row("missing", "no evidence of this job"), {})
            continue
        receipt = read_json(path)
        source = source or committed_source_digest(root, identity["tested"])
        printed, wanted = path.parent / receipt["commands"][0]["log"], environment["runner_says"].get(name)
        native, inside = {}, receipts(path.parent, JOB_RECEIPT)
        for where, inner in inside:
            if receipt_lane(inner) == lanes[name]:
                for check, result in receipt_rows(where, inner).items():
                    native[check] = worse(native.get(check, result), result)
        commits = {receipt.get("revision"), *(inner.get("revision") for _where, inner in inside)}
        if commits != {identity["tested"]} or receipt.get("base_revision") != identity["base"]:
            result = row("other_revision", f"evidence of {', '.join(map(str, commits))} on {receipt.get('base_revision')}")
        elif not wanted or not printed.is_file() or printed.read_text().strip() != wanted:
            result = row("other_platform", f"the runner did not say {wanted}")
        else:
            try:
                _completed_run(path, identity["tested"], source, name, name)
                own = [str(where.relative_to(path.parent) / JOB_RECEIPT) for where, _inner in inside] + outputs.get(name, [])
                why = lost_evidence(path.parent, receipt["artifacts"], own)
                if digest([command["argv"] for command in receipt["commands"]]) != environment["commands_sha256"].get(name):
                    why = "its commands are not those of the planned job"
                result = row("incomplete" if why else "passed", why or "no case count", receipt["duration_seconds"])
            except Hold as exc:
                result = row("failed", str(exc))
        results[name] = (result, native)
    rows = []
    for check in plan["environments"][HOSTED]["checks"]:
        if check["job"] in results:
            result, native = results[check["job"]]
            inner = native.get(check["check"])
            # The job says where and on what commit it ran. Its own receipt says which part failed.
            use_inner = inner and (result["result"] == "passed" or
                                   result["result"] == "failed" and any(item["result"] == "failed" for item in native.values()))
            if check["lane"] and not inner and result["result"] == "passed":
                result = row("incomplete", "the job kept no receipt of its tests")
            rows.append({**check, **(inner if use_inner else result)})
    return join_shards(rows), {}


def native_rows(plan, folder, wanted):
    """Results of local runs, which must come from the platform ``wanted``.

    Only the record of the wrapper says where and on what they ran. Its platform is judged
    first, then its commit, then whether the reports are whole. The first fault replaces every
    result of that run, because none of them is evidence for the plan; only a failure whose
    reports are cut stays a failure. When several runs hold
    one check, the worst counts, so that a good run never hides a bad one.
    """
    found, absent, recorded = {}, set(), set()

    def add(check, result):
        before = found.get(check)
        if before:
            cases = before["cases"] + result["cases"]
            kept = worse(before, result)
            result = row(kept["result"], kept["detail"], (before["seconds"] or 0) + (result["seconds"] or 0), cases or None,
                         kept["counts"])
        found[check] = result

    for path in sorted(folder.rglob(LOCAL_RECORD)):
        record, here = read_json(path), path.parent
        recorded.add(here)
        absent |= {tool for tool, present in record["tools"].items() if not present}
        report = LOCAL_REPORTS[record["command"]]
        why, commits, fault = lost_evidence(here, record["artifacts"], [report]), {record["revision"]}, None
        if record["command"] == "runner":
            receipt = read_json(here / report)
            commits.add(receipt.get("revision"))
            if (receipt["status"] == "passed") != (record["exit_status"] == 0):
                why = f"its receipt says {receipt['status']}, its record exit {record['exit_status']}"
        if f"{record['system']}/{record['machine']}" != wanted:
            fault = ("other_platform", f"ran on {record['system']}/{record['machine']}, not on {wanted}")
        elif commits != {plan["identity"]["tested"]} or not (record["clean_before"] and record["clean_after"]):
            fault = ("other_revision", f"evidence of {', '.join(map(str, commits))}"
                     + ("" if record["clean_before"] and record["clean_after"] else " with local changes"))
        elif why or record["narrowed"]:
            fault = ("incomplete", why or f"narrowed: {record['narrowed']}")
        command = {"status": "passed" if record["exit_status"] == 0 else "failed", "exit_code": record["exit_status"],
                   "duration_seconds": record["seconds"]}
        if record["command"] == "helpers":
            rows = {"CI helpers": row(command["status"], "", record["seconds"], None, record["counts"])}
            if not record["counts"] or not record["counts"]["passed"]:
                rows["CI helpers"] = worse(rows["CI helpers"], row("incomplete", "no test ran", record["seconds"]))
        elif record["command"] == "runner":
            rows = {receipt_lane(receipt) if check == "browser" else check: result
                    for check, result in receipt_rows((here / report).parent, receipt).items()}
        else:
            result = test_command(here / report, command, True)
            opened = [case for case in result["cases"] if case[4]]
            rows = {"backend": result, "backend on PostgreSQL": judged(opened, True) if record["tools"]["POSTGRES_ADMIN_URL"]
                    else row("unmet", "POSTGRES_ADMIN_URL")}
        for check, result in rows.items():
            # A failure stays one when a part of its evidence is lost.
            keep = not fault or (fault[0], result["result"]) == ("incomplete", "failed")
            add(check, result if keep else faulted(result, *fault))
    for where, receipt in receipts(folder, RECEIPT):
        if where.parent not in recorded:
            for check, result in receipt_rows(where, receipt).items():
                name = receipt_lane(receipt) if check == "browser" else check
                add(name, faulted(result, "other_platform", "no record says where this ran"))
    rows = []
    for check in plan["environments"][NATIVE]["checks"]:
        tools = sorted(absent.intersection(check["needs"]))
        nothing = row("unmet", ", ".join(tools)) if tools else row("missing", "not run")
        rows.append({**check, **found.pop(check["check"], nothing)})
    return rows, {"platform": wanted, "ran_but_not_planned": {check: result["result"] for check, result in found.items()}}


def coverage(planned, cases, ran=()):
    executed = {case[0] for case in cases} | set(ran)
    active = {case[0] for case in cases if case[2] != "skipped"} | set(ran)
    return {"planned_files": len(planned), "executed_files": len(executed & set(planned)),
            "not_executed": sorted(set(planned) - executed), "wholly_skipped": sorted(executed - active),
            **row("", cases=cases)["counts"], "seconds": round(sum(case[3] for case in cases), 1)}


def public(item):
    """A row for the report: the names of the failed cases instead of all cases."""
    kept = {key: value for key, value in item.items() if key not in ("cases", "lane", "needs", "shard", "step")}
    return {**kept, "failed_cases": [f"{case[0]}::{case[1]}" for case in item["cases"] if case[2] == "failed"]}


def add_files(rows, area, planned, ran=()):
    """Hold the executed files of one area against the planned ones, as a check of its own."""
    parts = [item for item in rows if item["check"] == ("backend" if area == "backend" else "unit")]
    found = coverage(planned, [case for item in parts for case in item["cases"]], ran)
    required = any(item.get("required", True) for item in parts)
    lost = found["not_executed"]
    detail = f"{len(lost)} of {len(planned)} planned files did not run" + (f": {', '.join(lost[:5])}" if lost else "")
    result = row("passed") if planned and not lost else row("incomplete", detail)
    # A shard passes for itself. Local runs are one check together, and that has not passed while files are open.
    for item in rows:
        if lost and item["job"] is None and item["result"] == "passed" and (item in parts or item["check"].startswith(f"{area} on ")):
            item.update(result="incomplete", detail=detail)
    rows.append({"check": f"{area} files", "job": None, "required": required, **result})
    return found


def smaller_run(plan, rows, backend, planned):
    """What the smaller selection would have run and missed. ``unknown`` when the complete run is not complete."""
    listed = plan["smaller_run"]["backend_files"]
    inside = set(planned if isinstance(listed, int) else listed)
    cases = [case for item in rows if item["check"] == "backend" for case in item["cases"]]
    whole = not backend["not_executed"] and all(item["result"] in ("passed", "failed") for item in rows if item["check"] == "backend")
    part = {name: {**row("", cases=chosen)["counts"], "seconds": round(sum(case[3] for case in chosen), 1)}
            for name, chosen in (("inside", [case for case in cases if case[0] in inside]),
                                 ("outside", [case for case in cases if case[0] not in inside]))}
    missed = [f"{case[0]}::{case[1]}" for case in cases if case[2] == "failed" and case[0] not in inside]
    return {"applied": False, "files": len(inside), **part, "missed_by_smaller_run": missed if whole else "unknown"}


def against(native, hosted):
    """The cases of the files that ran here, one by one against the hosted run. ``unknown`` when one side has none."""
    if not native or not hosted:
        return {"cases_here": len(native), "cases_there": len(hosted), **dict.fromkeys(("only_here", "only_there", "other_outcome"), "unknown")}
    files = {case[0] for case in native}
    here = Counter(case[:3] for case in native)
    there = Counter(case[:3] for case in hosted if case[0] in files)
    names_here, names_there = (Counter(key[:2] for key in side.elements()) for side in (here, there))
    differs = {key[:2] for key in (here - there) + (there - here)}
    label = "::".join
    return {"files": len(files), "cases_here": len(native), "cases_there": there.total(),
            "only_here": sorted(map(label, (names_here - names_there))), "only_there": sorted(map(label, (names_there - names_here))),
            "other_outcome": sorted(label(name) for name in differs if names_here[name] == names_there[name])}


def stale(plan, args):
    """Build the plan again and name what is no longer the same."""
    identity = plan["identity"]
    if plan.get("plan_sha256") != digest({key: value for key, value in plan.items() if key != "plan_sha256"}):
        return ["digest"]
    merge = identity["candidate"] if identity["candidate"] != identity["tested"] else None
    now = build(args.checkout, args.base, merge, identity["event"], args.predecessor)
    names = {"candidate": "tested", "base": "base", "policy": "policy_sha256"}
    return [name for name, key in names.items() if now["identity"][key] != identity[key]] or (
        ["digest"] if now["plan_sha256"] != plan["plan_sha256"] else [])


def markdown(report):
    lines = [f"### Checks of `{report['identity']['tested']}` on `{report['identity']['base']}`", ""]
    for name, environment in report["environments"].items():
        lines += [f"**{name}: {environment['verdict']}**", ""]
        if "checks" not in environment:
            continue
        lines += ["| Check | Job | Required | Result | Passed | Failed | Skipped | Seconds | Note |", "|" + " --- |" * 9]
        for item in environment["checks"]:
            counts = item["counts"] or dict.fromkeys(("passed", "failed", "skipped"), "")
            seconds = "" if item["seconds"] is None else f"{item['seconds']:.0f}"
            note = "; ".join(filter(None, [item["detail"], *item["failed_cases"][:5]])).replace("|", "\\|")
            lines.append(f"| {item['check']} | {item['job'] or ''} | {'yes' if item.get('required', True) else 'no'} | {item['result']} "
                         f"| {counts['passed']} | {counts['failed']} | {counts['skipped']} | {seconds} | {note} |")
        for area in ("backend", "frontend"):
            if area in environment:
                found = environment[area]
                lines += ["", f"{area.capitalize()}: {found['executed_files']} of {found['planned_files']} files, {found['passed']} passed, "
                          f"{found['failed']} failed, {found['skipped']} skipped. Wholly skipped files: {len(found['wholly_skipped'])}."]
        for name, conclusion in environment["evidence"].get("ran_but_not_planned", {}).items():
            lines += [f"- Not in the plan: {name}: {conclusion}"] * (conclusion != "success")
        for attempt in environment["evidence"].get("attempts_without_a_record", ()):
            lines.append(f"- No record of attempt {attempt}: it is not known what failed in it")
        for item in environment["evidence"].get("failed_in_an_earlier_attempt", ()):
            lines.append(f"- Failed in an earlier attempt: {item['check']}, {item['job']}: {', '.join(item['failed_cases'][:5]) or item['detail']}")
        if "smaller_run" in environment:
            small = environment["smaller_run"]
            lines.append(f"- Smaller run, not applied: {small['files']} files, {small['inside']['passed']} passed, "
                         f"{small['inside']['failed']} failed; missed by it: {small['missed_by_smaller_run'] or 'nothing'}")
        lines.append("")
    lines += [f"- Gap: {gap}" for gap in report["gaps"]]
    return "\n".join(lines) + "\n"


def compare(args):
    plan = read_json(args.plan)
    changed = stale(plan, args)
    if changed:
        raise ValueError(f"The plan is stale, these differ now: {', '.join(changed)}")
    judges = {HOSTED: (args.hosted, lambda: hosted_rows(plan, args.hosted, args.attempt, args.commits or args.hosted)),
              DOCKER: (args.docker, lambda: docker_rows(plan, args.checkout, args.docker)),
              NATIVE: (args.native, lambda: native_rows(plan, args.native, args.native_platform))}
    if not any(folder for folder, _judge in judges.values()):
        raise ValueError("Name the evidence of at least one environment")
    tracked = git(args.checkout, "ls-tree", "-r", "-z", "--name-only", plan["identity"]["tested"]).split("\0")
    whole = [path for path in tracked if selector.is_test_file(path)]
    frontend = [path.removeprefix("frontend/") for path in tracked if path.startswith("frontend/") and TEST_FILE.search(path)]
    unclassified = plan["environments"][HOSTED]["unclassified"]
    environments, kept = {}, {}
    for name, (folder, judge) in judges.items():
        if folder is None:
            environments[name] = {"verdict": "not compared"}
            continue
        if not folder.is_dir():
            raise ValueError(f"No evidence folder {folder}")
        rows, evidence = judge()
        kept[name] = rows
        report = {"evidence": evidence}
        if any(item["check"] == "backend" for item in rows):
            listed = plan["environments"][NATIVE]["backend_files"] if name == NATIVE else len(whole)
            planned = whole if isinstance(listed, int) else listed
            report["backend"] = add_files(rows, "backend", planned)
            if name != NATIVE:
                report["smaller_run"] = smaller_run(plan, rows, report["backend"], planned)
        if any(item["check"] == "unit" for item in rows):
            node = [item for item in rows if item["check"] == "node tests"]
            named = pretest_files(json.loads(git(args.checkout, "show", "HEAD:frontend/package.json")))
            ran = named if node and all(item["result"] == "passed" for item in node) else ()
            report["frontend"] = add_files(rows, "frontend", frontend, ran)
        if name != NATIVE:
            rows += [{"check": item, "job": None, **row("unclassified")} for item in unclassified]
        required = [item["result"] for item in rows if item.get("required", True)]
        good = bool(required) and set(required) == {"passed"}
        environments[name] = {"verdict": "every required check passed" if good else "not every required check passed",
                              **report, "checks": [public(item) for item in rows]}
    report = {"report_version": 1, "plan_sha256": plan["plan_sha256"], "identity": plan["identity"], "gaps": plan["gaps"],
              "environments": environments}
    if HOSTED in kept and NATIVE in kept:
        here, there = ([case for item in kept[name] if item["check"] == "backend" for case in item["cases"]] for name in (NATIVE, HOSTED))
        report["native_against_hosted"] = against(here, there)
    if args.output:
        args.output.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    print(markdown(report), end="")
    return 0 if all(environments[name]["verdict"].startswith("every") for name in kept) else 1
