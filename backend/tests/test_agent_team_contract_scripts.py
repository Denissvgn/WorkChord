"""The agent-team schema scripts render their schema on demand and need an output path."""

import json
from pathlib import Path
import runpy

import pytest


ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = {
    "scripts/generate_agent_team_contract.py": "agent-team-master-v1",
    "scripts/generate_agent_team_report_contract.py": "agent-team-setup-report-v1",
}


@pytest.mark.parametrize("script,name", SCRIPTS.items())
def test_schema_renders_with_its_identity(script, name):
    rendered = runpy.run_path(str(ROOT / script))["rendered_schema"]()
    schema = json.loads(rendered)
    assert schema["$id"] == f"https://workchord.local/contracts/{name}.schema.json"
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert schema["properties"]


@pytest.mark.parametrize("script,name", SCRIPTS.items())
def test_script_writes_only_where_it_is_told(script, name, tmp_path):
    exporter = runpy.run_path(str(ROOT / script))
    output = tmp_path / "nested" / f"{name}.schema.json"
    assert exporter["main"](["--output", str(output)]) == 0
    assert output.read_bytes() == exporter["rendered_schema"]()


@pytest.mark.parametrize("script", SCRIPTS)
def test_script_without_an_output_path_asks_for_one(script, capsys):
    exporter = runpy.run_path(str(ROOT / script))
    with pytest.raises(SystemExit) as exit_info:
        exporter["main"]([])
    assert exit_info.value.code == 2
    assert "--output" in capsys.readouterr().err
    source = (ROOT / script).read_text(encoding="utf-8")
    assert "--check" not in source and "docs" + "/contracts" not in source
