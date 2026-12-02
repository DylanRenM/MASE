"""Resolve the canonical MASE specification layout for a project."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Optional, Union

from mase_cli.schema import GovernanceError


PathInput = Union[str, Path]


@dataclass(frozen=True)
class SpecLayout:
    """The selected specification roots for one project."""

    project_root: Path
    name: str
    root: Path
    changes: Path
    capabilities: Path
    archive: Path
    snapshot: Path
    legacy: bool

    @property
    def label(self) -> str:
        return "historical openspec" if self.legacy else "canonical spec"

    @property
    def active(self) -> bool:
        return self.changes.is_dir()


def _has_active_changes(changes: Path) -> bool:
    if not changes.is_dir():
        return False
    ignored = {"archive", "_archived", ".gitkeep", "README.md"}
    return any(item.name not in ignored and item.is_dir() for item in changes.iterdir())


def _layout(project_root: Path, name: str) -> SpecLayout:
    root = project_root / name
    if name == "spec":
        return SpecLayout(
            project_root=project_root,
            name=name,
            root=root,
            changes=root / "changes",
            capabilities=root / "capabilities",
            archive=root / "archive",
            snapshot=root / "baseline",
            legacy=False,
        )
    return SpecLayout(
        project_root=project_root,
        name=name,
        root=root,
        changes=root / "changes",
        capabilities=root / "specs",
        archive=root / "archive",
        snapshot=root / "master",
        legacy=True,
    )


def _exists_as_layout(layout: SpecLayout) -> bool:
    return layout.root.exists() or layout.changes.exists() or layout.capabilities.exists()


def resolve_layout(project_root: PathInput, *, for_write: bool = False) -> SpecLayout:
    """Choose one layout, rejecting two active roots instead of guessing."""

    root = Path(project_root).expanduser().resolve()
    canonical = _layout(root, "spec")
    historical = _layout(root, "openspec")
    canonical_active = _has_active_changes(canonical.changes)
    historical_active = _has_active_changes(historical.changes)
    if canonical_active and historical_active:
        raise GovernanceError(
            "both spec/changes and openspec/changes contain active changes; "
            "choose one layout or migrate explicitly",
            path=root,
            code="layout_conflict",
        )
    if canonical_active or (_exists_as_layout(canonical) and not historical_active):
        return canonical
    if historical_active or _exists_as_layout(historical):
        return historical
    return canonical


def layout_for_change(change_path: PathInput) -> SpecLayout:
    """Resolve a layout from a change directory or its state file."""

    path = Path(change_path).expanduser().resolve()
    if path.name == "mase-state.yaml":
        path = path.parent
    for parent in (path, *path.parents):
        if parent.name != "changes":
            continue
        root = parent.parent
        project_root = root.parent
        if root.name in {"spec", "openspec"}:
            return _layout(project_root, root.name)
    raise GovernanceError(
        "change path must be inside spec/changes or openspec/changes",
        path=path,
        code="layout_path",
    )


def candidate_change_path(project_root: PathInput, name: str) -> Path:
    """Return the selected layout's safe change path."""

    if Path(name).name != name or name in {"", ".", ".."}:
        raise GovernanceError(
            "change name must be a single safe path component", code="invalid_name"
        )
    return resolve_layout(project_root, for_write=True).changes / name


def layout_paths(project_root: PathInput) -> dict[str, str]:
    layout = resolve_layout(project_root)
    return {
        "name": layout.name,
        "root": str(layout.root.relative_to(layout.project_root)),
        "changes": str(layout.changes.relative_to(layout.project_root)),
        "capabilities": str(layout.capabilities.relative_to(layout.project_root)),
        "archive": str(layout.archive.relative_to(layout.project_root)),
        "snapshot": str(layout.snapshot.relative_to(layout.project_root)),
        "legacy": str(layout.legacy).lower(),
    }


def active_change_directories(project_root: PathInput) -> tuple[Path, ...]:
    layout = resolve_layout(project_root)
    if not layout.changes.is_dir():
        return ()
    ignored = {"archive", "_archived"}
    return tuple(
        sorted(item for item in layout.changes.iterdir() if item.is_dir() and item.name not in ignored)
    )
