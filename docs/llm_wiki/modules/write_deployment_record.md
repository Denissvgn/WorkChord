# write_deployment_record Module

**Path:** `scripts/server/write_deployment_record.py`

## Description

Write the deployment record of a self-hosted WorkChord instance.

The record names the exact images of every service, the source revision and
release version, the Compose project, the folder, the database volumes, the
time, the operator, and the deployment it replaces. It holds no secrets: paths
and identities only. A later scratch twin of the instance starts from it.

`--snapshot FILE` instead records the images the project runs now, before an
upgrade replaces them; `--replaces-snapshot FILE` names that snapshot as the
replaced deployment in the record written after the upgrade.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `record_release_deployment` |
| `argparse` | `argparse` |
| `datetime` | `datetime` |
| `getpass` | `getpass` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `record_release_deployment` | `release_recorder` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |
| `tomllib` | `tomllib` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["scripts/server/record_release_deployment.py"]
    n1["scripts/server/write_deployment_record.py"]
    n1 --> n0
    click n0 "../modules/record_release_deployment.md"
    click n1 "../modules/write_deployment_record.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [record_release_deployment](../modules/record_release_deployment.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `docker` | `(*args)` | — | — |
| `git` | `(folder, *args)` | — | — |
| `parse_json_lines` | `(text)` | — | Accept both a JSON array and one JSON object per line. |
| `image_identity` | `(reference)` | — | Return the immutable identity of one local image. |
| `container_service` | `(container)` | — | — |
| `compose_images` | `(project, compose_args)` | — | Images of the containers a Compose project holds, read from `docker compose images`. |
| `project_images` | `(project)` | — | Images of the containers of any Compose project, read with `docker inspect`. |
| `project_volumes` | `(project)` | — | — |
| `database_volumes` | `(project, names)` | — | — |
| `release_version` | `(folder)` | — | — |
| `source_identity` | `(folder)` | — | — |
| `service_images` | `(services)` | — | The (service, image id) pairs that identify what a project runs. |
| `read_record` | `(path)` | — | — |
| `warn` | `(message)` | — | — |
| `with_overrides` | `(value, args)` | — | --replaces-revision and --replaces-version name the replaced deployment whatever its source. |
| `replaced_by_record` | `(previous, current_services)` | — | The deployment a previous record describes, unless it describes the stack running now. |
| `replaced_deployment` | `(args, destination, current_services)` | — | Describe what this record replaces: an explicit project, a snapshot or record file, else the prior record. |
| `take_snapshot` | `(args, destination)` | — | Record the images a project runs now, before an upgrade replaces them. |
| `acceptance_receipt_identity` | `(path)` | — | Name the accepted receipt a record belongs to, after checking its digest. |
| `build_record` | `(args, destination)` | — | — |
| `write_json` | `(value, destination)` | — | Write a JSON file atomically, readable by others (it holds no secrets). |
| `write_record` | `(record, destination)` | — | Write atomically and archive a record that already exists. |
| `parser` | `()` | — | — |
| `main` | `(argv = None)` | — | — |
