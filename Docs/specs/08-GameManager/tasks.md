# 08-GameManager 任务清单

> 关联：requirements.md、design.md
> 版本：v1.0 | 日期：2026-11-03

---

| ID | Epic | 标题 | 类型 | 优先级 | 估时 | 负责人 | 依赖 | 验收标准 | 状态 |
|----|------|------|------|--------|------|--------|------|----------|------|
| T-GM-001 | 08-GameManager | 创建 GameConfig SO 并添加游戏时长字段 | 功能 | P0 | 2h | | | SO 资产存在，字段可在 Inspector 修改 | 待办 |
| T-GM-002 | 08-GameManager | 定义 GameState 枚举与 IGameManager 接口 | 功能 | P0 | 2h | | | 接口可被其他系统实现 | 待办 |
| T-GM-003 | 08-GameManager | 实现 GameManager 游戏状态机 | 功能 | P0 | 6h | T-GM-001, T-GM-002 | 状态转换正确，事件正常抛出 | 待办 |
| T-GM-004 | 08-GameManager | 与 UI、WaveSystem、Combat 事件绑定 | 功能 | P1 | 4h | T-GM-003 | 状态转换触发对应界面显示/隐藏 | 待办 |
| T-GM-005 | 08-GameManager | 游戏状态机零 GC 检查（Profiler） | 性能 | P2 | 2h | T-GM-003 | Update() 分配内存为 0 | 待办 |
| T-GM-006 | 08-GameManager | 编写 TC-GM-001~006 测试用例并执行 | 测试 | P0 | 2h | T-GM-003 | 所有测试用例通过 | 待办 |
