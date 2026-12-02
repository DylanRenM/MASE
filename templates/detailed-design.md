---
change: "<change-name>"
created: "YYYY-MM-DD"
agent: "agent-3-development"
profiles: [strict]
generated_when: "state machine, irreversible migration, complex data model or algorithm"
---

## Baseline Reuse and Design Delta

- Change mode: <baseline / incremental>
- Baseline references: <首次建立的事实，或复用的既有 Journey/架构/契约/测试/门禁>
- Design delta: <本次新增或改变的模块、数据流、契约、异常策略和任务；不复制未受影响设计>
- Protected invariants and regression scope: <incremental 必填；baseline 无比较基线时说明不适用>

## 管道/流程设计
<数据处理流程图或步骤描述>

## 数据模型
| 表/集合 | 字段 | 类型 | 说明 |
|---------|------|------|------|
| <表名> | <字段> | <类型> | <说明> |

## API 接口定义
| 方法 | 路径 | 请求体 | 响应体 | 说明 |
|------|------|--------|--------|------|
| GET/POST | /api/... | <请求> | <响应> | <说明> |

## 关键算法/策略
### <算法名>
- 输入:
- 输出:
- 复杂度:
- 策略描述:

## 正确性设计

- 正向追踪: <Requirement/Scenario → 组件/接口 → Test ID>
- 反向行为归属: <实际可观察行为 → 已接受 Spec/质量不变量>
- 明确不做: <未确认范围；不得擅自扩展>

## 可靠性设计

| 异常域 | 暴露点 | 预期行为 | 适用策略 | 验证 |
|---|---|---|---|---|
| 输入域 | <非法/边界/组合/恶意输入> | <明确失败或约定结果> | <感知/恢复/隔离/优雅退化> | <Test ID> |
| 依赖域 | <超时/失败/漂移/部分可用> | <约定结果> | <适用策略> | <Test ID> |
| 内部状态域 | <状态机/并发/事务/资源/持久化> | <约定结果> | <适用策略> | <Test ID> |

> 四种策略按风险组合，不适用项写明理由，不机械扩展为四套全局门禁。

## 优美性设计

- 易读性目标: <命名、职责、控制流和意图表达>
- 长期维护目标: <变化隔离、耦合、测试可设计性和演进路径>
- 信号—判断—处置: <指标/评审信号、上下文判断、最小有效处置>
- 保护: <重构涉及历史代码时的影响链、受保护测试与 diff 复扫>
- 非目标: <不以统一函数行数/嵌套/重复率硬阈值裁决，不强制设计模式>
