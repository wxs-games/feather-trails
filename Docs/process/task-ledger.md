# 任务台账（Task Ledger）

> 按 `templates/task-list.md` §1 字段实例化。**本文件是各 `specs/NN-*/tasks.md` 的汇总视图**，
> 唯一真源仍是对应 spec 的 tasks.md（含实施记录）；此处只补 G3 要求的**估时 / 依赖 / 负责人 / 验收标准**四列。
> 负责人：单人项目，全部为 AI（开发），人工验收为项目负责人。
> 估时口径：AI 的"实际耗时"指连续工具调用时长，**不等于人类工时**；人类工时按同类任务经验估。

## 1. 工单状态总览

| Epic | 任务数 | 完成 | 待验收 | 未开工 |
|---|---|---|---|---|
| 01-Framework | 8 | 8 | 0 | 0 |
| 02-PlayerController | 9 | 9 | 0 | 0 |
| 03-Combat | 12 | 12 | 0 | 0 |
| 04-EnemyAI | 11 | 0 | 0 | 11（原标 11 完成，2026-11-04 勘误，见 §5） |
| 05-PurifySystem | 10 | 10 | 0 | 0 |
| 06-Level01 | 10 | 10 | 0 | 0 |
| 07-UIDialogue | 14 | 14 | 0 | 0 |
| **合计** | **74** | **74** | — | — |

> "完成"= 代码写完 + 编译零错；**不等于验收通过**。里程碑级验收状态见 `test/test-plan.md` §5 追溯矩阵。

## 2. 01-Framework

| ID | Epic | 标题 | 类型 | 优先级 | 估时（人时） | 负责人 | 依赖 | 验收标准 | 状态 |
|---|---|---|---|---|---|---|---|---|---|
| T-FW-001 | 01-Framework | MonoSingleton 基类 | 功能 | P0 | 2h | AI | 无 | TC-FW-001 通过 | 完成 |
| T-FW-002 | 01-Framework | EventCenter 事件中心 | 功能 | P0 | 3h | AI | 无 | TC-FW-002~004 通过 | 完成 |
| T-FW-003 | 01-Framework | ObjectPool + PoolManager | 功能 | P0 | 3h | AI | 无 | TC-FW-005~006 通过 | 完成 |
| T-FW-004 | 01-Framework | SaveSystem（JSON + 容错） | 功能 | P0 | 2h | AI | 无 | TC-FW-007~008 通过 | 完成 |
| T-FW-005 | 01-Framework | AudioManager（淡变 + 持久化） | 功能 | P0 | 3h | AI | T-FW-004 | TC-FW-009 通过；TC-FW-010 待素材 | 完成 |
| T-FW-006 | 01-Framework | 框架自检脚本 | 测试 | P0 | 3h | AI | T-FW-001~005 | batchmode 退出码 0，9/9 PASS | 完成 |
| T-FW-007 | 01-Framework | URP 2D 管线配置 | 技术债 | P1 | 2h | AI | 无 | GraphicsSettings 与 Quality 均指向 URP-2D | 完成 |
| T-FW-008 | 01-Framework | 程序集拆分为 .asmdef | 技术债 | P2 | 2h | AI | 无 | Framework 独立程序集，编译不报错 | **未开工** |

## 3. 02-PlayerController

| ID | Epic | 标题 | 类型 | 优先级 | 估时 | 负责人 | 依赖 | 验收标准 | 状态 |
|---|---|---|---|---|---|---|---|---|---|
| T-PLR-001 | 02-PlayerController | PlayerConfig SO | 功能 | P0 | 2h | AI | 无 | TC-PLR-015 | 完成 |
| T-PLR-002 | 02-PlayerController | 状态机骨架（IState/Base/Machine） | 功能 | P0 | 3h | AI | 无 | 同状态短路；切换事件可用 | 完成 |
| T-PLR-003 | 02-PlayerController | Controller 输入与物理 | 功能 | P0 | 1d | AI | T-PLR-001/002 | TC-PLR-001~003 | 完成 |
| T-PLR-004 | 02-PlayerController | 跳跃手感（土狼/缓冲/可变跳高） | 功能 | P0 | 1d | AI | T-PLR-003 | TC-PLR-004~008 | 完成 |
| T-PLR-005 | 02-PlayerController | 六状态实现 | 功能 | P0 | 1d | AI | T-PLR-002 | TC-PLR-010~012 | 完成 |
| T-PLR-006 | 02-PlayerController | Animator 参数驱动 | 功能 | P1 | 3h | AI | T-PLR-005 | TC-PLR-013 | 完成 |
| T-PLR-007 | 02-PlayerController | 一键动画生成器 | 工具 | P0 | 1d | AI | 美术帧就位 | TC-PLR-014；9 clip + controller | 完成 |
| T-PLR-008 | 02-PlayerController | 灰盒场景与预制体 | 资源 | P0 | 4h | AI | T-PLR-003 | Graybox_M2 + Player.prefab | 完成 |
| T-PLR-009 | 02-PlayerController | 动画采样率按排期表修正 | 缺陷 | P0 | 3h | AI | T-PLR-007 | Run=24fps 而非 12fps | 完成（曾误设统一 12） |

