"""Risk-adaptive correctness, reliability and maintainability contracts."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Union

from mase_cli.evidence import path_digest
from mase_cli.impact import file_digest
from mase_cli.layout import layout_for_change
from mase_cli.schema import GovernanceError, load_yaml_document, validate_payload


PathInput = Union[str, Path]
QUALITY_GATES = frozenset({"quality_contract", "quality_reconcile"})
_PENDING_VALUES = {"", "pending", "planned"}


@dataclass(frozen=True)
class QualityStatus:
    change: str
    artifact: str
    applicability: str
    complete: bool
    accepted_behaviors: int
    observable_behaviors: int
    exposures: int
    beauty_signals: int
    issues: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "change": self.change,
            "artifact": self.artifact,
            "applicability": self.applicability,
            "complete": self.complete,
            "accepted_behaviors": self.accepted_behaviors,
            "observable_behaviors": self.observable_behaviors,
            "exposures": self.exposures,
            "beauty_signals": self.beauty_signals,
            "issues": list(self.issues),
        }


def _unique_ids(items: list[Mapping[str, Any]], label: str, path: Path) -> set[str]:
    values = [str(item.get("id", "")) for item in items]
    if len(values) != len(set(values)):
        raise GovernanceError(f"duplicate {label} id", path=path, code="schema")
    return set(values)


def _validate_policy(payload: Mapping[str, Any], path: Path) -> None:
    if payload.get("applicability") == "exempt":
        return
    correctness = dict(payload.get("correctness", {}))
    accepted = list(correctness.get("accepted_behaviors", []))
    observable = list(correctness.get("observable_behaviors", []))
    accepted_ids = _unique_ids(accepted, "accepted behavior", path)
    _unique_ids(observable, "observable behavior", path)
    _unique_ids(list(payload.get("reliability", {}).get("exposures", [])), "exposure", path)
    _unique_ids(list(payload.get("beauty", {}).get("signals", [])), "beauty signal", path)
    for behavior in observable:
        unknown = sorted(set(str(item) for item in behavior.get("supported_by", [])) - accepted_ids)
        if unknown:
            raise GovernanceError(
                "observable behavior supported_by references unknown accepted behavior: "
                + ", ".join(unknown),
                path=path,
                code="schema",
            )
        if behavior.get("source_kind") == "necessary_engineering_constraint" and not behavior.get("rationale"):
            raise GovernanceError(
                "necessary engineering constraint requires rationale",
                path=path,
                code="schema",
            )


def load_quality_contract(path: PathInput) -> dict[str, Any]:
    source = Path(path).expanduser().resolve()
    payload = load_yaml_document(source)
    validate_payload(payload, "mase-quality-contract.schema.json", path=source)
    _validate_policy(payload, source)
    return payload


def assess_quality(payload: Mapping[str, Any], *, change: str = "", artifact: str = "quality-contract.yaml") -> QualityStatus:
    applicability = str(payload.get("applicability", ""))
    if applicability == "exempt":
        return QualityStatus(change, artifact, applicability, True, 0, 0, 0, 0, ())

    correctness = dict(payload.get("correctness", {}))
    accepted = list(correctness.get("accepted_behaviors", []))
    observable = list(correctness.get("observable_behaviors", []))
    reliability = dict(payload.get("reliability", {}))
    exposures = list(reliability.get("exposures", []))
    beauty = dict(payload.get("beauty", {}))
    signals = list(beauty.get("signals", []))
    bindings = dict(payload.get("bindings", {}))
    verification = dict(payload.get("verification", {}))
    issues: list[str] = []

    for name, value in bindings.items():
        if str(value).strip().lower() in _PENDING_VALUES:
            issues.append(f"binding {name} is planned or pending")
    for item in accepted:
        if item.get("status") not in {"verified", "excluded"}:
            issues.append(f"accepted behavior {item.get('id')} is planned")
    for item in observable:
        disposition = item.get("disposition")
        if disposition not in {"verified", "accepted", "remove"}:
            issues.append(f"observable behavior {item.get('id')} disposition is {disposition}")
    if correctness.get("unowned_behaviors"):
        issues.append("unowned observable behaviors remain")

    for item in exposures:
        if item.get("status") not in {"verified", "not_applicable"}:
            issues.append(f"reliability exposure {item.get('id')} is planned")
    if reliability.get("unassessed_required_exposures"):
        issues.append("unassessed required reliability exposures remain")

    for item in signals:
        if item.get("disposition") not in {"resolved", "accepted"}:
            issues.append(f"beauty signal {item.get('id')} disposition is {item.get('disposition')}")
    if beauty.get("unresolved_blockers"):
        issues.append("unresolved readability or maintainability blockers remain")

    if verification.get("status") != "matched":
        issues.append(f"quality verification is {verification.get('status', 'missing')}")
    actual = str(verification.get("actual_diff_digest", ""))
    expected = str(bindings.get("diff_digest", ""))
    if not actual or actual != expected:
        issues.append("quality diff binding is stale or unmatched")
    if not str(verification.get("completed_at", "")):
        issues.append("quality completion timestamp is missing")

    return QualityStatus(
        change,
        artifact,
        applicability,
        not issues,
        len(accepted),
        len(observable),
        len(exposures),
        len(signals),
        tuple(issues),
    )


def quality_status(change_dir: PathInput, *, require_complete: bool = False) -> QualityStatus:
    change = Path(change_dir).expanduser().resolve()
    artifact = change / "quality-contract.yaml"
    payload = load_quality_contract(artifact)
    report = assess_quality(payload, change=change.name, artifact=artifact.name)
    if payload.get("applicability") != "exempt":
        issues = list(report.issues)
        try:
            root = layout_for_change(change).project_root
        except GovernanceError as exc:
            issues.append(str(exc))
        else:
            bindings = dict(payload.get("bindings", {}))
            specs = [
                item.relative_to(root).as_posix()
                for item in sorted((change / "specs").rglob("spec.md"))
            ]
            current: dict[str, str] = {
                "spec_digest": path_digest(root, specs),
            }
            canonical = {
                "rules_digest": root / "project-rules.md",
                "risk_digest": root / "profiles" / "risks.yaml",
                "test_manifest_digest": root / ".mase" / "tests.yaml",
            }
            for name, source in canonical.items():
                if source.is_file():
                    current[name] = file_digest(source)
                else:
                    issues.append(f"binding {name} source is missing")
            diff_paths = [str(item) for item in bindings.get("diff_paths", [])]
            if not diff_paths:
                issues.append("binding diff_paths is empty")
            else:
                current["diff_digest"] = path_digest(root, diff_paths)
            for name, actual in current.items():
                if str(bindings.get(name, "")) != actual:
                    issues.append(f"binding {name} is stale")
        report = QualityStatus(
            report.change,
            report.artifact,
            report.applicability,
            not issues,
            report.accepted_behaviors,
            report.observable_behaviors,
            report.exposures,
            report.beauty_signals,
            tuple(issues),
        )
    if require_complete and not report.complete:
        raise GovernanceError(
            "quality contract is incomplete: " + "; ".join(report.issues),
            path=artifact,
            code="blocked",
        )
    return report
