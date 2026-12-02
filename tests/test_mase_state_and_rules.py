from pathlib import Path

import yaml

from mase_cli.rules import RuleSynchronizer
from mase_cli.state import ChangeState, inspect_change_status


def test_completed_tasks_with_build_phase_is_reported_inconsistent(tmp_path):
    change = tmp_path / "openspec" / "changes" / "demo"
    change.mkdir(parents=True)
    (change / "mase-state.yaml").write_text(
        yaml.safe_dump(
            {
                "schema": "mase-project/v2",
                "profile": "lite",
                "stack": "generic",
                "phase": "build",
                "risk": {"triggers": []},
                "gates": {},
                "evidence": [],
            },
            sort_keys=False,
            allow_unicode=True,
        )
    )
    (change / "tasks.md").write_text("- [x] 1.1 done\n- [x] 1.2 done\n")

    report = inspect_change_status(change)

    assert report.complete == 2
    assert report.total == 2
    assert report.consistent is False
    assert "phase" in report.issues[0]


def test_state_collects_structured_gate_evidence(tmp_path):
    state_file = tmp_path / "mase-state.yaml"
    state_file.write_text(
        yaml.safe_dump(
            {
                "schema": "mase-project/v2",
                "profile": "standard",
                "stack": "swift",
                "phase": "verify",
                "risk": {"triggers": ["concurrency"]},
                "gates": {"unit": "passed"},
                "evidence": [
                    {"gate": "unit", "result": "passed", "path": "reports/unit.json"}
                ],
            },
            sort_keys=False,
        )
    )

    state = ChangeState.load(state_file)

    assert state.profile == "standard"
    assert state.evidence[0]["path"] == "reports/unit.json"


