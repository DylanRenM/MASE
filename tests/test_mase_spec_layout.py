from pathlib import Path

import pytest

from mase_cli.commands import init_project
from mase_cli.layout import resolve_layout
from mase_cli.schema import GovernanceError
from mase_cli.spec_layout import migrate, plan_migration


def _args(tmp_path: Path, name: str):
    from argparse import Namespace

    return Namespace(
        name=name,
        capabilities=["core"],
        package=None,
        stack="generic",
        profile="lite",
        dir=str(tmp_path),
    )


def test_new_project_uses_spec_layout(tmp_path):
    project = init_project.run(_args(tmp_path, "new-project"))

    layout = resolve_layout(project)
    assert layout.legacy is False
    assert layout.changes == project / "spec" / "changes"
    assert layout.capabilities == project / "spec" / "capabilities"
    assert not (project / "openspec").exists()


def test_historical_project_uses_openspec_layout(tmp_path):
    project = tmp_path / "legacy"
    (project / "openspec" / "changes" / "demo").mkdir(parents=True)

    layout = resolve_layout(project)

    assert layout.legacy is True
    assert layout.changes == project / "openspec" / "changes"


def test_active_dual_layout_is_blocked(tmp_path):
    project = tmp_path / "dual"
    (project / "spec" / "changes" / "new").mkdir(parents=True)
    (project / "openspec" / "changes" / "old").mkdir(parents=True)

    with pytest.raises(GovernanceError, match="both spec/changes"):
        resolve_layout(project)


def test_migration_dry_run_is_non_mutating(tmp_path):
    project = tmp_path / "legacy"
    change = project / "openspec" / "changes" / "demo"
    change.mkdir(parents=True)
    (change / "mase-state.yaml").write_text("inputs: openspec/changes/demo\n", encoding="utf-8")

    report = plan_migration(project)

    assert report.dry_run is True
    assert report.ok is True
    assert report.backup_plan == ".mase-backup/spec-layout-<UTC timestamp>"
    assert (project / "openspec" / "changes" / "demo").exists()
    assert not (project / "spec").exists()


def test_migration_creates_backup_and_updates_active_references(tmp_path):
    project = tmp_path / "legacy"
    change = project / "openspec" / "changes" / "demo"
    change.mkdir(parents=True)
    (change / "mase-state.yaml").write_text("inputs: openspec/changes/demo\n", encoding="utf-8")
    (project / ".mase").mkdir()
    (project / ".mase" / "gates.yaml").write_text("inputs: [openspec/changes]\n", encoding="utf-8")

    report = migrate(project)

    assert report.ok is True
    assert (project / "spec" / "changes" / "demo" / "mase-state.yaml").exists()
    assert not (project / "openspec").exists()
    assert "spec/changes" in (project / "spec" / "changes" / "demo" / "mase-state.yaml").read_text()
    assert report.backup
    assert (project / report.backup / "inventory.json").exists()
    assert (project / "spec" / "capabilities").is_dir()
    assert report.destination_inventory_digest


def test_migration_lists_real_evidence_and_marks_passes_stale(tmp_path):
    project = tmp_path / "legacy"
    change = project / "openspec" / "changes" / "demo"
    change.mkdir(parents=True)
    (change / "mase-state.yaml").write_text(
        "schema: mase-project/v2\nprofile: lite\nstack: generic\nphase: verify\n"
        "gates:\n  related_tests: passed\nevidence:\n"
        "  - gate: related_tests\n    kind: automatic\n    result: passed\n",
        encoding="utf-8",
    )
    evidence = project / ".mase" / "evidence" / "demo" / "related_tests-1.json"
    evidence.parent.mkdir(parents=True)
    evidence.write_text("{}\n", encoding="utf-8")

    report = migrate(project)

    assert ".mase/evidence/demo/related_tests-1.json" in report.affected_evidence
    migrated_state = (project / "spec" / "changes" / "demo" / "mase-state.yaml").read_text()
    assert "related_tests: stale" in migrated_state
    assert "result: stale" in migrated_state


def test_migration_rejects_invalid_state_before_moving(tmp_path):
    project = tmp_path / "legacy"
    change = project / "openspec" / "changes" / "broken"
    change.mkdir(parents=True)
    state = change / "mase-state.yaml"
    state.write_text("invalid: [\n", encoding="utf-8")

    with pytest.raises(GovernanceError, match="invalid state"):
        migrate(project)

    assert state.exists()
    assert not (project / "spec").exists()


def test_migration_blocks_different_destination_content(tmp_path):
    project = tmp_path / "legacy"
    source = project / "openspec" / "changes" / "demo"
    target = project / "spec" / "changes" / "demo"
    source.mkdir(parents=True)
    target.mkdir(parents=True)
    (source / "tasks.md").write_text("old", encoding="utf-8")
    (target / "tasks.md").write_text("different", encoding="utf-8")

    with pytest.raises(GovernanceError, match="canonical spec layout"):
        migrate(project)

    assert (source / "tasks.md").read_text() == "old"
