# Waiting for a change and reading state

A coordinator spends most of an iteration waiting: for a worker to finish, a review to arrive, a pull request's checks to settle. Use `workchord-iteration wait` to block until one of those changes, and `workchord-iteration api` to read WorkChord state as a small selection. Both commands only read. They use the instance profile described in [Dispatching an iteration](iteration-dispatch.md) and take the credential from the environment variable named by a `secret_refs` entry. Without `--secret-ref` they use the dispatch reader. The dispatch reader is sent as an operator credential; any other reference is sent as an agent credential.

If the agent host reviews commands before running them, put the CLI's directory on `PATH` and call `workchord-iteration` by name. A host rule can then allow the `wait` and `api` subcommands by their exact prefix while every other subcommand stays under review.

## Waiting

Name everything the next decision depends on in one call. The command returns when any watch changes, or when the timeout passes.

```sh
workchord-iteration wait --instance-profile "$instance_profile" \
  --state "$state_root/coordinator-wait.json" \
  --iteration 2 --pr 11 --repository example/project \
  --pid "$ci_pid" --file "$state_root/ci/result.json"
```

| Watch | Ends the wait when |
| --- | --- |
| `--task ID` | The task's status, displayed state, implemented or accepted flag, agent activity or blocked reason changes. |
| `--iteration ID` | The same, for any task in the iteration, including nested tasks. A task joining or leaving also counts. |
| `--pr NUMBER` | The pull request's state, draft flag, head commit or review decision changes, or its checks reach an outcome. |
| `--pid PID` | The process exits. |
| `--file PATH` | The file appears, is rewritten or is removed. Use it for result files, not for logs that grow. |

Checks are reduced to one state: `failed` as soon as any check fails, `pending` while any is still running, then `passed`. One finished job among several running ones does not end the wait.

The result is one line of JSON. A change lists only the fields that differ:

```json
{"changed":true,"waited_s":412,"unavailable":[],"events":[{"watch":"iteration:2/task:5","before":{"is_implemented":false},"after":{"is_implemented":true}}]}
```

A timeout exits with status 0 and reports `"changed":false` with the list of watches. Call the same command again to keep waiting. The default timeout is 1500 seconds; polling starts at `--interval` seconds (30 by default) and backs off to two minutes.

Keep `--state` in the host state directory and reuse the same path for the same set of watches. The file holds the last reported values, so a change that happens between two calls is returned by the next call at once. Changing the set of watches, the WorkChord instance or the `--pr` repository starts a new baseline. The command refuses a `--state` path that holds anything other than its own baseline.

A watch that cannot be read is listed under `unavailable` and is not treated as a change. If nothing can be read on the first attempt the command stops with `HOLD` and status 2.

## Reading state

```sh
workchord-iteration api --instance-profile "$instance_profile" /iterations/2/tasks \
  --fields id,status,is_implemented,assignee.name --where status=active
```

The path is a resource below `/api`. For a list, or a page with `items`, the result is `{"count": N, "rows": [...]}`; `count` is the number of matching rows before `--limit`. For a single resource the result is that object. `--fields` keeps only the named fields, with dots for nested values. `--where FIELD=VALUE` can be repeated; write booleans and null as `true`, `false` and `null`.

The command sends GET requests only. Use the dispatch, run and resume commands for anything that changes WorkChord.
