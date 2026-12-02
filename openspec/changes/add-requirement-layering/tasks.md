## 1. 契约与测试

- [x] 1.1 为 spec 模板含 Journey 四字段补充 RED 测试
- [x] 1.2 为 proposal 模板含需求层次影响字段补充 RED 测试
- [x] 1.3 为 Agent 2 含层次定位与流程影响指令、project-rules 含分层规则补充 RED 测试

## 2. 模板

- [x] 2.1 `templates/specs/_capability_/spec.md` 新增 Journey 层与层级注释
- [x] 2.2 `templates/proposal.md` 新增需求层次影响字段

## 3. Agent 与规则

- [x] 3.1 `agents/agent-2-requirements/SKILL.md` 增加层次定位与流程影响判断
- [x] 3.2 `agents/agent-3-development/SKILL.md` 识别 Journey 层对应流程测试
- [x] 3.3 `project-rules.md` R02 增加需求四层组织与变更层次定位语义
- [x] 3.4 `docs/MASE-framework.md` 需求阶段增加分层描述

## 5. 测试两层化（续）

- [x] 5.1 spec 模板测试注释改为两层（流程测试用例 + 场景测试用例，功能契约并入场景测试）
- [x] 5.2 Journey `acceptance` 标注为流程测试用例（端到端 GWT，产品经理确认）
- [x] 5.3 Agent 2 增加需求阶段流程测试用例完成+产品经理确认、场景测试用例设计
- [x] 5.4 Agent 3 增加设计阶段场景测试用例实现、两层测试边界
- [x] 5.5 project-rules R02 与 docs 增加两层测试与阶段归属语义
- [x] 5.6 spec.md 测试分层 Requirement 改为两层 + 阶段产出

## 4. 集成

- [x] 4.1 重算核心规则 hash 并重新生成 IDE adapters
- [x] 4.2 运行定向测试并记录实际影响复扫
