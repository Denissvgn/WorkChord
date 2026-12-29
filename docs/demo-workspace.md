# Demo workspace

The demo workspace is a throwaway WorkChord with seed data. Use it to look at
every admin screen, or to check an interface change in a browser, without access
to a real server. The browser becomes admin with a local admin code, the same way
as in any trusted-local workspace; a published admin key is there for scripts and
API calls only.

## Start it

From the repository root, after the [source install](local-development.md#install):

```bash
.venv/bin/python scripts/demo/start_demo_workspace.py
```

The command needs the backend dependencies. The root `.venv` holds tooling only,
so when they are missing the command runs itself again through
`uv run --project backend --frozen python`, in the backend environment. That needs
[uv](https://docs.astral.sh/uv/) and, the first time, network access to install the
dependencies. If uv cannot be found, the command stops and prints the `uv run`
command to use. Nothing is installed into the root `.venv`.

The command builds the role skill release, creates a new SQLite database in a
temporary directory, upgrades and seeds it, then starts the backend on port 8001
and the frontend on port 5173. Press Ctrl-C to stop both and remove the data.
It needs `npm ci --prefix frontend` once. Pass `--no-frontend` to
[run only the backend](#backend-only-with-your-own-frontend), `--backend-port` or
`--frontend-port` to move a port, and `--data-dir DIRECTORY` to keep the data in
a new, empty directory.

The command checks its ports before it creates anything and stops with
`The backend port N is unavailable` (or `frontend`) when another program holds
one; pass other ports then. To keep ports free also while nothing listens on
them, such as those of a server that is stopped for the moment, name them in the
environment variable `WORKCHORD_RESERVED_PORTS`, separated by commas. It is empty
unless you set it; these numbers are an example:

```bash
export WORKCHORD_RESERVED_PORTS=9080,9443,9432
```

The command then refuses such a port for `--backend-port` and `--frontend-port`,
with or without `--no-frontend`, and as a default too. A value that is not a list
of ports stops the command. To run more than one demo, or a demo beside other
work, follow
[Run several lanes on one machine](local-development.md#run-several-lanes-on-one-machine).

If the backend or the frontend stops on its own, the command exits with status 1,
keeps the data and prints its path; remove the folder when you are done. A stop you
ask for with Ctrl-C removes the data as described.

A stop does not wait for anyone to read the output. If the output goes to a pipe
that is full, or to a terminal that has stopped taking output, Ctrl-C or SIGTERM
still ends the command within 10 seconds. The command writes nothing more after
the stop, so messages that were not read can be lost; text that the pipe or
terminal had already taken can still appear. The processes it started get 2
seconds to exit before they are killed. The data is removed or kept as described
above.

The data directory also holds a `credentials` folder (owner-only, mode 0700) that the
demo server uses as its agent-team credential sink. Connect can deliver a one-time
agent key there, so the sink shows as available. Nothing is put in it at start: the
seed stores no credential, and the folder goes with the data.

## Backend only, with your own frontend

With `--no-frontend` the address that the command prints, as
`WorkChord demo API`, is the API and not the app: Settings and Access are pages
of a frontend that you start yourself. The command prints the command for that,
with the API address as `VITE_API_URL`. With the default ports it is, from the
repository root:

```bash
VITE_API_URL=http://127.0.0.1:8001 npm --prefix frontend run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Run it in another terminal, then open `http://127.0.0.1:5173`. The server takes
the admin view's changes only from the port given as `--frontend-port` (5173
unless you set it): from another port a code is accepted and the changes are
refused. For a frontend on another port, start the demo again with that option.
Vite runs one dev server started with `npm` per checkout, so stop an earlier one
of the same checkout first.

## Turn the admin view on

Once the demo is ready, the command prints its address and a local admin code
with its expiry and a command for a fresh one:

```text
Local admin code: JNVHP7UA
It works once, until 09:30:45 (five minutes).
To turn the admin view on in the browser, open <printed address>, then Settings, then Access: enter it under Admin access in the Admin code field and choose Confirm.
Unlock admin view on any hidden admin section opens the same field.
For a fresh code while the demo runs:
  cd /tmp/workchord-demo-.../run && env -i PYTHONPATH=... DATABASE_URL=sqlite+aiosqlite:///... ... python -m app.cli.local_admin_code
```

Open the app of the demo you want to use (the address printed by the launcher,
or your own frontend's with `--no-frontend`), then go to Settings, then Access. Under Admin access, enter the code printed by that
launcher in the Admin code field and choose Confirm. The browser session is then
admin until it ends. Unlock admin view on any hidden admin section opens the
same field.

A code works once and expires after five minutes. If it has expired or was used,
copy the printed command into another terminal: it issues a fresh code for the
same demo database, with the demo settings and nothing from your shell. Sensitive
changes ask for a code again after 15 minutes; the same command gives you one.
The command only works while the demo runs, because stopping it removes the
data unless you passed `--data-dir`.

## Open a read-only browser session

The admin code gives the browser an admin session. To look at the admin screens
without any way to change them, give the browser a read-only session that belongs
to an agent instead:

1. Create an agent in the demo workspace (Team, then Connect), or use one you
   created there. The seeded team members have no keys.
2. Grant the agent the `admin:read` scope beside its other scopes, with the demo
   admin key from the next section in the `X-Admin-API-Key` header, as in
   [Check admin screens as an agent](agent-team-setup.md#check-admin-screens-as-an-agent-read-only).
3. Call `POST /api/auth/agent-admin-session` with the agent's own key in the
   `X-Agent-API-Key` header. An agent key without `admin:read` is refused with
   `agent_scope_required`. The answer gives the expiry; the session is not renewed.
4. Put the returned `workchord_session` cookie (path `/api`) into the browser. The
   page then shows the banner **Read-only admin view (agent)**, and editing
   controls are disabled.

## The demo admin key

Scripts and API calls can use the published demo admin key in the
`X-Admin-API-Key` header:

```text
workchord-demo-admin-key-published-not-a-secret
```

The key is public on purpose and is valid only on a server that runs in demo
mode. The browser does not take an admin key, and never type the key of a shared
or production server anywhere for this.

## What it holds

- Two projects, a current iteration with a parent task, tasks in every working
  status, and a next iteration.
- Two human profiles and a hybrid profile that also takes assigned work.
- A model catalog with enabled, local-first and disabled entries, and the
  bindings of each team member.
- A task that is Implemented, with a brief and recorded evidence, whose pull
  request is still open. An independent verifier's approval is waiting for the
  merge, so the task detail shows the merge hold and a pending approval that is
  not stale. The pull request is a recorded observation only: a server in demo
  mode never calls GitHub. Refresh and catch-up are refused before any request and
  say that this is a demo, and the recorded status stays. An agent reviewer's
  pass, which needs a read, is refused in the same way.
- Two open triage items that need details: one without a project, and one without
  a priority and a label. Filter the triage list by needs details to find them.
- One agent team with a member in each connection state: connected, acknowledged
  but not yet seen, not seen lately, runtime replaced, identity refused, waiting
  for its first acknowledgement, and key delivery unconfirmed. Open Team, then
  Members, to see them. The agents cannot be driven; the seed keeps none of their keys.

## How it stays away from a real server

- The seed runs only on an empty database. It refuses a database that holds any
  data and a database it already seeded, and it records a demo marker in system
  settings before it writes anything else.
- A server whose admin key is the published value does not start unless
  `WORKCHORD_DEMO_MODE=true`, and the key check refuses the value again when demo
  mode is off.
- A server in demo mode does not start on a database without the demo marker, and
  never in a production deployment.
- A server in demo mode never reads GitHub, also when it was started by hand and
  inherits a GitHub token, another GitHub address or
  `GITHUB_ANONYMOUS_READS=true`, and also when somebody changes the GitHub
  settings in the demo.

The start command sets the database, the key and demo mode itself and drops any
`WORKCHORD_*`, `DATABASE_*`, `OIDC_*`, `SMTP_*`, `SETTINGS_*` and `AGENT_*`
variables it inherits from what it starts, and runs the backend from a directory that has no `.env` file, so a real
configuration in your shell or in `backend/.env` is not used.

To run the steps yourself, start from a database you have just upgraded, set
`WORKCHORD_DEMO_MODE=true`, `WORKCHORD_ADMIN_API_KEY` to the key above and
`WORKCHORD_AUTH_MODE=trusted_local`, then run
`python -m app.cli.demo_workspace seed` from `backend/`. With the same settings,
`python -m app.cli.local_admin_code` issues a local admin code for that database.
There is no demo-only way into the admin view: the browser uses the same local
admin code as any trusted-local workspace.

## Checking an interface change

A worker or reviewer who changes an admin-only screen starts the demo workspace,
turns the admin view on with the printed local admin code, opens the screen and
looks at each state the change touches. The Team, Models, Access and Settings
screens all render there once the admin view is on. Record what was seen in the
evidence for the task, and do not use a real server's key or code for this.
