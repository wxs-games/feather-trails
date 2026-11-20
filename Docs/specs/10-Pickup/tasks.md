# 10-Pickup 任务清单

> 关联：requirements.md、design.md
> 版本：v1.0 | 日期：2026-11-03

---

| ID | Epic | 标题 | 类型 | 优先级 | 估时 | 负责人 | 依赖 | 验收标准 | 状态 |
|----|------|------|------|--------|------|--------|------|----------|------|
| T-PICK-001 | 10-Pickup | 创建 PickupConfig SO 并添加拾取物参数字段 | 功能 | P0 | 2h | | | SO 资产存在，字段可在 Inspector 修改 | 待办 |
| T-PICK-002 | 10-Pickup | 定义 PickupType 枚举与 IPickup 接口 | 功能 | P0 | 2h | | | 接口可被拾取物实现 | 待办 |
| T-PICK-003 | 10-Pickup | 实现 PickupPool 对象池（经验球/HP 补给） | 功能 | P0 | 6h | T-PICK-001, T-PICK-002 | 拾取物对象复用，不频繁 Instantiate | 待办 |
| T-PICK-004 | 10-Pickup | 实现 Pickup 碰撞拾取与自动销毁 | 功能 | P0 | 4h | T-PICK-003 | 玩家接触触发拾取，5 秒未拾取自毁 | 待办 |
| T-PICK-005 | 10-Pickup | 与 ExperienceController、CombatController 绑定 | 功能 | P1 | 4h | T-PICK-004 | 拾取经验球增加 XP，拾取 HP 补给回血 | 待办 |
| T-PICK-006 | 10-Pickup | 拾取物零 GC 检查（Profiler） | 性能 | P2 | 2h | T-PICK-003 | 对象池复用，无 GC 峰值 | 待办 |
| T-PICK-007 | 10-Pickup | 编写 TC-PICK-001~006 测试用例并执行 | 测试 | P0 | 2h | T-PICK-003 | 所有测试用例通过 | 待办 |
