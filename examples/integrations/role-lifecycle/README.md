# Role lifecycle check

An example script that shows which lifecycle operations one role may use on one
WorkChord server. It applies `config/runner-lifecycle.json`, the contract behind
the shared `runner-lifecycle.md` reference in the PM, worker and reviewer role
packages, to the server's advertised capabilities. It is an example to adapt, not
part of the product. It needs only `python3` and never writes to WorkChord.

```sh
python3 role_lifecycle_example.py --role verifier --capabilities capabilities.json
AGENT_API_KEY=... python3 role_lifecycle_example.py --role worker \
  --base-url http://localhost:8001
```

`--role` is `pm`, `worker` or `verifier`. The script prints JSON with a `status` and
a state for each operation, and exits 0 for `ready`, 2 for `rejected` and 3 for
`unavailable`. Operations whose state is `fallback` carry the step to take instead.
The role's key is read from `AGENT_API_KEY` and is never printed.

See [Agent role lifecycle for runners](../../../docs/runbooks/agent-role-lifecycle.md)
for the full walk-through.
