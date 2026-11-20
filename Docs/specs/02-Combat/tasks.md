# 02-Combat 任务清单

> 关联：requirements.md、design.md  
> 版本：v1.1 | 日期：2026-11-04

---

| ID | Epic | 标题 | 类型 | 优先级 | 估时 | 负责人 | 依赖 | 验收标准 | 状态 |
|----|------|------|------|--------|------|--------|------|----------|------|
| T-COM-001 | 02-Combat | 实现 IDamageable / IAttacker / IEnemy 接口 | 功能 | P0 | 2h | AI | | 接口定义正确，可被主角和敌人实现 | 部分完成（IDamageable 已实现于 `Assets/Scripts/Combat/`；IAttacker / IEnemy 未实现） |
| T-COM-002 | 02-Combat | 实现 CombatController，点击敌人自动攻击 | 功能 | P0 | 8h | | T-COM-001, T-MOV-003 | 点击敌人后主角移动并周期性攻击，间隔来自 SO | 待办 |
| T-COM-003 | 02-Combat | 实现敌人受伤与死亡，掉落经验球 | 功能 | P0 | 6h | AI | T-COM-002 | 敌人 HP 归零销毁，掉落 1~3 个经验球 | 部分完成（EnemyHealth 受伤与死亡事件已实现；经验球掉落未实现） |
| T-COM-004 | 02-Combat | 实现玩家受伤、无敌 1 秒、HP 归零失败 | 功能 | P0 | 6h | AI | T-COM-002 | 玩家受伤扣 1 血，无敌 1 秒不扣血，HP 0 显示失败 | 完成（PlayerHealth 受伤 + 1 秒无敌已实现；失败结算由 WaveSystemController 订阅 `OnDied` 触发 `OnDefeated`，2026-11-05 实测：3 HP 被小怪 A 接触伤害于 5.77 秒归零并判负） |
| T-COM-005 | 02-Combat | 实现小怪 B 跳跃攻击（红色阴影预警，范围伤害 2 点） | 功能 | P1 | 6h | AI | T-COM-003 | 小怪 B 每 3 秒跳跃，落点前 1 秒红色阴影，范围伤害 2 点 | 完成（由 09-EnemyAI T-AI-004 实现并实测；预警时长以 R-VIS-005 为准，现为与动画滞空同步的 0.73 秒） |
| T-COM-006 | 02-Combat | 实现小怪 C 远程投掷 | 功能 | P1 | 6h | | T-COM-003 | 小怪 C 每 2 秒投掷弹道物，命中玩家扣 1 血 | 代码完成（由 09-EnemyAI T-AI-005 实现：`BeginThrow/TickThrowing/FireProjectile` + `EnemyProjectile` SphereCast 命中 + 对象池；⚠️ **弹幕预制体未制作**，占位 C 的 `_projectilePrefab` 为空，实测中 C 未实际发射，命中链路待弹幕资产就位后实测） |
| T-COM-007 | 02-Combat | 实现 Boss 3 阶段技能切换 | 功能 | P1 | 8h | | T-COM-003 | Boss HP 降至 70%/40% 时切换阶段，改变攻击模式 | 待办 |
| T-COM-008 | 02-Combat | 编写 TC-COM-001~008 测试用例并执行 | 测试 | P0 | 4h | | T-COM-007 | 所有测试用例通过 | 待办 |
