// MASE 培训：智能化软件过程框架的八个组成部分
// 独立单主题演示文稿生成脚本（PptxGenJS）
// 用法：node training/mase-framework/build-eight-elements.js
"use strict";

const path = require("path");
const PptxGenJS = require("pptxgenjs");

// ---------- 版式与主题 ----------
const W = 13.333;
const H = 7.5;
const MX = 0.62; // 左右页边距
const CW = W - MX * 2; // 内容宽度 12.09
const FONT = "Microsoft YaHei";

const C = {
  BG: "0E1B33",
  BG_DEEP: "091223",
  PANEL: "17294B",
  PANEL_ALT: "1D3560",
  GOLD: "E0B23C",
  GOLD_DIM: "B98F26",
  CYAN: "7DCECE",
  TEXT: "E6ECF7",
  MUTED: "A6BADA",
  BORDER: "2E4877",
  WHITE: "FFFFFF",
};

const pptx = new PptxGenJS();
pptx.defineLayout({ name: "MASE16x9", width: W, height: H });
pptx.layout = "MASE16x9";
pptx.author = "MASE";
pptx.company = "麦哲思科技";
pptx.subject = "智能化软件过程框架的八个组成部分";
pptx.title = "智能化软件过程框架的八个组成部分";

let pageNo = 0;

// 右上角透明 logo（素材已按 alpha 裁掉四周留白，保持 4.697:1）
const LOGO = path.join(__dirname, "..", "..", "build", "mase-ppt", "logo-white-trim.png");
const LOGO_H = 0.34;
const LOGO_W = 1.597;

function newSlide() {
  const s = pptx.addSlide();
  pageNo += 1;
  s.background = { color: C.BG };
  s.addImage({ path: LOGO, x: W - MX - LOGO_W, y: 0.4, w: LOGO_W, h: LOGO_H });
  return s;
}

function rect(s, x, y, w, h, fill, line) {
  s.addShape(pptx.ShapeType.rect, {
    x, y, w, h,
    fill: { color: fill },
    line: { color: line || fill, width: line ? 1 : 0 },
  });
}

function roundRect(s, x, y, w, h, fill, border) {
  s.addShape(pptx.ShapeType.roundRect, {
    x, y, w, h,
    rectRadius: 0.05,
    fill: { color: fill },
    line: { color: border || fill, width: 1 },
  });
}

function text(s, str, x, y, w, h, opts) {
  const o = Object.assign(
    { fontFace: FONT, fontSize: 14, color: C.TEXT, valign: "top", align: "left" },
    opts || {}
  );
  s.addText(str, Object.assign({ x, y, w, h }, o));
}

// 页眉：小标签 + 金色标题 + 分隔线（可选副标题；reserve 表示无副标题也保留其空间）
function header(s, tag, title, sub, reserve) {
  rect(s, MX, 0.47, 0.13, 0.28, C.CYAN);
  text(s, tag, MX + 0.24, 0.42, 9, 0.36, { fontSize: 14, color: C.CYAN, bold: true });
  text(s, title, MX, 0.80, CW, 0.58, { fontSize: 26, color: C.GOLD, bold: true });
  rect(s, MX, 1.46, CW, 0.015, C.BORDER);
  if (sub) {
    text(s, sub, MX, 1.54, CW, 0.34, { fontSize: 14, color: C.MUTED });
    return 2.02;
  }
  return reserve ? 2.02 : 1.66;
}

function footer(s) {
  text(s, "MASE · 智能化软件过程框架的八个组成部分", MX, 7.02, 8.4, 0.28, {
    fontSize: 14,
    color: "7C93B8",
  });
  text(s, String(pageNo), W - MX - 0.7, 7.02, 0.7, 0.28, {
    fontSize: 14,
    color: "7C93B8",
    align: "right",
  });
}

// 结论条：底部强调句
function callout(s, y, str, color) {
  rect(s, MX, y, 0.1, 0.5, color || C.GOLD);
  text(s, str, MX + 0.24, y + 0.02, CW - 0.3, 0.48, {
    fontSize: 15,
    color: color || C.GOLD,
    bold: true,
    valign: "middle",
  });
}

// 卡片：标题 + 若干行
function card(s, x, y, w, h, title, lines, opts) {
  const o = opts || {};
  roundRect(s, x, y, w, h, o.fill || C.PANEL, o.border || C.BORDER);
  let cy = y + 0.14;
  if (title) {
    text(s, title, x + 0.18, cy, w - 0.36, 0.34, {
      fontSize: o.titleSize || 17,
      color: o.titleColor || C.GOLD,
      bold: true,
    });
    cy += o.titleSize && o.titleSize > 17 ? 0.46 : 0.42;
  }
  const body = (lines || []).join("\n");
  if (body) {
    text(s, body, x + 0.18, cy, w - 0.36, h - (cy - y) - 0.12, {
      fontSize: o.fontSize || 14,
      color: o.textColor || C.TEXT,
      lineSpacing: o.lineSpacing || 22,
    });
  }
}

// 带序号的元素卡（全局图用）
function numberedCard(s, x, y, w, h, num, name, desc, highlight) {
  roundRect(s, x, y, w, h, highlight ? C.PANEL_ALT : C.PANEL, highlight ? C.CYAN : C.BORDER);
  text(s, String(num).padStart(2, "0"), x + 0.18, y + 0.10, 0.7, 0.34, {
    fontSize: 15,
    color: highlight ? C.CYAN : C.GOLD_DIM,
    bold: true,
  });
  text(s, name, x + 0.18, y + 0.48, w - 0.36, 0.36, {
    fontSize: 18,
    color: C.GOLD,
    bold: true,
  });
  text(s, desc, x + 0.18, y + 0.92, w - 0.36, h - 1.04, {
    fontSize: 14,
    color: C.TEXT,
    lineSpacing: 21,
  });
}

