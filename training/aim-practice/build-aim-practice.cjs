// 演讲：《AIM 落地实践：MASE 智能化研发框架》
// 用法：node training/aim-practice/build-aim-practice.cjs
// 基线：以用户手工修订后的 38 页版本为准（2026-10-29）
"use strict";

const path = require("path");
const PptxGenJS = require("pptxgenjs");

// ---------- 版式与主题（沿用 MASE 八元素培训模板）----------
const W = 13.333;
const H = 7.5;
const MX = 0.62;
const CW = W - MX * 2; // 12.09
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
pptx.subject = "AIM 落地实践：MASE 智能化研发框架";
pptx.title = "AIM 落地实践：MASE 智能化研发框架";

let pageNo = 0;

const LOGO = path.join(__dirname, "..", "..", "build", "mase-ppt", "logo-white-trim.png");
const LOGO_H = 0.34;
const LOGO_W = 1.597;
const PHOTO = path.join(__dirname, "assets", "renjialin-photo.png");
const WECHAT_QR = path.join(__dirname, "assets", "renjialin-wechat-qr.png");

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
  text(s, "AIM 落地实践 · MASE 智能化研发框架", MX, 7.02, 8.4, 0.28, {
    fontSize: 14,
    color: "7C93B8",
  });
  text(s, String(pageNo), W - MX - 0.7, 7.02, 0.7, 0.28, {
    fontSize: 14,
    color: "7C93B8",
    align: "right",
  });
}

function callout(s, y, str, color) {
  rect(s, MX, y, 0.1, 0.5, color || C.GOLD);
  text(s, str, MX + 0.24, y + 0.02, CW - 0.3, 0.48, {
    fontSize: 15,
    color: color || C.GOLD,
    bold: true,
    valign: "middle",
  });
}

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

