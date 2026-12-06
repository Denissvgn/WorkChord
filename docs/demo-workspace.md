# Demo workspace

The demo workspace is a throwaway WorkChord with seed data and a published admin
key. Use it to look at every admin screen, or to check an interface change in a
browser, without the key of a real server. Never type the key of a shared or
production server into a page for this.

## Start it

From the repository root, after the [source install](local-development.md#install):

```bash
.venv/bin/python scripts/demo/start_demo_workspace.py
```

The command builds the role skill release, creates a new SQLite database in a
temporary directory, upgrades and seeds it, then starts the backend on port 8001
and the frontend on port 5173. Press Ctrl-C to stop both and remove the data.
It needs `npm ci --prefix frontend` once. Pass `--no-frontend` to run only the
backend, `--backend-port` or `--frontend-port` to move a port, and
`--data-dir DIRECTORY` to keep the data in a new, empty directory.

Open [localhost:5173](http://localhost:5173). The browser starts as a trusted-local
workspace without admin access. To see admin states, choose Unlock admin view
(or Enable admin mode) and enter the one-time code that the server prints. Mint
one in a second terminal, from `backend/`, with the same environment the demo
uses (the database path is printed in the start output, or use `--data-dir`):

```bash
python -m app.cli.local_admin_code
```

The code is valid for five minutes, once. Scripts and API calls use the
published admin key in the `X-Admin-API-Key` header instead:

```text
workchord-demo-admin-key-published-not-a-secret
```

The key is public on purpose and is valid only on a server that runs in demo mode.

## What it holds

- Two projects, a current iteration with a parent task, tasks in every working
  status, and a next iteration.
- Two human profiles and a hybrid profile that also takes assigned work.
- A model catalog with enabled, local-first and disabled entries, and the
  bindings of each team member.
- One agent team with a member in each connection state: connected, acknowledged
  but not yet seen, not seen lately, runtime replaced, identity refused, waiting
  for its first acknowledgement, and key delivery unconfirmed. Open Team, then
  Members, to see them. The agents cannot be driven; their keys are not kept.

## How it stays away from a real server

- The seed runs only on an empty database. It refuses a database that holds any
  data and a database it already seeded, and it records a demo marker in system
  settings before it writes anything else.
- A server whose admin key is the published value does not start unless
  `WORKCHORD_DEMO_MODE=true`, and the key check refuses the value again when demo
  mode is off.
- A server in demo mode does not start on a database without the demo marker, and
  never in a production deployment.

The start command sets the database, the key and demo mode itself and drops any
`WORKCHORD_*`, `DATABASE_*`, `OIDC_*`, `SMTP_*`, `SETTINGS_*` and `AGENT_*`
variables it inherits, and runs the backend from a directory that has no `.env` file, so a real
configuration in your shell or in `backend/.env` is not used.

To run the steps yourself, start from a database you have just upgraded, set
`WORKCHORD_DEMO_MODE=true`, `WORKCHORD_ADMIN_API_KEY` to the key above and
`WORKCHORD_AUTH_MODE=trusted_local`, then run
`python -m app.cli.demo_workspace seed` from `backend/`.

## Checking an interface change

A worker or reviewer who changes an admin-only screen starts the demo workspace,
confirms the browser with a local admin code and looks at each state the change touches.
The Team, Models, Access and Settings screens all render there once the
browser is confirmed. Record what was seen in the evidence for the task, and do not use a real
server's key for this.
