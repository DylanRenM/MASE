"""Deterministic IDE adapters generated from the canonical MASE rules."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Union

from mase_cli.schema import GovernanceError


ADAPTERS = (
    "AGENTS.md",
    "CLAUDE.md",
    "CONVENTIONS.md",
    ".github/copilot-instructions.md",
)
CANONICAL_RULES = "project-rules.md"
HASH_PATTERN = re.compile(r"source_hash=([0-9a-f]{64})")
BODY_HASH_PATTERN = re.compile(r"body_hash=([0-9a-f]{64})")

# ---- canonical 规则文件的区块标记 --------------------------------------------
# CORE 区块携带自身的 body 哈希：采用项目里它用于识别「核心段落被绕过扩展区改动」，
# 框架仓库里它同时是 mase rules sync 的可修复对象。
CORE_RULES_PATTERN = re.compile(
    r"<!-- MASE:CORE:START source_hash=(?P<hash>[0-9a-f]{64}) -->\n"
    r"(?P<body>.*?)<!-- MASE:CORE:END -->",
    re.DOTALL,
)
EXTENSION_RULES_PATTERN = re.compile(
    r"<!-- MASE:PROJECT-EXTENSIONS:START -->\n"
    r"(?P<body>.*?)<!-- MASE:PROJECT-EXTENSIONS:END -->",
    re.DOTALL,
)


@dataclass(frozen=True)
class RuleSections:
    core: str
    extensions: str
    declared_core_hash: str


def split_rule_sections(text: str) -> Optional[RuleSections]:
    """提取 CORE 与 PROJECT-EXTENSIONS 区块，不校验声明哈希。

    两个标记都不存在时返回 None（历史布局）。只存在其中一个时抛出：这种文件
    无法确定性地修复。不校验哈希，是为了让 mase rules sync 能够重算漂移的哈希。
    """

    core = CORE_RULES_PATTERN.search(text)
    extensions = EXTENSION_RULES_PATTERN.search(text)
    if not core and not extensions:
        return None
    if not core or not extensions:
        raise GovernanceError(
            "project rules contain incomplete MASE section markers", code="conflict"
        )
    return RuleSections(core.group("body"), extensions.group("body"), core.group("hash"))


def core_rule_sections(text: str) -> Optional[tuple[str, str, str]]:
    """校验并返回 (core, extensions, 实际哈希)；文件无标记时返回 None。"""

    sections = split_rule_sections(text)
    if sections is None:
        return None
    actual = hashlib.sha256(sections.core.encode("utf-8")).hexdigest()
    if actual != sections.declared_core_hash:
        raise GovernanceError(
            "generated MASE core rule section was modified outside the project extension block",
            code="conflict",
        )
    return sections.core, sections.extensions, actual


def render_rule_sections(core: str, extensions: str) -> str:
    """按 canonical 布局渲染规则文件；CORE 哈希由 core 正文重算。"""

    digest = hashlib.sha256(core.encode("utf-8")).hexdigest()
    return (
        f"<!-- MASE:CORE:START source_hash={digest} -->\n"
        f"{core}<!-- MASE:CORE:END -->\n\n"
        "<!-- MASE:PROJECT-EXTENSIONS:START -->\n"
        f"{extensions}<!-- MASE:PROJECT-EXTENSIONS:END -->\n"
    )


# ---- LEGACY FALLBACK TEMPLATE ------------------------------------------------
# 当 project-rules.md 未声明任何「（IDE 适配器抽取）」section 时逐字节使用。
# 拆为三段（上下文路由/设计宗旨/硬下限）以便 sections+fallback 模式局部复用。
_LEGACY_TITLE = "# MASE IDE adapter"
_LEGACY_CONTEXT = (
    "Before changing or reviewing this project, run "
    "`mase context plan --change <change> --task <task> --json` (or "
    "`mase context plan --change <change> --capability <name> --json`) "
    "and read the returned references first. "
    "Load `project-rules.md` and Skill references only when the plan routes them; "
    "it is the only maintained rule source."
)
_LEGACY_PURPOSE = (
    "MASE purpose: 让 Agentic Coding 高效开发并交付正确、可靠、优美的代码. "
    "Judge every trade-off by four dimensions: 正确性管理需求边界；"
    "可靠性管理异常边界；优美性管理软件的易读性与长期可维护性；"
    "高效性管理经过验证的交付成本."
)
_LEGACY_HARDMIN = (
    "Hard minimum: confirm user-visible behavior; test before implementation; "
    "analyze impact before historical behavior changes, protect baseline tests and "
    "reconcile actual paths, call edges and side effects; "
    "map accepted behavior forward to implementation/tests and actual observable "
    "behavior back to accepted Specs; assess input, dependency, and internal-state "
    "failures; keep API contracts and P0 E2E green; diagnose root causes; back up before "
    "destructive migration. For releases, bind an immutable artifact identity, verify "
    "live consumer behavior, and retain tested recovery through observation. "
    "Keep product code, data, backups, demos, and generated caches outside the MASE "
    "framework repository. "
    "For complete changes, distinguish baseline establishment from incremental change; "
    "reuse unaffected facts but preserve impact analysis and protected regressions. "
    "Load detailed docs and Skill references only when the "
    "current Profile, risk, or task routes to them."
)
LEGACY_FALLBACK_BODY = (
    f"{_LEGACY_TITLE}\n\n"
    f"{_LEGACY_CONTEXT}\n\n"
    f"{_LEGACY_PURPOSE}\n\n"
    f"{_LEGACY_HARDMIN}\n"
)

# ---- SECTION 抽取 / PROJECT-EXTENSIONS 区块的正则 -------------------------------
# 匹配 heading 起始：## 中文标题（IDE 适配器抽取）
_SECTION_HEADING_RE = re.compile(
    r"^##\s+{base}（IDE 适配器抽取）\s*$", re.MULTILINE
)
# 匹配 section 结束：同级 ## heading、--- 分隔符、或 MASE HTML 注释块开头（如 PROJECT-EXTENSIONS）
_SECTION_BOUNDARY_RE = re.compile(
    r"^(?:##\s|---\s*$|<!--\s*MASE:)", re.MULTILINE
)
# PROJECT-EXTENSIONS HTML 注释块
_EXTENSIONS_BLOCK_RE = re.compile(
    r"<!--\s*MASE:PROJECT-EXTENSIONS:START\s*-->"
    r"(.*?)"
    r"<!--\s*MASE:PROJECT-EXTENSIONS:END\s*-->",
    re.DOTALL,
)
# 单行 HTML 注释（用于过滤掉 extensions 中的注释占位行）
_HTML_COMMENT_LINE_RE = re.compile(r"^\s*<!--.*-->\s*$", re.MULTILINE)
# 截断搜索的句末标点：中文 。 ； / 英文 . ;
_SENTENCE_PUNCT = "。；.;"

# ---- 平台差异化尾段（方案 A：Render 层硬编码注入） ----------------------------
# 目标：
#   1) 解决 TRAE 双加载冗余（AGENTS.md + CLAUDE.md 内容同 → 2× token）
#   2) 为 Codex 补 LLM 级完整性校验（Claude Code 不解析 header hash）
#   3) 为 CONVENTIONS/copilot 补「完整规则以主适配器为准」的引用尾注
#
# 设计原则：各 target 的尾段内容、长度、关键词必须不同 → body_hash 自然不同 → 去重证据可验证

# 硬下限操作索引表（方案 F）：
#   * 紧凑表格，只列「条目 → 规则编号 → 关键文件」三列
#   * 只追加到两个主适配器（AGENTS.md / CLAUDE.md），CONVENTIONS/copilot 不需要
#   * LLM 读摘要正文看到 →R0X 后，翻到尾段即可找到关键文件引用
_HARDMIN_INDEX = (
    "\n"
    "## Hard minimum operation index\n"
    "\n"
    "| # | Hard minimum | Rule | Key file |\n"
    "|---|---|---|---|\n"
    "| 1 | Confirm behavior / no scope creep | R01 | mase-state.yaml |\n"
    "| 2 | Test before implementation | R06 | — |\n"
    "| 3 | Impact analysis before change | R04 | impact-analysis.yaml |\n"
    "| 4 | Forward/reverse traceability | R02,R04 | spec.md |\n"
    "| 5 | Three-domain failure strategy | R05 | profiles/risks.yaml |\n"
    "| 6 | API 100% / P0 E2E 100% | R11 | gates.yaml |\n"
    "| 7 | Root cause / no patch-only | R07,R08 | — |\n"
    "| 8 | Backup before destructive ops | R10 | — |\n"
    "| 9 | Release integrity | R12 | candidate.yaml |\n"
    "| 10 | Product code outside framework | R14 | — |\n"
    "| 11 | Baseline vs incremental | R13 | mase-state.yaml |\n"
    "| 12 | Context routing | — | mase context plan |\n"
)

# TRAE 规范适配器（AGENTS.md）：
#   * 放置可被 IDE 解析的 HTML 注释标记，供未来去重逻辑消费
#   * 文字化提示：本文件是 TRAE 体系的 canonical adapter，CLAUDE.md 是面向 Codex 的等价文件，不要重复读取
#   * 注意：下文保留连续词组 "canonical adapter" 以及 "CLAUDE.md" + "equivalent adapter" 以命中去重意图的语义测试
_TRAE_TAIL = (
    "\n"
    "<!-- TRAE:CANONICAL_ADAPTER -->\n"
    "\n"
    "## Platform: Trae IDE (本文件为规范适配器)\n"
    "This file (AGENTS.md) is the canonical adapter for the Trae IDE ecosystem — it is "
    "the authoritative rule source for Trae IDE sessions. If the workspace also contains "
    "CLAUDE.md, that file is the equivalent adapter targeting the Claude Code / OpenAI "
    "Codex ecosystem only. Do NOT load CLAUDE.md a second time in the same Trae IDE "
    "session (it is duplicate content relative to this canonical adapter). Mandatory "
    "skills to enable for this harness: tdd-enforcer, code-quality-controller, "
    "test-driven-development.\n"
) + _HARDMIN_INDEX

# Codex/CLAUDE.md 适配器尾段：
#   * 完整性自检指令（让 LLM 自己核查 body_hash / 硬下限是否存在）
#   * 明确提示：TRAE 用户应该使用 AGENTS.md 作为 canonical adapter
_CODEX_TAIL = (
    "\n"
    "## Integrity self-check (Claude Code / Codex — must execute)\n"
    "1. Verify the body_hash in the header HTML comment matches the SHA-256 of the body "
    "(i.e. everything from line 2 to end-of-file).\n"
    "2. Confirm the section describing the hard minimum (硬下限 / Hard minimum) is present "
    "and non-empty.\n"
    "3. If either check fails, or any mandatory rule is missing, **STOP all coding actions "
    "immediately** and ask the user to run `mase rules sync` in the project root to regenerate "
    "the canonical adapters from project-rules.md.\n"
    "\n"
    "For Trae IDE users: the canonical MASE adapter for your platform is AGENTS.md. "
    "This file (CLAUDE.md) is the canonical adapter for the Claude Code / OpenAI Codex "
    "ecosystem only; if you are inside Trae IDE, prefer AGENTS.md as the authoritative rule "
    "source and skip duplicate loading of this file.\n"
) + _HARDMIN_INDEX

# 简化视图尾段（CONVENTIONS.md / .github/copilot-instructions.md）：
#   * 明确：完整硬约束与平台专属逻辑请以两个主适配器为准
_REFERENCE_TAIL = (
    "\n"
    "## Reference note\n"
    "This file is a simplified view of the MASE engineering rules. The complete, "
    "authoritative hard constraints and platform-specific directives live in the two "
    "canonical adapters: **AGENTS.md** (Trae IDE ecosystem) and **CLAUDE.md** "
    "(Claude Code / OpenAI Codex ecosystem). Always load the canonical adapter matching "
    "your IDE instead of treating this file as the sole rule source.\n"
)

# target → 差异化尾段映射。确保各尾段互不相同（这是保证 body_hash 各异的关键）
_TARGET_TAILS: dict[str, str] = {
    "AGENTS.md": _TRAE_TAIL,
    "CLAUDE.md": _CODEX_TAIL,
    "CONVENTIONS.md": _REFERENCE_TAIL,
    ".github/copilot-instructions.md": _REFERENCE_TAIL,
}


@dataclass(frozen=True)
class RuleChange:
    path: Path
    action: str
    reason: str
    content: Optional[str] = None


class RuleSynchronizer:
    def __init__(self, source: Union[str, Path], *, source_text: Optional[str] = None):
        self.source = Path(source)
        self.source_text = (
            self.source.read_text(encoding="utf-8") if source_text is None else source_text
        )
        self.source_hash = hashlib.sha256(self.source_text.encode("utf-8")).hexdigest()

    # ---- 辅助方法：section 抽取 / truncate / extensions --------------------------
    def _extract_section(self, heading_base: str) -> Optional[str]:
        """从 source_text 中提取 `## heading_base（IDE 适配器抽取）` 对应的正文段落。

        heading_base 是不含括号后缀的中文标题名（如 "设计宗旨"）。
        未找到带 `（IDE 适配器抽取）` 后缀的匹配 heading 时返回 None。
        提取后返回去除首尾空行的纯文本正文（不包含 heading 本身，也不包含之后的同级 section）。
        """
        pattern_str = _SECTION_HEADING_RE.pattern.format(
            base=re.escape(heading_base)
        )
        heading_re = re.compile(pattern_str, re.MULTILINE)
        start_match = heading_re.search(self.source_text)
        if not start_match:
            return None
        # 从 heading 行之后开始搜索结束边界
        pos_after_heading = start_match.end()
        # 跳过紧接的换行
        body_start = pos_after_heading
        while body_start < len(self.source_text) and self.source_text[body_start] == "\n":
            body_start += 1
        end_match = _SECTION_BOUNDARY_RE.search(self.source_text, pos=body_start)
        if end_match:
            body_end = end_match.start()
        else:
            body_end = len(self.source_text)
        content = self.source_text[body_start:body_end].strip()
        return content or None

    def _extract_project_extensions(self) -> Optional[str]:
        """从 PROJECT-EXTENSIONS HTML 注释块中提取非注释的真实规则行。

        仅包含注释或块不存在时返回 None。
        """
        block_match = _EXTENSIONS_BLOCK_RE.search(self.source_text)
        if not block_match:
            return None
        raw = block_match.group(1)
        # 去掉所有纯 HTML 注释行
        meaningful = _HTML_COMMENT_LINE_RE.sub("", raw)
        meaningful = "\n".join(
            line for line in meaningful.splitlines() if line.strip()
        ).strip()
        return meaningful or None

    @staticmethod
    def _truncate(text: str, max_chars: int) -> str:
        """按 max_chars 截断 text，并在最后一次出现的句末标点处断开，末尾加省略号。

        当 text 整体不超过 max_chars 时原样返回；
        当找不到句末标点时在字符边界直接截断并加省略号。
        """
        if len(text) <= max_chars:
            return text
        window = text[:max_chars]
        # 找到窗口中最后一个句末标点的位置
        last_punct = -1
        for ch in _SENTENCE_PUNCT:
            idx = window.rfind(ch)
            if idx > last_punct:
                last_punct = idx
        if last_punct < 0:
            # 没有标点就直接在字符边界截断
            return text[:max_chars] + "…"
        return text[: last_punct + 1] + "…"

    # ---- 渲染 ------------------------------------------------------------------
    def render(self, target: str) -> str:
        ctx_raw = self._extract_section("上下文路由指令")
        purpose_raw = self._extract_section("设计宗旨")
        hardmin_raw = self._extract_section("硬下限摘要")

        extracted = [ctx_raw, purpose_raw, hardmin_raw]
        hit_count = sum(1 for x in extracted if x is not None)

        if hit_count == 0:
            extraction_from = "legacy-fallback"
            body = LEGACY_FALLBACK_BODY
        else:
            ctx = ctx_raw.strip() if ctx_raw else _LEGACY_CONTEXT
            purpose = purpose_raw.strip() if purpose_raw else _LEGACY_PURPOSE
            hardmin = hardmin_raw.strip() if hardmin_raw else _LEGACY_HARDMIN

            # 对用户自定义的段落做 token 预算截断；legacy 段已紧凑不截断
            # 设计宗旨预算更大：需完整包含宗旨句 + 四维模型总览 + 高效性三条执行细则 bullet
            if ctx_raw:
                ctx = self._truncate(ctx, 320)
            if purpose_raw:
                purpose = self._truncate(purpose, 620)
            if hardmin_raw:
                hardmin = self._truncate(hardmin, 480)

            body = f"{_LEGACY_TITLE}\n\n{ctx}\n\n{purpose}\n\n{hardmin}"

            extensions = self._extract_project_extensions()
            if extensions:
                extensions = self._truncate(extensions, 520)
                body += f"\n\nProject rules:\n{extensions}\n"
            else:
                body += "\n"

            extraction_from = "sections" if hit_count == 3 else "sections+fallback"

        # 方案 A：按 target 追加平台差异化尾段
        #  注意：必须在 body_hash 计算之前追加，这样各 target 的 hash 才会不同（去重证据）
        #  未知 target（向前兼容新增适配器）不追加尾段，保持与旧行为一致
        tail = _TARGET_TAILS.get(target, "")
        if tail:
            body = body if body.endswith("\n") else body + "\n"
            body += tail

        body_hash = hashlib.sha256(body.encode("utf-8")).hexdigest()
        header = (
            f"<!-- generated by MASE; source=project-rules.md; "
            f"source_hash={self.source_hash}; body_hash={body_hash}; "
            f"extraction_from={extraction_from}; target={target} -->\n"
        )
        return header + body

    def render_all(self) -> dict[str, str]:
        return {target: self.render(target) for target in ADAPTERS}

    @staticmethod
    def extract_source_hash(content: str) -> Optional[str]:
        match = HASH_PATTERN.search(content)
        return match.group(1) if match else None

    @staticmethod
    def _body_is_unmodified(content: str) -> bool:
        expected = BODY_HASH_PATTERN.search(content)
        if not expected:
            return False
        body = content.split("\n", 1)[1] if "\n" in content else ""
        actual = hashlib.sha256(body.encode("utf-8")).hexdigest()
        return actual == expected.group(1)

    def plan(self, project_dir: Union[str, Path]) -> list[RuleChange]:
        root = Path(project_dir)
        changes: list[RuleChange] = []
        for relative, desired in self.render_all().items():
            target = root / relative
            if not target.exists():
                changes.append(RuleChange(target, "create", "adapter missing", desired))
                continue
            current = target.read_text(encoding="utf-8")
            if current == desired:
                changes.append(RuleChange(target, "none", "already synchronized"))
            elif self.extract_source_hash(current) is not None and self._body_is_unmodified(current):
                changes.append(RuleChange(target, "update", "generated adapter source changed", desired))
            elif self.extract_source_hash(current) is not None:
                changes.append(RuleChange(target, "conflict", "generated adapter body was modified", desired))
            else:
                changes.append(RuleChange(target, "conflict", "unmanaged target already exists", desired))
        return changes

    def write_missing(self, project_dir: Union[str, Path]) -> list[RuleChange]:
        plan = self.plan(project_dir)
        for item in plan:
            if item.action in {"create", "update"} and item.content is not None:
                item.path.parent.mkdir(parents=True, exist_ok=True)
                item.path.write_text(item.content, encoding="utf-8")
        return plan
