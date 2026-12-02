from pathlib import Path

import pytest
import yaml

from mase_cli import main as cli
from mase_cli.evidence import path_digest
from mase_cli.impact import file_digest
from mase_cli.quality import assess_quality, load_quality_contract, quality_status
from mase_cli.schema import GovernanceError


def quality_payload(*, complete: bool = False):
    terminal = "verified" if complete else "planned"
    digest = "sha256:diff" if complete else "planned"
    return {
        "schema": "mase-quality-contract/v1",
        "applicability": "required",
        "bindings": {
            "spec_digest": "sha256:spec",
            "rules_digest": "sha256:rules",
            "risk_digest": "sha256:risk",
            "test_manifest_digest": "sha256:tests",
            "diff_paths": [],
            "diff_digest": digest,
        },
        "correctness": {
            "accepted_behaviors": [
                {
                    "id": "REQ-1",
                    "source": "spec.md#scenario",
                    "test_ids": ["behavior-test"],
                    "status": terminal,
                }
            ],
            "observable_behaviors": [
                {
                    "id": "B-1",
                    "kind": "api",
                    "location": "src/api.py",
                    "description": "return accepted response",
                    "supported_by": ["REQ-1"],
                    "source_kind": "accepted_requirement",
                    "disposition": terminal,
                }
            ],
            "unowned_behaviors": [],
        },
        "reliability": {
            "exposures": [
                {
                    "id": "R-1",
                    "domain": "input",
                    "trigger": "invalid input",
                    "expected_behavior": "explicit typed failure",
                    "strategies": ["detect"],
                    "test_ids": ["invalid-input"],
                    "status": terminal,
                }
            ],
            "unassessed_required_exposures": [],
        },
        "beauty": {
            "signals": [
                {
                    "id": "M-1",
                    "category": "naming_intent",
                    "source": "review",
                    "finding": "public names express intent",
                    "disposition": "resolved" if complete else "planned",
                    "rationale": "reviewed against public contract",
                }
            ],
            "unresolved_blockers": [],
        },
        "verification": {
            "status": "matched" if complete else "planned",
            "actual_diff_digest": "sha256:diff" if complete else "",
            "completed_at": "2026-08-03T00:00:00Z" if complete else "",
            "residual_risks": [],
        },
    }


def write_change(root: Path, payload: dict) -> Path:
    change = root / "openspec" / "changes" / "demo"
    change.mkdir(parents=True)
    (change / "specs" / "demo").mkdir(parents=True)
    (change / "specs" / "demo" / "spec.md").write_text("accepted spec\n", encoding="utf-8")
    (root / "profiles").mkdir()
    (root / ".mase").mkdir()
    (root / "src").mkdir()
    (root / "project-rules.md").write_text("rules\n", encoding="utf-8")
    (root / "profiles" / "risks.yaml").write_text("risk\n", encoding="utf-8")
    (root / ".mase" / "tests.yaml").write_text("tests\n", encoding="utf-8")
    (root / "src" / "api.py").write_text("result = 1\n", encoding="utf-8")
    if payload["verification"]["status"] == "matched":
        payload["bindings"].update({
            "spec_digest": path_digest(root, ["openspec/changes/demo/specs/demo/spec.md"]),
            "rules_digest": file_digest(root / "project-rules.md"),
            "risk_digest": file_digest(root / "profiles" / "risks.yaml"),
            "test_manifest_digest": file_digest(root / ".mase" / "tests.yaml"),
            "diff_paths": ["src/api.py"],
            "diff_digest": path_digest(root, ["src/api.py"]),
        })
        payload["verification"]["actual_diff_digest"] = payload["bindings"]["diff_digest"]
    (change / "quality-contract.yaml").write_text(
        yaml.safe_dump(payload, sort_keys=False), encoding="utf-8"
    )
    return change


def test_quality_contract_schema_and_planned_status(tmp_path):
    change = write_change(tmp_path, quality_payload())

    loaded = load_quality_contract(change / "quality-contract.yaml")
    report = assess_quality(loaded)

    assert report.complete is False
    assert report.observable_behaviors == 1
    assert report.exposures == 1
    assert any("planned" in issue for issue in report.issues)


def test_complete_quality_contract_passes_and_cli_reports_json(tmp_path, capsys):
    change = write_change(tmp_path, quality_payload(complete=True))

    report = quality_status(change, require_complete=True)
    assert report.complete is True
    assert report.issues == ()
    assert cli.main([
        "quality", "status", "--change", "demo", "--dir", str(tmp_path),
        "--require-complete", "--json",
    ]) == 0
    assert '"complete": true' in capsys.readouterr().out


def test_complete_quality_contract_becomes_stale_when_bound_input_changes(tmp_path):
    change = write_change(tmp_path, quality_payload(complete=True))
    assert quality_status(change).complete is True

    (tmp_path / "project-rules.md").write_text("changed rules\n", encoding="utf-8")

    report = quality_status(change)
    assert report.complete is False
    assert any("rules_digest" in issue and "stale" in issue for issue in report.issues)


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (lambda p: p["correctness"]["unowned_behaviors"].append("unexpected metric"), "unowned"),
        (lambda p: p["reliability"]["unassessed_required_exposures"].append("queue stall"), "unassessed"),
        (lambda p: p["beauty"]["unresolved_blockers"].append("cyclic dependency"), "maintainability"),
    ],
)
def test_quality_completion_blocks_unowned_unassessed_and_maintenance_debt(
    tmp_path, mutate, message
):
    payload = quality_payload(complete=True)
    mutate(payload)
    change = write_change(tmp_path, payload)

    with pytest.raises(GovernanceError, match=message):
        quality_status(change, require_complete=True)


def test_observable_behavior_requires_known_source_and_engineering_rationale(tmp_path):
    payload = quality_payload()
    payload["correctness"]["observable_behaviors"][0].update({
        "supported_by": ["UNKNOWN"],
        "source_kind": "necessary_engineering_constraint",
    })
    change = write_change(tmp_path, payload)

    with pytest.raises(GovernanceError, match="supported_by|rationale"):
        load_quality_contract(change / "quality-contract.yaml")


def test_quality_cli_validate_rejects_unsafe_change_name(tmp_path):
    with pytest.raises(SystemExit) as exc:
        cli.main(["quality", "validate", "--change", "../outside", "--dir", str(tmp_path)])

    assert exc.value.code == 4


def test_canonical_surfaces_use_new_quality_purpose():
    root = Path(__file__).resolve().parents[1]
    phrase = "让 Agentic Coding 高效开发并交付正确、可靠、优美的代码"
    for relative in (
        "project-rules.md", "README.md", "docs/MASE-framework.md",
        "docs/user-guide.md", "docs/design-principles.md", "docs/glossary.md",
    ):
        assert phrase in (root / relative).read_text(encoding="utf-8")
    assert "高效交付、需求正确、运行健壮、质量优化、整洁可维护" not in (
        root / "project-rules.md"
    ).read_text(encoding="utf-8")