function table(s, x, y, w, cols, rows, opts) {
  const o = opts || {};
  const headerRow = cols.map((c) => ({
    text: c,
    options: {
      fontFace: FONT, fontSize: 14, bold: true, color: C.BG,
      fill: { color: C.CYAN }, valign: "middle", align: "left", margin: 3,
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

// 大引语
function quote(s, str, y, size) {
  text(s, "“", MX, y - 0.55, 1.2, 0.9, { fontSize: 64, color: C.GOLD_DIM, bold: true });
  text(s, str, MX + 0.1, y, CW - 0.4, 1.9, {
    fontSize: size || 30,
    color: C.TEXT,
    bold: true,
    lineSpacing: (size || 30) * 1.6,
  });
}

/* =======================================================================
   01 封面
   ======================================================================= */
{
  const s = newSlide();
  rect(s, 0, 0, 0.16, H, C.GOLD);
  text(s, "AIM 落地实践", MX + 0.3, 1.95, 11.2, 1.0, {
    fontSize: 46, color: C.GOLD, bold: true,
  });
  text(s, "MASE 智能化研发框架", MX + 0.3, 2.95, 11.2, 0.8, {
    fontSize: 36, color: C.TEXT, bold: true,
  });
  text(s, "麦哲思科技 · 任甲林", MX + 0.3, 6.62, 11, 0.32, {
    fontSize: 14, color: "7C93B8",
  });
}

/* =======================================================================
   02 讲者简介
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "讲者", "任甲林先生简介");
  const lw = 7.3;
  text(s, "人物介绍", MX, top + 0.2, lw, 0.36, { fontSize: 18, color: C.GOLD, bold: true });
  text(
    s,
    "麦哲思科技、艾纵企业管理咨询公司创始人\n敏捷性能合弄模型（APH）评估师、教练\n通用软件度量国际协会（COSMIC）实践委员会成员、中国区主席\nCMMI AIM 高成熟度评估师、教员",
    MX, top + 0.62, lw, 1.5,
    { fontSize: 15, color: C.TEXT, lineSpacing: 27 }
  );
  text(s, "工程经验", MX, top + 2.3, lw, 0.36, { fontSize: 18, color: C.GOLD, bold: true });
  text(
    s,
    "1993-2004年，开发人员，项目经理，研发总监，副总经理\n2005年开始从事咨询，累积为200多家软件企业提供了咨询培训服务\n2007年成立麦哲思科技（北京）有限公司\n2014年出版专著《术以载道-软件过程改进实践指南》\n2020年出版专著《以道御术-CMMI 2.0实践指南》\n2023年出版专著《数以达理-量化研发管理指南》",
    MX, top + 2.72, lw, 2.3,
    { fontSize: 15, color: C.TEXT, lineSpacing: 27 }
  );
  // 右侧照片（原始比例 4.57 x 5.55）
  const pw = 3.6;
  const ph = pw * (5.55 / 4.57);
  s.addImage({ path: PHOTO, x: 8.6, y: top + 0.2, w: pw, h: ph });
  footer(s);
}

/* =======================================================================
   03 议程（清单式，不用表格）
   ======================================================================= */
{
  const s = newSlide();
  header(s, "议程", "五个部分");
  const items = [
    "AI 智能化编程时代带来的变化",
    "AIM 长啥样",
    "AIM 的评估",
    "AIM 的实现框架：MASE",
    "MASE 到 CMMI 的映射",
  ];
  const rowH = 0.88;
  const y0 = 2.1;
  items.forEach((t, i) => {
    const y = y0 + i * rowH;
    text(s, "0" + (i + 1), MX + 0.1, y + 0.1, 0.9, 0.6, {
      fontSize: 24, color: C.GOLD, bold: true, valign: "middle",
    });
    text(s, t, MX + 1.15, y + 0.1, CW - 1.3, 0.6, {
      fontSize: 22, color: C.TEXT, bold: true, valign: "middle",
    });
    if (i < items.length - 1) {
      rect(s, MX + 0.1, y + rowH - 0.08, CW - 0.2, 0.012, C.BORDER);
    }
  });
  footer(s);
}

/* =======================================================================
   03 变化：三个转移
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "01 变化", "AI 进来之后，变的是三件事", "不是工具换了，而是工作方式与责任边界一起变了");
  const items = [
    ["谁写 → 谁审", "代码由 AI 生成、由人判断\n人的主要工作从“写”变成“审”"],
    ["交付物 → 证据", "“我做完了”不再是结论\n能复现的记录才是结论"],
    ["个人效率 → 组织能力", "一个人用得好不算数\n换个人、换个项目还能重现才算"],
  ];
  const w = (CW - 2 * 0.3) / 3;
  items.forEach((it, i) => {
    card(s, MX + i * (w + 0.3), top + 0.45, w, 2.7, it[0], [it[1]], {
      fontSize: 16, lineSpacing: 30, titleSize: 20,
    });
  });
  footer(s);
}

/* =======================================================================
   04 三类典型失效
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "01 变化", "三类典型失效", "这三类问题，换更强的模型也解决不了");
  const items = [
    ["风格飘忽", "同一功能，两次生成的写法不一样\n代码库逐渐失去一致性"],
    ["质量黑洞", "没有评审门禁，缺陷层层累积\n直到谁也不敢改"],
    ["知识流失", "这次踩的坑下次还会踩\n经验留在聊天记录里"],
  ];
  const w = (CW - 2 * 0.3) / 3;
  items.forEach((it, i) => {
    card(s, MX + i * (w + 0.3), top + 0.25, w, 2.4, it[0], [it[1]], {
      fontSize: 16, lineSpacing: 30, titleSize: 20, titleColor: i === 1 ? C.CYAN : C.GOLD,
    });
  });
  text(
    s,
    "共同点：都不是“模型不够聪明”，而是过程没有约束。提示词写得再好，也管不住第 30 次对话。",
    MX, 5.05, CW, 0.5,
    { fontSize: 17, color: C.TEXT }
  );
  footer(s);
}

/* =======================================================================
   05 问题换了
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "01 变化", "问题已经换了", null, true);
  quote(s, "不再是“要不要用 AI”，\n而是“AI 的产出，在什么条件下可以被采信”。", top + 0.5, 30);
  text(
    s,
    "这个问题一旦成立，就必须回答三件事：要求写在哪、证据由谁产生、谁有批准权。\n三件事都不是提示词能回答的。",
    MX, 4.9, CW, 0.9,
    { fontSize: 17, color: C.MUTED, lineSpacing: 30 }
  );
  footer(s);
}

/* =======================================================================
   06 五个导入信号
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "01 变化", "需要治理AI的五个信号");
  const items = [
    ["PoC 无法复制", "试点很惊艳\n推广后失效"],
    ["收益说不清", "效率提升多少\n拿不出数据"],
    ["风险无人兜底", "出了事谁负责\n说不清楚"],
    ["客户开始追问", "你们的 AI 代码\n怎么保证质量"],
    ["供应链传导", "上游要求你\n证明过程能力"],
  ];
  const gap = 0.22;
  const w = (CW - gap * 4) / 5;
  const cy = top + 0.45;
  const ch = 2.8;
  items.forEach((it, i) => {
    const x = MX + i * (w + gap);
    roundRect(s, x, cy, w, ch, C.PANEL, C.BORDER);
    text(s, it[0], x + 0.16, cy + 0.2, w - 0.32, 0.62, {
      fontSize: 16, color: C.GOLD, bold: true,
    });
    text(s, it[1], x + 0.16, cy + 0.82, w - 0.32, 1.2, {
      fontSize: 15, color: C.TEXT, lineSpacing: 26,
    });
    text(s, "0" + (i + 1), x + 0.16, cy + ch - 0.44, 0.6, 0.3, {
      fontSize: 14, color: C.MUTED, bold: true,
    });
  });
  callout(s, 5.97, "AIM 不问“你用了什么模型”，只问“你的过程管得住吗”。", C.CYAN);
  footer(s);
}

/* =======================================================================
   07 AIM 是什么
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "02 AIM", "CMMI AIM 是什么", "CMMI Artificial Intelligence Maturity，V4.0");
  const lw = 7.0;
  const rx = MX + lw + 0.3;
  const rw = W - MX - rx;
  card(s, MX, top + 0.25, lw, 2.35, "定义", [
    "衡量组织“用 AI 完成工作”的过程成熟度。\n它不评价模型本身的好坏，也不评价算法先进程度。",
  ], { fontSize: 16, lineSpacing: 30, titleSize: 19 });
  card(s, rx, top + 0.25, rw, 1.05, "发布", ["CMMI Institute · 2026 年 7 月"], {
    fontSize: 15, titleSize: 17,
  });
  card(s, rx, top + 1.55, rw, 1.05, "底座", ["以 CMMI DEV / SVC 为底座，叠加 AI 语境"], {
    fontSize: 15, titleSize: 17,
  });
  text(
    s,
    "为什么需要它：AI 已经实质参与开发，组织却缺少一把尺子 —— 既量不出能力，也说不清风险由谁兜底。",
    MX, 4.95, CW, 0.5,
    { fontSize: 16, color: C.TEXT }
  );
  callout(s, 5.95, "AIM 衡量的不是“你有多强的 AI”，而是“你的组织能不能稳定地用 AI 交付”。", C.CYAN);
  footer(s);
}

/* =======================================================================
   08 标准地图
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "02 AIM", "AIM 在标准地图上的位置", null, true);
  const items = [
    ["CMMI DEV / SVC", "过程能力底座", false],
    ["CMMI AIM", "在全部 Practice Area 上\n增加 AI 语境信息", true],
    ["ISO/IEC 42001", "AI 治理侧", false],
    ["ISO/IEC 5338", "AI 工程侧", false],
  ];
  const gap = 0.24;
  const w = (CW - gap * 3) / 4;
  items.forEach((it, i) => {
    const x = MX + i * (w + gap);
    roundRect(s, x, top + 0.35, w, 1.6, it[2] ? C.PANEL_ALT : C.PANEL, it[2] ? C.CYAN : C.BORDER);
    text(s, it[0], x + 0.16, top + 0.55, w - 0.32, 0.4, {
      fontSize: 16, color: it[2] ? C.CYAN : C.GOLD, bold: true,
    });
    text(s, it[1], x + 0.16, top + 1.0, w - 0.32, 0.85, {
      fontSize: 14, color: C.TEXT, lineSpacing: 24,
    });
  });
  text(
    s,
    "AIM 是“在既有模型上加 AI 语境”，不是另起一套模型。已经做过 CMMI 的组织，升级成本主要在语境信息与证据。",
    MX, 4.45, CW, 0.8,
    { fontSize: 16, color: C.TEXT, lineSpacing: 28 }
  );
  card(s, MX, 5.45, CW, 1.05, "最小可行组合", [
    "DATA + SEC + DEV 和 / 或 SVC —— 数据、安保、开发（或服务）是必选，其余按情境增减。",
  ], { fontSize: 15, titleSize: 16, fill: C.PANEL_ALT, border: C.BORDER });
  footer(s);
}

/* =======================================================================
   09 两个情境，八个领域
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "02 AIM", "两个情境，八个领域", "先看你在造 AI，还是在用 AI");
  const colW = 5.55;
  text(s, "Building AI Solutions", MX + 0.2, top + 0.16, colW, 0.3, {
    fontSize: 16, color: C.GOLD, bold: true,
  });
  text(s, "造 AI：把 AI 能力做进产品", MX + 0.2, top + 0.48, colW, 0.3, {
    fontSize: 14, color: C.MUTED,
  });
  text(s, "Using AI Solutions", MX + 6.31, top + 0.16, colW, 0.3, {
    fontSize: 16, color: C.GOLD, bold: true,
  });
  text(s, "用 AI：采购、集成、运营、退役", MX + 6.31, top + 0.48, colW, 0.3, {
    fontSize: 14, color: C.MUTED,
  });
  const domains = ["数据", "开发", "人员", "安全 Safety", "安保 Security", "服务", "供应商", "虚拟与仿真"];
  const gap = 0.2;
  const w = (CW - gap * 3) / 4;
  domains.forEach((d, i) => {
    const x = MX + (i % 4) * (w + gap);
    const y = top + 1.05 + Math.floor(i / 4) * 0.95;
    roundRect(s, x, y, w, 0.75, i === 1 ? C.PANEL_ALT : C.PANEL, i === 1 ? C.CYAN : C.BORDER);
    text(s, d, x, y, w, 0.75, {
      fontSize: 16, color: C.TEXT, bold: true, align: "center", valign: "middle",
    });
  });
  text(
    s,
    "必选：数据 + 安保 + 开发 和 / 或 服务。其余四个域按业务情境决定是否纳入。",
    MX, 5.5, CW, 0.4,
    { fontSize: 16, color: C.TEXT }
  );
  footer(s);
}

/* =======================================================================
   10 DEV 域家底
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "02 AIM", "以 DEV 域为例，看它的家底", "8 个能力域 · 19 个实践域 · 185 条实践");
  const nums = [
    ["8", "能力域 Capability Area"],
    ["19", "实践域 Practice Area"],
    ["185", "实践 Practice"],
  ];
  nums.forEach((n, i) => {
    const x = MX + 0.2 + i * 4.11;
    text(s, n[0], x, top + 0.16, 1.1, 0.56, { fontSize: 32, color: C.GOLD, bold: true });
    text(s, n[1], x + (i === 2 ? 1.16 : 1.0), top + 0.32, 2.7, 0.4, {
      fontSize: 15, color: C.TEXT,
    });
  });
  const pas = [
    ["RDM", "TS", "PI", "PQA", "PR", "VV", "EST"],
    ["PLAN", "MC", "CM", "CAR", "DAR", "PCM", "MPM"],
    ["PAD", "RSK", "GOV", "II", "OT"],
  ];
  const gap = 0.135;
  const w = (CW - gap * 6) / 7;
  pas.forEach((row, r) => {
    row.forEach((pa, i) => {
      const x = MX + i * (w + gap);
      const y = top + 1.25 + r * 0.62;
      roundRect(s, x, y, w, 0.5, r === 2 ? C.PANEL_ALT : C.PANEL, r === 2 ? C.CYAN : C.BORDER);
      text(s, pa, x, y, w, 0.5, {
        fontSize: 14, color: C.TEXT, bold: true, align: "center", valign: "middle",
      });
    });
  });
  text(
    s,
    "19 个实践域覆盖需求、技术方案、集成、评审、验证、估算、计划、监控、配置、根因、决策、过程改进、度量、裁剪、风险、治理、创新、培训。",
    MX, 5.35, CW, 0.75,
    { fontSize: 15, color: C.MUTED, lineSpacing: 26 }
  );
  footer(s);
}

/* =======================================================================
   11 三层 + 三档
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "02 AIM", "每个实践域三层，AI 参与方式三档");
  const lw = 6.6;
  const rx = MX + lw + 0.3;
  const rw = W - MX - rx;
  const left = [
    ["Intent / Value", "这个实践域要达成什么"],
    ["Practices（逐条标 L1–L5）", "具体做法与等级归属"],
    ["AI 语境与必需信息", "用 AI 做时额外需要什么证据"],
  ];
  const right = [
    ["Support 支持增强", "AI 帮人做一部分，人对结果负责"],
    ["Verified 验证增强", "AI 做，人验证后才采用"],
    ["Autonomous 自主增强", "AI 自主完成，过程受监控"],
  ];
  left.forEach((b, i) => {
    const y = top + 0.24 + i * 1.05;
    roundRect(s, MX, y, lw, 0.9, C.PANEL, C.BORDER);
    text(s, b[0], MX + 0.2, y + 0.12, lw - 0.4, 0.3, { fontSize: 15, color: C.GOLD, bold: true });
    text(s, b[1], MX + 0.2, y + 0.46, lw - 0.4, 0.3, { fontSize: 14, color: C.TEXT });
  });
  right.forEach((b, i) => {
    const y = top + 0.24 + i * 1.05;
    roundRect(s, rx, y, rw, 0.9, C.PANEL_ALT, C.CYAN);
    text(s, b[0], rx + 0.2, y + 0.12, rw - 0.4, 0.3, { fontSize: 15, color: C.CYAN, bold: true });
    text(s, b[1], rx + 0.2, y + 0.46, rw - 0.4, 0.3, { fontSize: 14, color: C.TEXT });
  });
  text(
    s,
    "三档不是成熟度阶梯，可以并存：同一个组织里，有的实践是 Support，有的是 Autonomous。",
    rx, 5.55, rw, 0.75,
    { fontSize: 14, color: C.MUTED, lineSpacing: 24 }
  );
  callout(s, 6.15, "所以评估问的不是“到第几档了”，而是“每档都说得清吗”。", C.CYAN);
  footer(s);
}

/* =======================================================================
   12 评估的考察内容
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "03 评估", "评估的考察内容");
  const items = [
    ["①", "PA 必需信息", "这个域要求你先有什么"],
    ["②", "实践必需信息", "每条实践要什么产物"],
    ["③", "最低 OE 准则", "证据要到什么程度算够"],
    ["④", "AI 语境信息", "用 AI 做时额外要什么"],
  ];
  const gap = 0.3;
  const w = (CW - gap * 3) / 4;
  items.forEach((it, i) => {
    const x = MX + i * (w + gap);
    roundRect(s, x, top + 0.45, w, 2.1, C.PANEL, C.BORDER);
    text(s, it[0], x + 0.2, top + 0.62, 0.6, 0.45, { fontSize: 24, color: C.GOLD, bold: true });
    text(s, it[1], x + 0.2, top + 1.15, w - 0.4, 0.36, { fontSize: 17, color: C.GOLD, bold: true });
    text(s, it[2], x + 0.2, top + 1.58, w - 0.4, 0.7, {
      fontSize: 14, color: C.TEXT, lineSpacing: 24,
    });
  });
  text(
    s,
    "四步的顺序不能颠倒：先确认这个域要不要，再看每条实践，再判断证据够不够，最后才看 AI 语境。",
    MX, 5.05, CW, 0.5,
    { fontSize: 17, color: C.TEXT }
  );
  footer(s);
}

/* =======================================================================
   13 证据的三条硬规则
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "03 评估", "证据的三条硬规则");
  const items = [
    ["适当且充分", "客观证据要与实践直接相关，\n数量与覆盖要够"],
    ["不允许“验证”法", "不能靠访谈表态取证，\n必须看实际的过程记录"],
    ["可确认的边界", "可由过程角色确认；\n数字资源无法声明时，用演示 + 监督人确认"],
  ];
  const w = (CW - 2 * 0.3) / 3;
  items.forEach((it, i) => {
    card(s, MX + i * (w + 0.3), top + 0.3, w, 2.05, it[0], [it[1]], {
      fontSize: 15, lineSpacing: 26, titleSize: 19,
    });
  });
  roundRect(s, MX, 4.75, CW, 1.2, C.PANEL_ALT, C.CYAN);
  text(s, "HITL / HOTL / HOOTL：AI 参与程度要在证据里说清楚", MX + 0.2, 4.9, CW - 0.4, 0.34, {
    fontSize: 16, color: C.CYAN, bold: true,
  });
  text(
    s,
    "人在环内（HITL）、人在环上（HOTL）、人在环外（HOOTL）—— 评估关心的是：这一档，谁在看、看什么、看不住时谁兜底。",
    MX + 0.2, 5.3, CW - 0.4, 0.57,
    { fontSize: 14, color: C.TEXT, lineSpacing: 24 }
  );
  footer(s);
}

/* =======================================================================
   14 评估团队门槛
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "03 评估", "评估团队本身也有门槛", "不是谁都能进评估组");
  const rows = [
    ["资质", "全体 ATM 须为 CMMI AIM 从业者（培训 → 考试 → 认证）"],
    ["构成", "至少 1 人来自被评估组织（OU）内部"],
    ["经验", "全员不少于 6 个月的 AI 采用经验"],
    ["定人", "最终由主任评估师（ATL）确定团队成员"],
  ];
  table(s, MX, top + 0.15, CW, ["维度", "要求"], rows, {
    colW: [1.8, 10.29],
    rowH: 0.68,
  });
  text(
    s,
    "这条门槛的用意：既懂模型、又在这个组织里干过 —— 否则判断不了证据是真的还是补出来的。",
    MX, 5.55, CW, 0.5,
    { fontSize: 16, color: C.TEXT }
  );
  footer(s);
}

/* =======================================================================
   15 MASE 总览：4 / 6 / 8
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "04 MASE", "MASE：把过程写成可执行条件的框架");
  const rows = [
    ["4", "Agent", "计划统管 / 需求 / 开发 / 质量"],
    ["6", "阶段", "Proposal → Design → Build → Verify → Retro → Release"],
    ["8", "元素", "原则 / 规则 / Agent / 阶段 / 门禁 / Skill / 输出物 / 工具"],
  ];
  rows.forEach((r, i) => {
    const y = top + 0.4 + i * 1.35;
    text(s, r[0], MX + 0.2, y, 0.9, 0.7, { fontSize: 40, color: C.GOLD, bold: true });
    text(s, r[1], MX + 1.35, y + 0.04, 2.0, 0.4, { fontSize: 20, color: C.CYAN, bold: true });
    text(s, r[2], MX + 1.35, y + 0.48, CW - 1.6, 0.36, { fontSize: 16, color: C.TEXT });
    if (i < rows.length - 1) {
      rect(s, MX + 0.2, y + 1.1, CW - 0.4, 0.012, C.BORDER);
    }
  });
  footer(s);
}

/* =======================================================================
   16 八元素全景
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "04 MASE", "智能化软件过程框架的八个元素");
  const items = [
    ["① 原则", "每次提示词都要有\n宏观指导思想"],
    ["② 规则", "具体活动的做事要求\n按活动触发"],
    ["③ Agent", "职责与判断边界\n谁不能替谁判断"],
    ["④ 阶段", "把过程切成能收口的段落\n每段都要有交付"],
    ["⑤ 门禁", "DOD 的可执行版本\n条件 + 证据 + 时机"],
    ["⑥ Skill", "具体动作怎么做\n命中才加载"],
    ["⑦ 输出物", "过程留下什么\n单一事实源"],
    ["⑧ 工具", "确定性工具兜住\nAgent 的不可靠"],
  ];
  const gap = 0.24;
  const w = (CW - gap * 3) / 4;
  items.forEach((it, i) => {
    const x = MX + (i % 4) * (w + gap);
    const y = top + 0.45 + Math.floor(i / 4) * 2.0;
    roundRect(s, x, y, w, 1.75, i >= 4 ? C.PANEL_ALT : C.PANEL, i >= 4 ? C.CYAN : C.BORDER);
    text(s, it[0], x + 0.18, y + 0.2, w - 0.36, 0.36, { fontSize: 18, color: C.GOLD, bold: true });
    text(s, it[1], x + 0.18, y + 0.7, w - 0.36, 0.9, {
      fontSize: 14, color: C.TEXT, lineSpacing: 24,
    });
  });
  footer(s);
}

/* =======================================================================
   17-29 逐元素 + 表格页
   ======================================================================= */
function elementSlide(tag, title, sub, cards, note, insight) {
  const s = newSlide();
  const top = header(s, tag, title, sub);
  const w = (CW - 2 * 0.3) / 3;
  const maxLines = Math.max(...cards.map((c) => String(c[1]).split("\n").length));
  const ch = maxLines >= 4 ? 2.3 : maxLines === 3 ? 2.15 : 2.0;
  cards.forEach((c, i) => {
    card(s, MX + i * (w + 0.3), top + 0.25, w, ch, c[0], [c[1]], {
      fontSize: 15, lineSpacing: 26, titleSize: 18,
    });
  });
  text(s, note, MX, 4.95, CW, 0.8, { fontSize: 16, color: C.TEXT, lineSpacing: 28 });
  if (insight) callout(s, 6.0, insight, C.CYAN);
  footer(s);
}

elementSlide(
  "04 MASE · ① 原则",
  "原则：常驻的宏观指导思想",
  "载体是 project-rules.md 的“设计宗旨”，每次会话注入",
  [
    ["四个维度", "正确性管需求边界\n可靠性管异常边界\n优美性管可维护性\n高效性管交付成本"],
    ["为什么要常驻", "AI 没有跨会话记忆\n写进手册的会被忘掉\n写进提示词的才生效"],
    ["怎么算合格", "量少、不冗余\n可被编号引用\n不能因为赶进度关掉"],
  ],
  "MASE 的做法：四条设计宗旨 + 高效性三条执行细则（不重复动作、不做无用功、节约 token），由 IDE 适配器锚定。"
);

elementSlide(
  "04 MASE · ② 规则",
  "规则：具体活动必须遵守的要求",
  "原则说做什么，规则说这件事怎么做才算合规",
  [
    ["编号化", "R01–R14，可被精确引用\n“违反了 R03”"],
    ["按活动触发", "不一次性全量加载\n由 context plan 路由命中"],
    ["两层结构", "硬规则常驻\n场景规范按需加载"],
  ],
  "MASE 的做法：十四条规则覆盖需求确认、影响分析、测试先行、根因、变更治理、仓库边界等，违反即硬阻断。",
  "写在文档里的要求人会绕过，写进工作流的要求绕不过去。"
);

elementSlide(
  "04 MASE · ③ Agent",
  "Agent：划清判断边界，而不是多几个角色",
  "核心是：发现问题的人，不能同时是判定合格的人",
  [
    ["A1 计划统管", "判风险等级、编排工作\n校验门禁证据、执行发布"],
    ["A2 需求 / A3 开发", "澄清与原型；预研、设计\n契约、TDD 构建"],
    ["A4 质量", "独立评审、合规检查\n安全扫描、回归验证"],
  ],
  "MASE 的做法：Lite 风险可由单个工作 Agent 连续执行；Standard / Strict 才强制独立交接 —— 分工强度跟风险走。"
);

/* 20 四个 Agent 分工表 */
{
  const s = newSlide();
  const top = header(s, "04 MASE", "四个 Agent，各管一段判断", "分工强度跟风险走");
  const rows = [
    ["A1 计划统管", "定级与编排", "判 Profile 与风险等级、派活、校验证据、发布", "计划与发布记录"],
    ["A2 需求", "把问题问清楚", "brainstorming 澄清、交互原型、E2E 验收场景", "proposal.md"],
    ["A3 开发", "把设计做实", "预研 POC、架构、契约推导、Gherkin、TDD", "代码与测试"],
    ["A4 质量", "独立判定", "设计评审、代码评审、安全扫描、回归验证", "验证证据与结论"],
  ];
  table(s, MX, top + 0.12, CW, ["Agent", "一句话职责", "关键动作", "产出"], rows, {
    colW: [1.9, 2.0, 5.6, 2.59],
    rowH: 0.72,
  });
  text(
    s,
    "为什么要分：A4 不看 A3 的结论，只看越界路径、受保护测试是否完整、副作用证据是否成立。",
    MX, 5.85, CW, 0.45,
    { fontSize: 16, color: C.TEXT }
  );
  footer(s);
}

elementSlide(
  "04 MASE · ④ 阶段",
  "阶段：把过程切成能收口的段落",
  "每段都有进入条件、核心动作、产出物、退出条件",
  [
    ["六阶段", "Proposal → Design → Build\n→ Verify → Retro → Release"],
    ["对应 PDCA", "Plan / Plan / Do\nCheck / Act / Deliver"],
    ["为什么必须切", "长过程无法验收\n切成段落才能一段一收口"],
  ],
  "MASE 的做法：阶段的退出条件由门禁判定，不由“我觉得差不多了”判定。"
);

/* 22 六阶段表 */
{
  const s = newSlide();
  const top = header(s, "04 MASE", "六个阶段，各做什么", "六阶段对应 PDCA");
  const rows = [
    ["1 Proposal", "Plan", "A2", "澄清需求、确认原型，写清不做什么", "proposal.md"],
    ["2 Design", "Plan", "A3", "技术预研与 POC、架构、契约推导", "spec / contract"],
    ["3 Build", "Do", "A3", "按边界做 TDD，E2E 同步编写", "代码与测试"],
    ["4 Verify", "Check", "A4", "独立评审、合规、安全、回归", "评审结论与证据"],
    ["5 Retro", "Act", "A4", "复盘返工，沉淀为规则或 Skill", "复盘记录"],
    ["6 Release", "Deliver", "A1", "冻结候选、绑定证据、可回滚发布", "发布与回滚方案"],
  ];
  table(s, MX, top + 0.12, CW, ["阶段", "PDCA", "主责", "核心动作", "关键产出"], rows, {
    colW: [1.9, 1.1, 0.9, 5.4, 2.79],
    rowH: 0.6,
  });
  callout(s, 6.25, "阶段之间的交接靠门禁：上一阶段的产出物，就是下一阶段的输入。", C.CYAN);
  footer(s);
}

elementSlide(
  "04 MASE · ⑤ 门禁",
  "门禁：把“完成”变成可执行的条件",
  "条件 + 证据 + 时机 + 分级，四件事缺一不可",
  [
    ["条件", "通过标准写死\n不是“大致符合”"],
    ["证据", "只能由 Gate Runner 产生\n绑定输入指纹，输入变则失效"],
    ["分级", "硬阻断 / 软提醒 / 豁免\n全部设成红线等于没有红线"],
  ],
  "MASE 的做法：17 道门禁分布在开发、合并、发布三个时点，其中 12 道自动、5 道人工。",
  "Agent 说‘已完成’不是证据，gate run 跑出来的才是。"
);

/* 24 门禁三种强度 */
{
  const s = newSlide();
  const top = header(s, "04 MASE", "门禁不是全有全无：三种强度", "全部设成红线，等于没有红线");
  const rows = [
    ["硬阻断", "不通过就禁止进入下一阶段", "P0 E2E 失败、API 契约失败、凭据泄露"],
    ["软提醒", "不阻断，但必须记录并跟踪", "规约建议、模块级契约缺口"],
    ["豁免", "需显式批准并留痕", "纯样式调整免 E2E、紧急热修复"],
  ];
  table(s, MX, top + 0.15, CW, ["级别", "含义", "典型例子"], rows, {
    colW: [1.6, 4.6, 5.89],
    rowH: 0.7,
  });
  text(
    s,
    "配套三条：DoD 只有一个权威来源；连续失败要有升级路径（谁决定回退或豁免）；豁免必须留痕，否则例外会变成常态。",
    MX, 5.1, CW, 0.8,
    { fontSize: 16, color: C.TEXT, lineSpacing: 28 }
  );
  footer(s);
}

/* 25 17 道门禁（一） */
{
  const s = newSlide();
  const top = header(s, "04 MASE", "17 道门禁（一）：开发与合并时点", "越靠后的门禁，能容忍的返工成本越低");
  const rows = [
    ["requirement_confirmation", "开发", "人工", "需求范围、不做清单、原型确认"],
    ["impact_analysis", "开发", "自动", "影响链与变更风险分级"],
    ["quality_contract", "开发", "自动", "质量契约：测什么、怎么算过"],
    ["contract_differential", "开发", "自动", "契约差分：新旧行为是否一致"],
    ["related_tests", "开发", "自动", "受影响的既有测试必须全绿"],
    ["quality_reconcile", "合并", "自动", "质量契约逐项落实，不留缺口"],
    ["impact_reconcile", "合并", "自动", "影响分析与实际改动是否对得上"],
    ["api_contract", "合并", "自动", "API 契约测试 100% 通过"],
    ["integration_tests", "合并", "自动", "集成测试通过"],
    ["security_review", "合并", "自动", "凭据泄露、路径越界、发布权限"],
  ];
  table(s, MX, top + 0.1, CW, ["门禁", "最晚时点", "形式", "校验什么"], rows, {
    colW: [3.9, 1.5, 1.2, 5.49],
    rowH: 0.42,
  });
  footer(s);
}

/* 26 17 道门禁（二） */
{
  const s = newSlide();
  const top = header(s, "04 MASE", "17 道门禁（二）：合并与发布时点", "12 道自动，5 道人工");
  const rows = [
    ["impact_review", "合并", "人工", "影响分析复核"],
    ["architecture_review", "合并", "人工", "架构与设计评审"],
    ["code_review", "合并", "人工", "代码评审与规约合规"],
    ["independent_review", "合并", "人工", "独立评审：不看开发的结论"],
    ["full_chain_smoke", "合并", "自动", "全链路冒烟"],
    ["rollback_verification", "发布", "自动", "回滚路径可执行"],
    ["full_regression", "发布", "自动", "绑定候选版本的全量回归"],
  ];
  table(s, MX, top + 0.1, CW, ["门禁", "最晚时点", "形式", "校验什么"], rows, {
    colW: [3.9, 1.5, 1.2, 5.49],
    rowH: 0.5,
  });
  text(
    s,
    "为什么还有 5 道人工：范围对不对、架构合不合理，目前没有确定性工具能替代。",
    MX, 6.1, CW, 0.4,
    { fontSize: 16, color: C.TEXT }
  );
  footer(s);
}

elementSlide(
  "04 MASE · ⑥ Skill",
  "Skill：把“怎么做才好”变成可复用的动作",
  "规则管必须做，Skill 管做得对",
  [
    ["有触发条件", "命中才加载，未命中默认排除\n不挤占上下文"],
    ["可复用资产", "写在代码库里\n随版本一起演进"],
    ["与规则的分工", "规则说“必须做”\nSkill 说“怎么做才好”"],
  ],
  "MASE 的做法：需求引导、原型、TDD、代码评审、根因分析等动作都以 Skill 形式沉淀"
);

elementSlide(
  "04 MASE · ⑦ 输出物",
  "输出物：过程必须留下什么，谁来读",
  "文档不是为了交差，而是为了让下一个人能做判断",
  [
    ["单一事实源", "同一信息只写一处\n其余引用，不复制"],
    ["三个固定", "固定位置、固定格式、固定模板\n结构越自由，下游越难解析"],
    ["按风险分级", "L1 简、L4 严\n该写的必写，不该写的别写"],
  ],
  "MASE 的做法：proposal / spec / contract / 验证摘要 / 追踪矩阵 / 基线快照，位置与模板固定，生成物只读不手改。"
);

elementSlide(
  "04 MASE · ⑧ 工具",
  "工具：Agent 不可靠的地方，交给确定性工具",
  "这是框架里唯一不依赖模型能力的一层",
  [
    ["为什么需要", "合规检查、过程记录\nAgent 自己做不可靠"],
    ["管什么", "初始化、门禁执行\n证据落盘与失效"],
    ["判据", "让 LLM 做，每次结果一样吗？\n不一样就该做成工具"],
  ],
  "MASE 的做法：mase CLI 负责 init / context plan / gate run / status，测试与依赖锁定跟随项目版本。",
  "能被命令行检查的框架才是真框架，只能被宣讲的是 PPT。"
);

/* =======================================================================
   30 落地节奏
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "04 MASE", "落地节奏：不要一次性铺开", "1–2 个场景打样，再按 3 / 6 / 12 个月推进");
  const rows = [
    ["第 0 阶段", "选 1–2 个真实场景", "把八元素配齐，跑通一遍完整链路"],
    ["3 个月", "试点固化", "形成本项目可复用的规则、Skill 与门禁配置"],
    ["6 个月", "推广", "第二、第三个项目复用，八成证据可复用"],
    ["12 个月", "组织级", "度量、裁剪准则、培训与治理进入组织资产"],
  ];
  rows.forEach((r, i) => {
    const y = top + 0.35 + i * 1.1;
    roundRect(s, MX, y, 1.9, 0.85, C.PANEL_ALT, C.CYAN);
    text(s, r[0], MX, y, 1.9, 0.85, {
      fontSize: 17, color: C.CYAN, bold: true, align: "center", valign: "middle",
    });
    text(s, r[1], MX + 2.4, y + 0.08, 3.8, 0.34, { fontSize: 17, color: C.GOLD, bold: true });
    text(s, r[2], MX + 2.4, y + 0.44, CW - 2.6, 0.34, { fontSize: 15, color: C.TEXT });
  });
  footer(s);
}

/* =======================================================================
   31 组织级准备
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "04 MASE", "组织级要准备什么", "四件事，缺一件都会在评估时暴露");
  const items = [
    ["角色", "知识工程师、AI 赋能师\nAgent 开发与维护职责"],
    ["培训", "AI4SE 体系化培训\n不止工具操作课"],
    ["度量", "短期看 token、中期看任务\n长期看价值"],
    ["治理", "可接受使用政策\n监督方式与问责机制"],
  ];
  const gap = 0.26;
  const w = (CW - gap * 3) / 4;
  items.forEach((it, i) => {
    card(s, MX + i * (w + gap), top + 0.3, w, 1.95, it[0], [it[1]], {
      fontSize: 15, lineSpacing: 26, titleSize: 18,
    });
  });
  text(
    s,
    "这四件事分别对应 AIM 的 OT、II、MPM 与 GOV 四个实践域 —— 不是额外负担，是评估一定会看的证据。",
    MX, 5.0, CW, 0.8,
    { fontSize: 16, color: C.TEXT, lineSpacing: 28 }
  );
  footer(s);
}

/* =======================================================================
   32 MASE 不做什么
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "04 MASE", "MASE 不做什么", null, true);
  const rows = [
    ["不替代 CMMI / AIM", "它提供落地手段，评估仍按 AIM 的规则做"],
    ["不评价模型好坏", "选模型是工程决策，不是框架职责"],
    ["不做逐条符合性判定", "185 条实践需要按情境裁剪，不是打勾"],
    ["不承诺自动通过评估", "证据充分与否由主任评估师判定"],
  ];
  table(s, MX, top + 0.15, CW, ["边界", "说明"], rows, {
    colW: [3.6, 8.49],
    rowH: 0.7,
  });
  text(
    s,
    "一个框架的价值，一半来自它约束了什么，一半来自它明确不碰什么。",
    MX, 5.75, CW, 0.45,
    { fontSize: 16, color: C.TEXT }
  );
  footer(s);
}

/* =======================================================================
   33 三个层次
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "05 映射", "MASE 与 AIM 怎么对齐：三个层次", "PA 级全覆盖 19/19，不做 185 条逐条判定");
  const items = [
    ["结构层", "AIM 的四层内容\n↔ MASE 的四层治理"],
    ["实践层", "L1–L3 的 170 条（91.9%）\n↔ MASE 的七个机制"],
    ["条目层", "每个 PA 取 2–4 条代表性实践\n做机制映射"],
  ];
  const w = (CW - 2 * 0.3) / 3;
  items.forEach((it, i) => {
    card(s, MX + i * (w + 0.3), top + 0.25, w, 1.85, it[0], [it[1]], {
      fontSize: 15, lineSpacing: 26, titleSize: 19,
    });
  });
  roundRect(s, MX, 4.75, CW, 1.05, C.PANEL_ALT, C.CYAN);
  text(s, "明确不做的事", MX + 0.2, 4.9, CW - 0.4, 0.34, {
    fontSize: 16, color: C.CYAN, bold: true,
  });
  text(
    s,
    "不做 185 条逐条符合性判定，也不做缺口分析 —— 那是评估机构和组织的职责，不是框架的职责。",
    MX + 0.2, 5.3, CW - 0.4, 0.36,
    { fontSize: 14, color: C.TEXT }
  );
  footer(s);
}

/* =======================================================================
   34 结构层
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "05 映射", "结构层：四层对四层", "先对齐“怎么组织要求”，再谈具体条目");
  const rows = [
    ["Intent / Value", "唯一事实来源", "同一信息只写一处，其余引用"],
    ["Practices 与等级", "三种正交等级", "风险 L1–L4、Profile、门禁强度各管一维"],
    ["AI 语境信息", "可执行门禁", "AI 要求落成门禁字段与产物，不停留在文字"],
    ["必需信息与证据", "证据新鲜度", "证据绑定输入指纹，输入变则失效"],
  ];
  table(s, MX, top + 0.15, CW, ["AIM 的结构", "MASE 的治理", "对应做法"], rows, {
    colW: [3.0, 2.6, 6.49],
    rowH: 0.68,
  });
  text(
    s,
    "四层能对上的原因：AIM 关心的不是“写没写”，而是“要求能不能被核验”——MASE 的四层治理正是围绕可核验性设计的。",
    MX, 5.7, CW, 0.6,
    { fontSize: 16, color: C.TEXT, lineSpacing: 28 }
  );
  footer(s);
}

/* =======================================================================
   35 实践层：七个机制
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "05 映射", "实践层：七个机制覆盖 L1–L3", "170 条实践，占全部 185 条的 91.9%");
  const items = [
    ["双向追踪", "需求 → 设计 → 代码 → 测试"],
    ["分级 TDD", "按风险决定测试强度"],
    ["影响链", "改什么、谁受影响、谁要复核"],
    ["三域异常", "输入 / 依赖 / 内部状态"],
    ["硬门禁", "证据不过不许往下走"],
    ["根因分析", "修机制，不打补丁"],
    ["变更治理", "轨道级别与仓库边界"],
  ];
  const gap = 0.24;
  const w = (CW - gap * 3) / 4;
  items.forEach((it, i) => {
    const x = MX + (i % 4) * (w + gap);
    const y = top + 0.3 + Math.floor(i / 4) * 1.35;
    roundRect(s, x, y, w, 1.18, C.PANEL, C.BORDER);
    text(s, it[0], x + 0.18, y + 0.14, w - 0.36, 0.34, {
      fontSize: 16, color: C.GOLD, bold: true,
    });
    text(s, it[1], x + 0.18, y + 0.54, w - 0.36, 0.56, {
      fontSize: 14, color: C.TEXT, lineSpacing: 22,
    });
  });
  text(
    s,
    "为什么重点在 L1–L3：它们是“把事做对”的基础，也是 AI 最容易失守的地方；L4–L5 的 15 条另行按度量与根因机制处理。",
    MX, 5.0, CW, 0.8,
    { fontSize: 16, color: C.TEXT, lineSpacing: 28 }
  );
  footer(s);
}

/* =======================================================================
   36 条目级示例
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "05 映射", "条目级：举几个能对上的例子", "每条都指向一个可核验的机制，而不是一句口号");
  const rows = [
    ["CM 2.6", "配置审计", "input_digest 逐字节新鲜度校验"],
    ["VV 3.1", "验证准则", "API 100% + UI P0 E2E 100% 硬门禁"],
    ["PQA 2.2", "客观评价", "passed 只能由 Gate Runner 产生"],
    ["RDM 2.1 / 2.3", "需求确认", "requirement_confirmation（人工门禁）"],
    ["RDM 2.4", "双向追踪", "需求 ↔ 设计 ↔ 测试追踪矩阵"],
    ["PAD 3.4", "裁剪准则", "lite / standard / strict 三级"],
    ["GOV 2.4", "权限与问责", "Release Overlay 的批准权归属"],
    ["II 2.2", "过程遵循", "会话 / 门禁 / 状态 / 仓库四层验证"],
    ["RSK 3.1", "风险应对", "三域异常 + 四种处理策略"],
    ["CAR 2.2 / 3.3", "根因分析", "R07 根因、R08 系统化解决"],
    ["MPM 2.2", "度量定义", "11 项度量的操作定义"],
  ];
  table(s, MX, top + 0.08, CW, ["PA 与条目", "主题", "MASE 中对应的机制"], rows, {
    colW: [2.6, 2.2, 7.29],
    rowH: 0.38,
  });
  footer(s);
}

/* =======================================================================
   37 三档定位
   ======================================================================= */
{
  const s = newSlide();
  const top = header(s, "05 映射", "19 个实践域，按默认增强场景定位", "不是覆盖率打分，而是说清“默认怎么用 AI”");
  const items = [
    ["Verified", "10 个", "AI 做，人验证后采用"],
    ["双档并存", "3 个", "VV、PAD、MPM"],
    ["Autonomous", "2 个", "MC、CM"],
    ["Support", "4 个", "EST、DAR、OT、GOV"],
  ];
  const gap = 0.24;
  const w = (CW - gap * 3) / 4;
  items.forEach((it, i) => {
    const x = MX + i * (w + gap);
    roundRect(s, x, top + 0.45, w, 2.2, i === 0 ? C.PANEL_ALT : C.PANEL, i === 0 ? C.CYAN : C.BORDER);
    text(s, it[0], x + 0.18, top + 0.65, w - 0.36, 0.34, {
      fontSize: 16, color: C.CYAN, bold: true,
    });
    text(s, it[1], x + 0.18, top + 1.05, w - 0.36, 0.6, {
      fontSize: 30, color: C.GOLD, bold: true,
    });
    text(s, it[2], x + 0.18, top + 1.75, w - 0.36, 0.55, {
      fontSize: 14, color: C.TEXT, lineSpacing: 24,
    });
  });
  footer(s);
}

/* =======================================================================
   38 总结
   ======================================================================= */
{
  const s = newSlide();
  rect(s, 0, 0, 0.16, H, C.CYAN);
  text(s, "总结", MX + 0.3, 0.85, 8, 0.36, { fontSize: 15, color: C.CYAN, bold: true });
  text(s, "AI 跑得快，\n过程得跟得上", MX + 0.3, 1.25, 9.2, 1.7, {
    fontSize: 38, color: C.GOLD, bold: true, lineSpacing: 52,
  });
  text(
    s,
    "AIM 给尺子，MASE 给做法：把要求写成可执行的证据条件，\n把证据绑到内容指纹上，把批准权从 AI 手里拿走。",
    MX + 0.32, 3.3, 11.6, 0.95,
    { fontSize: 18, color: C.TEXT, lineSpacing: 32 }
  );
  rect(s, MX + 0.32, 4.5, 2.2, 0.05, C.GOLD);
  text(s, "从一个场景开始，跑通一遍完整链路。", MX + 0.32, 4.72, 11.4, 0.5, {
    fontSize: 22, color: C.CYAN, bold: true,
  });
  // 右侧微信条码（原始比例 856 x 1266）
  const qw = 1.96;
  const qh = qw * (1266 / 856);
  s.addImage({ path: WECHAT_QR, x: 10.45, y: 3.1, w: qw, h: qh });
  text(s, "微信交流", 10.45, 3.1 + qh + 0.08, qw, 0.3, {
    fontSize: 14, color: C.MUTED, align: "center",
  });
  text(s, "麦哲思科技 · MASE", MX + 0.3, 6.62, 11, 0.32, { fontSize: 14, color: "7C93B8" });
}

// ---------- 输出 ----------
const out = path.resolve(__dirname, "AIM落地实践-MASE智能化研发框架.pptx");
pptx.writeFile({ fileName: out }).then((f) => {
  console.log(`生成完成：${f}，共 ${pageNo} 页`);
});
