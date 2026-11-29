"""Team setup shares deployed bundle identities and integrity failures."""

from __future__ import annotations

import json
import hashlib
import io
from collections.abc import Iterator
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

import pytest
import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.main import app as main_app
from app.models.agent import AgentActor, AgentModelCatalogEntry
from app.schemas.agent_skill_bundle import SkillBundleCatalogResponse
from app.schemas.agent_team_setup import (
    AgentTeamManifestRequest,
    AgentTeamMaster,
    AgentTeamPlanRequest,
)
from app.services.agent_skill_bundle_service import (
    AgentSkillBundleService,
    SkillBundleArtifactError,
    SkillBundleNotFoundError,
)
from app.services.agent_team_setup_service import (
    AgentTeamSetupConflictError,
    AgentTeamSetupService,
)
from app.utils.time import utc_now
from app.services.agent_service import hash_api_key


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def deployed_release(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, agent_skill_artifact_root: Path,
) -> Iterator[Path]:
    release = tmp_path / "role-artifacts"
    shutil.copytree(agent_skill_artifact_root, release)
    monkeypatch.setenv("WORKCHORD_AGENT_SKILL_ARTIFACTS_DIR", str(release))
    monkeypatch.setenv("AGENT_SKILL_BUNDLES_PUBLIC", "false")
    monkeypatch.setenv("AGENT_SKILL_BUNDLE_TRUSTED_CHECKSUMS_SHA256", "")
    get_settings.cache_clear()
    AgentSkillBundleService.clear_cache()
    yield release
    AgentSkillBundleService.clear_cache()
    get_settings.cache_clear()


def test_setup_uses_the_delivery_catalog_and_returns_independent_copies(
    deployed_release: Path,
) -> None:
    delivery = AgentSkillBundleService()
    setup = AgentTeamSetupService(None)
    served = SkillBundleCatalogResponse.model_validate_json(
        delivery.catalog_payload().content
    )
    selected = setup._skill_catalog()
    assert setup.skill_bundle_service.artifact_root == deployed_release
    assert selected == served
    selected.skills.clear()
    assert setup._skill_catalog() == served
    assert delivery.catalog() == served


