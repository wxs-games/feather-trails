# 任务清单与工单模板（Task List / Ticket）

> **用途**：把 spec 拆成**可排期、可指派、可验收**的工单；也是 Jira/Trello 的导入底稿。
> **用法**：复制到 `Docs/specs/NN-*/tasks.md`，或导入 Jira/Trello；每个任务必须满足 DoR 才能进"Ready"。
> **关联**：`process/production-plan.md` §6、`process/stage-gates.md` §4、`specs/*/requirements.md`。
> **版本**：v1.0（模板）

---

## 1. 工单字段

| 字段 | 必填 | 说明 |
|---|---|---|
| ID | 是 | `T-<模块>-<序号>`，如 `T-COM-003` |
| Epic | 是 | 对应 Spec 包，如 `03-Combat` |
| 标题 | 是 | 动词开头，可验收 |
| 类型 | 是 | 功能 / 缺陷 / 技术债 / 文档 / 资源 / 测试 |
| 优先级 | 是 | P0 阻断 / P1 必须 / P2 应该 / P3 可选 |
| 估时 | 是 | 小时或理想天；>2 天继续拆 |
| 负责人 | 是 | 一个人，不写"大家" |
| 依赖 | 否 | 任务 ID / 外部资源 / ADR |
| 验收标准 | 是 | 引用 requirements 编号或测试用例 ID |
| 状态 | 是 | 待办 / 进行中 / 待评审 / 完成 / 阻塞 |
| 迭代 | 否 | Sprint/周 |
| 备注 | 否 | 风险/技术要点 |

## 2. 看板列

```
Backlog → Ready（DoR 通过）→ In Progress → Review → Done（DoD 通过）
                                   ↘ Blocked（写清阻塞原因/解除条件）
```

- **Ready** = DoR 全过，不是"想做"。
- **Done** = DoD 全过，不是"代码写完"。
- **Blocked** 必须有解除条件和负责人。

## 3. DoR / DoD 检查

### DoR（进 Ready 前）

- [ ] 问题/玩家价值写清
- [ ] 验收标准可测（引用 R 编号或 TC ID）
- [ ] 依赖已确认
- [ ] 美术/音频/UI 规格已就位或不需要
- [ ] 测试用例已写或豁免
- [ ] 估时/负责人/优先级已定
- [ ] 无阻塞性待决问题

### DoD（进 Done 前）

- [ ] 代码/资产已提交，编译零报错、零新增警告
- [ ] 按验收标准自测通过
- [ ] 测试用例执行并记录
- [ ] 文档/配置/Changelog 已更新
- [ ] 代码评审/自审清单通过
- [ ] 无临时调试代码/占位资源（或已标记）
- [ ] 可演示

## 4. 任务表

| ID | Epic | 标题 | 类型 | 优先级 | 估时 | 负责人 | 依赖 | 验收标准 | 状态 |
|---|---|---|---|---|---|---|---|---|---|
| T-COM-001 | 03-Combat | 定义 DamageInfo + IHittable | 功能 | P0 | {{2h}} | {{}} | 无 | {{编译通过；接口可被玩家/敌人实现}} | 待办 |
| T-COM-002 | 03-Combat | 实现 CombatConfig SO | 功能 | P0 | {{2h}} | {{}} | T-COM-001 | {{HP/伤害/窗口/硬直/无敌/击退可配}} | 待办 |
| T-COM-003 | 03-Combat | 三段连击状态与窗口 | 功能 | P0 | {{1d}} | {{}} | T-COM-002 | {{TC-COM-001~003 通过}} | 待办 |
| T-COM-004 | 03-Combat | 空中攻击分支 | 功能 | P1 | {{4h}} | {{}} | T-COM-003 | {{TC-COM-004 通过}} | 待办 |
| T-COM-005 | 03-Combat | 受击/无敌/死亡 | 功能 | P0 | {{1d}} | {{}} | T-COM-002 | {{TC-COM-006~008 通过}} | 待办 |
| T-COM-006 | 03-Combat | 命中开窗与测试靶 | 测试 | P0 | {{4h}} | {{}} | T-COM-003 | {{TC-COM-005 通过；开窗外不命中}} | 待办 |

## 5. Jira / Trello 映射

| 本模板 | Jira | Trello |
|---|---|---|
| ID | Issue key | 卡片标题前缀 |
| Epic | Epic Link | Label `epic:03-Combat` |
| 类型 | Issue Type | Label `type:feature` |
| 优先级 | Priority | Label `P0/P1/P2/P3` |
| 估时 | Story Points / Original Estimate | 自定义字段或标题后缀 `(4h)` |
| 依赖 | Issue Link (blocks/is blocked by) | 卡片描述 checklist |
| 验收标准 | Acceptance Criteria | 卡片描述模板 |
| 状态 | Workflow | List |
| 迭代 | Sprint | 里程碑 Label |

### 5.1 Jira CSV 列头（可复制）

```csv
Summary,Issue Type,Epic Link,Priority,Original Estimate,Assignee,Labels,Description,Acceptance Criteria
```

### 5.2 Trello 卡片模板

```
标题：[T-COM-003] 三段连击状态与窗口
描述：
- 背景/价值：
- 验收标准：TC-COM-001~003 通过
- 依赖：T-COM-002
- 技术要点：
- 测试数据：
Checklist：
[ ] 实现
[ ] 自测
[ ] 用例
[ ] 文档
[ ] 评审
```

## 6. 任务拆分示例

> 反例："完成战斗系统"（太大、不可验收）
> 正例：
> - T-COM-001 接口
> - T-COM-002 配置
> - T-COM-003 连击
> - T-COM-004 空中攻击
> - T-COM-005 受击/无敌/死亡
> - T-COM-006 命中测试靶
> - T-COM-007 动画事件
> - T-COM-008 运行验证
> - T-COM-009 提交

## 7. 变更记录

| 版本 | 日期 | 变化 | 原因 |
|---|---|---|---|
| v1.0 | {{}} | 初稿：字段/看板/DoR/DoD/映射 | G3 规格冻结 |