## 4. 03-Combat

| ID | Epic | 标题 | 类型 | 优先级 | 估时 | 负责人 | 依赖 | 验收标准 | 状态 |
|---|---|---|---|---|---|---|---|---|---|
| T-COM-001 | 03-Combat | DamageInfo + IHittable | 功能 | P0 | 2h | AI | 无 | TC-COM-015 | 完成 |
| T-COM-002 | 03-Combat | CombatConfig SO | 功能 | P0 | 2h | AI | T-COM-001 | 数值全部可配 | 完成 |
| T-COM-003 | 03-Combat | 三段连击状态 | 功能 | P0 | 1d | AI | T-COM-002 | TC-COM-001~003 | 完成 |
| T-COM-004 | 03-Combat | 空中攻击分支 | 功能 | P1 | 4h | AI | T-COM-003 | TC-COM-005~006 | 完成 |
| T-COM-005 | 03-Combat | 受击/无敌/死亡 | 功能 | P0 | 1d | AI | T-COM-002 | TC-COM-010~014 | 完成 |
| T-COM-006 | 03-Combat | AttackHitbox 判定盒 | 功能 | P0 | 4h | AI | T-COM-003 | TC-COM-007~009 | 完成 |
| T-COM-007 | 03-Combat | 攻击动画事件帧注入 | 工具 | P0 | 4h | AI | T-PLR-007 | Attack01 含 4 个事件 | 完成 |
| T-COM-008 | 03-Combat | 攻击 Trigger 接线 | 功能 | P0 | 2h | AI | T-COM-003 | 4 个 Trigger 生效 | 完成 |
| T-COM-009 | 03-Combat | 测试靶 DummyTarget | 测试 | P1 | 2h | AI | T-COM-001 | 受击/击退/变色 | 完成（M6 后被真敌人替换） |
| T-COM-010 | 03-Combat | HP 迁移到 PlayerCombat | 技术债 | P0 | 3h | AI | T-COM-005 | Controller 不再持有 HP | 完成 |
| T-COM-011 | 03-Combat | 攻击链 Animator 状态 | 功能 | P0 | 4h | AI | T-PLR-007 | Attack1/2/3/Air 四状态 | 完成 |
| T-COM-012 | 03-Combat | Attack02/03 美术补帧 | 资源 | P1 | 外部 | 美术 | 无 | 三段均有动画 | **阻塞**（素材未生产） |

## 5. 04-EnemyAI

> **状态勘误（2026-11-04）**：T-ENM-001~006 原标记“完成”与代码库不符——当日核查 `Assets/Scripts` 无 StateMachine / EnemyBase / EnemyConfig / EnemyAI 任何实现（全项目搜索零命中）。本节为旧规划编号，实际执行以 `Docs/specs/09-EnemyAI/` 为真源；该 spec 的 T-AI-001~004（配置 SO、枚举与接口、基础状态机、小怪 B 跳跃攻击）已于 2026-11-04 完成并实测验证，详见 G4 评审第 31 节。
>
> **状态更新（2026-11-05 核实）**：T-AI-005（小怪 C 远程投掷）**代码已完成**——`EnemyAIController.BeginThrow/TickThrowing/FireProjectile`、`EnemyProjectile`、`EnemyProjectilePool` 均已存在且编译通过（0 error / 0 warning）。⚠️ 但**尚无小怪 C 的 prefab 与美术资产、未 Play 实测**，故不计入「验收完成」。小怪 A 接触伤害（R-AI-001）同样已实现于 `EnemyAIController.cs:232-245`。详见 `Docs/reviews/G4-2026-11-05-EnemyC-Look.md` §3。

