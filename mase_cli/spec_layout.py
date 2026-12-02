"""Safe migration from the historical openspec layout to the MASE spec layout."""

from __future__ import annotations

import hashlib
import json
import shutil
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Union

import yaml

from mase_cli.schema import GovernanceError, load_yaml_document


PathInput = Union[str, Path]
MAPPING = {
    "changes": "changes",
    "specs": "capabilities",
    "archive": "archive",
    "master": "baseline",
}


@dataclass(frozen=True)
class MigrationReport:
    project: str
    source: str
    destination: str
    dry_run: bool
    backup: str = ""
    backup_plan: str = ""
    source_inventory_digest: str = ""
    destination_inventory_digest: str = ""
    moved: tuple[str, ...] = ()
    updated: tuple[str, ...] = ()
    conflicts: tuple[str, ...] = ()
    affected_evidence: tuple[str, ...] = ()
    checks: tuple[str, ...] = ()
    recovery: tuple[str, ...] = ()

    @property
    def ok(self) -> bool:
        return not self.conflicts

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "project": self.project,
            "source": self.source,
            "destination": self.destination,
            "dry_run": self.dry_run,
            "backup": self.backup,
            "backup_plan": self.backup_plan,
            "source_inventory_digest": self.source_inventory_digest,
            "destination_inventory_digest": self.destination_inventory_digest,
            "moved": list(self.moved),
            "updated": list(self.updated),
            "conflicts": list(self.conflicts),
            "affected_evidence": list(self.affected_evidence),
            "checks": list(self.checks),
            "recovery": list(self.recovery),
        }


def _inventory(root: Path) -> tuple[tuple[str, str], ...]:
    entries: list[tuple[str, str]] = []
    if not root.exists():
        return ()
    for path in sorted(item for item in root.rglob("*") if item.is_file()):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        entries.append((path.relative_to(root).as_posix(), digest))
    return tuple(entries)


