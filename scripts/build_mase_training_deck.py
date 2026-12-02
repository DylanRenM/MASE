#!/usr/bin/env python3
"""Build the editable MASE v2.5 deck by updating the guarded V1 template."""

from __future__ import annotations

import argparse
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
from typing import Any

import yaml
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.util import Pt


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / "training/mase-framework/mase-training-v2.5.yaml"
DEFAULT_OUTPUT = ROOT / "training/mase-framework/MASE框架培训讲义V2.5.pptx"


def load_source(path: Path) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    manifest = yaml.safe_load((ROOT / "framework-manifest.yaml").read_text(encoding="utf-8"))
    if data.get("source_version") != manifest.get("version"):
        raise ValueError(
            f"training source {data.get('source_version')} does not match "
            f"framework {manifest.get('version')}"
        )
    slides = data.get("slides", [])
    template_count = int(data.get("template", {}).get("slides", 0))
    expected_count = int(data.get("slide_count", len(slides)))
    if template_count != 37 or len(slides) != expected_count:
        raise ValueError(
            f"expected {expected_count} slides, got source={len(slides)} template={template_count}"
        )
    if [slide.get("number") for slide in slides] != list(range(1, expected_count + 1)):
        raise ValueError(f"slide numbers must be continuous from 1 to {expected_count}")
    valid_tracks = {"core", "deep-dive", "exercise"}
    default_track = str(data.get("default_track", "core"))
    if default_track not in valid_tracks:
        raise ValueError(f"invalid default track: {default_track}")
    for slide in slides:
        slide.setdefault("track", default_track)
        if slide["track"] not in valid_tracks:
            raise ValueError(f"slide {slide['number']} has invalid track: {slide['track']}")
        template_slide = int(slide.get("template_slide", 0))
        if not 1 <= template_slide <= template_count:
            raise ValueError(
                f"slide {slide['number']} requires template_slide within 1..{template_count}"
            )
    principle_slides = [slide for slide in slides if slide.get("principles")]
    principles = principle_slides[0].get("principles", []) if len(principle_slides) == 1 else []
    if len(principles) != 6 or any(
        set(item) != {"number", "title", "description"} for item in principles
    ):
        raise ValueError("the deck must define exactly one six-principle slide")
    return data


def template_path(data: dict[str, Any]) -> Path:
    relative = Path(str(data["template"]["path"]))
    path = (ROOT / relative).resolve()
    try:
        path.relative_to(ROOT)
    except ValueError as exc:
        raise ValueError("training template escapes repository root") from exc
    if not path.is_file():
        raise FileNotFoundError(path)
    actual = sha256(path.read_bytes()).hexdigest()
    expected = str(data["template"]["sha256"])
    if actual != expected:
        raise ValueError(f"V1 template checksum changed: expected {expected}, got {actual}")
    return path


def replace_text_preserving_style(
    shape,
    new_text: str,
    *,
    slide_number: int,
    font_sizes: list[float] | None = None,
) -> None:
    if not getattr(shape, "has_text_frame", False):
        raise ValueError(f"slide {slide_number} target shape is not editable text")
    paragraphs = list(shape.text_frame.paragraphs)
    values = str(new_text).split("\n")
    if len(values) != len(paragraphs):
        raise ValueError(
            f"slide {slide_number} paragraph mismatch for {shape.name}: "
            f"template={len(paragraphs)} source={len(values)}"
        )
    if font_sizes is not None and len(font_sizes) != len(paragraphs):
        raise ValueError(
            f"slide {slide_number} font-size mismatch for {shape.name}: "
            f"paragraphs={len(paragraphs)} font_sizes={len(font_sizes)}"
        )
    for index, (paragraph, value) in enumerate(zip(paragraphs, values)):
        runs = list(paragraph.runs)
        if runs:
            runs[0].text = value
            for run in runs[1:]:
                run.text = ""
        else:
            runs = [paragraph.add_run()]
            runs[0].text = value
        if font_sizes is not None:
            size = float(font_sizes[index])
            if size <= 0:
                raise ValueError(f"slide {slide_number} font size must be positive")
            for run in runs:
                run.font.size = Pt(size)