// 表格
function table(s, x, y, w, cols, rows, opts) {
  const o = opts || {};
  const headerRow = cols.map((c) => ({
    text: c,
    options: {
      fontFace: FONT, fontSize: 14, bold: true, color: C.BG,
      fill: { color: C.CYAN }, valign: "middle", align: "left",
      margin: 3,
    },
  }));
  const bodyRows = rows.map((r, i) =>
    r.map((cell) => ({
      text: cell,
      options: {
        fontFace: FONT, fontSize: 14, color: C.TEXT,
        fill: { color: i % 2 === 0 ? C.PANEL : C.PANEL_ALT },
        valign: "middle", align: "left", margin: 3,
      },
    }))
  );
  s.addTable([headerRow].concat(bodyRows), {
    x, y, w,
    colW: o.colW,
    rowH: o.rowH || 0.44,
    border: { type: "solid", color: C.BORDER, pt: 1 },
    autoPage: false,
  });
}

/* =======================================================================
   01 封面
   ======================================================================= */
{
  const s = newSlide();
  rect(s, 0, 0, 0.16, H, C.GOLD);
  text(s, "MASE · 方法论总览", MX + 0.3, 1.55, 9, 0.36, {
    fontSize: 15, color: C.CYAN, bold: true,
  });
  text(s, "智能化软件过程框架的\n八个组成部分", MX + 0.3, 2.05, 11.2, 1.9, {
    fontSize: 40, color: C.GOLD, bold: true, lineSpacing: 54,
  });
  rect(s, MX + 0.32, 4.12, 2.2, 0.05, C.CYAN);
  text(
    s,
    "原则 · 规则 · Agent · 阶段 · 门禁 · Skill · 输出物 · 工具",
    MX + 0.3, 4.42, 11.4, 0.4,
    { fontSize: 17, color: C.TEXT }
  );
  text(
    s,
    "八个元素缺一不可：原则定方向，规则划边界，门禁守底线\n少一个，框架就从制度退回话术",
    MX + 0.3, 5.05, 11.4, 0.9,
    { fontSize: 15, color: C.MUTED, lineSpacing: 26 }
  );
  text(s, "麦哲思科技 · Measures AI Software Engineering", MX + 0.3, 6.62, 11, 0.32, {
    fontSize: 14, color: "7C93B8",
  });
}

