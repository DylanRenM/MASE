"""mase rules sync — 修复 canonical 规则自校验哈希并重生成 IDE 适配器。

背景：`project-rules.md` 的 CORE 区块声明自身 body 的 SHA-256。手工编辑核心规则
后该哈希会漂移，于是采用项目的 `mase update` 会把该文件判为 conflict，而 IDE 适配
器也无法从漂移的源正确重算。此命令把「重算哈希 + 重生成适配器」变成一次可重复、
可校验的动作，而不是依赖人工心算。
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Union

from mase_cli.rules import (
    CANONICAL_RULES,
    RuleChange,
    RuleSynchronizer,
    render_rule_sections,
    split_rule_sections,
)
from mase_cli.schema import GovernanceError

ACTIONABLE = {"create", "update"}


def sync_rules(
    project_dir: Union[str, Path] = ".", *, check: bool = False
) -> list[RuleChange]:
    """重算 canonical 规则的 CORE 哈希，并按修复后的内容重生成 IDE 适配器。

    只重写声明哈希那一行，CORE 正文与 PROJECT-EXTENSIONS 区块逐字节保留；因此
    「修复漂移」永远不会顺手改掉规则内容。已同步时返回空列表。
    """

    root = Path(project_dir).expanduser().resolve()
    rules_path = root / CANONICAL_RULES
    if not rules_path.is_file():
        raise GovernanceError(
            f"canonical rules not found: {CANONICAL_RULES}", path=rules_path, code="not_found"
        )

    text = rules_path.read_text(encoding="utf-8")
    sections = split_rule_sections(text)
    desired = (
        render_rule_sections(sections.core, sections.extensions) if sections else text
    )

    changes: list[RuleChange] = []
    if desired != text:
        changes.append(
            RuleChange(
                rules_path,
                "update",
                "canonical core rule hash was re-rendered from its own body",
                desired,
            )
        )
    changes.extend(
        item for item in RuleSynchronizer(rules_path, source_text=desired).plan(root)
        if item.action in ACTIONABLE
    )

    if check:
        return changes
    for item in changes:
        if item.content is None:
            continue
        item.path.parent.mkdir(parents=True, exist_ok=True)
        item.path.write_text(item.content, encoding="utf-8")
    return changes


def run(args) -> list[RuleChange]:
    root = Path(args.dir).expanduser().resolve()
    changes = sync_rules(root, check=args.check_only)

    def label(item: RuleChange) -> str:
        return item.path.relative_to(root).as_posix() if item.path.is_relative_to(root) else item.path.name

    if args.json:
        print(
            json.dumps(
                {
                    "synchronized": not changes,
                    "changes": [
                        {"path": label(item), "action": item.action, "reason": item.reason}
                        for item in changes
                    ],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return changes
    if not changes:
        print("MASE canonical rules and generated IDE adapters are synchronized")
        return changes
    for item in changes:
        print(f"{item.action}: {label(item)} — {item.reason}")
    return changes