def apply_slide_updates(slide, spec: dict[str, Any]) -> None:
    seen: set[int] = set()
    for update in spec.get("updates", []):
        shape_index = int(update["shape"])
        if shape_index in seen:
            raise ValueError(f"slide {spec['number']} repeats shape {shape_index}")
        if not 0 <= shape_index < len(slide.shapes):
            raise ValueError(f"slide {spec['number']} has no shape {shape_index}")
        replace_text_preserving_style(
            slide.shapes[shape_index],
            str(update["text"]),
            slide_number=int(spec["number"]),
            font_sizes=update.get("font_sizes"),
        )
        seen.add(shape_index)
    slide_text = "\n".join(
        shape.text
        for shape in slide.shapes
        if getattr(shape, "has_text_frame", False) and shape.text.strip()
    )
    if str(spec["title"]) not in slide_text:
        raise ValueError(f"slide {spec['number']} does not contain declared title: {spec['title']}")


NOTE_GUIDANCE: dict[int, str] = {
    1: "先说明 MASE 的定位：它治理 Agentic Coding 的开发过程，不是某个产品的业务框架。",
    2: "用三个常见失控场景引入框架价值，强调速度必须和正确、可靠、可维护同时成立。",
    3: "先用四个日常问题建立判断坐标：需求、失败、维护和等待；术语只作为这些问题的简称。",
    4: "先看输出总览再看细节，说明六步主线每阶段交付什么、解决什么问题；输出按风险增减。",
    5: "逐条解释六项原则，并用可观察动作表达：确认、预期失败、保护存量、先测再写和保持证据有效。",
    6: "用触发情境说明如何行动：用户可见变化、历史代码、编码、BUG、提交和破坏性操作各做什么。",
    7: "强调人、AI、自动化的职责边界：人做判断，AI 做分析与实现，自动化提供证据。",
    8: "把三次回看讲成三个具体问题，不把它讲成额外审批层；有偏差就回到产生偏差的阶段。",
    9: "说明角色何时可以合并、何时需要独立判断：低风险连续推进，高风险增加独立检查。",
    10: "强调 Orchestrator 的价值是风险路由和门禁编排，不是替代需求、开发或质量判断。",
    11: "这是需求阶段总览：先澄清意图，再按四层建模，最后把边界和行为交给后续设计。",
    12: "说明开发不是直接写代码，而是影响与契约、RED、最小实现、复扫组成的闭环。",
    13: "质量 Agent 检查的是四维结果和证据，不是简单重复运行所有测试。",
    14: "用订单案例建立后续页面的共同语境，提醒学员同时关注新增折扣和旧消费者。",
    15: "区分连续开发主线与验证状态：六步不是逐级审批，状态才说明当前能做什么。",
    16: "用项目本身、这次改动和旧代码影响三个问题解释三个风险维度，避免只记缩写。",
    17: "用 L1 到 L4 说明验证重量如何随风险增加，同时保留开发阶段的快速反馈。",
    18: "强调硬触发不能降级，UI 也要按展示、交互和关键旅程分类，避免无差别运行 P0。",
    19: "说明 GatePlan 只给当前 change 的最小下一步，并区分现在手测和以后合并、发布要做的检查。",
    20: "逐一解释门禁状态的行动含义，特别是延后不等于跳过，过期不等于失败。",
    21: "强调 Agent 只读当前任务所需内容；范围过宽时先拆任务而不是递归加载全部历史。",
    22: "按用户能手测的等待、发布认证、返工和线上缺陷分别衡量效率，不能用少测冒充提速。",
    23: "强调 MASE 框架仓库与采用项目物理隔离，产品代码和产品数据不应进入框架仓库。",
    24: "把 Skill 按阶段路由，只有命中任务和风险时才加载，避免无关上下文和工具开销。",
    25: "先判断本次是建立基线还是维护增量；两种模式共享质量边界，并沿同一条六步主线推进。",
    26: "这是需求活动的核心页：baseline 建立首批四层模型，incremental 只治理受影响行为、边界和测试确认。",
    27: "把退出条件讲成门禁：不是文档数量达标，而是行为可验收、范围受控、风险可交接。",
    28: "强调意图先于方案；一次只追问会改变验收结果的问题，减少无效往返。",
    29: "说明原型用于确认用户可见行为，不能静默创造需求；异常状态也必须能被看见和操作。",
    30: "说明 baseline 建立首批架构/契约/测试事实，incremental 只拆变化、影响链和回归任务。",
    31: "解释基础流程档位和本次风险如何共同决定流程重量，技术预研只解决未知事实。",
    32: "用订单案例演示一个变更如何同时触发影响链、契约、持久化和异步消息验证。",
    33: "强调预研必须可重跑、有停止条件；已验证事实直接复用，不继续消耗上下文。",
    34: "把设计讲成四个可回答的问题：谁负责、对外怎么约定、失败时怎样做、怎样交给任务和测试。",
    35: "强调只维护后续实现、评审、测试或回滚会使用的设计内容，删掉无决策价值的模板页。",
    36: "把契约优先解释成从行为承诺到失败测试的桥梁，而不是额外的文档层。",
    37: "逐项说明前置、后置、不变量和错误语义，提醒不要凭空添加幂等或默认值。",
    38: "把设计评审讲成四个具体检查：改多大、需求有没有落空、失败时怎样、下次是否改得动。",
    39: "说明影响分析的触发条件，用“会影响谁”替代抽象分类；纯文案豁免也要有无行为变化证据。",
    40: "显性调用扫描是起点，记录路径、符号、层级和递归终止原因，不能只给一个文件列表。",
    41: "强调序列化、反射、代理、配置和异步回调等隐性通道最容易漏查，必须逐类标记状态。",
    42: "停止追踪要说明原因：到入口、出了库或达到自动分析上限；上限不是分析完成。",
    43: "用 L1/L2/L3 说明历史波及验证深度独立于 Profile，低档项目也可能出现高影响变更。",
    44: "影响过大时 AI 不得继续强行修改，版本隔离、特性开关、拆分或终止是决策选项。",
    45: "用开始前、编码中、完成后三个时点说明范围控制；实际差异永远比自述更可靠。",
    46: "明确需求评审同时确认流程和场景的验收方式，设计阶段只把已确认场景实现成自动化测试。",
    47: "把 Build 讲成一个行为一个循环：先失败、只改必要代码、聚焦验证、再在能力边界扩展检查。",
    48: "属性测试补充确定性样例；种子和最小反例必须保存，方便失败重放和修复。",
    49: "解释手测、合并、发布和观察不是同一结论；昂贵门禁延后而不删除。",
    50: "区分 requires、covers、cache 和 candidate_bound，只有等价输入才允许复用证据。",
    51: "验证里程碑表达证据允许的动作，人工确认可选，但证据状态不能手写伪造。",
    52: "缺陷修复从失败证据和可证伪根因开始，避免猜测式改代码和只遮蔽症状。",
    53: "证据绑定输入、命令、环境和候选；任何相关变化都应使旧证据过期。",
    54: "正确性必须双向证明：需求覆盖到测试，同时实际行为必须能回指已接受 Spec。",
    55: "浏览器测试按 UI contract、P0 旅程和 P1 回归分层，框架与产品测试资产保持边界。",
    56: "去重只消除同候选、同输入和等价环境下的冗余，开发聚焦测试与发布全量回归不是重复。",
    57: "代码评审围绕当前 diff 和受影响行为；无异议可结束，有问题或证据变化才追加复审。",
    58: "安全评审由风险触发，重点覆盖输入、权限、密钥、日志、迁移和恢复，不做形式化扫描。",
    59: "用科学修复闭环固定问题：复现、假设、验证、修根因、回归和同类扫描。",
    60: "复盘只沉淀重大、重复或可复用经验，并把改进落实到规则、模板、测试或门禁。",
    61: "完成不是测试全绿，而是稳定候选、无主行为清零、适用最终验证和清晰发布边界。",
    62: "区分提交、制品、目标、线上和观察事实；任何输入变化都可能使证据过期。",
    63: "发布演练必须沿真实消费者路径验证，并明确停止条件、恢复路径和观察窗口。",
    64: "用三步命令启动一次真实 change，先写需求与影响分析，再按门禁推进。",
    65: "练习目标是完成最小闭环，不追求背命令；让风险、契约和证据决定过程重量。",
    66: "回到四维设计宗旨，要求学员把框架转化为团队可执行的工作习惯。",
}