/* =======================================================================
   05 八个元素全局图
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "全局", "八个元素", null, true);
  const items = [
    ["原则", "宏观指导思想\n每次提示词都要带"],
    ["规则", "具体活动的做事要求\n按活动触发"],
    ["Agent", "职责与判断边界\n谁不能替谁判断"],
    ["阶段划分", "把过程切成能收口的段落\n每段结束都要有交付"],
    ["门禁", "完成的客观判据\n有证据才放行"],
    ["Skill", "具体动作怎么做\n可复用、可版本化"],
    ["输出物", "过程留下什么\n单一事实源"],
    ["工具", "工具软件清单\n保证结论可复现"],
  ];
  const gap = 0.28;
  const w = (CW - 3 * gap) / 4;
  const h = 1.92;
  items.forEach((it, i) => {
    const col = i % 4;
    const row = Math.floor(i / 4);
    numberedCard(s, MX + col * (w + gap), top + 0.08 + row * (h + 0.22), w, h, i + 1, it[0], it[1], i === 0);
  });
  text(
    s,
    "咬合关系：原则约束规则，规则约束门禁与 Skill；门禁校验输出物；工具支撑一切动作；\nAgent 负责执行与交接，阶段负责编排与放行。",
    MX, 5.98, CW, 0.75,
    { fontSize: 15, color: C.MUTED, lineSpacing: 26 }
  );
  footer(s);
}

/* =======================================================================
   06 三层结构
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "全局", "八元素分三层，各管一段", null, true);
  const layers = [
    ["思想层", "① 原则  ② 规则", "回答：我们坚持什么、\n什么事不许做"],
    ["执行层", "③ Agent  ④ 阶段\n⑤ 门禁  ⑥ Skill", "回答：谁、什么时候、\n按什么条件、怎么做"],
    ["承载层", "⑦ 输出物  ⑧ 工具", "回答：留下什么证据、\n靠什么能力完成"],
  ];
  const w = (CW - 2 * 0.3) / 3;
  const colors = [C.GOLD, C.CYAN, C.MUTED];
  layers.forEach((l, i) => {
    const x = MX + i * (w + 0.3);
    roundRect(s, x, top + 0.12, w, 2.55, C.PANEL, i === 1 ? C.CYAN : C.BORDER);
    rect(s, x, top + 0.12, w, 0.09, colors[i]);
    text(s, l[0], x + 0.2, top + 0.32, w - 0.4, 0.38, { fontSize: 20, color: colors[i], bold: true });
    text(s, l[1], x + 0.2, top + 0.80, w - 0.4, 0.78, { fontSize: 15, color: C.TEXT, lineSpacing: 24 });
    text(s, l[2], x + 0.2, top + 1.68, w - 0.4, 0.86, { fontSize: 14, color: C.MUTED, lineSpacing: 22 });
  });
  text(
    s,
    "上层约束下层：思想层说不许做什么，执行层把它变成不许越过的条件。\n下层反过来为上层提供证据：没有输出物和工具，思想层的判断无从验证。",
    MX, 4.95, CW, 0.9,
    { fontSize: 16, color: C.TEXT, lineSpacing: 30 }
  );
  callout(s, 6.1, "只建上层是口号，只建下层是忙碌。", C.CYAN);
  footer(s);
}

/* =======================================================================
   08 原则：是什么
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "① 原则", "原则：每次都要在场的宏观指导思想", null, true);
  const left = [
    ["量少", "常驻消耗 token，\n每条都要精简到极限"],
    ["不冗余", "只写“是什么”，\n不写“怎么做”"],
    ["可引用", "编号后可精确引用\n“违反了哪一条”"],
    ["不可裁减", "不能因为赶进度\n临时把它关掉"],
  ];
  const gap = 0.26;
  const w = (CW - gap * 3) / 4;
  left.forEach((it, i) => {
    card(s, MX + i * (w + gap), top + 0.08, w, 1.72, it[0], [it[1]], { fontSize: 14, lineSpacing: 22 });
  });
  text(
    s,
    "为什么必须“每次都在”：AI 没有跨会话记忆，也没有组织惯性。原则写在手册第 37 页，\n三个月没人翻——那不是原则，是装饰。原则必须出现在每一次提示词里，才叫约束。",
    MX, 4.2, CW, 0.9,
    { fontSize: 16, color: C.TEXT, lineSpacing: 30 }
  );
  text(
    s,
    "配套动作：原则文件末尾附一张“规范索引表”，告诉 Agent 什么场景该去加载哪个文件。",
    MX, 5.4, CW, 0.4,
    { fontSize: 15, color: C.GOLD }
  );
  footer(s);
}

/* =======================================================================
   09 原则：MASE 做法
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "① 原则", "MASE 的原则：四个维度，各管一个边界", "载体是 project-rules.md 的“设计宗旨”，由 IDE 适配器每次会话常驻注入");
  const dims = [
    ["正确性", "管理需求边界", "不发明未确认的范围\n做对不该做的事也是错"],
    ["可靠性", "管理异常边界", "按输入域、依赖域、\n内部状态域定策略"],
    ["优美性", "管理长期可维护", "消除坏味道要用影响链\n和受保护测试守历史"],
    ["高效性", "管理交付成本", "不做重复动作与无用功\n高效不等于跳过验证"],
  ];
  const gap = 0.26;
  const w = (CW - gap * 3) / 4;
  dims.forEach((d, i) => {
    const x = MX + i * (w + gap);
    roundRect(s, x, top + 0.1, w, 2.25, C.PANEL, C.BORDER);
    text(s, d[0], x + 0.18, top + 0.24, w - 0.36, 0.36, { fontSize: 19, color: C.GOLD, bold: true });
    text(s, d[1], x + 0.18, top + 0.64, w - 0.36, 0.32, { fontSize: 14, color: C.CYAN, bold: true });
    text(s, d[2], x + 0.18, top + 1.02, w - 0.36, 1.15, { fontSize: 14, color: C.TEXT, lineSpacing: 22 });
  });
  text(
    s,
    "四个维度不是四条口号，而是四个可以被追问的问题：需求边界清了吗？异常边界划了吗？\n历史行为被守住了吗？成本是验证过的还是估算的？",
    MX, 4.72, CW, 0.85,
    { fontSize: 16, color: C.TEXT, lineSpacing: 30 }
  );
  footer(s);
}

/* =======================================================================
   10 规则：是什么
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "② 规则", "规则：具体活动必须遵守的做事要求", "原则回答“我们要什么”，规则回答“这件事具体怎么做才算合规”");
  const items = [
    ["绑定活动", "设计、编码、测试、提交、\n发布各有各的规则"],
    ["可裁剪", "可以按项目裁剪，\n但裁剪必须留下记录"],
    ["可判定", "评审时能指出\n“违反了哪一条”"],
    ["可引用", "有编号，便于在评审、\n门禁与文档里引用"],
  ];
  const gap = 0.26;
  const w = (CW - gap * 3) / 4;
  items.forEach((it, i) => {
    card(s, MX + i * (w + gap), top + 0.1, w, 1.72, it[0], [it[1]], { fontSize: 14, lineSpacing: 22 });
  });
  text(
    s,
    "原则与规则的关系：原则是“安全第一”，规则是“限速 60、系安全带、不许闯红灯”。\n只说原则，落实全靠自觉；只说规则，遇到没写的情况就没人能判断。",
    MX, 4.15, CW, 0.9,
    { fontSize: 16, color: C.TEXT, lineSpacing: 30 }
  );
  text(
    s,
    "规则与 Skill 的分工：规则说“必须做”，Skill 说“怎么做才好”。把两者混在一起，\n结果是规则变成教程，或者教程被当成强制要求。",
    MX, 5.05, CW, 0.9,
    { fontSize: 16, color: C.TEXT, lineSpacing: 30 }
  );
  footer(s);
}

/* =======================================================================
   11 规则：MASE 做法
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "② 规则", "MASE 的规则：14 条编号规则，按活动触发", "不一次性全量加载，由 context plan 按当前活动路由命中");
  const rows = [
    ["R01", "需求确认", "需求", "不发明未确认的范围"],
    ["R04", "影响链先行", "设计 / 编码", "改历史行为前先算影响链、守住基线测试"],
    ["R06", "分级 TDD", "编码", "先写失败测试，除非有记录在案的 POC 例外"],
    ["R07", "根因分析", "修复", "没找到根本原因不许动手"],
    ["R11", "硬门禁", "各阶段", "API 100%、P0 E2E 100%，不可绕过"],
    ["R12", "发布完整性", "发布", "候选冻结、证据绑定、可回滚"],
  ];
  table(s, MX, top + 0.1, CW, ["编号", "规则", "管什么活动", "典型约束"], rows, {
    colW: [1.1, 2.6, 2.5, 5.89],
    rowH: 0.5,
  });
  footer(s);
}

/* =======================================================================
   11b 规则：两层组织
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "② 规则", "规则不止一份：硬规则常驻，场景规范按需加载", "原则说做什么，规则说怎么做 —— 所以规则天然是分层的");
  const rows = [
    ["project-rules.md（R01–R14）", "每次会话常驻", "必须做的硬约束，不可绕过"],
    ["coding-standards.md", "Agent 3 编码时", "跨语言通用编码规范"],
    ["design-principles.md", "设计阶段与设计评审", "设计原则清单与评审重点"],
    ["project-structure-spec.md", "项目初始化时", "目录结构与镜像规范"],
    ["glossary.md", "术语容易混淆时", "契约、外循环等核心术语定义"],
  ];
  table(s, MX, top + 0.1, CW, ["规则载体", "什么时候加载", "装什么"], rows, {
    colW: [3.7, 3.4, 4.99],
    rowH: 0.48,
  });
  text(
    s,
    "为什么必须分两层：硬规则如果按需加载，就会在最关键的时候缺席；场景规范如果每次常驻，\n就会把真正重要的代码与规格挤出上下文。分层的依据只有一条 —— 违反了会出什么后果。",
    MX, 5.15, CW, 0.9,
    { fontSize: 16, color: C.TEXT, lineSpacing: 30 }
  );
  text(
    s,
    "反例：把所有规范都塞进常驻原则，原则会膨胀到没人读；把所有规则都改成按需加载，约束会在关键时刻缺席。",
    MX, 6.25, CW, 0.4,
    { fontSize: 14, color: C.GOLD }
  );
  footer(s);
}

/* =======================================================================
   12 Agent：是什么
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "③ Agent", "Agent 定义：不是多几个角色，是划清判断边界", "核心不是分工，而是让“发现问题的人”和“判定合格的人”不是同一个");
  const items = [
    ["职责", "每个 Agent 要负责什么，\n到哪一步交出去"],
    ["输入输出", "接手时拿到什么，\n交出时留下什么"],
    ["交接条件", "什么条件下必须换人，\n什么情况下可以连续做"],
    ["与 Skill 的区别", "Agent 是角色，常驻\nSkill 是能力，被调用"],
  ];
  const gap = 0.26;
  const w = (CW - gap * 3) / 4;
  items.forEach((it, i) => {
    card(s, MX + i * (w + gap), top + 0.1, w, 1.78, it[0], [it[1]], { fontSize: 14, lineSpacing: 22 });
  });
  text(
    s,
    "为什么必须拆：写代码的人给自己发合格证，是 AI 开发里最常见的失效模式 —— 而且它看起来\n完全正常：AI 说“已完成并验证”，测试也确实绿了，但它验证的可能是自己假设出来的需求。",
    MX, 4.15, CW, 0.9,
    { fontSize: 16, color: C.TEXT, lineSpacing: 30 }
  );
  callout(s, 5.4, "一个 Agent 从头做到尾还自己签字，等于没有质量环节。", C.CYAN);
  footer(s);
}

/* =======================================================================
   13 Agent：MASE 做法
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "③ Agent", "MASE 的四个 Agent：分工强度跟风险走", "Lite 可由单个工作 Agent 连续执行，Standard / Strict 才需要独立交接");
  const agents = [
    ["A1 计划统管", "判定 Profile、变更风险与影响等级，\n编排工作、校验门禁证据，执行发布"],
    ["A2 需求", "先读来源、批量澄清、确认原型；\n明确受保护不变量与“不做什么”"],
    ["A3 开发", "锁定变更边界与副作用预算；影响扫描、\n调用边比较，再按边界做 TDD"],
    ["A4 质量", "独立检查越界路径与符号、受保护测试\n完整性、副作用证据与剩余风险"],
  ];
  const gap = 0.28;
  const w = (CW - gap) / 2;
  const h = 1.62;
  agents.forEach((a, i) => {
    const col = i % 2;
    const row = Math.floor(i / 2);
    const x = MX + col * (w + gap);
    const y = top + 0.1 + row * (h + 0.22);
    roundRect(s, x, y, w, h, C.PANEL, C.BORDER);
    text(s, a[0], x + 0.2, y + 0.16, w - 0.4, 0.36, { fontSize: 18, color: C.GOLD, bold: true });
    text(s, a[1], x + 0.2, y + 0.60, w - 0.4, 0.9, { fontSize: 14, color: C.TEXT, lineSpacing: 23 });
  });
  text(
    s,
    "A4 的关键词是“独立”：它不看 A3 的结论，只看越界路径、受保护测试是否完整、副作用证据是否成立。\nL1/L2 风险不生成形式化人工证据，L3 一次综合独立审查，L4 才按风险保留安全与发布判断。",
    MX, 5.72, CW, 0.85,
    { fontSize: 14, color: C.MUTED, lineSpacing: 24 }
  );
  text(
    s,
    "定义模板五段：角色定位 / 激活条件 / 执行流程 / 产出物 / 关键原则。",
    MX, 6.55, CW, 0.4,
    { fontSize: 14, color: C.GOLD }
  );
  footer(s);
}

/* =======================================================================
   14 阶段：是什么
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "④ 阶段", "阶段：把开发过程切成能收口的段落", "每个阶段都有明确的进入条件、核心动作、产出物与退出条件");
  const items = [
    ["为什么分阶段", "长过程没法验收，切成段落\n才能一段一收口"],
    ["阶段由什么构成", "进入条件、核心动作、\n产出物、退出条件"],
    ["谁在阶段里干活", "每个阶段由某个 Agent 主责，\n交接点就是阶段边界"],
  ];
  const w = (CW - 2 * 0.3) / 3;
  items.forEach((it, i) => {
    card(s, MX + i * (w + 0.3), top + 0.1, w, 1.85, it[0], [it[1]], {
      fontSize: 15, lineSpacing: 24, titleColor: i === 2 ? C.CYAN : C.GOLD,
    });
  });
  text(
    s,
    "阶段不是行政流程：它不是“填一张表就能过”，而是把判断落到具体位置上 —— 这个阶段该谁做、\n做到什么算完、要留下什么证据。阶段之间靠门禁交接：上一阶段的产出物就是下一阶段的输入。",
    MX, 4.3, CW, 0.9,
    { fontSize: 16, color: C.TEXT, lineSpacing: 30 }
  );
  callout(s, 5.55, "没有阶段的开发，验收只能等到最后一次性赌一把。", C.CYAN);
  footer(s);
}

/* =======================================================================
   15 六阶段：各做什么
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "④ 阶段", "MASE 的六个阶段，各做什么", "六阶段对应 PDCA：Plan → Plan → Do → Check → Act → Deliver");
  const rows = [
    ["1 Proposal", "Plan", "A2", "澄清需求、确认原型，写清不做什么", "proposal.md（含 E2E 验收场景）"],
    ["2 Design", "Plan", "A3", "技术预研与 POC、架构设计、契约推导", "spec、architecture、contract"],
    ["3 Build", "Do", "A3", "按边界做 TDD，E2E 测试同步编写", "代码、单元测试、E2E 测试"],
    ["4 Verify", "Check", "A4", "独立评审、合规检查、安全扫描与回归", "评审结论与验证证据"],
    ["5 Retro", "Act", "A4", "复盘缺陷与返工，沉淀为规则或 Skill", "复盘记录与改进项"],
    ["6 Release", "Deliver", "A1", "冻结候选、绑定证据、发布并确认可回滚", "发布记录与回滚方案"],
  ];
  table(s, MX, top + 0.08, CW, ["阶段", "PDCA", "主责", "核心动作", "关键产出"], rows, {
    colW: [1.6, 1.0, 0.9, 4.5, 4.09],
    rowH: 0.55,
  });
  text(
    s,
    "每个阶段的退出条件由门禁判定：产出物齐不齐、证据成不成立，都写在门禁里，而不是靠“我觉得差不多了”。",
    MX, 6.15, CW, 0.4,
    { fontSize: 15, color: C.GOLD }
  );
  footer(s);
}

/* =======================================================================
   16 门禁：是什么
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "⑤ 门禁", "门禁：把“完成”变成可执行的条件", "DOD 的可执行版本 —— 满足条件、留下证据，才允许进入下一步");
  const items = [
    ["条件", "可判定：写得出\n“通过 / 不通过”\n不是“基本没问题”"],
    ["证据", "可追溯：谁跑的、\n跑了什么、\n绑定了哪一版输入"],
    ["时机", "可编排：最晚在哪个\n时点必须满足，\n谁有权要求先满足"],
    ["新生性", "证据与输入绑定\n代码或配置一改，\n旧证据立刻失效"],
  ];
  const gap = 0.26;
  const w = (CW - gap * 3) / 4;
  items.forEach((it, i) => {
    card(s, MX + i * (w + gap), top + 0.1, w, 2.05, it[0], [it[1]], { fontSize: 14, lineSpacing: 22 });
  });
  text(
    s,
    "为什么必须“可执行”：门禁一旦只写在文档里，它就会退化成建议；建议在赶进度的时候\n总是第一个被牺牲。门禁是闸机不是标语 —— 不通过，就是过不去。",
    MX, 4.6, CW, 0.9,
    { fontSize: 16, color: C.TEXT, lineSpacing: 30 }
  );
  text(
    s,
    "第四个属性最容易被忽略：测试是绿的，但绿的是三天前的代码 —— 这种“绿灯”比红灯更危险。",
    MX, 5.85, CW, 0.4,
    { fontSize: 15, color: C.GOLD }
  );
  footer(s);
}

/* =======================================================================
   17 门禁：MASE 做法
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "⑤ 门禁", "MASE 的门禁：条件、证据、时机、分级", "自动通过只能来自 Gate Runner；输入、日志或制品变化会让证据失效");
  const items = [
    ["门禁怎么定义", "gates.yaml 记录执行阶段、最晚要求时点、\nDAG 依赖、命令与基础输入"],
    ["按风险分级", "lite / standard / strict 三档 Profile，\n门禁强度随变更风险调整"],
    ["硬门禁不可绕", "API 100%、P0 E2E 100%、\n凭据与数据安全，基线也不能绕过"],
    ["效率有边界", "等价证据可复用并标注来源，\n但不得跳过硬门禁"],
  ];
  const gap = 0.28;
  const w = (CW - gap) / 2;
  const h = 1.62;
  items.forEach((it, i) => {
    const x = MX + (i % 2) * (w + gap);
    const y = top + 0.1 + Math.floor(i / 2) * (h + 0.22);
    card(s, x, y, w, h, it[0], [it[1]], { fontSize: 14, lineSpacing: 23 });
  });
  text(
    s,
    "设计要点：门禁不是“跑一遍测试”，而是“在正确的时点、对正确的输入、留下可复核的证据”。\n这也是为什么它能同时管住正确性与效率 —— 有证据就复用，没证据就必须重跑。",
    MX, 5.72, CW, 0.95,
    { fontSize: 14, color: C.MUTED, lineSpacing: 24 }
  );
  footer(s);
}

/* =======================================================================
   17b 门禁：三级强度
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "⑤ 门禁", "门禁不是全有全无：硬阻断、软提醒、豁免", "全部设成红线，等于没有红线");
  const rows = [
    ["硬阻断", "不通过就禁止进入下一阶段", "P0 E2E 失败、API 契约失败、凭据泄露"],
    ["软提醒", "不阻断，但必须记录并跟踪", "规约建议、模块级契约缺口"],
    ["豁免", "需显式批准并留痕", "纯样式调整免 E2E、紧急热修复"],
  ];
  table(s, MX, top + 0.1, CW, ["级别", "含义", "典型例子"], rows, {
    colW: [2.0, 4.8, 5.29],
    rowH: 0.64,
  });
  text(
    s,
    "配套三条：DoD 只能有一个权威来源，否则多处定义必然不一致；连续失败要有升级路径\n（谁来决定回退或豁免），而不是无限重试；豁免必须留痕，否则例外会慢慢变成常态。",
    MX, 4.72, CW, 0.9,
    { fontSize: 16, color: C.TEXT, lineSpacing: 30 }
  );
  callout(s, 5.9, "把软提醒当硬阻断，流程会被卡死；把硬阻断当软提醒，门禁会名存实亡。", C.CYAN);
  footer(s);
}

/* =======================================================================
   17c 门禁清单（一）
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "⑤ 门禁", "门禁清单（一）：开发时点与合并时点", "MASE 共 17 个门禁，按最晚要求时点排列");
  const rows = [
    ["requirement_confirmation", "开发", "人工", "需求范围、不做清单、原型确认"],
    ["impact_analysis", "开发", "自动", "影响链与变更风险分级"],
    ["quality_contract", "开发", "自动", "质量契约：测什么、怎么测、怎么算过"],
    ["contract_differential", "开发", "自动", "契约差分：新旧行为是否一致"],
    ["related_tests", "开发", "自动", "受影响的既有测试必须全绿"],
    ["quality_reconcile", "合并", "自动", "质量契约逐项落实，不留缺口"],
    ["impact_reconcile", "合并", "自动", "影响分析与实际改动是否对得上"],
    ["api_contract", "合并", "自动", "API 契约测试 100% 通过"],
    ["integration_tests", "合并", "自动", "集成测试通过"],
    ["security_review", "合并", "自动", "凭据泄露、路径越界、发布权限"],
  ];
  table(s, MX, top + 0.08, CW, ["门禁", "最晚时点", "形式", "校验什么"], rows, {
    colW: [3.4, 1.35, 1.05, 6.29],
    rowH: 0.38,
  });
  text(
    s,
    "前 5 个在开发时点必须满足，后 5 个可以推到合并前 —— 越靠后的门禁，能容忍的返工成本越低。",
    MX, 6.4, CW, 0.36,
    { fontSize: 14, color: C.GOLD }
  );
  footer(s);
}

/* =======================================================================
   17d 门禁清单（二）
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "⑤ 门禁", "门禁清单（二）：合并时点与发布时点", "剩下 7 个，以及人机分工的边界");
  const rows = [
    ["impact_review", "合并", "人工", "影响分析复核"],
    ["architecture_review", "合并", "人工", "架构与设计评审"],
    ["code_review", "合并", "人工", "代码评审与规约合规"],
    ["independent_review", "合并", "人工", "独立评审：不看开发的结论"],
    ["full_chain_smoke", "合并", "自动", "全链路冒烟"],
    ["rollback_verification", "发布", "自动", "回滚路径可执行"],
    ["full_regression", "发布", "自动", "绑定候选版本的全量回归"],
  ];
  table(s, MX, top + 0.08, CW, ["门禁", "最晚时点", "形式", "校验什么"], rows, {
    colW: [3.4, 1.35, 1.05, 6.29],
    rowH: 0.48,
  });
  text(
    s,
    "17 个门禁里 12 个由命令自动判定，5 个由人工判定 —— 人要判断的是范围与架构是否合理。",
    MX, 6.28, CW, 0.4,
    { fontSize: 15, color: C.GOLD }
  );
  footer(s);
}

/* =======================================================================
   18 Skill：是什么
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "⑥ Skill", "Skill：把“怎么做才好”变成可复用的动作", "规则管必须做，Skill 管做得对");
  const items = [
    ["是什么", "一个具体动作的操作方法：\n步骤、判据、常见坑"],
    ["为什么要有", "好做法不该只留在个人经验里，\n人一走就归零"],
    ["怎么管", "可版本化、可被引用、\n按需加载而不是每次全塞"],
  ];
  const w = (CW - 2 * 0.3) / 3;
  items.forEach((it, i) => {
    card(s, MX + i * (w + 0.3), top + 0.1, w, 1.72, it[0], [it[1]], { fontSize: 14, lineSpacing: 22 });
  });
  text(
    s,
    "类比：食品安全法是规则，菜谱是 Skill。只有法律，你不会做菜；只有菜谱，你不管卫生。\n之所以分开，是因为它们的变更节奏完全不同 —— 法律很少改，菜谱一直在迭代。",
    MX, 4.15, CW, 0.9,
    { fontSize: 16, color: C.TEXT, lineSpacing: 30 }
  );
  footer(s);
}

/* =======================================================================
   19 Skill：MASE 做法
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "⑥ Skill", "MASE 的 Skill：按活动命中，不默认全量加载", "每个 Skill 有触发条件，由 context plan 命中才读，未命中默认排除");
  const groups = [
    ["澄清与设计", "brainstorming\nproject-planning-expert"],
    ["测试与开发", "test-driven-development\nbug-fixer\ntdd-enforcer"],
    ["评审与质量", "code-review\ncode-quality-controller\nsecurity-review"],
    ["验证与交付", "webapp-testing\nrelease-software\nflowchart-review"],
  ];
  const gap = 0.26;
  const w = (CW - gap * 3) / 4;
  groups.forEach((g, i) => {
    const x = MX + i * (w + gap);
    roundRect(s, x, top + 0.1, w, 2.2, C.PANEL, C.BORDER);
    text(s, g[0], x + 0.18, top + 0.24, w - 0.36, 0.34, { fontSize: 16, color: C.CYAN, bold: true });
    text(s, g[1], x + 0.18, top + 0.66, w - 0.36, 1.5, { fontSize: 14, color: C.TEXT, lineSpacing: 22 });
  });
  text(
    s,
    "为什么强调“按需加载”：Skill 全文塞进上下文，会挤掉真正重要的代码与规格，反而降低质量。\n加载什么，本身就是一个需要被管理的决策 —— 这属于高效性原则的执行细则。",
    MX, 4.62, CW, 0.9,
    { fontSize: 16, color: C.TEXT, lineSpacing: 30 }
  );
  footer(s);
}

/* =======================================================================
   20 输出物：是什么
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "⑦ 输出物", "输出物：过程必须留下什么，谁来读、谁来校验", "文档不是为了交差，而是为了让下一个人能做判断");
  const items = [
    ["谁读它", "没人读，就不该要求产出"],
    ["谁用它判断", "必须支撑一个具体决策"],
    ["冲突听谁的", "同一事实只有一个源头"],
    ["什么时候可以不写", "按风险分级，不必全套"],
  ];
  const gap = 0.26;
  const w = (CW - gap * 3) / 4;
  items.forEach((it, i) => {
    card(s, MX + i * (w + gap), top + 0.1, w, 1.38, it[0], [it[1]], { fontSize: 14, lineSpacing: 22 });
  });
  text(
    s,
    "铁律是“单一事实源”：同一个事实只允许有一个源头，其余都是生成物，禁止双写。\n一旦允许双写，两份文档就会在第一次修改时分叉，然后团队开始争论“以哪个为准”。",
    MX, 4.15, CW, 0.9,
    { fontSize: 16, color: C.TEXT, lineSpacing: 30 }
  );
  callout(s, 5.4, "输出物的价值不在“写了”，而在“冲突时知道听谁的”。", C.CYAN);
  footer(s);
}

/* =======================================================================
   21 输出物：MASE 做法
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "⑦ 输出物", "MASE 的输出物：按风险分级生成，单一事实源", "该写的必写，不该写的别写 —— 这两件事同样重要");
  const left = [
    "需求与设计：proposal、spec、architecture、\ndetailed-design、contract、tech-feasibility",
    "执行与证据：tasks、tests、impact-analysis、\nquality-contract、release-context",
    "分级生成：tech-feasibility 仅未知工具链或高风险；\narchitecture 仅 Standard / Strict；\ndetailed-design 仅 Strict 或状态机/迁移触发",
  ];
  card(s, MX, top + 0.1, 6.0, 3.15, "产什么", left, { fontSize: 14, lineSpacing: 24 });
  const right = [
    "框架版本与发布边界 → framework-manifest.yaml",
    "工程规则 → project-rules.md",
    "变更记录与门禁证据 → mase-state.yaml",
    "门禁定义 → gates.yaml；测试分层 → tests.yaml",
    "验收行为 → spec.md",
  ];
  card(s, MX + 6.29, top + 0.1, 5.8, 3.15, "唯一来源在哪", right, {
    fontSize: 14, lineSpacing: 24, titleColor: C.CYAN,
  });
  text(
    s,
    "三个固定：固定位置、固定格式、固定模板 —— AI 不能自由发挥文档结构，结构越自由，下游越难解析。",
    MX, 5.4, CW, 0.4,
    { fontSize: 14, color: C.GOLD }
  );
  footer(s);
}

/* =======================================================================
   22 工具：是什么
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "⑧ 工具", "工具：Agent 不可靠的地方，交给确定性工具", "这是框架里唯一不依赖模型能力的一层");
  const items = [
    ["为什么需要", "合规检查、过程记录这类事\nAgent 自己做不可靠"],
    ["工具管什么", "初始化、合规检查、\n过程记录都要确定实现"],
    ["清单与版本", "有哪些工具、什么版本、\n由谁校验它可用"],
  ];
  const w = (CW - 2 * 0.3) / 3;
  items.forEach((it, i) => {
    card(s, MX + i * (w + 0.3), top + 0.1, w, 1.78, it[0], [it[1]], { fontSize: 14, lineSpacing: 22 });
  });
  text(
    s,
    "判断标准：这件事让 LLM 做，每次结果会一样吗？只要答案是否定的，它就该被做成工具。\n同一份代码换一个框架版本、换一台机器，结论就可能从“通过”变成“不确定”。",
    MX, 4.2, CW, 0.9,
    { fontSize: 16, color: C.TEXT, lineSpacing: 30 }
  );
  text(
    s,
    "与 Skill 的边界：Skill 是方法，工具是能力；同一个 Skill 可以换工具实现，但换完必须重新验证。",
    MX, 5.4, CW, 0.4,
    { fontSize: 16, color: C.TEXT }
  );
  footer(s);
}

/* =======================================================================
   23 工具：MASE 做法
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "⑧ 工具", "MASE 的工具：编排、测试、锁定、审计", "工具层的目标只有一个：让结论可复现");
  const rows = [
    ["过程编排", "mase CLI：init 初始化 / context plan 决定读什么 / gate run 跑门禁"],
    ["测试与验证", "pytest、vitest、Playwright"],
    ["依赖锁定", "requirements-runtime.txt、requirements-offline.txt"],
    ["边界审计", "scripts/audit_repository_boundary.py"],
    ["门禁证据", "gate run 落盘证据，并与输入版本绑定"],
  ];
  table(s, MX, top + 0.1, CW, ["用途", "工具"], rows, { colW: [3.0, 9.09], rowH: 0.5 });
  card(s, MX, 5.32, CW, 1.3, "工具层在框架里的位置", [
    "门禁命令、依赖锁定文件与审计脚本共同构成工具层，随框架版本一起分发；换工具或升级版本都要重新验证。",
  ], { fontSize: 14, lineSpacing: 24, titleColor: C.GOLD });
  footer(s);
}

/* =======================================================================
   24 约束矩阵
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "结构与自检", "八个元素，谁约束谁、谁负责发现", "把八个元素当成一张表来读，缺口会自己显形");
  const rows = [
    ["① 原则", "由用户与团队共识确定", "约束规则、门禁的价值取向", "评审时追问“违反了哪个维度”"],
    ["② 规则", "原则", "约束门禁条件与 Skill 动作", "代码评审逐条对照"],
    ["③ Agent", "规则规定的活动边界", "约束各自的判断与交接", "检查是否出现自证清白"],
    ["④ 阶段", "规则与门禁结果", "约束下一步能做什么", "阶段边界与门禁证据是否一致"],
    ["⑤ 门禁", "规则与风险等级", "约束能否进入下一阶段", "证据是否新鲜、是否来自 Runner"],
    ["⑥ Skill", "规则与原则", "约束具体动作的做法", "产物是否符合 Skill 判据"],
    ["⑦ 输出物", "门禁与规则的取证要求", "约束结论能否被复核", "单一事实源是否被双写破坏"],
    ["⑧ 工具", "输出物需要的取证能力", "约束结论能否复现", "换机器能否重跑出一致结果"],
  ];
  table(s, MX, top + 0.06, CW, ["元素", "被谁约束", "它约束谁", "失败时谁来发现"], rows, {
    colW: [2.2, 3.3, 3.3, 3.29],
    rowH: 0.52,
  });
  footer(s);
}

/* =======================================================================
   25 八问自检
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "结构与自检", "八问自检：审一遍你现在的 AI 开发流程", "每个问题对应一个元素，答不上来的地方就是缺口");
  const qs = [
    ["①", "你的原则每次都在提示词里，还是只在第一次说过？"],
    ["②", "你的规则能被编号引用吗，评审时说得清违反哪条吗？"],
    ["③", "发现问题的人和判定合格的人，是同一个吗？"],
    ["④", "你知道现在处在哪个阶段、进入下一阶段的条件吗？"],
    ["⑤", "你的“完成”是自我声明，还是有可执行证据？"],
    ["⑥", "好做法沉淀成可复用动作了吗，还是留在个人经验里？"],
    ["⑦", "两个产物冲突时，你的团队知道听谁的？"],
    ["⑧", "换一台机器，你的结论还能复现吗？"],
  ];
  const gap = 0.24;
  const w = (CW - gap) / 2;
  const h = 0.62;
  qs.forEach((q, i) => {
    const x = MX + (i % 2) * (w + gap);
    const y = top + 0.08 + Math.floor(i / 2) * (h + 0.16);
    roundRect(s, x, y, w, h, C.PANEL, C.BORDER);
    text(s, q[0], x + 0.16, y + 0.12, 0.5, 0.38, { fontSize: 16, color: C.CYAN, bold: true });
    text(s, q[1], x + 0.66, y + 0.12, w - 0.84, 0.42, { fontSize: 14, color: C.TEXT, valign: "middle" });
  });
  text(
    s,
    "建议做法：先自己答一遍，再把答案交给团队答一遍。两边不一致的地方，就是流程里最薄的一层。",
    MX, 5.35, CW, 0.4,
    { fontSize: 15, color: C.GOLD }
  );
  footer(s);
}

/* =======================================================================
   26 落地顺序与误区
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "落地", "先立哪三个，别踩哪些坑", "八个元素要全，但不必同时上");
  const steps = [
    ["先立 ① 原则", "把“不可裁剪”写进每次提示词，\n先解决“每次都从头解释”"],
    ["再立 ⑤ 门禁", "把“完成”变成可执行条件，\n先解决“自己给自己签字”"],
    ["后立 ⑦ 输出物", "固化留什么证据、谁说了算，\n先解决“文档变成第二套真相”"],
  ];
  const gap = 0.3;
  const w = (CW - 2 * gap) / 3;
  steps.forEach((st, i) => {
    const x = MX + i * (w + gap);
    roundRect(s, x, top + 0.1, w, 1.75, C.PANEL, C.BORDER);
    text(s, st[0], x + 0.18, top + 0.2, w - 0.36, 0.36, { fontSize: 17, color: C.GOLD, bold: true });
    text(s, st[1], x + 0.18, top + 0.68, w - 0.36, 1.0, { fontSize: 14, color: C.TEXT, lineSpacing: 23 });
  });
  text(s, "三个常见误区", MX, 4.12, CW, 0.34, { fontSize: 16, color: C.CYAN, bold: true });
  const wrongs = [
    "只做 Skill 不做门禁 —— 有菜谱没标准，做得好坏全凭手感",
    "只做输出物不做单一事实源 —— 文档变成第二套真相，越写越乱",
    "一次上全八个元素 —— 没人能坚持，最后整体荒废",
  ];
  text(s, wrongs.map((x, i) => `${i + 1}. ${x}`).join("\n"), MX, 4.52, CW, 1.3, {
    fontSize: 15, color: C.TEXT, lineSpacing: 30,
  });
  callout(s, 6.05, "顺序可以商量，缺项不能商量。", C.CYAN);
  footer(s);
}

/* =======================================================================
   27 总结
   ======================================================================= */
{
  const s = newSlide();
  rect(s, 0, 0, 0.16, H, C.CYAN);
  text(s, "总结", MX + 0.3, 0.85, 8, 0.36, { fontSize: 15, color: C.CYAN, bold: true });
  text(s, "八个元素，\n一个整体", MX + 0.3, 1.25, 8.6, 1.7, {
    fontSize: 38, color: C.GOLD, bold: true, lineSpacing: 52,
  });
  text(
    s,
    "原则定方向，规则划边界，Agent 分判断，阶段给节奏，\n门禁守底线，Skill 保质量，输出物留证据，工具保可复现。",
    MX + 0.32, 3.25, 11.6, 0.95,
    { fontSize: 18, color: C.TEXT, lineSpacing: 32 }
  );
  rect(s, MX + 0.32, 4.62, 2.2, 0.05, C.GOLD);
  text(
    s,
    "缺一个，框架就从“制度”退回“话术”。",
    MX + 0.32, 4.9, 11.4, 0.5,
    { fontSize: 22, color: C.CYAN, bold: true }
  );
  text(s, "麦哲思科技 · MASE", MX + 0.3, 6.62, 11, 0.32, { fontSize: 14, color: "7C93B8" });
}

// ---------- 输出 ----------
const out = "/tmp/verify.pptx";
pptx.writeFile({ fileName: out }).then((f) => {
  console.log("生成完成：" + f + "，共 " + pageNo + " 页");
});