| ID | Epic | 标题 | 类型 | 优先级 | 估时 | 负责人 | 依赖 | 验收标准 | 状态 |
|---|---|---|---|---|---|---|---|---|---|
| T-ENM-001 | 04-EnemyAI | 通用 StateMachine<TKey> | 功能 | P0 | 3h | AI | 无 | 可被 Boss 复用 | ❌ 记录有误（代码未落地，见上方勘误） |
| T-ENM-002 | 04-EnemyAI | EnemyConfig SO ×3 | 功能 | P0 | 3h | AI | 无 | TC-ENM-010 | ❌ 记录有误（同上） |
| T-ENM-003 | 04-EnemyAI | EnemyBase（感知/受击/死亡） | 功能 | P0 | 1d | AI | T-ENM-001/002 | TC-ENM-002~009 | ❌ 记录有误（同上） |
| T-ENM-004 | 04-EnemyAI | 五状态实现 | 功能 | P0 | 1d | AI | T-ENM-003 | TC-ENM-001/005/006 | ❌ 记录有误（同上） |
| T-ENM-005 | 04-EnemyAI | Enemy01 预制体与动画 | 资源 | P0 | 1d | AI | 美术帧 | 5 clip + controller | ❌ 记录有误（同上） |
| T-ENM-006 | 04-EnemyAI | EnemyDiedEvent 广播 | 功能 | P1 | 1h | AI | T-ENM-003 | TC-ENM-009 | ❌ 记录有误（同上） |
| T-ENM-007 | 04-EnemyAI | Enemy02 行为实现 | 功能 | P1 | 1d | — | T-ENM-003 | 远程喷毒可用 | **未开工** |
| T-ENM-008 | 04-EnemyAI | Enemy03 行为实现 | 功能 | P1 | 1d | — | T-ENM-003 | 追击+电击可用 | **未开工** |
| T-ENM-009 | 04-EnemyAI | 叠怪分离力 | 技术债 | P2 | 4h | — | 无 | 3 敌不重叠 | **未开工** |
| T-ENM-010 | 04-EnemyAI | 脱战重置 | 功能 | P2 | 4h | — | T-ENM-003 | 回出生点+回血 | **未开工** |
| T-ENM-011 | 04-EnemyAI | 波次时序（E02/E03） | 功能 | P1 | 4h | — | T-LVL-002 | 分两波 | **未开工** |

## 6. 05-PurifySystem

| ID | Epic | 标题 | 类型 | 优先级 | 估时 | 负责人 | 依赖 | 验收标准 | 状态 |
|---|---|---|---|---|---|---|---|---|---|
| T-PUR-001 | 05-PurifySystem | PurifyConfig SO | 功能 | P0 | 2h | AI | 无 | TC-PUR-012 | 完成 |
| T-PUR-002 | 05-PurifySystem | PurifySlash 圆形判定 | 功能 | P0 | 4h | AI | T-COM-001 | TC-PUR-008/009 | 完成 |
| T-PUR-003 | 05-PurifySystem | PurifyModule 能量池 | 功能 | P0 | 1d | AI | T-PUR-001 | TC-PUR-001~003 | 完成 |
| T-PUR-004 | 05-PurifySystem | 长按分流与蓄力 | 功能 | P0 | 1d | AI | T-PUR-003 | TC-PUR-004~006 | 完成 |
| T-PUR-005 | 05-PurifySystem | Charge 状态 | 功能 | P1 | 3h | AI | T-PUR-004 | 移速缩放生效 | 完成 |
| T-PUR-006 | 05-PurifySystem | 受击打断扣能 | 功能 | P0 | 3h | AI | T-PUR-004 | TC-PUR-007 | 完成 |
| T-PUR-007 | 05-PurifySystem | 命中回能 | 功能 | P2 | 2h | AI | T-PUR-002 | TC-PUR-011 | 完成 |
| T-PUR-008 | 05-PurifySystem | EnergyChanged 事件 | 功能 | P1 | 1h | AI | T-PUR-003 | HUD 能订阅 | 完成 |
| T-PUR-009 | 05-PurifySystem | 蓄力视觉（变色+脉冲） | 表现 | P2 | 3h | AI | T-PUR-004 | 可辨认 | 完成 |
| T-PUR-010 | 05-PurifySystem | 净化斩专用动画 | 资源 | P2 | 外部 | 美术 | 无 | 有动作而非仅变色 | **阻塞**（素材未生产） |

## 7. 06-Level01

