from pathlib import Path

import yaml

from mase_cli.fix import promote_lite_change, start_lite_change
from mase_cli.state import ChangeState, inspect_change_status


ROOT = Path(__file__).resolve().parents[1]


def _state(mode: str) -> dict:
    return {
        "schema": "mase-project/v2",
        "profile": "lite",
        "stack": "generic",
        "phase": "proposal",
        "change_mode": mode,
        "risk": {"triggers": []},
        "gates": {},
        "evidence": [],
    }


def test_change_mode_is_loaded_and_reported(tmp_path: Path):
    change = tmp_path / "openspec" / "changes" / "baseline"
    change.mkdir(parents=True)
    (change / "mase-state.yaml").write_text(
        yaml.safe_dump(_state("baseline"), sort_keys=False), encoding="utf-8"
    )
    (change / "proposal.md").write_text(
        "## Change Mode and Baseline\n\n- Change mode: baseline\n",
        encoding="utf-8",
    )

    state = ChangeState.load(change / "mase-state.yaml")
    report = inspect_change_status(change)

    assert state.change_mode == "baseline"
    assert report.change_mode == "baseline"
    assert not any("Change mode" in issue for issue in report.issues)


def test_incremental_mode_requires_matching_proposal_fields(tmp_path: Path):
    change = tmp_path / "openspec" / "changes" / "incremental"
    change.mkdir(parents=True)
    (change / "mase-state.yaml").write_text(
        yaml.safe_dump(_state("incremental"), sort_keys=False), encoding="utf-8"
    )
    (change / "proposal.md").write_text(
        "## Change Mode and Baseline\n\n- Change mode: baseline\n",
        encoding="utf-8",
    )

    report = inspect_change_status(change)

    assert report.consistent is False
    assert "proposal Change mode does not match mase-state.yaml" in report.issues


def test_templates_expose_baseline_and_incremental_fields():
    proposal = (ROOT / "templates/proposal.md").read_text(encoding="utf-8")
    design = (ROOT / "templates/detailed-design.md").read_text(encoding="utf-8")
    state = (ROOT / "templates/mase-state.yaml").read_text(encoding="utf-8")

    for text in (proposal, design):
        assert "baseline" in text
        assert "incremental" in text
        assert "Baseline references" in text
    assert "change_mode: incremental" in state


def test_lite_promotion_defaults_to_incremental_mode(tmp_path: Path):
    start_lite_change(tmp_path, "repair")
    promote_lite_change(tmp_path, "repair")

    state = yaml.safe_load(
        (tmp_path / "spec" / "changes" / "repair" / "mase-state.yaml").read_text(
            encoding="utf-8"
        )
    )

    assert state["change_mode"] == "incremental"