def test_setup_uses_an_explicit_release_service(
    deployed_release: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    delivery = AgentSkillBundleService(artifact_root=deployed_release)
    monkeypatch.setenv("WORKCHORD_AGENT_SKILL_ARTIFACTS_DIR", str(tmp_path / "unavailable"))
    setup = AgentTeamSetupService(None, skill_bundle_service=delivery)
    assert setup.skill_bundle_service is delivery
    assert setup._skill_catalog() == delivery.catalog()


@pytest.mark.parametrize(
    "damage",
    ["missing-directory", "missing-checksums", "invalid-catalog", "invalid-checksums", "archive", "trust-pin"],
)
def test_setup_and_delivery_fail_closed_on_damaged_release(
    deployed_release: Path,
    monkeypatch: pytest.MonkeyPatch,
    damage: str,
) -> None:
    if damage == "missing-directory":
        deployed_release.rename(deployed_release.with_name("unavailable"))
    elif damage == "missing-checksums":
        (deployed_release / "checksums.json").unlink()
    elif damage in {"invalid-catalog", "invalid-checksums"}:
        name = "catalog.json" if damage == "invalid-catalog" else "checksums.json"
        (deployed_release / name).write_text("{}", encoding="utf-8")
    elif damage == "archive":
        archive = next(deployed_release.glob("*.zip"))
        archive.write_bytes(archive.read_bytes() + b"corrupt")
    else:
        monkeypatch.setenv("AGENT_SKILL_BUNDLE_TRUSTED_CHECKSUMS_SHA256", "0" * 64)
        get_settings.cache_clear()

    with pytest.raises(SkillBundleArtifactError):
        AgentSkillBundleService().catalog_payload()
    with pytest.raises(AgentTeamSetupConflictError) as failure:
        AgentTeamSetupService(None)._skill_catalog()
    assert failure.value.code == "agent_team_skill_catalog_unavailable"
    assert isinstance(failure.value.__cause__, SkillBundleArtifactError)


def test_setup_revalidates_an_archive_changed_after_cache_population(
    deployed_release: Path,
) -> None:
    setup = AgentTeamSetupService(None)
    setup._skill_catalog()
    archive = next(deployed_release.glob("*.zip"))
    archive.write_bytes(archive.read_bytes() + b"corrupt")
    with pytest.raises(AgentTeamSetupConflictError) as failure:
        setup._skill_catalog()
    assert failure.value.code == "agent_team_skill_catalog_unavailable"


def _write_json(path: Path, value: object) -> bytes:
    content = (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
    path.write_bytes(content)
    return content


def _historical_release(source: Path, target: Path, version: str) -> None:
    """Create a complete, valid builder-shaped fixture with a distinct role pin."""
    shutil.copytree(source, target)
    catalog_path = target / "catalog.json"
    catalog = json.loads(catalog_path.read_text())
    checksums_path = target / "checksums.json"
    checksums = json.loads(checksums_path.read_text())
    role = next(item for item in catalog["skills"] if item["name"] == "workchord-worker")
    old_version = role["version"]
    role["version"] = version
    for archive in role["archives"]:
        old_path = archive["path"]
        new_path = old_path.replace(old_version, version)
        (target / old_path).rename(target / new_path)
        archive["path"] = new_path
    catalog_bytes = _write_json(catalog_path, catalog)
    checksums["catalog"] = {
        "path": "catalog.json",
        "sha256": hashlib.sha256(catalog_bytes).hexdigest(),
        "size": len(catalog_bytes),
    }
    for artifact in checksums["artifacts"]:
        if old_version in artifact["path"]:
            artifact["path"] = artifact["path"].replace(old_version, version)
    _write_json(checksums_path, checksums)


def _run_handoff_cli_fixture(
    release: Path, handoff_path: Path, destination: Path,
    monkeypatch: pytest.MonkeyPatch, *, failing: bool = False,
) -> tuple[int, str, str, int]:
    """Run the public CLI entry point with a mocked HTTP transport, not a live service."""
    sys.path.insert(0, str(REPOSITORY_ROOT))
    import scripts.build_agent_skills as installer

    release_catalog = json.loads((release / "catalog.json").read_text())
    manifest_response = {
        "entry_revision": "fixture-historical-revision",
        "skill": next(item for item in release_catalog["skills"] if item["name"] == "workchord-worker"),
    }
    manifest = manifest_response["skill"]
    archives = {item["format"]: (release / item["path"]).read_bytes() for item in manifest["archives"]}
    state = {"failing": failing, "download_attempts": 0}

    class Response(io.BytesIO):
        status = 200
        def __enter__(self):
            return self
        def __exit__(self, *args: object) -> None:
            self.close()

    class MockOpener:
        def open(self, request, timeout: int):
            assert timeout == 20
            assert request.get_header("X-agent-api-key") == "disposable-cli-test-key"
            parsed = urlsplit(request.full_url)
            if parsed.path.endswith("/manifest"):
                return Response(json.dumps(manifest_response).encode())
            if parsed.path.endswith("/download"):
                state["download_attempts"] += 1
                if state["failing"]:
                    body = json.dumps({"detail": {
                        "code": "skill_bundle_artifact_unavailable",
                        "message": "Pinned archive failed integrity verification",
                        "recovery_action": "Restore the verified retained generation, then retry this exact pin.",
                    }}).encode()
                    raise HTTPError(request.full_url, 503, "Service Unavailable", {}, io.BytesIO(body))
                return Response(archives[parse_qs(parsed.query)["format"][0]])
            raise AssertionError(f"Unexpected WorkChord REST route: {request.full_url}")

    monkeypatch.setattr(installer, "build_opener", lambda *args: MockOpener())
    monkeypatch.setenv("WORKCHORD_AGENT_API_KEY", "disposable-cli-test-key")
    handoff = json.loads(handoff_path.read_text())
    handoff["server_url"] = "http://127.0.0.1:8000"
    _write_json(handoff_path, handoff)
    stdout, stderr = io.StringIO(), io.StringIO()
    with pytest.MonkeyPatch.context() as process_env:
        process_env.setattr(sys, "stdout", stdout)
        process_env.setattr(sys, "stderr", stderr)
        status = installer.main(["install-handoff", "--handoff", str(handoff_path), "--dest", str(destination)])
        return status, stdout.getvalue(), stderr.getvalue(), state["download_attempts"]


def _write_worker_handoff(path: Path, release: Path) -> dict[str, object]:
    catalog = json.loads((release / "catalog.json").read_text())
    worker = next(item for item in catalog["skills"] if item["name"] == "workchord-worker")
    # Pin the older ZIP digest explicitly; the API serves both archive formats.
    archive = next(item for item in worker["archives"] if item["format"] == "zip")
    handoff: dict[str, object] = {
        "server_url": "http://127.0.0.1:1",
        "role": "worker",
        "skill_package": {"name": worker["name"], "version": worker["version"], "sha256": archive["sha256"]},
    }
    _write_json(path, handoff)
    return handoff


def test_normal_handoff_entry_point_restores_old_zip_after_catalog_advances(
    deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    old = tmp_path / "old-release"
    _historical_release(deployed_release, old, "1.19.0")
    current_worker = next(item for item in json.loads((deployed_release / "catalog.json").read_text())["skills"] if item["name"] == "workchord-worker")
    old_worker = next(item for item in json.loads((old / "catalog.json").read_text())["skills"] if item["name"] == "workchord-worker")
    assert current_worker["version"] != old_worker["version"]
    handoff_path = tmp_path / "captured-handoff.json"
    pin = _write_worker_handoff(handoff_path, old)
    destination = tmp_path / "cold-client"
    # No client release cache is supplied: the normal command fetches only the
    # immutable package named by the separately captured handoff.
    status, stdout, stderr, attempts = _run_handoff_cli_fixture(old, handoff_path, destination, monkeypatch)
    assert status == 0, stderr
    assert attempts == 2
    assert f"workchord-worker@{old_worker['version']}" in stdout
    assert pin["skill_package"]["sha256"] == next(item["sha256"] for item in old_worker["archives"] if item["format"] == "zip")
    for record in old_worker["files"]:
        installed = destination / "workchord-worker" / record["path"]
        assert installed.is_file()
        assert hashlib.sha256(installed.read_bytes()).hexdigest() == record["sha256"]


def test_handoff_cli_preserves_corrupt_pin_recovery_and_retries_after_restore(
    deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    old = tmp_path / "old-release"
    _historical_release(deployed_release, old, "1.19.0")
    handoff = tmp_path / "captured-handoff.json"
    _write_worker_handoff(handoff, old)
    destination = tmp_path / "cold-client"
    status, _, stderr, attempts = _run_handoff_cli_fixture(old, handoff, destination, monkeypatch, failing=True)
    assert status == 2
    assert attempts == 3
    assert "Pinned archive failed integrity verification" in stderr
    assert "Restore the verified retained generation, then retry this exact pin." in stderr
    assert not (destination / "workchord-worker").exists()

    status, _, stderr, attempts = _run_handoff_cli_fixture(old, handoff, destination, monkeypatch)
    assert status == 0, stderr
    assert attempts == 2
    worker = next(item for item in json.loads((old / "catalog.json").read_text())["skills"] if item["name"] == "workchord-worker")
    for record in worker["files"]:
        installed = destination / "workchord-worker" / record["path"]
        assert hashlib.sha256(installed.read_bytes()).hexdigest() == record["sha256"]


def test_ordinary_handoff_cli_cleans_staging_after_success_and_failure(
    deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Exercise the ordinary CLI against a REST mock and inspect its staging owner."""
    old = tmp_path / "old-release"
    _historical_release(deployed_release, old, "1.19.0")
    catalog = json.loads((old / "catalog.json").read_text(encoding="utf-8"))
    manifest = next(item for item in catalog["skills"] if item["name"] == "workchord-worker")
    archive_bytes = {
        item["format"]: (old / item["path"]).read_bytes()
        for item in manifest["archives"]
    }
    handoff = tmp_path / "runtime-handoff.json"
    pin = _write_worker_handoff(handoff, old)
    destination = tmp_path / "installed"
    temp_root = tmp_path / "cli-temp"
    temp_root.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(temp_root))
    status, _, stderr, attempts = _run_handoff_cli_fixture(
        old, handoff, destination, monkeypatch, failing=True
    )
    assert status == 2
    assert "Pinned archive failed integrity verification" in stderr
    assert attempts == 3
    assert not list(temp_root.glob("workchord-handoff-release-*"))

    invalid_destination = tmp_path / "not-a-directory"
    invalid_destination.write_text("occupied", encoding="utf-8")
    status, _, stderr, attempts = _run_handoff_cli_fixture(
        old, handoff, invalid_destination, monkeypatch
    )
    assert status == 2
    assert "file exists" in stderr.lower()
    assert attempts == 2
    assert not list(temp_root.glob("workchord-handoff-release-*"))

    status, stdout, stderr, attempts = _run_handoff_cli_fixture(
        old, handoff, destination, monkeypatch
    )
    assert status == 0, stderr
    assert attempts == 2
    assert f"{pin['skill_package']['name']}@{pin['skill_package']['version']}" in stdout
    assert not list(temp_root.glob("workchord-handoff-release-*"))
    for record in manifest["files"]:
        installed = destination / "workchord-worker" / record["path"]
        assert hashlib.sha256(installed.read_bytes()).hexdigest() == record["sha256"]


def test_cold_cache_resolves_historical_pin_after_catalog_advances(
    deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A cold service resolves and serves every file from the exact retained package."""
    store = tmp_path / "immutable-releases"
    store.mkdir()
    old_version = "1.19.0"
    _historical_release(deployed_release, store / "catalog-generation-one", old_version)
    monkeypatch.setenv("WORKCHORD_AGENT_SKILL_ARCHIVE_STORE_DIR", str(store))
    AgentSkillBundleService.clear_cache()
    service = AgentSkillBundleService()
    current = service.catalog()
    assert any(item.name == "workchord-worker" and item.version != old_version for item in current.skills)
    assert any(item.name == "workchord-worker" and item.version == old_version for item in current.skills)
    pinned = service.manifest_payload("workchord-worker", old_version)
    manifest = json.loads(pinned.content)["skill"]
    for record in manifest["files"]:
        payload = service.file_payload("workchord-worker", old_version, record["path"])
        assert len(payload.content) == record["size"]
        assert hashlib.sha256(payload.content).hexdigest() == record["sha256"]
    archive = service.archive_payload("workchord-worker", old_version, "zip")
    assert hashlib.sha256(archive.content).hexdigest() == next(
        item["sha256"] for item in manifest["archives"] if item["format"] == "zip"
    )


def test_normal_build_retains_verified_generation_before_replacing_it(
    deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The regular builder retains the whole previous generation before publish."""
    output = tmp_path / "release"
    shutil.copytree(deployed_release, output)
    _historical_release(deployed_release, tmp_path / "historical", "1.19.0")
    shutil.rmtree(output)
    shutil.copytree(tmp_path / "historical", output)
    store = tmp_path / "durable-archive"
    monkeypatch.setenv("WORKCHORD_AGENT_SKILL_ARCHIVE_STORE_DIR", str(store))
    command = [
        sys.executable, str(REPOSITORY_ROOT / "scripts/build_agent_skills.py"), "build",
        "--output-dir", str(output),
    ]
    subprocess.run(command, check=True, capture_output=True, text=True, cwd=REPOSITORY_ROOT)
    subprocess.run(command, check=True, capture_output=True, text=True, cwd=REPOSITORY_ROOT)

    assert len(list(store.iterdir())) == 2
    monkeypatch.setenv("WORKCHORD_AGENT_SKILL_ARTIFACTS_DIR", str(output))
    monkeypatch.setenv("WORKCHORD_AGENT_SKILL_ARCHIVE_STORE_DIR", str(store))
    AgentSkillBundleService.clear_cache()
    service = AgentSkillBundleService()
    current = service.catalog()
    assert any(item.version != "1.19.0" for item in current.skills if item.name == "workchord-worker")
    acknowledged = {}
    for name, version in (("workchord-worker", "1.19.0"),):
        manifest = json.loads(service.manifest_payload(name, version).content)["skill"]
        archive = next(item for item in manifest["archives"] if item["format"] == "tar.gz")
        payload = service.archive_payload(name, version, "tar.gz")
        acknowledged[(name, version)] = archive["sha256"]
        assert hashlib.sha256(payload.content).hexdigest() == acknowledged[(name, version)]
        with tarfile.open(fileobj=io.BytesIO(payload.content), mode="r:gz") as bundle:
            names = {member.name.removeprefix(f"{name}/") for member in bundle.getmembers() if member.isfile()}
            assert names == {item["path"] for item in manifest["files"]}
            for file_record in manifest["files"]:
                content = bundle.extractfile(f"{name}/{file_record['path']}").read()
                assert hashlib.sha256(content).hexdigest() == file_record["sha256"]
        assert archive["sha256"] == acknowledged[(name, version)]


def test_retention_retries_are_idempotent_and_conflicts_or_partial_layouts_fail(
    deployed_release: Path, tmp_path: Path,
) -> None:
    sys.path.insert(0, str(REPOSITORY_ROOT))
    from scripts.build_agent_skills import SkillPackError, retain_release

    store = tmp_path / "store"
    retained = retain_release(deployed_release, store)
    assert retain_release(deployed_release, store) == retained
    conflicting = tmp_path / "conflicting"
    shutil.copytree(deployed_release, conflicting)
    catalog_path = conflicting / "catalog.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    next(item for item in catalog["skills"] if item["name"] == "workchord-worker")["license"] = "Different-License"
    catalog_bytes = _write_json(catalog_path, catalog)
    checksums_path = conflicting / "checksums.json"
    checksums = json.loads(checksums_path.read_text(encoding="utf-8"))
    checksums["catalog"].update(sha256=hashlib.sha256(catalog_bytes).hexdigest(), size=len(catalog_bytes))
    _write_json(checksums_path, checksums)
    with pytest.raises(SkillPackError, match="Conflicting immutable"):
        retain_release(conflicting, store)

    partial_store = tmp_path / "partial-store"
    partial_release = partial_store / "incomplete"
    partial_release.mkdir(parents=True)
    (partial_release / "catalog.json").write_text("{}", encoding="utf-8")
    with pytest.raises(SkillPackError, match="Release metadata"):
        retain_release(deployed_release, partial_store)


def test_invalid_historical_release_does_not_block_current_or_other_pin(
    deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    store = tmp_path / "immutable-releases"
    store.mkdir()
    _historical_release(deployed_release, store / "good", "1.19.0")
    _historical_release(deployed_release, store / "damaged", "1.19.0")
    damaged_archive = store / "damaged" / "workchord-worker-1.19.0.zip"
    damaged_archive.write_bytes(damaged_archive.read_bytes() + b"tamper")
    monkeypatch.setenv("WORKCHORD_AGENT_SKILL_ARCHIVE_STORE_DIR", str(store))
    AgentSkillBundleService.clear_cache()
    service = AgentSkillBundleService()
    current_worker = next(item for item in service.catalog().skills if item.name == "workchord-worker" and item.version != "1.19.0")
    assert service.archive_payload(current_worker.name, current_worker.version, "zip").content
    current_reviewer = next(item for item in service.catalog().skills if item.name == "workchord-reviewer")
    assert service.archive_payload(current_reviewer.name, current_reviewer.version, "tar.gz").content
    with pytest.raises(SkillBundleArtifactError, match="integrity"):
        service.archive_payload("workchord-worker", "1.19.0", "zip")


def test_oversized_retained_generation_is_isolated_from_current_release(
    deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    store = tmp_path / "immutable-releases"
    oversized = store / "oversized"
    oversized.mkdir(parents=True)
    # Exceed the metadata/archive entry allowance without large files or I/O.
    for index in range(270):
        (oversized / f"extra-{index}.bin").touch()
    monkeypatch.setenv("WORKCHORD_AGENT_SKILL_ARCHIVE_STORE_DIR", str(store))
    AgentSkillBundleService.clear_cache()
    service = AgentSkillBundleService()
    worker = next(item for item in service.catalog().skills if item.name == "workchord-worker")
    assert service.archive_payload(worker.name, worker.version, "zip").content


def test_rejected_retained_catalog_paths_use_bounded_artifact_reader(
    deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    store = tmp_path / "immutable-releases"
    generation = store / "bad-catalog"
    _historical_release(deployed_release, generation, "1.19.0")
    sentinel = tmp_path / "sentinel.bin"
    sentinel.write_bytes(b"leave unchanged")
    catalog_path = generation / "catalog.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    worker = next(item for item in catalog["skills"] if item["name"] == "workchord-worker")
    worker["archives"][0]["path"] = "../sentinel.bin"
    catalog_bytes = _write_json(catalog_path, catalog)
    checksums_path = generation / "checksums.json"
    checksums = json.loads(checksums_path.read_text(encoding="utf-8"))
    checksums["catalog"].update(sha256=hashlib.sha256(catalog_bytes).hexdigest(), size=len(catalog_bytes))
    _write_json(checksums_path, checksums)
    monkeypatch.setenv("WORKCHORD_AGENT_SKILL_ARCHIVE_STORE_DIR", str(store))
    AgentSkillBundleService.clear_cache()
    service = AgentSkillBundleService()
    current = next(item for item in service.catalog().skills if item.name == "workchord-worker")
    assert service.archive_payload(current.name, current.version, "zip").content
    assert sentinel.read_bytes() == b"leave unchanged"


def test_fifo_in_retained_generation_is_rejected_without_blocking_unrelated_reads(
    deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Special files are rejected by the same bounded reader used for bad paths."""
    store = tmp_path / "immutable-releases"
    generation = store / "fifo-generation"
    _historical_release(deployed_release, generation, "1.19.0")
    fifo = generation / "workchord-worker-1.19.0.zip"
    fifo.unlink()
    import os
    os.mkfifo(fifo)
    monkeypatch.setenv("WORKCHORD_AGENT_SKILL_ARCHIVE_STORE_DIR", str(store))
    AgentSkillBundleService.clear_cache()
    service = AgentSkillBundleService()

    current = next(item for item in service.catalog().skills if item.name == "workchord-worker")
    assert service.archive_payload(current.name, current.version, "zip").content
    with pytest.raises(SkillBundleArtifactError):
        service.archive_payload("workchord-worker", "1.19.0", "zip")


@pytest.mark.parametrize("kind", ["file", "symlink"])
def test_unsafe_direct_archive_store_entry_is_isolated(
    deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str,
) -> None:
    store = tmp_path / "immutable-releases"
    store.mkdir()
    bad = store / "unsafe-generation"
    if kind == "file":
        bad.write_text("not a generation", encoding="utf-8")
    else:
        bad.symlink_to(tmp_path)
    monkeypatch.setenv("WORKCHORD_AGENT_SKILL_ARCHIVE_STORE_DIR", str(store))
    AgentSkillBundleService.clear_cache()
    service = AgentSkillBundleService()
    worker = next(item for item in service.catalog().skills if item.name == "workchord-worker")
    assert service.archive_payload(worker.name, worker.version, "tar.gz").content


def test_non_directory_archive_store_root_does_not_block_current_release(
    deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    store_file = tmp_path / "archive-store"
    store_file.write_text("unsafe", encoding="utf-8")
    monkeypatch.setenv("WORKCHORD_AGENT_SKILL_ARCHIVE_STORE_DIR", str(store_file))
    AgentSkillBundleService.clear_cache()
    service = AgentSkillBundleService()
    worker = next(item for item in service.catalog().skills if item.name == "workchord-worker")
    assert service.archive_payload(worker.name, worker.version, "tar.gz").content


@pytest.mark.asyncio
async def test_authenticated_cold_download_installs_acknowledged_pin(
    deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    db_session: AsyncSession,
) -> None:
    sys.path.insert(0, str(REPOSITORY_ROOT))
    from scripts.build_agent_skills import install_skill

    store = tmp_path / "immutable-releases"
    store.mkdir()
    _historical_release(deployed_release, store / "source-generation", "1.19.0")
    monkeypatch.setenv("WORKCHORD_AGENT_SKILL_ARCHIVE_STORE_DIR", str(store))
    monkeypatch.setenv("AGENT_SKILL_BUNDLES_PUBLIC", "false")
    service = AgentSkillBundleService()
    key = "disposable-skills-read-key"
    db_session.add(AgentActor(
        name="disposable-skill-reader", display_name="Disposable skill reader",
        api_key_hash=hash_api_key(key), scopes='["skills:read"]', enabled=True,
        role="worker",
    ))
    await db_session.commit()

    async def override_db():
        yield db_session

    main_app.dependency_overrides[get_db] = override_db
    client = httpx.AsyncClient(
        transport=httpx.ASGITransport(app=main_app), base_url="http://workchord.test"
    )
    try:
        headers = {"X-Agent-API-Key": key}
        response = await client.get(
            "/api/agent/skill-bundles/workchord-worker/1.19.0/manifest",
            headers=headers,
        )
        assert response.status_code == 200
        manifest_response = response.json()
        manifest = manifest_response["skill"]
        archives = manifest["archives"]
        archive = next(item for item in archives if item["format"] == "tar.gz")
        acknowledged = archive["sha256"]
        assert archive["sha256"] == acknowledged
        download = await client.get(
            "/api/agent/skill-bundles/workchord-worker/1.19.0/download?format=tar.gz",
            headers=headers,
        )
        assert download.status_code == 200
        assert hashlib.sha256(download.content).hexdigest() == acknowledged
        zip_archive = next(item for item in archives if item["format"] == "zip")
        zip_download = await client.get(
            "/api/agent/skill-bundles/workchord-worker/1.19.0/download?format=zip",
            headers=headers,
        )
        assert zip_download.status_code == 200
        assert hashlib.sha256(zip_download.content).hexdigest() == zip_archive["sha256"]
        absent = await client.get(
            "/api/agent/skill-bundles/workchord-worker/9.9.9/manifest", headers=headers
        )
        assert absent.status_code == 404
        assert absent.json()["detail"]["code"] == "skill_bundle_pin_unavailable"
        retained_archive = store / "source-generation" / archive["path"]
        retained_bytes = retained_archive.read_bytes()
        retained_archive.write_bytes(retained_bytes + b"tamper")
        damaged = await client.get(
            "/api/agent/skill-bundles/workchord-worker/1.19.0/manifest", headers=headers
        )
        assert damaged.status_code == 503
        assert damaged.json()["detail"]["code"] == "skill_bundle_artifact_unavailable"
        assert "recovery_action" in damaged.json()["detail"]
        retained_archive.write_bytes(retained_bytes)
        recovered = await client.get(
            "/api/agent/skill-bundles/workchord-worker/1.19.0/manifest", headers=headers
        )
        assert recovered.status_code == 200
        pm_missing = await client.get(
            "/api/agent/skill-bundles/workchord-pm/1.19.0/manifest", headers=headers
        )
        assert pm_missing.status_code == 404
        assert pm_missing.json()["detail"]["code"] == "skill_bundle_pin_unavailable"
        reviewer_version = next(item.version for item in service.catalog().skills if item.name == "workchord-reviewer")
        reviewer_digest = next(item.sha256 for item in next(item for item in service.catalog().skills if item.name == "workchord-reviewer").archives if item.format == "tar.gz")
        reviewer_manifest_response = await client.get(
            f"/api/agent/skill-bundles/workchord-reviewer/{reviewer_version}/manifest", headers=headers
        )
        assert reviewer_manifest_response.status_code == 200
        reviewer_manifest = reviewer_manifest_response.json()["skill"]
        reviewer_archive = next(item for item in reviewer_manifest["archives"] if item["format"] == "tar.gz")
        reviewer_download = await client.get(
            f"/api/agent/skill-bundles/workchord-reviewer/{reviewer_version}/download?format=tar.gz",
            headers=headers,
        )
        assert reviewer_download.status_code == 200
        assert hashlib.sha256(reviewer_download.content).hexdigest() == reviewer_digest
        assert reviewer_archive["sha256"] == reviewer_digest
        with tarfile.open(fileobj=io.BytesIO(reviewer_download.content), mode="r:gz") as bundle:
            for record in reviewer_manifest["files"]:
                content = bundle.extractfile(f"workchord-reviewer/{record['path']}").read()
                assert hashlib.sha256(content).hexdigest() == record["sha256"]
    finally:
        await client.aclose()
        main_app.dependency_overrides.pop(get_db, None)

    # Reconstruct an installer input only from the authenticated manifest and
    # download, then invoke the same atomic installer used by the CLI.
    install_release = tmp_path / "downloaded-release"
    install_release.mkdir()
    package_catalog = {
        "schema_version": "workchord-agent-skills/v1", "catalog_version": "1.0.0",
        "source_revision": manifest_response["entry_revision"],
        "api_contract": manifest["api_contract"], "skills": [manifest],
    }
    catalog_bytes = (json.dumps(package_catalog, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
    archive_name = archive["path"]
    (install_release / "catalog.json").write_bytes(catalog_bytes)
    zip_archive_name = zip_archive["path"]
    (install_release / archive_name).write_bytes(download.content)
    (install_release / zip_archive_name).write_bytes(zip_download.content)
    checksums = {
        "schema_version": "workchord-agent-skills-release/v1",
        "catalog": {"path": "catalog.json", "sha256": hashlib.sha256(catalog_bytes).hexdigest(), "size": len(catalog_bytes)},
        "artifacts": [
            {"path": archive_name, "sha256": acknowledged, "size": len(download.content)},
            {"path": zip_archive_name, "sha256": zip_archive["sha256"], "size": len(zip_download.content)},
        ],
    }
    (install_release / "checksums.json").write_text(json.dumps(checksums), encoding="utf-8")
    destination = tmp_path / "cold-install"
    install_skill(install_release, destination, "workchord-worker", "1.19.0", "tar.gz")
    for record in manifest["files"]:
        installed = destination / "workchord-worker" / record["path"]
        assert hashlib.sha256(installed.read_bytes()).hexdigest() == record["sha256"]


def test_missing_and_corrupt_historical_pins_fail_closed(
    deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    store = tmp_path / "immutable-releases"
    store.mkdir()
    monkeypatch.setenv("WORKCHORD_AGENT_SKILL_ARCHIVE_STORE_DIR", str(store))
    service = AgentSkillBundleService()
    with pytest.raises(SkillBundleNotFoundError, match="Unknown skill bundle"):
        service.archive_payload("workchord-worker", "1.19.0", "zip")
    _historical_release(deployed_release, store / "generation", "1.18.0")
    AgentSkillBundleService.clear_cache()
    archive_path = next((store / "generation").glob("workchord-worker-1.18.0.zip"))
    archive_path.write_bytes(archive_path.read_bytes() + b"tamper")
    with pytest.raises(SkillBundleArtifactError, match="integrity"):
        AgentSkillBundleService().archive_payload("workchord-worker", "1.18.0", "zip")
    assert not any(item.version == "1.18.0" for item in AgentTeamSetupService(None)._skill_catalog().skills if item.name == "workchord-worker")
    archive_path.write_bytes(next(deployed_release.glob("workchord-worker-*.zip")).read_bytes())
    AgentSkillBundleService.clear_cache()
    assert AgentSkillBundleService().archive_payload("workchord-worker", "1.18.0", "zip").content == archive_path.read_bytes()
    assert any(item.version == "1.18.0" for item in AgentTeamSetupService(None)._skill_catalog().skills if item.name == "workchord-worker")


@pytest.mark.asyncio
async def test_deployed_catalog_supports_validation_and_bound_planning(
    deployed_release: Path,
    db_session: AsyncSession,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manifest = AgentTeamMaster.model_validate_json(
        (REPOSITORY_ROOT / "config/examples/agent-team-master.json").read_text()
    )
    for key in {member.default_model_binding_key for member in manifest.all_members}:
        db_session.add(AgentModelCatalogEntry(
            key=key, provider="local", configured_model_alias=key,
            reasoning_tier=2, context_tier="medium", modality_tags=["text"],
            cost_tier="low", latency_tier="balanced", enabled=True, revision=1,
        ))
    await db_session.commit()
    sink = tmp_path / "credentials"
    sink.mkdir(mode=0o700)
    monkeypatch.setenv("AGENT_TEAM_CREDENTIAL_SINK_DIR", str(sink))
    get_settings.cache_clear()
    service = AgentTeamSetupService(db_session)
    actor = AgentActor(
        id=0, name="admin-api-key", display_name="Operator",
        api_key_hash="admin", scopes=json.dumps(["admin"]), enabled=True,
        lifecycle_state="active", role="pm", created_at=utc_now(),
    )
    validation = await service.validate(actor, AgentTeamManifestRequest(manifest=manifest))
    assert validation.valid
    assert not validation.blocker_codes
    request = AgentTeamPlanRequest(manifest=manifest, expected_topology_revision=0)
    plan = await service.plan(actor, request)
    assert not plan.blocker_codes
    assert plan.expected_topology_revision == 0
    assert plan.manifest_digest == manifest.digest()
    assert len(plan.plan_digest) == 64
    assert all(action.operation == "create_member" for action in plan.actions)
    assert plan == await service.plan(actor, request)
