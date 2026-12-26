# Run an independent iteration coordinator

Use `workchord-iteration coordinate` on a supervised host to hand work to connected agents. The host needs an enrolled PM installation and its own environment. The initiating terminal or desktop app can disconnect. The host never launches an agent or reads the worker's or reviewer's credentials.

## Configure the PM host

Choose one PM authorized for the project. Enroll a dedicated installation through the [PM connection procedure](../agent-team-setup.md). This command uses the existing PM writer session, which is **exclusive across all projects served by that PM actor**. Use separate actors for independent writers. Keep your fallback available for deliberate handback. Never run two dispatchers on the same actor.

Keep the operator-managed instance profile outside the source checkout. Add the following settings with the corresponding instance values. The secret reference names an environment variable that contains the installation credential.

```toml
base_url = "https://work.example.org"
secret_refs = { host_pm = "WORKCHORD_PM_INSTALLATION" }
authorized_stages = ["plan", "execute", "verify"]
requested_stages = ["plan", "execute", "verify"]

[dispatch]
project_id = 4
iteration_id = 9

[coordinator]
actor_id = 15
installation_id = "0123456789abcdef0123456789abcdef"
secret_ref = "host_pm"
```

Read `GET /api/agent/me/pm-harnesses` with the enrolled installation. Check the current generation, installation, expiry and outstanding assignments. Activating a writer fences earlier PM sessions, including legacy writes. Once ready, pass the **observed** generation.

```sh
workchord-iteration coordinate --instance-profile "$instance_profile" --expected-generation "$generation" --interval 60
```

Polling accepts intervals from 10 to 300 seconds. `--once` runs a single pass and **can write**. To continue accepted work through its release and deployment, use [`workchord-iteration deliver`](iteration-deliver.md) with another PM actor. Stopping the process leaves its generation in force until replaced or expired. After a restart, timeout or lost receipt, inspect the task timeline, assignments and live runs. Preserve existing work. Have the operator authorize `--handover` with the current generation to replace an active writer. A stale process cannot take control by guessing the next generation. Hand control back to a previously enrolled installation the same way. Keep credentials and session tokens out of logs.

## Scope and holds

The host handles structured tasks in shadow routing mode with current independent assessments and matching default bindings. It prioritizes verification, then priority and task ID, and skips work before its scheduled date. Keep the assessment current after the task version advances, including after submission. The host checks both selection and the latest readiness before one assignment. WorkChord checks the writer and task version in the assignment transaction. This serial host waits while its team has active or queued work.

A hold reports the responsible role and last contact when available. Reconnect a stale runtime, reconcile missing capacity or scope, or ask the PM to check the plan and assessment. Resolve approval gates through the normal owner process. If an assignment response is lost, check its receipt before restarting. No automatic retry of an uncertain mutation occurs.

## Reads within one poll

A poll looks for a task in a selection pass. When it finds one, a confirmation pass starts from the beginning before it assigns. When the selection pass holds one task and looks at the next, it may reuse two answers: the plan readiness and each actor's supplier capacity. The confirmation pass reuses nothing, so no assignment rests on a reused answer. No answer is kept for another poll.

A task reads an answer again when:

- it reports another iteration revision than the plan readiness answer names, or none;
- it plans another actor or model binding than the capacity answer is for;
- a quota window of the capacity answer has expired or grown too old.

All reused answers are dropped as soon as a task reads a roster or team status that differs from the one read before, apart from contact times. This covers what these two replies show, such as an actor's state, scopes, grant, model bindings, queue, running work, topology, acknowledgement and runtime instance. They are dropped even when that task then holds before it needs them, and they stay dropped when a later task reads the old state again.

The roster, the team status, the writer check and each task's own reads are never reused.

The following changes do not by themselves move the iteration revision, the roster or the team status. Within one selection pass, a later task can still use the earlier answer. If such a change would hold the poll and is still in place, the confirmation pass reports it, or the next poll when no task is eligible:

- a quota reading: usage, reset time or a used-up week;
- a session limit that is set or lifted;
- a supplier dispatch hold that is set or ends;
- an account that is disabled or changed, including its default targets and limits;
- an actor linked to, unlinked from or moved between accounts, or merged accounts;
- the model weight of an account;
- cost allocations, costs booked by other runs, the price on a model card or its expiry, and free local approval;
- work added, scheduled or finished in another iteration, for the same person or account or for a prerequisite;
- a new calendar day in the iteration's time zone, which can turn planned dates into risks;
- a capacity or plan readiness read that is now refused.

A change can also arrive while the poll is looking at a task: after that task has read itself, the team status or the roster, and before it would have read the plan or a capacity answer. With a reused answer, that task does not see it. No assignment rests on a reused answer, and this is what you see:

