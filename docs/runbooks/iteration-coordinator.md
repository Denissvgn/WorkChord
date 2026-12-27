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

## Connect a queue listener

Each trusted runtime creates its own `app.cli.iteration_queue.Runtime` with an `iteration_coordinator.Connection` using a dedicated `httpx.AsyncClient` for the instance origin and that role's private credential. Supply the authenticated actor ID, project, iteration, observed model and runtime kind. Keep these clients separate. An existing listener may instead use the [WorkChord role endpoints](../external-agent-runtime.md) directly.

- A worker awaits `begin()`. An empty queue returns `None`. An existing claim requires reconciliation. Work from the returned attempt's `context`. Replace the attempt with the result of `await attempt.renew()` before expiry. If the reply to a renewal is lost, call `renew()` again on the same attempt. WorkChord returns the renewal it already recorded while the claim is still live. Check `claim_expires_at` in the receipt, because the repeated call does not extend the lease. During rework the pull request is already linked, so WorkChord can record an update of it, such as the worker's own push, while the attempt runs. The attempt stays valid. The worker renews and submits as usual. It names the pull request and submits its current head. A submission that does not deliver the current head is refused with `submission_head_stale`, which lists the recorded heads. With a GitHub webhook, WorkChord records the worker's push by itself and the worker needs nobody. Without one, the PM or a person with edit rights runs the task's GitHub catch-up, and the worker then submits in the same attempt. Neither case needs a requeue or a new attempt. A refresh in which a pull request could not be read stops the attempt, even if it read the others. Any other change to the task or its links still stops renewal and submission, and so does an update recorded after the rejection but before the worker begins the rework. Have the PM requeue the task in those cases, then submit from the new attempt. Use `submit` with evidence, revisioned criteria and the actual artifact links. Keep claim data inside that runtime.
- A verifier awaits `review()`. Inspect the returned task and submission independently before calling `decide`. Pull request updates that WorkChord records after the submission do not block the review. Any other change to the task after the submission holds the review, and a new verification assignment does not clear that hold. Have the PM return the work to the worker for a new submission. If the pull request head moved, reject the submission so that the worker submits the new head. A rejection returns work to the submitting actor until the rework limit is reached. After that, `rework_assignment` is empty and `rework_handoff` names the PM who decides the next step. A later submission needs a fresh review. Respect a returned merge hold and use WorkChord's existing merge verification procedure. A held approval leaves the task open. If you find a defect before the merge, call `decide` with a rejection on the same review. If WorkChord has recorded another pull request update since that review was opened, have the PM refresh the verification assignment first.

These adapters confer no publication, merge, deployment, credential or approval authority. Leave specialized review packets, interrupted attempts and other blocked cases with their designated owner.
