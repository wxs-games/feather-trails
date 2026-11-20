# 09-EnemyAI 任务清单

> 关联：requirements.md、design.md
> 版本：v1.0 | 日期：2026-11-03

---

| ID | Epic | 标题 | 类型 | 优先级 | 估时 | 负责人 | 依赖 | 验收标准 | 状态 |
|----|------|------|------|--------|------|--------|------|----------|------|
| T-AI-001 | 09-EnemyAI | 创建 EnemyAIConfig SO 并添加 AI 参数字段 | 功能 | P0 | 2h | AI | | SO 资产存在，字段可在 Inspector 修改 | 完成（`Assets/Scripts/Settings/Gameplay_EnemyAIConfig.asset`） |
| T-AI-002 | 09-EnemyAI | 定义 EnemyType、EnemyState 枚举与 IEnemyAI 接口 | 功能 | P0 | 2h | AI | | 接口可被敌人实现 | 完成（`Assets/Scripts/EnemyAI/`，asmdef `CasualPrototype.EnemyAI`） |
| T-AI-003 | 09-EnemyAI | 实现 EnemyAI 基础状态机（Idle/Chasing/Dead） | 功能 | P0 | 6h | AI | T-AI-001, T-AI-002 | 敌人可追击玩家，死亡后停止 | 完成（类名 `EnemyAIController`，见 design.md；实测追击与停止距离生效） |
| T-AI-004 | 09-EnemyAI | 实现小怪 B 跳跃攻击与红色阴影预警 | 功能 | P1 | 4h | AI | T-AI-003 | 每 3 秒预警并跳跃，范围伤害 | 完成（实测 39 秒 8 次跳跃、落点=玩家位置、玩家每次扣 2 HP 至死亡；场景 `Assets/Scenes/EnemyBJumpAI_Verify_v01.unity`） |
| T-AI-005 | 09-EnemyAI | 实现小怪 C 远程投掷 AI | 功能 | P1 | 4h | T-AI-003 | 每 2 秒投掷，命中扣血 | **代码完成**（`EnemyAIController.BeginThrow/TickThrowing/FireProjectile` + `EnemyProjectile` + `EnemyProjectilePool`，编译 0 警告）；占位 prefab 已建（`Assets/Prefabs/Enemies/EnemyC_Placeholder.prefab`，白球占位，正式外观为白猩猩扔椰子）；⚠️ 弹幕预制体未制作 → `_projectilePrefab` 为空，实测中 C 未实际发射，命中链路待椰子资产就位后验证 |
| T-AI-006 | 09-EnemyAI | 实现 Boss 3 阶段 AI 与阶段切换 | 功能 | P1 | 6h | T-AI-003 | HP 阈值切换阶段，攻击模式改变 | 待办 |
| T-AI-007 | 09-EnemyAI | 敌人 AI 零 GC 检查（Profiler） | 性能 | P2 | 2h | T-AI-003 | Update() 分配内存为 0 | 待办 |
| T-AI-008 | 09-EnemyAI | 编写 TC-AI-001~006 测试用例并执行 | 测试 | P0 | 2h | T-AI-003 | 所有测试用例通过 | 待办 |
