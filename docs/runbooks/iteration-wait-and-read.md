# Waiting for a change and reading state

A coordinator spends most of an iteration waiting: for a worker to finish, a review to arrive, a pull request's checks to settle. Use `workchord-iteration wait` to block until one of those changes, and `workchord-iteration api` to read WorkChord state as a small selection. Both commands only read. They use the instance profile described in [Dispatching an iteration](iteration-dispatch.md) and take the credential from the environment variable named by a `secret_refs` entry. Without `--secret-ref` they use the dispatch reader. The dispatch reader is sent as an operator credential; any other reference is sent as an agent credential.

If the agent host reviews commands before running them, put the CLI's directory on `PATH` and call `workchord-iteration` by name. A host rule can then allow the `wait` and `api` subcommands by their exact prefix while every other subcommand stays under review.

## Waiting

Name everything the next decision depends on in one call. The command returns when a watch changes, when a watch needs its owner, or when the timeout passes.

```sh
workchord-iteration wait --instance-profile "$instance_profile" \
  --state "$state_root/coordinator-wait.json" \
  --iteration 2 --quota 57 --pr 11 --repository example/project \
  --pid "$ci_pid" --file "$state_root/ci/result.json"
```

| Watch | Ends the wait when |
| --- | --- |
| `--task ID` | One of these changes: the status, displayed state, implemented or accepted flag, agent activity or blocked reason; the prerequisites that lack the owner's approval; the blockers of its readiness, such as open dependencies; its review or review assignment; the state of its merge; whether an approved result waits for the merge; whether its claim is live or has lapsed. |
| `--iteration ID` | The same, for any task in the iteration, including nested tasks. A task joining or leaving also counts. |
| `--quota ACTOR` | The recorded supplier quota of this actor changes its state, reason or next action, or belongs to another account or model. It is the quota of the actor's default model. Name a catalog key for another one: `--quota ACTOR:MODEL`. WorkChord does not check that the actor has a binding for that model. |
| `--pr NUMBER` | The pull request's state, draft flag, head commit or review decision changes, or its checks reach another outcome. |
| `--pid PID` | The process exits. |
| `--file PATH` | The file appears, is rewritten or is removed. Use it for result files, not for logs that grow. |

Checks are reduced to one state: `failed` as soon as any check fails, `pending` while any is still running, then `passed`. One finished job among several running ones does not end the wait. `passed` covers the checks that GitHub lists at that moment, and a workflow that starts later can turn it back to `pending`.

A renewed claim and a changed usage figure do not end a wait. An edited title does so only when it makes a review or an approval of the task stale.

The result is one line of JSON. A change lists only the fields that differ, and for a quota also its account and model and everything else that the wait compares:

```json
{"changed":true,"waited_s":412,"unavailable":[],"events":[{"watch":"iteration:2/task:5","before":{"is_implemented":false},"after":{"is_implemented":true}}]}
```

**A result is a reason to read again, not a decision.** Before you assign, merge or resume anything, read the current state with the command for that step. The wait writes nothing to WorkChord, Git or GitHub, and it contacts no model provider.