def _inventory_digest(entries: Iterable[tuple[str, str]]) -> str:
    payload = json.dumps(list(entries), ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _file_conflicts(source: Path, destination: Path) -> list[str]:
    if not destination.exists():
        return []
    conflicts: list[str] = []
    if source.is_file():
        if destination.is_dir() or source.read_bytes() != destination.read_bytes():
            conflicts.append(str(destination))
        return conflicts
    if not destination.is_dir():
        return [str(destination)]
    for path in source.rglob("*"):
        target = destination / path.relative_to(source)
        if path.is_file() and target.exists():
            if not target.is_file() or path.read_bytes() != target.read_bytes():
                conflicts.append(str(target))
        elif path.is_dir() and target.exists() and not target.is_dir():
            conflicts.append(str(target))
    return conflicts


def _move_without_nesting(source: Path, destination: Path) -> None:
    """Merge a pre-created destination directory without creating a nested root."""

    if not source.is_dir() or not destination.is_dir():
        shutil.move(str(source), str(destination))
        return
    for child in sorted(source.iterdir()):
        target = destination / child.name
        if child.is_dir() and target.is_dir():
            _move_without_nesting(child, target)
        elif target.exists():
            # _file_conflicts already verified equal content before this point.
            child.unlink() if child.is_file() else shutil.rmtree(child)
        else:
            shutil.move(str(child), str(target))
    source.rmdir()


def _active_change_files(spec_changes: Path) -> Iterable[Path]:
    if not spec_changes.is_dir():
        return ()
    ignored = {"archive", "_archived"}
    files: list[Path] = []
    for change in sorted(item for item in spec_changes.iterdir() if item.is_dir() and item.name not in ignored):
        files.extend(item for item in change.rglob("*") if item.is_file())
    return files


def _active_change_names(spec_changes: Path) -> tuple[str, ...]:
    if not spec_changes.is_dir():
        return ()
    ignored = {"archive", "_archived"}
    return tuple(
        sorted(
            item.name
            for item in spec_changes.iterdir()
            if item.is_dir() and item.name not in ignored
        )
    )


def _evidence_files(project: Path, change_names: Iterable[str]) -> tuple[str, ...]:
    evidence_root = project / ".mase" / "evidence"
    paths: list[str] = []
    for name in change_names:
        directory = evidence_root / name
        if not directory.is_dir():
            continue
        paths.extend(
            path.relative_to(project).as_posix()
            for path in sorted(directory.rglob("*"))
            if path.is_file()
        )
    return tuple(paths)


def _state_conflicts(spec_changes: Path, project: Path) -> tuple[str, ...]:
    conflicts: list[str] = []
    for change_name in _active_change_names(spec_changes):
        state = spec_changes / change_name / "mase-state.yaml"
        if not state.exists():
            continue
        try:
            load_yaml_document(state)
        except GovernanceError as exc:
            conflicts.append(
                f"invalid state: {state.relative_to(project).as_posix()} ({exc})"
            )
    return tuple(conflicts)


def plan_migration(project_root: PathInput) -> MigrationReport:
    project = Path(project_root).expanduser().resolve()
    source_root = project / "openspec"
    destination_root = project / "spec"
    if not source_root.exists():
        raise GovernanceError("historical openspec layout is not present", path=source_root, code="not_found")
    if (destination_root / "changes").exists() and any(
        item.is_dir() for item in (destination_root / "changes").iterdir()
    ):
        raise GovernanceError(
            "canonical spec layout already contains active changes; resolve it before migration",
            path=destination_root,
            code="layout_conflict",
        )
    conflicts: list[str] = []
    moved: list[str] = []
    unknown = [
        item.relative_to(project).as_posix()
        for item in source_root.iterdir()
        if item.name not in MAPPING and item.name not in {".DS_Store", ".gitkeep"}
    ]
    conflicts.extend(f"unknown source content: {item}" for item in unknown)
    conflicts.extend(_state_conflicts(source_root / "changes", project))
    for source_name, destination_name in MAPPING.items():
        source = source_root / source_name
        if not source.exists():
            continue
        destination = destination_root / destination_name
        conflicts.extend(_file_conflicts(source, destination))
        moved.append(f"{source.relative_to(project).as_posix()} -> {destination.relative_to(project).as_posix()}")
    source_inventory = _inventory(source_root)
    destination_inventory = _inventory(destination_root)
    affected = _evidence_files(
        project, _active_change_names(source_root / "changes")
    )
    return MigrationReport(
        project=str(project),
        source="openspec",
        destination="spec",
        dry_run=True,
        backup_plan=".mase-backup/spec-layout-<UTC timestamp>",
        source_inventory_digest=_inventory_digest(source_inventory),
        destination_inventory_digest=_inventory_digest(destination_inventory),
        moved=tuple(moved),
        conflicts=tuple(dict.fromkeys(conflicts)),
        affected_evidence=affected,
        recovery=("No files changed in dry-run mode.",),
    )


def _backup(project: Path, source_root: Path) -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup = project / ".mase-backup" / f"spec-layout-{stamp}"
    backup.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source_root, backup / "openspec")
    entries = _inventory(source_root)
    inventory = {
        "source": "openspec",
        "created_at": stamp,
        "files": list(entries),
        "inventory_digest": _inventory_digest(entries),
    }
    (backup / "inventory.json").write_text(
        json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return backup


def _rewrite_active_references(project: Path, destination_root: Path) -> tuple[str, ...]:
    updated: list[str] = []
    candidates = [project / ".mase.yaml", project / ".mase" / "gates.yaml", project / ".mase" / "tests.yaml"]
    candidates.extend(_active_change_files(destination_root / "changes"))
    for path in candidates:
        if not path.is_file() or path.suffix not in {".yaml", ".yml", ".md", ".json", ".txt"}:
            continue
        text = path.read_text(encoding="utf-8")
        replaced = text.replace("openspec/", "spec/")
        if replaced != text:
            path.write_text(replaced, encoding="utf-8")
            updated.append(path.relative_to(project).as_posix())
    metadata = project / ".mase.yaml"
    if metadata.is_file():
        text = metadata.read_text(encoding="utf-8")
        if "layout:" not in text:
            text = text.rstrip() + "\n  layout:\n    name: spec\n    changes: spec/changes\n    capabilities: spec/capabilities\n"
            metadata.write_text(text, encoding="utf-8")
            updated.append(metadata.relative_to(project).as_posix())
    return tuple(dict.fromkeys(updated))


def _mark_passed_evidence_stale(destination_root: Path) -> tuple[str, ...]:
    updated: list[str] = []
    for state in _active_change_files(destination_root / "changes"):
        if state.name != "mase-state.yaml":
            continue
        payload = load_yaml_document(state)
        changed = False
        gates = payload.get("gates")
        if isinstance(gates, dict):
            for gate, result in list(gates.items()):
                if result in {"passed", "subsumed"}:
                    gates[gate] = "stale"
                    changed = True
        evidence = payload.get("evidence")
        if isinstance(evidence, list):
            for item in evidence:
                if isinstance(item, dict) and item.get("result") in {"passed", "subsumed"}:
                    item["result"] = "stale"
                    changed = True
        if changed:
            state.write_text(
                yaml.safe_dump(payload, sort_keys=False, allow_unicode=True),
                encoding="utf-8",
            )
            updated.append(state.relative_to(destination_root.parent).as_posix())
    return tuple(updated)


def _run_post_migration_check(project: Path) -> None:
    marker = project / ".mase.yaml"
    if not marker.is_file():
        return
    from mase_cli.commands.check_project import inspect_project

    report = inspect_project(project)
    if not report.ok:
        failures = "; ".join(
            item.path + ": " + item.message
            for item in report.items
            if item.required and not item.ok
        )
        raise GovernanceError(
            "post-migration mase check failed: " + (failures or "unknown failure"),
            path=project,
            code="post_check",
        )


def migrate(project_root: PathInput, *, dry_run: bool = False) -> MigrationReport:
    planned = plan_migration(project_root)
    if dry_run:
        return planned
    if planned.conflicts:
        raise GovernanceError(
            "spec layout migration has conflicts: " + "; ".join(planned.conflicts),
            code="conflict",
        )
    project = Path(project_root).expanduser().resolve()
    source_root = project / "openspec"
    destination_root = project / "spec"
    backup = _backup(project, source_root)
    destination_root.mkdir(parents=True, exist_ok=True)
    (destination_root / "capabilities").mkdir(parents=True, exist_ok=True)
    moved: list[str] = []
    for source_name, destination_name in MAPPING.items():
        source = source_root / source_name
        if not source.exists():
            continue
        destination = destination_root / destination_name
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists() and destination.is_dir() and source.is_dir():
            _move_without_nesting(source, destination)
        else:
            shutil.move(str(source), str(destination))
        moved.append(f"{source.relative_to(project).as_posix()} -> {destination.relative_to(project).as_posix()}")
    (destination_root / "changes").mkdir(parents=True, exist_ok=True)
    updated = _rewrite_active_references(project, destination_root)
    stale_updates = _mark_passed_evidence_stale(destination_root)
    updated = tuple(dict.fromkeys((*updated, *stale_updates)))
    destination_inventory = _inventory(destination_root)
    destination_inventory_digest = _inventory_digest(destination_inventory)
    for state in _active_change_files(destination_root / "changes"):
        if state.name == "mase-state.yaml":
            load_yaml_document(state)
    _run_post_migration_check(project)
    source_root.rmdir() if source_root.exists() and not any(source_root.iterdir()) else None
    return MigrationReport(
        project=str(project),
        source="openspec",
        destination="spec",
        dry_run=False,
        backup=str(backup.relative_to(project)),
        backup_plan=str(backup.relative_to(project)),
        source_inventory_digest=planned.source_inventory_digest,
        destination_inventory_digest=destination_inventory_digest,
        moved=tuple(moved),
        updated=updated,
        affected_evidence=planned.affected_evidence,
        checks=(
            "backup inventory recorded",
            "canonical spec/changes and spec/capabilities exist",
            "active state YAML validated",
            "post-migration mase check passed",
            "passed evidence marked stale",
            "destination inventory recorded",
            "source layout retained in backup",
        ),
        recovery=(f"Restore from {backup.relative_to(project)} if rollback is required.",),
    )
