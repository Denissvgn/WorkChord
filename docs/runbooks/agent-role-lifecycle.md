# Agent role lifecycle for runners

The PM, worker and reviewer role packages share one lifecycle reference,
`runner-lifecycle.md`. It fixes who owns each step for one submitted delivery,
which operations carry the step, and what a role does when the server does not
advertise an operation. Runners, the GitHub and Codex integrations, and people
who supervise agents follow the same rules. This page covers what an operator
checks and how to walk the local example.

The reference is generated from `config/runner-lifecycle.json` and
`config/runner-lifecycle.md`. Edit those files, never a copy inside a role
folder. `scripts/build_agent_skills.py validate` checks that the contract only
names scopes and features its role packages declare. Once the roles carry the
reference, it also checks that all three carry identical bytes.

## What a runner reads first

A role reads two advertisements before it acts:

| Advertisement | Carries |
| --- | --- |
| `GET /api/agent/capabilities` with the role's own key | The actor's `role` and `scopes`, the `api_contract`, and the contract `features` |
| `GET /api/auth/me`, which needs no credential | The server's `features` |

An operation is available only when the role is listed for it, a required scope is
granted and every feature it needs is advertised. Version numbers and tool names
are not evidence. An operation that is not advertised is unavailable, and the
role follows the fallback written beside it.

The review of a delivery shows the effect. When the server advertises
`merge-approval-receipt-v1`, a reviewer's pass for a pull request that is not yet
verified as merged is kept as an approval, and the reviewer closes the task from
it after the merge. When it does not, the reviewer keeps the assessment and sends
one verdict after WorkChord records the verified merge.
`workchord-iteration review` makes the same choice and
[its runbook](iteration-review.md#choosing-the-review-path) describes it.
`--require-server-approval` makes the runner hold instead of falling back.

## Checking an interface change

A worker or reviewer who changes or reviews an admin-only screen starts the
[demo workspace](../demo-workspace.md) and turns the admin view on with the
one-time local admin code the start command prints (**Settings → Access →
Admin access**, **Admin code**, **Confirm**). It holds a team member in each
connection state and the data behind Team, Models, Access and Settings. The
published demo admin key is for scripts and API calls only. Never enter the key
or a code of a shared server in a page for this.

## Walk the local example

The example reads the advertisements and prints, for one role, the state of every
operation: `available`, `fallback`, `skipped` or `stop`. It never writes to
WorkChord. From a clean checkout, with saved responses:

```sh
python3 examples/integrations/role-lifecycle/role_lifecycle_example.py \
  --role verifier --capabilities capabilities.json --server-features auth-me.json
```

Against a local server, using the role's own key:

```sh
AGENT_API_KEY="$(cat "$key_file")" \
  python3 examples/integrations/role-lifecycle/role_lifecycle_example.py \
  --role verifier --base-url http://localhost:8001
```

| Exit status | `status` | Meaning |
| --- | --- | --- |
| 0 | `ready` | Every operation the role must have is available. Operations in `fallback` name the next step. |
| 2 | `rejected` | The server answered, but the role cannot proceed: another role or API contract, a disabled actor, a missing scope or a required feature not advertised. |
| 3 | `unavailable` | The capability response could not be read. |

Run it for each role against the same server and compare the plans. The roles
agree on every operation they share, and the reviewer's `merge-close` is
`available` exactly when the runner's review path is the server approval.

## Handoff, rework and evidence

- The worker's submission carries the evidence, the delivery trace and the
  observed model. The runner publishes and merges the pull request. The reviewer
  never does.
- The reviewer's receipt names the next owner. A rejection returns the task to the
  submitting worker. When `rework_handoff` has `owner_role` `pm` or `state`
  `held`, the PM decides who acts.
- A new submission makes any earlier approval `stale`, and a stale approval can
  never close the task.
- Keep receipts, not log lines, as the proof of each step.

[Dispatching an iteration](iteration-dispatch.md),
[Reviewing and accepting a delivered pull request](iteration-review.md) and
[Closing out a release](iteration-release.md) describe the runner commands that
carry these steps.
