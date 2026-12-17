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

Polling accepts intervals from 10 to 300 seconds. `--once` runs a single pass and **can write**. Stopping the process leaves its generation in force until replaced or expired. After a restart, timeout or lost receipt, inspect the task timeline, assignments and live runs. Preserve existing work. Have the operator authorize `--handover` with the current generation to replace an active writer. A stale process cannot take control by guessing the next generation. Hand control back to a previously enrolled installation the same way. Keep credentials and session tokens out of logs.

## Scope and holds

The host handles structured tasks in shadow routing mode with current independent assessments and matching default bindings. It prioritizes verification, then priority and task ID, and skips work before its scheduled date. Keep the assessment current after the task version advances, including after submission. The host checks both selection and the latest readiness before one assignment. WorkChord checks the writer and task version in the assignment transaction. This serial host waits while its team has active or queued work.

A hold reports the responsible role and last contact when available. Reconnect a stale runtime, reconcile missing capacity or scope, or ask the PM to check the plan and assessment. Resolve approval gates through the normal owner process. If an assignment response is lost, check its receipt before restarting. No automatic retry of an uncertain mutation occurs.