def test_failed_required_gate_is_inconsistent(tmp_path):
    change = tmp_path / "openspec" / "changes" / "failed-gate"
    change.mkdir(parents=True)
    (change / "mase-state.yaml").write_text(
        yaml.safe_dump(
            {
                "schema": "mase-project/v2",
                "profile": "lite",
                "stack": "generic",
                "phase": "verify",
                "risk": {"triggers": []},
                "gates": {"api_contract": "failed"},
                "evidence": [],
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    (change / "tasks.md").write_text("- [x] done\n", encoding="utf-8")

    report = inspect_change_status(change)

    assert report.consistent is False
    assert any("api_contract=failed" in issue for issue in report.issues)


def test_rule_adapters_share_source_hash_and_are_deterministic(tmp_path):
    source = tmp_path / "project-rules.md"
    source.write_text("# Core rules\n\nR01: confirm requirements\n")
    sync = RuleSynchronizer(source)

    first = sync.render_all()
    second = sync.render_all()

    assert first == second
    hashes = {sync.extract_source_hash(content) for content in first.values()}
    assert hashes == {sync.source_hash}
    assert "mase context plan --change <change> --task <task> --json" in first["AGENTS.md"]
    assert "mase context plan --change <change> --capability <name> --json" in first["AGENTS.md"]
    assert "read the returned references first" in first["AGENTS.md"]
    assert set(first) == {
        "AGENTS.md",
        "CLAUDE.md",
        "CONVENTIONS.md",
        ".github/copilot-instructions.md",
    }


def test_rule_sync_detects_user_modified_generated_file(tmp_path):
    source = tmp_path / "project-rules.md"
    source.write_text("# Core rules\n")
    sync = RuleSynchronizer(source)
    target = tmp_path / "AGENTS.md"
    target.write_text("<!-- generated source_hash=old -->\nchanged by user\n")

    plan = sync.plan(tmp_path)

    agents_change = next(item for item in plan if item.path.name == "AGENTS.md")
    assert agents_change.action == "conflict"


def test_rule_sync_can_upgrade_an_unmodified_stale_adapter(tmp_path):
    source = tmp_path / "project-rules.md"
    source.write_text("# Rules v1\n")
    old_sync = RuleSynchronizer(source)
    target = tmp_path / "AGENTS.md"
    target.write_text(old_sync.render("AGENTS.md"))
    source.write_text("# Rules v2\n")

    plan = RuleSynchronizer(source).plan(tmp_path)

    agents_change = next(item for item in plan if item.path.name == "AGENTS.md")
    assert agents_change.action == "update"


# ============ 方案 A：IDE 适配器 section 抽取机制 TDD 测试 ============


def test_extract_section_happy_path():
    """带（IDE 适配器抽取）标记的 ## section 能被正确提取，并在下一个同级 ## 前停止。"""
    source_text = (
        "# 规则\n\n"
        "## 设计宗旨（IDE 适配器抽取）\n\n"
        "这是设计宗旨的正文第一段。\n\n"
        "这是第二段。\n\n"
        "## 过程 Profile\n\n"
        "不应被提取的内容。\n"
    )
    sync = RuleSynchronizer(Path("/fakerules.md"), source_text=source_text)
    extracted = sync._extract_section("设计宗旨")
    assert extracted is not None
    assert "这是设计宗旨的正文第一段" in extracted
    assert "第二段" in extracted
    assert "过程 Profile" not in extracted
    assert "不应被提取" not in extracted


def test_extract_section_returns_none_when_missing():
    """没有（IDE 适配器抽取）标记或 heading 不存在时返回 None。"""
    source_text = (
        "# 规则\n\n"
        "## 设计宗旨\n\n"
        "没有标记，不能提取。\n\n"
        "## 硬下限摘要\n\n"
        "也没有标记。\n"
    )
    sync = RuleSynchronizer(Path("/fakerules.md"), source_text=source_text)
    assert sync._extract_section("设计宗旨") is None
    assert sync._extract_section("硬下限摘要") is None
    assert sync._extract_section("不存在的标题") is None


def test_truncate_respects_sentence_boundaries():
    """truncate 在句号/分号/中文句号/分号之前截断，末尾加省略号，不切单词。"""
    sync = RuleSynchronizer(Path("/fakerules.md"), source_text="")
    # 中文标点（max_chars=5 窗口仅覆盖第一句末尾+第二个段首，最后标点在 index3）
    text_cn = "第一段。第二段。第三段。"
    assert sync._truncate(text_cn, 5) == "第一段。…"
    # 窗口足够包含两句时，截取到窗口内最后一个标点（两句都保留）
    assert sync._truncate(text_cn, 9) == "第一段。第二段。…"
    # 英文标点
    text_en = "First. Second. Third."
    assert sync._truncate(text_en, 8) == "First.…"
    # 分号
    text_semi = "A; B; C;"
    assert sync._truncate(text_semi, 4) == "A;…"
    # 不足长度时不截断
    assert sync._truncate("短文本", 100) == "短文本"
    # 边界：长度正好等于最后一句边界
    text_equal = "一。二。"
    result = sync._truncate(text_equal, 5)
    assert result.endswith("…") or result == "一。二。"


def test_render_legacy_fallback_when_no_sections():
    """老项目无 IDE 抽取 section 时，body 与现有硬编码模板字节级一致，header 标记 legacy-fallback。"""
    source_text = "# Old rules\n\nR01: old\n"
    sync = RuleSynchronizer(Path("/fakerules.md"), source_text=source_text)
    rendered = sync.render("CLAUDE.md")
    assert "extraction_from=legacy-fallback" in rendered
    # 验证内容仍包含 context plan 指令（来自原硬编码模板）
    assert "mase context plan --change <change> --task <task> --json" in rendered
    assert "MASE purpose: 让 Agentic Coding" in rendered
    assert "Hard minimum:" in rendered
    # 验证未出现抽取 section 的标记
    assert "（IDE 适配器抽取）" not in rendered


def test_render_extraction_from_sections():
    """3 个 section 都存在时，body 来自抽取内容，header 标记 extraction_from=sections。"""
    source_text = (
        "# 规则\n\n"
        "## 上下文路由指令（IDE 适配器抽取）\n\n"
        "先运行 mase context plan --change X --task Y --json 再读引用。\n\n"
        "## 设计宗旨（IDE 适配器抽取）\n\n"
        "让 Agentic Coding 交付正确可靠优美高效的代码。四维模型：正确性、可靠性、优美性、高效性。\n\n"
        "## 硬下限摘要（IDE 适配器抽取）\n\n"
        "- 确认用户可见行为；先写测试再实现。\n"
        "- 分析历史行为变化影响；保护基线测试。\n"
        "- 保持 API 契约和 P0 E2E 通过。\n"
        "## 其他内容\n\n"
        "不应该出现。\n"
    )
    sync = RuleSynchronizer(Path("/fakerules.md"), source_text=source_text)
    rendered = sync.render("AGENTS.md")
    assert "extraction_from=sections" in rendered
    # 来自各 section 的内容
    assert "mase context plan --change X --task Y --json" in rendered
    assert "四维模型" in rendered
    assert "确认用户可见行为" in rendered
    # 其他 section 内容
    assert "不应该出现" not in rendered
    # 不应出现原 heading 本身
    assert "上下文路由指令（IDE 适配器抽取）" not in rendered


def test_render_sections_plus_fallback_mode():
    """有部分 section 但不全时，标记 extraction_from=sections+fallback，缺失部分用 legacy 补充。"""
    # 只提供设计宗旨，缺失上下文路由和硬下限
    source_text = (
        "# 规则\n\n"
        "## 设计宗旨（IDE 适配器抽取）\n\n"
        "自定义宗旨内容。\n\n"
        "## 其他\n\n"
        "内容。\n"
    )
    sync = RuleSynchronizer(Path("/fakerules.md"), source_text=source_text)
    rendered = sync.render("CLAUDE.md")
    assert "extraction_from=sections+fallback" in rendered
    assert "自定义宗旨内容" in rendered
    # 缺失部分从 legacy fallback 补齐
    assert "mase context plan --change <change> --task <task> --json" in rendered
    assert "Hard minimum:" in rendered


def test_render_appends_project_extensions_when_present():
    """PROJECT-EXTENSIONS 区块有真实（非纯注释）内容时，body 末尾加 Project rules 段。"""
    source_text = (
        "# 规则\n\n"
        "## 上下文路由指令（IDE 适配器抽取）\n\n"
        "路由指令内容。\n\n"
        "## 设计宗旨（IDE 适配器抽取）\n\n"
        "宗旨内容。\n\n"
        "## 硬下限摘要（IDE 适配器抽取）\n\n"
        "下限内容。\n"
        "<!-- MASE:PROJECT-EXTENSIONS:START -->\n"
        "<!-- 这是注释占位 -->\n"
        "Project rule: 本项目禁止直接修改 DB schema，必须走 migration 脚本。\n"
        "Project rule: API 错误码前缀必须是本项目定义的 E-XXXX。\n"
        "<!-- MASE:PROJECT-EXTENSIONS:END -->\n"
    )
    sync = RuleSynchronizer(Path("/fakerules.md"), source_text=source_text)
    rendered = sync.render("AGENTS.md")
    assert "Project rule:" in rendered
    assert "禁止直接修改 DB schema" in rendered
    assert "错误码前缀必须是本项目定义的 E-XXXX" in rendered
    # HTML 注释标记本身不应出现在正文中
    assert "MASE:PROJECT-EXTENSIONS" not in rendered.split("\n", 1)[1]


def test_render_skips_empty_project_extensions():
    """PROJECT-EXTENSIONS 区块只有注释或完全空时，body 不出现 Project rules 段。"""
    source_text = (
        "# 规则\n\n"
        "## 上下文路由指令（IDE 适配器抽取）\n\n"
        "路由指令内容。\n\n"
        "## 设计宗旨（IDE 适配器抽取）\n\n"
        "宗旨内容。\n\n"
        "## 硬下限摘要（IDE 适配器抽取）\n\n"
        "下限内容。\n"
        "<!-- MASE:PROJECT-EXTENSIONS:START -->\n"
        "<!-- 只有此注释占位；项目自己的附加规则写在下面。 -->\n"
        "<!-- MASE:PROJECT-EXTENSIONS:END -->\n"
    )
    sync = RuleSynchronizer(Path("/fakerules.md"), source_text=source_text)
    rendered = sync.render("AGENTS.md")
    body = rendered.split("\n", 1)[1]
    assert "Project rule:" not in body


def test_header_extraction_field_all_modes():
    """验证三种 extraction_from 模式在 header 中出现正确，不影响 source_hash / body_hash / target 字段。"""
    # legacy
    sync_legacy = RuleSynchronizer(Path("/f.md"), source_text="# no sections\n")
    r_legacy = sync_legacy.render("CLAUDE.md")
    assert "extraction_from=legacy-fallback" in r_legacy
    assert sync_legacy.source_hash in r_legacy
    assert "body_hash=" in r_legacy
    assert "target=CLAUDE.md" in r_legacy

    # sections
    src_sections = (
        "## 上下文路由指令（IDE 适配器抽取）\n\na\n\n"
        "## 设计宗旨（IDE 适配器抽取）\n\nb\n\n"
        "## 硬下限摘要（IDE 适配器抽取）\n\nc\n"
    )
    sync_sec = RuleSynchronizer(Path("/f.md"), source_text=src_sections)
    r_sec = sync_sec.render("AGENTS.md")
    assert "extraction_from=sections" in r_sec
    assert sync_sec.source_hash in r_sec

    # sections+fallback
    src_partial = "## 设计宗旨（IDE 适配器抽取）\n\n仅宗旨.\n"
    sync_partial = RuleSynchronizer(Path("/f.md"), source_text=src_partial)
    r_partial = sync_partial.render("CONVENTIONS.md")
    assert "extraction_from=sections+fallback" in r_partial
    assert sync_partial.source_hash in r_partial
    assert "target=CONVENTIONS.md" in r_partial


# ============ 方案 A 延伸：Codex/TRAE 平台差异化 Harness TDD 测试 ============


def _body_hash_of(rendered: str) -> str:
    """从渲染结果中提取 body_hash 值。"""
    import re
    match = re.search(r"body_hash=([0-9a-f]{64})", rendered)
    assert match is not None, f"body_hash not found in rendered: {rendered[:200]}"
    return match.group(1)


def test_agents_md_has_trae_deduplication_marker():
    """AGENTS.md（TRAE 目标）必须包含 TRAE:CANONICAL_ADAPTER 去重标记。"""
    src_sections = (
        "## 上下文路由指令（IDE 适配器抽取）\n\na\n\n"
        "## 设计宗旨（IDE 适配器抽取）\n\nb\n\n"
        "## 硬下限摘要（IDE 适配器抽取）\n\nc\n"
    )
    sync = RuleSynchronizer(Path("/f.md"), source_text=src_sections)
    agents = sync.render("AGENTS.md")
    assert "TRAE:CANONICAL_ADAPTER" in agents, (
        "AGENTS.md 缺少 TRAE 去重标记 TRAE:CANONICAL_ADAPTER"
    )
    # legacy fallback 模式也必须有标记
    sync_legacy = RuleSynchronizer(Path("/f.md"), source_text="# old rules\n")
    agents_legacy = sync_legacy.render("AGENTS.md")
    assert "TRAE:CANONICAL_ADAPTER" in agents_legacy


def test_agents_md_tells_trae_to_skip_claude_md():
    """AGENTS.md 必须明确提示 TRAE：CLAUDE.md 是等价适配器，不要重复读取。"""
    sync = RuleSynchronizer(Path("/f.md"), source_text="# old rules\n")
    agents = sync.render("AGENTS.md")
    # 关键词：CLAUDE.md / 等价 / 忽略 / 不重复读取 / 不要读
    assert (
        "CLAUDE.md" in agents and ("等价" in agents or "忽略" in agents or "不要重复读取" in agents or "canonical adapter" in agents.lower())
    ), (
        "AGENTS.md 未提示 TRAE 不要重复读取 CLAUDE.md"
    )


def test_claude_md_has_self_check_instruction():
    """CLAUDE.md（Codex 目标）必须包含完整性自检指令（body_hash 不匹配或硬下限缺失时停止）。"""
    sync = RuleSynchronizer(Path("/f.md"), source_text="# old rules\n")
    claude = sync.render("CLAUDE.md")
    # 必须包含 self-check / integrity / body_hash / mase rules sync / 停止 等关键指令
    assert (
        ("mase rules sync" in claude or "mase rule sync" in claude)
        and ("body_hash" in claude or "硬下限" in claude)
        and ("停止" in claude or "STOP" in claude or "立即停止" in claude)
    ), (
        "CLAUDE.md 缺少完整性自检指令（body_hash/硬下限异常时要求执行 mase rules sync）"
    )
    # sections 模式也要有
    src_sections = (
        "## 上下文路由指令（IDE 适配器抽取）\n\na\n\n"
        "## 设计宗旨（IDE 适配器抽取）\n\nb\n\n"
        "## 硬下限摘要（IDE 适配器抽取）\n\nc\n"
    )
    sync_sec = RuleSynchronizer(Path("/f.md"), source_text=src_sections)
    claude_sec = sync_sec.render("CLAUDE.md")
    assert (
        "mase rules sync" in claude_sec or "mase rule sync" in claude_sec
    ), "CLAUDE.md sections 模式也必须包含完整性自检指令"


def test_claude_md_tells_trae_users_to_use_agents_md():
    """CLAUDE.md 必须标注：TRAE 用户应该使用 AGENTS.md 作为规范适配器。"""
    sync = RuleSynchronizer(Path("/f.md"), source_text="# old rules\n")
    claude = sync.render("CLAUDE.md")
    assert (
        "AGENTS.md" in claude and ("canonical" in claude.lower() or "规范" in claude or "Trae" in claude or "TRAE" in claude)
    ), (
        "CLAUDE.md 未标注 TRAE 用户应使用 AGENTS.md 作为规范适配器"
    )


def test_conventions_and_copilot_have_reference_footer():
    """CONVENTIONS.md 和 .github/copilot-instructions.md 必须包含尾注：完整硬约束以 AGENTS/CLAUDE 为准。"""
    sync = RuleSynchronizer(Path("/f.md"), source_text="# old rules\n")
    for target in ("CONVENTIONS.md", ".github/copilot-instructions.md"):
        rendered = sync.render(target)
        assert (
            "AGENTS.md" in rendered and "CLAUDE.md" in rendered
            and ("完整" in rendered or "完整硬约束" in rendered or "canonical" in rendered.lower())
        ), f"{target} 缺少「完整硬约束以 AGENTS/CLAUDE 为准」的尾注"


def test_platform_differentiation_produces_distinct_body_hashes():
    """同一规则源下，4 个 target 的 body_hash 必须互不相同（因为内容已差异化）。"""
    sync = RuleSynchronizer(Path("/f.md"), source_text="# old rules\n")
    agents = sync.render("AGENTS.md")
    claude = sync.render("CLAUDE.md")
    conv = sync.render("CONVENTIONS.md")
    copilot = sync.render(".github/copilot-instructions.md")

    hashes = {
        "AGENTS.md": _body_hash_of(agents),
        "CLAUDE.md": _body_hash_of(claude),
        "CONVENTIONS.md": _body_hash_of(conv),
        ".github/copilot-instructions.md": _body_hash_of(copilot),
    }
    unique = set(hashes.values())
    # AGENTS.md 与 CLAUDE.md 必须不同（解决双加载冗余问题的核心证据）
    assert hashes["AGENTS.md"] != hashes["CLAUDE.md"], (
        f"AGENTS.md 与 CLAUDE.md body_hash 相同 => 内容未差异化，双加载冗余未解决。\nHashes: {hashes}"
    )
    # CONVENTIONS.md 与 copilot 与两个主适配器也应不同（因为尾注内容不同）
    # 允许 CONVENTIONS 与 copilot 相同，但至少与主适配器不同
    assert hashes["CONVENTIONS.md"] != hashes["AGENTS.md"], "CONVENTIONS.md 应与 AGENTS.md 有差异"
    assert hashes["CONVENTIONS.md"] != hashes["CLAUDE.md"], "CONVENTIONS.md 应与 CLAUDE.md 有差异"


def test_source_hash_is_shared_across_all_differentiated_targets():
    """差异化后，source_hash（project-rules.md 的哈希）仍必须在所有 target 间共享且一致。"""
    source = "# old rules\n"
    sync = RuleSynchronizer(Path("/f.md"), source_text=source)
    results = sync.render_all()
    extracted = {sync.extract_source_hash(content) for content in results.values()}
    assert extracted == {sync.source_hash}, (
        f"差异化后 source_hash 不一致：expected {sync.source_hash}, got {extracted}"
    )


def test_render_is_deterministic_after_differentiation():
    """差异化后，同一 source 对同一 target 两次 render 必须字节级一致。"""
    sync = RuleSynchronizer(Path("/f.md"), source_text="# rules\n")
    for target in ("AGENTS.md", "CLAUDE.md", "CONVENTIONS.md", ".github/copilot-instructions.md"):
        assert sync.render(target) == sync.render(target), (
            f"{target} render 非确定性"
        )
    # render_all 两次也必须一致
    assert sync.render_all() == sync.render_all()


# ============ 方案 D+F：硬下限引用编号 & 操作索引表 TDD 测试 ============


def test_hardmin_summary_has_rule_references():
    """硬下限摘要的每条 bullet 末尾必须包含 →R0X 规则编号引用（方案 D）。"""
    src_sections = (
        "## 上下文路由指令（IDE 适配器抽取）\n\na\n\n"
        "## 设计宗旨（IDE 适配器抽取）\n\nb\n\n"
        "## 硬下限摘要（IDE 适配器抽取）\n\n"
        "- Confirm user-visible behavior before claiming completion; "
        "do not invent unconfirmed scope. (→R01)\n"
        "- Test before implementation: write failing tests (Red → Green → Refactor) "
        "unless a scoped, recorded POC exception is granted. (→R06)\n"
        "## 其他\n\n不提取。\n"
    )
    sync = RuleSynchronizer(Path("/f.md"), source_text=src_sections)
    agents = sync.render("AGENTS.md")
    # 摘要正文中必须出现规则编号引用
    assert "→R01" in agents, "硬下限第1条缺少 →R01 引用"
    assert "→R06" in agents, "硬下限第2条缺少 →R06 引用"


def test_hardmin_index_table_in_agents_and_claude():
    """AGENTS.md 和 CLAUDE.md 尾段必须包含硬下限操作索引表（方案 F）。"""
    sync = RuleSynchronizer(Path("/f.md"), source_text="# old rules\n")
    agents = sync.render("AGENTS.md")
    claude = sync.render("CLAUDE.md")

    for name, content in [("AGENTS.md", agents), ("CLAUDE.md", claude)]:
        assert "Hard minimum operation index" in content, (
            f"{name} 缺少硬下限操作索引表标题"
        )
        # 索引表必须包含关键文件引用
        assert "impact-analysis.yaml" in content, f"{name} 索引表缺少 impact-analysis.yaml"
        assert "mase-state.yaml" in content, f"{name} 索引表缺少 mase-state.yaml"
        assert "profiles/risks.yaml" in content, f"{name} 索引表缺少 profiles/risks.yaml"
        assert "gates.yaml" in content, f"{name} 索引表缺少 gates.yaml"
        # 索引表必须包含规则编号
        assert "R04" in content and "R05" in content and "R11" in content, (
            f"{name} 索引表缺少关键规则编号"
        )


def test_hardmin_index_table_not_in_conventions_and_copilot():
    """CONVENTIONS.md 和 copilot 不应包含索引表（它们只有引用尾注）。"""
    sync = RuleSynchronizer(Path("/f.md"), source_text="# old rules\n")
    conv = sync.render("CONVENTIONS.md")
    copilot = sync.render(".github/copilot-instructions.md")
    assert "Hard minimum operation index" not in conv, (
        "CONVENTIONS.md 不应包含硬下限索引表（已有引用尾注指向主适配器）"
    )
    assert "Hard minimum operation index" not in copilot, (
        "copilot 不应包含硬下限索引表（已有引用尾注指向主适配器）"
    )


def test_hardmin_index_has_all_12_entries():
    """索引表必须包含全部 12 条硬下限条目。"""
    sync = RuleSynchronizer(Path("/f.md"), source_text="# old rules\n")
    agents = sync.render("AGENTS.md")
    # 索引表中的 12 行（编号 1-12）
    for i in range(1, 13):
        assert f"| {i} |" in agents, f"索引表缺少第 {i} 条条目"