A timeout exits with status 0 and reports `"changed":false` with the list of watches. Call the same command again to keep waiting. The default timeout is 1500 seconds. A call reads each watch at once, unless the watch is stopped or [its service is in a cooldown](#reads-that-fail). It reads again after `--interval` seconds (30 by default), then at intervals that grow to two minutes. While you repeat the call at once and the reads succeed, a change is therefore reported at most two minutes after it happens, plus the time that the reads take. A longer `--interval` and [reads that fail](#reads-that-fail) can delay it further. A value that changes and changes back between two reads is not reported.

### What can notify a waiting coordinator

WorkChord and GitHub send this host nothing, so the timer finds their changes. While the wait sleeps, it looks at its files and processes every second.

| Connection | How it is read | What can end the wait sooner |
| --- | --- | --- |
| WorkChord | By the timer, with the profile's credential | A file that a local script writes, for example after a worker's submission |
| GitHub | By the timer, with the `gh` login of this host | The result file or the exit of a local CI runner |
| Codex subscription | By `quota-check`, which asks the local Codex program | A file that a local script writes |
| Claude Code, Antigravity, pi and other subscriptions | By `quota-check`, from the file that `quota-capture` wrote for an event of the runtime | That capture file |
| API account, approved local work | By the timer, from WorkChord's own records. No provider reading is needed | A file that a local script writes |
| Process or file of this host | Every second | It is the notification |

A watched file only says that it changed. The result never repeats what is in it. A repeated, late or missing notification is harmless: read WorkChord after each wake-up, and leave the rest to the timer. A program that writes a file in several steps can end two waits, so write the file beside its place and rename it.

`--quota` shows what WorkChord has recorded, not the provider's live figure. When its next action is `report_reading`, record a reading as described in [Read subscription limits from the connected runtime](../execution-usage.md#read-subscription-limits-from-the-connected-runtime). Run `quota-check` at most once for each return of the wait.

### The state file

Keep `--state` in the host state directory and reuse the same path. The file holds the last reported value of each watch and how its reads went. It holds no credentials and no quota amounts.

- A change that happens between two calls is returned by the next call at once, if that watch can be read then. A change is saved after it was printed, so after a wait that is killed in between, the next call reports it once more.
- You can add and remove watches. The others keep their values. A removed watch is forgotten, and adding it again starts a new baseline.
- Values of another WorkChord instance, or of another `--pr` repository, are never compared. Use one file for each instance: a wait on another instance also forgets the cooldown of the one before.
- One wait at a time uses a state file. A second one stops with `HOLD` and status 2, and so does a path that holds anything else than a wait baseline.
- An earlier version of the command refuses a file that this version wrote. After a downgrade, use a new path.

Use one wait with one state file for everything that you wait for. Waits with other state files, and `workchord-iteration coordinate`, do not know its cooldowns. Start watching a task before you read it for a decision. A change between that read and the first call would become the baseline and not be reported.

Watch a prerequisite itself when the next step needs its merge. The waiting task does not show when that merge is verified.

### Reads that fail

A watch that cannot be read is listed under `unavailable` and is not treated as a change. Do not act on its last value.

A call stops with `HOLD` and status 2 when its first reads all fail as `unreachable` and it has nothing to go on: the state file holds no value and no counted failure of any of its watches, and no cooldown of their services was running when it began. It then counts and saves nothing, not even a time that HTTP 503 named. The only exception is a `--retry` that gave a watch its reads back: that is saved, with the failed reads of this call. Two cases are no reason for `HOLD`:

- **The service refuses the read for its rate.** The refusal is counted, and the wait goes on.
- **A cooldown is running**, also when it comes from other watches or an earlier call. The call goes on and reads no watch of that service before the cooldown ends. If its timeout comes first, it exits with status 0 and lists these watches under `unavailable` and the service under `paused`.

The fourth failed read in a row of one watch ends the wait with `needs_owner`. A successful read of the same watch starts the count again. Times are Unix seconds.

```json
{"changed":false,"needs_owner":[{"failed_reads":4,"last_read_at":1798340000,"next_owner":"operator","next_step":"Check the rate limit of the service, then add --retry pr:11 to one wait call with the same watches","reason":"rate_limited","still_read":false,"watch":"pr:11"}],"paused":{"github":{"needs_review":true,"recheck_at":1798340900}},"unavailable":["pr:11"],"waited_s":420,"watching":["pr:11","task:5"]}
```

- **`rate_limited`:** the service refused the read with HTTP 429, or GitHub reported its rate limit. All watches of that service then wait until the time that the service named, or for one to eight minutes, longer with each failed read in a row. This includes watches that a later call adds. They are read when the cooldown ends. The other watches lose none of their reads. Afterwards the watches with fewer failures are read first. When the fourth or a later failure in a row is such a refusal, the watch is stopped. The others go on. GitHub and WorkChord have separate cooldowns. If a service refuses several watches, they use their reads in turn, and the first one stops later.
- **`unreachable`:** any other failure. The watch is still read, so the wait notices when the connection is back. HTTP 503 belongs here. If it names a time, no watch of that service is read before it, except by a new call after `HOLD`. The next read comes when the timer is due or the call ends.

Until the watch can be read again, the wait returns early once for each of the two. Its later results repeat the entry, but come only at the timeout or with other news. `recheck_at` is the end of the last cooldown. While a watch is stopped, it can lie in the past.

To read a stopped watch again, clear the cause and add `--retry` with its name to **one** call that names all your watches:

```sh
workchord-iteration wait --instance-profile "$instance_profile" \
  --state "$state_root/coordinator-wait.json" \
  --iteration 2 --pr 11 --repository example/project --retry pr:11
```

Do not leave `--retry` in a loop: each call that has it gives the reads back. It does not shorten a running cooldown. If another wait still uses the file, wait for its end.

Cooldowns and claims follow the clock of this host. If that clock is wrong, a claim can show as lapsed too early or too late. Setting it back makes a running cooldown longer.

## Reading state

```sh
workchord-iteration api --instance-profile "$instance_profile" /iterations/2/tasks \
  --fields id,status,is_implemented,assignee.name --where status=active
```

The path is a resource below `/api`. For a list, or a page with `items`, the result is `{"count": N, "rows": [...]}`; `count` is the number of matching rows before `--limit`. For a single resource the result is that object. `--fields` keeps only the named fields, with dots for nested values. `--where FIELD=VALUE` can be repeated; write booleans and null as `true`, `false` and `null`.

The command sends GET requests only. Use the dispatch, run and resume commands for anything that changes WorkChord.
