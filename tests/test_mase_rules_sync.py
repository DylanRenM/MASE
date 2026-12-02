"""mase rules sync — 修复 canonical 规则自校验哈希并重生成 IDE 适配器（TDD）

运行: python -m pytest tests/test_mase_rules_sync.py -v
"""

import hashlib
import os
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mase_cli.commands.rules_sync import sync_rules
from mase_cli.rules import (
    ADAPTERS,
    RuleSynchronizer,
    render_rule_sections,
    split_rule_sections,
)
from mase_cli.schema import GovernanceError


CORE = "# MASE 核心工程规则\n\nR01: 需求确认\nR06: 分级 TDD\n"
EXTENSIONS = "<!-- 在此维护采用项目自己的附加规则 -->\nR99: 本项目附加规则\n"
OLD_RULES = "# legacy rules\n"
ZERO_HASH = "0" * 64


def _write_project(tmp_path: Path, *, break_core_hash: bool, stale_adapters: bool = True) -> Path:
    """构造一个 canonical 规则自校验哈希失效、且适配器陈旧的 MASE 项目。"""

    rules = tmp_path / "project-rules.md"
    text = render_rule_sections(CORE, EXTENSIONS)
    if break_core_hash:
        text = re.sub(r"source_hash=[0-9a-f]{64}", f"source_hash={ZERO_HASH}", text, count=1)
    rules.write_text(text, encoding="utf-8")

    if stale_adapters:
        legacy = RuleSynchronizer(rules, source_text=OLD_RULES)
        for target in ADAPTERS:
            path = tmp_path / target
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(legacy.render(target), encoding="utf-8")
    return rules


def _declared_and_actual(text: str) -> tuple[str, str]:
    sections = split_rule_sections(text)
    assert sections is not None
    actual = hashlib.sha256(sections.core.encode("utf-8")).hexdigest()
    return sections.declared_core_hash, actual


def test_sync_repairs_stale_core_hash_and_regenerates_adapters(tmp_path):
    _write_project(tmp_path, break_core_hash=True)

    changes = sync_rules(tmp_path)

    declared, actual = _declared_and_actual((tmp_path / "project-rules.md").read_text(encoding="utf-8"))
    assert declared == actual
    assert {(item.path.relative_to(tmp_path).as_posix(), item.action) for item in changes} == {
        ("project-rules.md", "update"),
        *{(target, "update") for target in ADAPTERS},
    }
    for target, expected in RuleSynchronizer(tmp_path / "project-rules.md").render_all().items():
        assert (tmp_path / target).read_text(encoding="utf-8") == expected


def test_sync_preserves_core_body_and_project_extensions_verbatim(tmp_path):
    rules = _write_project(tmp_path, break_core_hash=True)
    before = split_rule_sections(rules.read_text(encoding="utf-8"))

    sync_rules(tmp_path)

    after = split_rule_sections(rules.read_text(encoding="utf-8"))
    assert after.core == before.core
    assert after.extensions == EXTENSIONS
    assert after.declared_core_hash != before.declared_core_hash


def test_sync_check_reports_drift_without_writing(tmp_path):
    rules = _write_project(tmp_path, break_core_hash=True)
    before_rules = rules.read_text(encoding="utf-8")
    before_adapter = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")

    changes = sync_rules(tmp_path, check=True)

    assert changes
    assert {item.action for item in changes} == {"update"}
    assert rules.read_text(encoding="utf-8") == before_rules
    assert (tmp_path / "AGENTS.md").read_text(encoding="utf-8") == before_adapter


def test_sync_is_idempotent(tmp_path):
    _write_project(tmp_path, break_core_hash=True)

    sync_rules(tmp_path)

    assert sync_rules(tmp_path) == []
    assert sync_rules(tmp_path, check=True) == []


def test_sync_creates_missing_adapters_for_legacy_rules_without_markers(tmp_path):
    rules = tmp_path / "project-rules.md"
    rules.write_text(OLD_RULES, encoding="utf-8")

    changes = sync_rules(tmp_path)

    assert {item.path.relative_to(tmp_path).as_posix() for item in changes} == set(ADAPTERS)
    assert {item.action for item in changes} == {"create"}
    assert rules.read_text(encoding="utf-8") == OLD_RULES
    for target, expected in RuleSynchronizer(rules).render_all().items():
        assert (tmp_path / target).read_text(encoding="utf-8") == expected


def test_sync_rejects_incomplete_section_markers(tmp_path):
    (tmp_path / "project-rules.md").write_text(
        f"<!-- MASE:CORE:START source_hash={ZERO_HASH} -->\n{CORE}<!-- MASE:CORE:END -->\n",
        encoding="utf-8",
    )

    with pytest.raises(GovernanceError):
        sync_rules(tmp_path)


def test_sync_requires_canonical_rules_file(tmp_path):
    with pytest.raises(GovernanceError):
        sync_rules(tmp_path)