- **The plan was edited without harm** and without a new version of the task, for example the effort of another task, after an earlier held task had read the plan and while the poll was looking at the task it would assign. The poll holds with `refresh_selection` and writes nothing. The next poll assigns the task if nothing else changes. With `--once` that run ends with exit code 2 and no assignment, so run it again.
- **The plan is no longer ready.** Nothing is assigned while that lasts. A later task, or the confirmation pass, reports the plan. When no task is eligible and none reads the plan after the change, this poll reports the holds of the tasks and the next poll reports the plan.
- **A worker, reviewer or PM changed**, so that its roster entry and its capacity answer both differ, for example a disabled actor or another default model. A task is not assigned when the confirmation pass finds its worker, reviewer or PM unfit. A change after that read is left to the server's checks, as before. A task that is ready after the change can still be assigned in this poll, after the confirmation pass has read everything for it again. Without reuse, this poll could have held and the next one assigned it. A hold that ends a poll at once, such as a capacity or plan hold or `check_access`, is reported itself, also when earlier tasks hold. When every task has been looked at and each is held, the hold that ranks first is reported, as in every poll, and it need not be the one the change causes. When the confirmation pass instead arrives at another selection than the first pass, or at none without a hold, the poll holds with `refresh_selection`. When the change arrived behind the last read that could show it, the next poll is the first to see it.
- **A change that ends before any read would show it** can stay unnoticed. An assignment then rests on the confirmation pass, which reads everything itself.

A hold that reports a change names the task, owner and contact of the read that showed it, which can differ from the task during which the change arrived.

## Count the reads

Add `--report-reads` to see what each poll reads.

```sh
workchord-iteration coordinate --instance-profile "$instance_profile" --expected-generation "$generation" --interval 60 --report-reads
```

The line printed for each poll then has a `reads` list, with one entry for each kind of read that a part of the poll sent or reused:

```json
{"read": "supplier_capacity", "pass": "selection", "sent": 3, "reused": 9, "failed": 0, "throttled": 0, "ms": 13}
```

`read` names the reason for the read, and is `other` for a read without a name of its own. `pass` is `selection`, `confirmation` or `dispatch`, the reads around the assignment. `sent` counts the requests, including those in `failed` and `throttled`, which is HTTP 429. `reused` counts answers that were used again instead of a request. `ms` is the total time of the requests. The reads that activate the writer before the first poll are not listed. The list holds these names and numbers only: no path, identifier, request or response content, credential or host name. It goes to standard output with the rest of the line.

## Connect a queue listener

Each trusted runtime creates its own `app.cli.iteration_queue.Runtime` with an `iteration_coordinator.Connection` using a dedicated `httpx.AsyncClient` for the instance origin and that role's private credential. Supply the authenticated actor ID, project, iteration, observed model and runtime kind. Keep these clients separate. An existing listener may instead use the [WorkChord role endpoints](../external-agent-runtime.md) directly.

- A worker awaits `begin()`. An empty queue returns `None`. An existing claim requires reconciliation. Work from the returned attempt's `context`. Replace the attempt with the result of `await attempt.renew()` before expiry. If the reply to a renewal is lost, call `renew()` again on the same attempt. WorkChord returns the renewal it already recorded while the claim is still live. Check `claim_expires_at` in the receipt, because the repeated call does not extend the lease. During rework the pull request is already linked, so WorkChord can record an update of it, such as the worker's own push, while the attempt runs. The attempt stays valid. The worker renews and submits as usual. It names the pull request and submits its current head. A submission that does not deliver the current head is refused with `submission_head_stale`, which lists the recorded heads. With a GitHub webhook, WorkChord records the worker's push by itself and the worker needs nobody. Without one, the PM or a person with edit rights runs the task's GitHub catch-up, and the worker then submits in the same attempt. Neither case needs a requeue or a new attempt. A refresh in which a pull request could not be read stops the attempt, even if it read the others. Any other change to the task or its links still stops renewal and submission, and so does an update recorded after the rejection but before the worker begins the rework. Have the PM requeue the task in those cases, then submit from the new attempt. Use `submit` with evidence, revisioned criteria and the actual artifact links. Keep claim data inside that runtime.
- A verifier awaits `review()`. Inspect the returned task and submission independently before calling `decide`. Pull request updates that WorkChord records after the submission do not block the review. Any other change to the task after the submission holds the review, and a new verification assignment does not clear that hold. Have the PM return the work to the worker for a new submission. If the pull request head moved, reject the submission so that the worker submits the new head. A rejection returns work to the submitting actor until the rework limit is reached. After that, `rework_assignment` is empty and `rework_handoff` names the PM who decides the next step. A later submission needs a fresh review. Respect a returned merge hold and use WorkChord's existing merge verification procedure. A held approval leaves the task open. If you find a defect before the merge, call `decide` with a rejection on the same review. If WorkChord has recorded another pull request update since that review was opened, have the PM refresh the verification assignment first.

These adapters confer no publication, merge, deployment, credential or approval authority. Leave specialized review packets, interrupted attempts and other blocked cases with their designated owner.
