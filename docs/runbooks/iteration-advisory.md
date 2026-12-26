# Asking for an advisory before qualification

`workchord-iteration advisory` puts an independent reviewer's look between a frozen candidate and its expensive qualification. A reviewer reads the exact commit first, and blocking findings go back to the worker before a full run starts.

An advisory opens or refuses one thing: the start of an expensive qualification. It has no verdict. The formal review of the published candidate, the CI qualification, the merge authorization and the acceptance stay as described in [Reviewing and accepting a delivered pull request](iteration-review.md), with one addition: a merge authorization refuses a text that carries the mark `workchord-advisory-v1`. An advisory is required nowhere until you turn it on.

## Who does what

| Step | Process and credential |
| --- | --- |
| `request` | Coordinator, with `WORKCHORD_BASE_URL`, `WORKCHORD_ADMIN_API_KEY` and an authenticated `gh` |
| `answer` | Reviewer, with `WORKCHORD_BASE_URL`, its own `AGENT_API_KEY` and its own checkout of the candidate |
| `accept` | Coordinator, as for `request`. With `--proceed-without` it needs no service |
| `note` | Worker of the task, with `WORKCHORD_BASE_URL`, its own `AGENT_API_KEY` and the live claim |
| `status` | Anyone who can read the journal. It asks no service |

Use one journal for each task and keep it, the packet and the answers outside every checkout. The worker and the coordinator can keep it beside the task's operation journal; `deliver` ignores it.

## Ask

The PM supplies a plan with the allowed paths, the contract files that change or stay, the targeted checks of this candidate, and the tools and skills a reviewer needs. Give both lists, also when they are empty.

```json
{
  "allowed_paths": ["backend/app/cli", "backend/tests"],
  "contracts": {"backend/openapi.json": "unchanged"},
  "checks": [{"id": "watch", "command": "python -m pytest tests/test_watch.py", "head": "<candidate commit>",
              "base_head": "<target commit>", "result": "passed", "observed": "40 passed"}],
  "required_tools": ["host-shell"],
  "required_skills": {"backend-python": 3}
}
```

```sh
workchord-iteration advisory request --journal "$advisory" --plan "$plan" --packet "$packet" --task-id "$task" \
  --repository-root "$checkout" --head "$head" --base "$base" \
  --target-repository OWNER/REPO --target-branch BRANCH --remote REMOTE
```

The command asks only about a clean checkout of `--head` whose base is the current target. Every changed file must lie in an allowed path, and every check must have passed for this head and base. A failed check goes back to the worker, and it stays in the journal when the rest of the plan fits. A plan that is refused for another reason records nothing. The task needs one running attempt, and the candidate needs the CI workflow that `ci-contract` reads.

You can run `request` again. With the same brief and CI contract, a candidate that was already asked keeps its round and its packet, unless the round misses an open finding. The command still checks the candidate against the plan you give now. If the round stays and that plan fits but differs from the plan of the question, the output says that it differs and was not used. If a check failed since and the rest of the plan fits, the command records and names the check and exits with code 2; the state of the round does not change.

The output names the eligible reviewers. A reviewer is eligible when all of this is true:

- It is an active verifier with a profile and access to the project.
- Neither its actor nor its profile worked on this task. The client it uses does not matter.
- One of its enabled models declares every required tool tag. When the project requires another publisher, the same model has one that no contributor has.
- Its profile has every required skill level.

This filter reads present profiles. It does not recognize the earlier profile of a contributor whose profile was linked anew later. The server decides again at the formal review.

When the task's records show that the command cannot name every contributor with its profile, it refuses everybody, for example after manual provenance or a replaced task. When nobody is eligible, nothing is asked, and the output gives the reason for each verifier. A tool that no model declares makes nobody eligible: have the operator declare it, or leave it out of the plan.

Give the packet to one or more eligible reviewers. Besides their own key they need the packet and the commit. The commit reaches them from a shared repository or as a `git bundle`; the command does not move it.

## Answer

The reviewer checks out the commit and writes an assessment. The packet's `answer_format` holds its JSON schema.

```json
{
  "observed_model": "<configured alias of the model in use>",
  "checked": "Read the diff and alternated two refused watches",
  "findings": [{"id": "F1", "kind": "blocking", "criterion": {"id": "<criterion>", "revision": 1},
                "statement": "One watch resets the attempts of another", "reproduction": "python -m pytest tests/test_watch.py -k alternating",
                "expected": "Polling stops after four attempts", "observed": "Polling never stops"}],
  "earlier_findings": [],
  "missing_evidence": [{"name": "Backend (postgresql)", "supplied_by": "ci", "reason": "Only SQLite was run"}]
}
```

```sh
workchord-iteration advisory answer --packet "$packet" --assessment "$assessment" --answer "$answer" \
  --repository-root "$review_checkout" --harness codex --session "$session_id"
```

- `blocking` closes the gate once the answer is accepted and counted. Use it for a failure that you reproduced and that a criterion forbids. `question` and `optional` are kept and do not close it.
- State every finding under `earlier_findings` of the packet as `open` or `fixed`. `fixed` needs `shown_by`.
- `missing_evidence` names what the qualification still has to show: a CI job (`ci`), a repository hook (`hook`) or something for the formal reviewer (`review`).
- Name files by their repository path. The command does not clean your text, and it is copied to WorkChord.
- A text that looks like a credential, or an answer too large for one WorkChord event, is refused before it is saved. Remove the first, shorten the second.

The file belongs to the reviewer. Keep it where the worker cannot write.

## Accept and note