def build_speaker_notes(spec: dict[str, Any]) -> str:
    """Create presenter notes from the source slide plus a page-specific teaching cue."""

    number = int(spec["number"])
    title = str(spec["title"])
    guidance = NOTE_GUIDANCE.get(number, "围绕本页结论说明它解决的风险，并联系下一步交付物。")
    content_lines: list[str] = []
    for update in spec.get("updates", []):
        text = str(update.get("text", "")).strip()
        if not text:
            continue
        for line in text.splitlines():
            line = line.strip()
            if line and line not in content_lines and not re.fullmatch(r"\d{1,3}\s*/\s*\d{1,3}", line):
                content_lines.append(line)
    content = "；".join(content_lines[:8])
    return (
        f"讲解重点：{guidance}\n"
        f"页面内容：{title}。{content}\n"
        "讲解提示：提醒学员把本页结论落实到当前 change 的输入、行为、证据和下一步，不要把模板填写或测试数量本身当成质量。"
    )


def apply_slide_notes(slide, spec: dict[str, Any]) -> None:
    """Write speaker notes without changing visible slide geometry."""

    notes = str(spec.get("notes") or build_speaker_notes(spec))
    text_frame = slide.notes_slide.notes_text_frame
    text_frame.clear()
    paragraphs = notes.splitlines() or [notes]
    text_frame.paragraphs[0].text = paragraphs[0]
    for line in paragraphs[1:]:
        text_frame.add_paragraph().text = line