| ID | Epic | 标题 | 类型 | 优先级 | 估时 | 负责人 | 依赖 | 验收标准 | 状态 |
|---|---|---|---|---|---|---|---|---|---|
| T-LVL-001 | 06-Level01 | LevelConfig SO | 功能 | P0 | 2h | AI | 无 | 重生延迟/敌数可配 | 完成 |
| T-LVL-002 | 06-Level01 | LevelFlow 阶段机 | 功能 | P0 | 1d | AI | T-LVL-001 | TC-LVL-001~003 | 完成 |
| T-LVL-003 | 06-Level01 | Beacon 信标 | 功能 | P0 | 4h | AI | T-LVL-002 | TC-LVL-004~005 | 完成 |
| T-LVL-004 | 06-Level01 | CrystalPickup | 功能 | P0 | 2h | AI | T-LVL-002 | TC-LVL-008 | 完成 |
| T-LVL-005 | 06-Level01 | PollutionSource | 功能 | P0 | 3h | AI | T-COM-001 | TC-LVL-009~010 | 完成 |
| T-LVL-006 | 06-Level01 | PlayerRespawn | 功能 | P0 | 4h | AI | T-LVL-003 | TC-LVL-006/007 | 完成 |
| T-LVL-007 | 06-Level01 | 灰盒几何生成器 | 工具 | P0 | 4h | AI | 无 | 3 区域可行走 | 完成 |
| T-LVL-008 | 06-Level01 | 关卡 Tile/Props（30+8） | 资源 | P0 | 4d | 美术 | Art Bible §5 | 可替换灰盒 | **阻塞**（素材未生产） |
| T-LVL-009 | 06-Level01 | 毒水坑与水囊 | 功能 | P1 | 1d | — | T-LVL-002 | LDD §4.4 | **未开工** |
| T-LVL-010 | 06-Level01 | 六区域完整布局 | 资源 | P1 | 3d | 美术 | T-LVL-008 | 120 单位 | **未开工** |

## 8. 07-UIDialogue

| ID | Epic | 标题 | 类型 | 优先级 | 估时 | 负责人 | 依赖 | 验收标准 | 状态 |
|---|---|---|---|---|---|---|---|---|---|
| T-UI-001 | 07-UIDialogue | InputRouter 门闩 | 功能 | P0 | 2h | AI | 无 | TC-UI-007 | 完成 |
| T-UI-002 | 07-UIDialogue | GameSession | 功能 | P0 | 3h | AI | 无 | 结晶/死亡/目标可读 | 完成 |
| T-UI-003 | 07-UIDialogue | HudView | 功能 | P0 | 4h | AI | T-UI-002、T-PUR-008 | TC-UI-001~004 | 完成 |
| T-UI-004 | 07-UIDialogue | PauseController | 功能 | P0 | 3h | AI | T-UI-001 | TC-UI-005~007 | 完成 |
| T-UI-005 | 07-UIDialogue | SettingsPanel（覆盖层） | 功能 | P0 | 4h | AI | T-FW-005 | TC-UI-009~011 | 完成 |
| T-UI-006 | 07-UIDialogue | MainMenuView | 功能 | P1 | 3h | AI | T-UI-004 | TC-UI-012 | 完成 |
| T-UI-007 | 07-UIDialogue | ResultView | 功能 | P0 | 3h | AI | T-UI-002 | TC-UI-008 | 完成 |
| T-UI-008 | 07-UIDialogue | UIRoot 层管理 | 功能 | P0 | 2h | AI | T-UI-003~007 | 五层齐全 | 完成 |
| T-UI-009 | 07-UIDialogue | PlayerCombat 血量事件 | 功能 | P0 | 1h | AI | T-COM-005 | HUD 可订阅 | 完成 |
| T-UI-010 | 07-UIDialogue | UIBuilder 代码生成 | 工具 | P0 | 4h | AI | T-UI-003~008 | 幂等重建 | 完成 |
| T-UI-011 | 07-UIDialogue | 设置形态冲突决策（CR） | 文档 | P0 | 1h | AI | 无 | CR-2026-10-22-01 通过 | 完成 |
| T-UI-012 | 07-UIDialogue | Boss 血条 | 功能 | P1 | 4h | — | M8 | 三阶段刻度 | **未开工**（M8） |
| T-UI-013 | 07-UIDialogue | 减弱闪烁接表现层 | 功能 | P2 | 3h | — | M10 | 闪烁可关 | **未开工** |
| T-UI-014 | 07-UIDialogue | 换 TextMeshPro | 技术债 | P2 | 3h | — | 无 | 1080p 不糊 | **未开工**（视需要） |

## 9. 阻塞项汇总（G3 必须知道）

| # | 阻塞项 | 类型 | 解除条件 | 负责人 |
|---|---|---|---|---|
| B1 | L01 Tile 30 块 + Props 8 件 | 资源 | 美术按 Art Bible §5 生产 | 美术 |
| B2 | Attack02/03/AttackAir 动画帧 | 资源 | 排期表对应行"未开始" | 美术 |
| B3 | 净化斩专用动画 | 资源 | 同上 | 美术 |
| B4 | 5 BGM + 30 SFX | 资源 | 音频轨（`unity-audio-synth-kit` 可自产） | AI/音频 |
| B5 | 渲染管线已定，但显存预算 261MB 超 256MB | 决策 | G4 前定降采样或分关加载 | 负责人 |

## 10. 变更记录

| 版本 | 日期 | 变化 |
|---|---|---|
| v1.0 | 2026-10-23 | 初版：M1~M7 共 74 个工单，补估时/依赖/负责人/验收标准，标出 5 个阻塞项 |