```sh
workchord-iteration advisory accept --journal "$advisory" --answer "$answer"
workchord-iteration advisory note --journal "$advisory"
```

`accept` checks the reviewer again with fresh reads. It also refuses a declared session that worked on this task, and a reported model that the reviewer does not have. An answer that is refused because of its reviewer is kept with the reason and does not count, and exit code 2 says so. A reviewer answers each question once: a second, different answer is refused and not kept.

`note` writes each question, answer and decision once as an `agent.checkpoint` event of the task. If a reply was lost, run it again. If the claim is gone, the PM recovers the assignment, and the worker of the new attempt runs `note`. After the submission nobody can note, unless a new attempt begins.

**WorkChord does not confirm the author of an advisory.** The event is the worker's, and the reviewer's file is trusted as far as its directory is. An invented advisory could start a full run early. It could not accept or merge anything.

## Let the qualification start

```sh
workchord-iteration ci-contract --repository-root "$checkout" --head "$head" --base "$base" \
  --target-repository OWNER/REPO --target-branch BRANCH --remote REMOTE --advisory "$advisory"
workchord-iteration run-hooks --repository "$checkout" --host-profile "$host_profile" \
  --head "$head" --base-head "$base" --hook full-suite --advisory "$advisory"
```

With `--advisory`, `ci-contract` runs in the coordinator's process and names no job until the advisory is clear or the PM decided to go on, and every entry is noted. It lists the missing evidence that the counted answers of the candidate's latest round name. Without the PM's decision it refuses when one of them asks for a CI job that the contract does not have. What an earlier round named stays in the journal and in the noted events, and is not required here.

For `run-hooks`, name the expensive hooks in the host profile or in `.workchord/repository.toml`, above the first table:

```toml
require_advisory = ["full-suite"]
```

A listed hook then starts only with a clear advisory or the PM's decision to go on, also when it is a prerequisite. Other hooks run as before. The host's list counts even when the candidate drops its own. A listed name that is no hook of the candidate refuses every `run-hooks` call. Without any list, `--advisory` guards all selected hooks. `run-hooks` has no WorkChord credential, so it knows the candidate by head and base only: it cannot see a changed brief or whether the advisory is noted. Its account must be able to write the journal, because a refusal is recorded there.

When the advisory closes a gate, the exit code is 2 and the message names the next owner. The table shows the states of a round. Another reason, such as a journal that cannot be read, has its owner in the message too:

| State | Next owner |
| --- | --- |
| Asked, and no counted answer yet | Reviewer |
| A blocking finding is open, and the candidate's round made or carries it | Worker |
| Clear or decided by the PM, and not noted (`ci-contract`) | Worker |
| The head or the base changed, or for `ci-contract` also the brief or the CI contract | Coordinator, who asks again |
| The candidate's round misses an open finding of another round, or was never asked and another round followed | Coordinator, who asks again |
| A counted answer of the candidate's latest round asks for a CI job or hook that this qualification does not produce | Coordinator |
| Nobody was eligible, and no other round followed | PM |

An advisory counts for one head, base, CI contract, brief and artifact revision. A new schedule does not make it outdated. After a correction, run `request` with new checks. The new packet carries every open blocking finding with its first head and base. A new round does not change the earlier ones. A late answer is kept in the round it belongs to, and a decision of the PM in the latest round of its candidate.

A blocking finding of a counted answer is open until a round shows it fixed. A round that carries the finding shows it fixed when it has a counted answer and all its counted answers say fixed. One more counted answer in that round that says open takes this back for that round: the finding is then open again, unless another round shows it fixed. On the exact candidate of an answer that made the finding or left it open, it stays open in any case. The order of the rounds does not matter:

- After a return to an exact earlier head and base, with the same brief and CI contract, the round of that candidate applies again only when it was asked and carries every open finding of other rounds. When it misses one, run `request`, which adds a round. When a reviewer is eligible, that round is asked and its packet carries the finding.
- For a finding that stays open on its exact candidate, only another candidate or the PM's decision helps. A changed brief makes another candidate, too.
- A finding that a round shows fixed is not carried to a new commit that brings the old work back. It stays in the journal, and the later candidate gets its own look.

## Go on without an advisory

When nobody is eligible, a finding is disputed or no answer comes, the PM can decide to go on:

```sh
workchord-iteration advisory accept --journal "$advisory" --head "$head" --base "$base" \
  --proceed-without "The finding is disputed; the formal review decides"
```

The coordinator records the PM's word. No credential enforces that it is the PM's. The decision opens this gate for this candidate only. It lists the findings that are open for the candidate at that time; they stay open, and `note` copies them to the task with the reason. The next packet carries those that are open then.

The decision holds while it lists every finding that is open for its candidate. A blocking finding of an answer that is accepted and counted later closes the gate again, also one of another candidate, until the PM decides anew. A finding of another candidate also stops closing it when a round shows it fixed, unless a counted answer left it open on this candidate.

The decision also covers evidence that nothing produces, for example a misspelled job in an answer of the latest round. The gate then lists it under `not_supplied`. The noted answer names it for the formal review.

## Limits

- An installed version without this command ignores `require_advisory`. Update every host before you rely on it.
- A batch of tasks under one parent has one candidate, and one journal for each task you ask under. The gate takes the journal you name. Ask under the task whose worker delivers the final head and has the running attempt. The packet then holds the brief of that task only. To cover another task of the batch, ask under it while its attempt runs, and call `ci-contract` with each journal.
- `status` shows the rounds in order and, for each round, the open findings and the time from the question to the acceptance of the first blocking finding. Both times are the coordinator's. The time in the answer is what the reviewer stated.