def _clone_shape(slide, shape):
    clone = deepcopy(shape.element)
    slide.shapes._spTree.insert_element_before(clone, "p:extLst")
    return slide.shapes[-1]


def clone_slide(prs: Presentation, source_slide):
    """Clone an approved V1 layout while preserving editable shapes and logo geometry."""

    destination = prs.slides.add_slide(prs.slide_layouts[6])
    source_background = source_slide.element.cSld.bg
    if source_background is not None:
        destination.element.cSld.insert(0, deepcopy(source_background))
    for placeholder in list(destination.shapes):
        destination.shapes._spTree.remove(placeholder.element)
    for shape in source_slide.shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
            picture = destination.shapes.add_picture(
                BytesIO(shape.image.blob), shape.left, shape.top, shape.width, shape.height
            )
            picture.crop_left = shape.crop_left
            picture.crop_right = shape.crop_right
            picture.crop_top = shape.crop_top
            picture.crop_bottom = shape.crop_bottom
        else:
            clone = deepcopy(shape.element)
            destination.shapes._spTree.insert_element_before(clone, "p:extLst")
    return destination


def update_page_number(slide, number: int, total: int) -> None:
    pattern = re.compile(r"^\d{1,3}\s*/\s*\d{1,3}$")
    for shape in slide.shapes:
        if getattr(shape, "has_text_frame", False) and pattern.fullmatch(shape.text.strip()):
            replace_text_preserving_style(
                shape, f"{number:02d} / {total}", slide_number=number
            )


def keep_shapes_inside_canvas(slide, prs: Presentation) -> None:
    """Move inherited shapes inside the canvas without changing their size or style."""

    for shape in slide.shapes:
        if shape.width > prs.slide_width or shape.height > prs.slide_height:
            raise ValueError(f"shape {shape.name} is larger than the slide canvas")
        shape.left = min(max(shape.left, 0), prs.slide_width - shape.width)
        shape.top = min(max(shape.top, 0), prs.slide_height - shape.height)


