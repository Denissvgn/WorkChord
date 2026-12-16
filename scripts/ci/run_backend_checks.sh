#!/bin/bash
# Bootstrap with the primary checkout's tooling while keeping the candidate here.
set -eu

checkout=$(cd -P -- "$(dirname -- "$0")/../.." && pwd)
if ! IFS= read -r -d '' primary < <(git -C "$checkout" worktree list --porcelain -z) ||
   [[ $primary != 'worktree '* ]]; then
    printf 'Cannot find the primary Git checkout for %s. Run this from a WorkChord checkout.\n' "$checkout" >&2
    exit 2
fi
tooling=${primary#worktree }/.venv
for tool in python uv; do
    if [[ ! -x "$tooling/bin/$tool" ]]; then
        printf 'Missing %s/bin/%s. Set up Python and uv in the primary checkout’s .venv. uv selects the backend Python.\n' \
            "$tooling" "$tool" >&2
        exit 2
    fi
done

exec "$tooling/bin/python" -E -B "$checkout/scripts/ci/run_backend_checks.py" "$@"
