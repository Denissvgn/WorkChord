# Reviewing and accepting a delivered pull request

The independent reviewer assesses the exact submitted candidate before the merge. WorkChord accepts the task only after the merge of that candidate into the intended target is verified. The run journal from [Dispatching an iteration](iteration-dispatch.md) must already hold a verified coordinator readback.

## Choosing the review path

`workchord-iteration review` reads `/agent/capabilities` with the reviewer's credential. When WorkChord advertises the verification features but no non-closing pre-merge approval, the command follows the verdict-after-merge path: it keeps the assessment in the reviewer journal and sends the closing verdict only after WorkChord records the verified merge. The journal records the path and the server version. A journal recorded on another path is never resumed on this one. Pass `--require-server-approval` to hold instead when no supported server-side approval is advertised.

## Recording the pre-merge assessment

Run the command in the assigned reviewer's process with `WORKCHORD_BASE_URL`, `AGENT_API_KEY` and an authenticated `gh`. Keep the reviewer journal separate from the run journal.

```sh
workchord-iteration review --journal "$run_journal" --review-journal "$review_journal" \
  --assessment "$assessment"
```

The assessment names the candidate, the reviewer's actor ID and a WorkChord verdict with a finding for every current criterion revision. The command checks the verdict fence and the reviewer's independence against the live review queue. The command exits with status 2 while acceptance is pending:

| Provider state | Result |
| --- | --- |
| Draft | The assessment is kept. Acceptance stays pending. |
| Open and ready, same head and target | A passing assessment is recorded as the pre-merge approval. Acceptance waits for the merge. |
| Closed without merging | Acceptance stays pending. |
| Head, target or PR changed | The command holds. A fresh submission and assessment are needed. |
| Merged, recorded by WorkChord | The verdict can be sent. |

A rejection goes to WorkChord at once and returns the task to the submitting worker.

## Binding the merge to the review

Name the reviewer journal in the coordinator's merge authorization instead of `independent_review`. A relative path is read from the authorization's directory.

```json
{"authorized": true, "action": "github.pull_request.merge", "pr_number": 11, "task_version": 7,
 "review_journal": "review.json", "...": "the run's instance, task, assignment, run, repository and refs"}
```

The merge holds unless the journal holds a passing pre-merge approval of this exact submission, and every provider observation matched the submitted head and target. The guard then reads the task's verification assignments from WorkChord with the coordinator's own `WORKCHORD_ADMIN_API_KEY`. The assignment the assessment names must exist on this task and be queued or accepted. It must belong to the journal's reviewer, who cannot be the submitting worker, and match the assessment's task version. WorkChord assigns verification only to verifier actors. The merge holds if any of this cannot be confirmed.

### Trusted inputs

| Input | Trust |
| --- | --- |
| Merge authorization file | Coordinator input. Keep it in a coordinator-owned directory. |
| Run journal | Coordinator input. Its readback was verified with the coordinator's credential. |
| Reviewer and verification assignment | Confirmed by the coordinator's WorkChord read. Never taken from the journal alone. |
| Assessment content and recorded provider observations | Reviewer-written. A reviewer journal path names a file the assigned reviewer controls. Keep it outside any directory the worker can write. |
| Merge target and head | Re-read from GitHub by the merge guard before it merges. |

## Accepting after the merge

After the merge, WorkChord records the provider observation through the webhook or a catch-up, which advances the task version. If the reviewer's queued verification is then stale, the project PM runs `review-renew` with the same journals. It replaces only that verification assignment, for the same reviewer and candidate. The reviewer then resumes:

```sh
workchord-iteration review --journal "$run_journal" --review-journal "$review_journal" --authorize-verdict
```

The command compares the provider's merge with WorkChord's observation of it before it sends the verdict. If the response is lost, rerun the same command: it replays the identical request, and WorkChord records one verdict and one closure. Use `review-status` with the PM credential to read current acceptance. A later material change leaves the historical receipt in the journal and reports that acceptance is no longer current.