def _remove_slide(prs: Presentation, index: int) -> None:
    slide_id = prs.slides._sldIdLst[index]
    relationship_id = slide_id.rId
    prs.part.drop_rel(relationship_id)
    del prs.slides._sldIdLst[index]


def apply_six_principle_layout(slide, spec: dict[str, Any]) -> None:
    principles = spec.get("principles")
    if not principles:
        return
    if len(principles) != 6:
        raise ValueError(f"slide {spec['number']} requires exactly six principles")

    groups = [
        tuple(slide.shapes[index] for index in range(start, start + 4))
        for start in (2, 6, 10, 14)
    ]
    template_group = groups[0]
    for _ in range(2):
        groups.append(tuple(_clone_shape(slide, shape) for shape in template_group))

    area_left = 731520
    area_width = 10728655
    column_gap = 180000
    card_width = (area_width - 2 * column_gap) // 3
    card_height = 1750000
    row_tops = (1950000, 4050000)
    column_lefts = tuple(
        area_left + column * (card_width + column_gap) for column in range(3)
    )

    for index, (group, principle) in enumerate(zip(groups, principles)):
        background, number, title, description = group
        left = column_lefts[index % 3]
        top = row_tops[index // 3]
        background.left, background.top = left, top
        background.width, background.height = card_width, card_height
        number.left, number.top = left + 250000, top + 170000
        number.width, number.height = 600000, 360000
        title.left, title.top = left + 250000, top + 520000
        title.width, title.height = card_width - 500000, 440000
        description.left, description.top = left + 250000, top + 1030000
        description.width, description.height = card_width - 500000, 500000
        replace_text_preserving_style(
            number, str(principle["number"]), slide_number=int(spec["number"])
        )
        replace_text_preserving_style(
            title, str(principle["title"]), slide_number=int(spec["number"])
        )
        replace_text_preserving_style(
            description,
            str(principle["description"]),
            slide_number=int(spec["number"]),
        )


def build_deck(source: Path, output: Path, *, track: str = "full") -> Path:
    data = load_source(source)
    template = template_path(data)
    prs = Presentation(template)
    template_count = int(data["template"]["slides"])
    if len(prs.slides) != template_count:
        raise ValueError(f"V1 template must contain 37 slides, got {len(prs.slides)}")

    template_slides = list(prs.slides)[:template_count]
    selected_specs = list(data["slides"])
    if track != "full":
        if track not in {"core", "deep-dive", "exercise"}:
            raise ValueError(f"unsupported training track: {track}")
        selected_specs = [
            spec for spec in data["slides"]
            if spec["track"] == "core" or spec["track"] == track
        ]

    for spec in selected_specs:
        slide = clone_slide(prs, template_slides[int(spec["template_slide"]) - 1])
        apply_slide_updates(slide, spec)
        apply_six_principle_layout(slide, spec)
        apply_slide_notes(slide, spec)

    for index in range(template_count - 1, -1, -1):
        _remove_slide(prs, index)

    total = len(prs.slides)
    for number, slide in enumerate(prs.slides, 1):
        update_page_number(slide, number, total)
        keep_shapes_inside_canvas(slide, prs)

    prs.core_properties.title = data["title"]
    prs.core_properties.subject = "MASE v2.5 training in the V1 teaching structure"
    prs.core_properties.author = "Measures · MASE"
    prs.core_properties.keywords = "MASE,v2.5,correct,reliable,beautiful,risk-adaptive,evidence"
    prs.core_properties.comments = (
        "Generated from the checksum-guarded V1 template and mase-training-v2.5.yaml; "
        "canonical rules remain in runtime sources."
    )

    output.parent.mkdir(parents=True, exist_ok=True)
    prs.save(output)
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--track", choices=("full", "core", "deep-dive", "exercise"), default="full")
    args = parser.parse_args()
    path = build_deck(args.source.resolve(), args.output.resolve(), track=args.track)
    print(f"built {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
