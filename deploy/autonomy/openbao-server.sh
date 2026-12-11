#!/bin/sh
set -eu

log_dir="$(mktemp -d)"
trap 'rm -f "$log_dir/output"; rmdir "$log_dir"' EXIT
mkfifo "$log_dir/output"
awk -f /opt/workchord/openbao-redact.awk <"$log_dir/output" &
redactor_pid=$!

# The image entrypoint still configures and executes the OpenBao process.
/bin/sh "$(command -v docker-entrypoint.sh)" "$@" >"$log_dir/output" 2>&1 &
server_pid=$!

stop_server() {
    trap '' TERM INT
    kill -TERM "$server_pid" 2>/dev/null || true
    status=0
    wait "$server_pid" || status=$?
    wait "$redactor_pid"
    exit "$status"
}
trap stop_server TERM INT

status=0
wait "$server_pid" || status=$?
wait "$redactor_pid"
exit "$status"
