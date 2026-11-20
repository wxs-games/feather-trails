# 01-Movement 任务清单

> 关联：requirements.md、design.md  
> 版本：v1.0 | 日期：2026-11-02

---

| ID | Epic | 标题 | 类型 | 优先级 | 估时 | 负责人 | 依赖 | 验收标准 | 状态 |
|----|------|------|------|--------|------|--------|------|----------|------|
| T-MOV-001 | 01-Movement | 创建 CombatConfig SO 并添加移动速度字段 | 功能 | P0 | 2h | | | SO 资产存在，字段可在 Inspector 修改 | 待办 |
| T-MOV-002 | 01-Movement | 实现 InputDetector，监听触屏点击并过滤 UI | 功能 | P0 | 4h | | | Android 真机单指点击非 UI 区域抛出事件 | 待办 |
| T-MOV-003 | 01-Movement | 实现 MovementController，点击移动至目标点 | 功能 | P0 | 6h | | T-MOV-001, T-MOV-002 | 点击屏幕后主角移动至目标点并停止，误差 ≤ 0.1 | 待办 |
| T-MOV-004 | 01-Movement | 添加 Idle/Run 动画状态切换 | 功能 | P1 | 4h | | T-MOV-003 | 移动时播放 Run，停止时播放 Idle | 待办 |
| T-MOV-005 | 01-Movement | 移动逻辑零 GC 检查（Profiler） | 性能 | P2 | 2h | | T-MOV-003 | Update() 分配内存为 0 | 待办 |
| T-MOV-006 | 01-Movement | 编写 TC-MOV-001~005 测试用例并执行 | 测试 | P0 | 2h | | T-MOV-003 | 所有测试用例通过 | 待办 |
| T-MOV-007 | 01-Movement | 起伏地面贴地移动与点击验收 | 功能/测试 | P0 | 4h | Codex | T-MOV-003、T-ART-006 | 指定碰撞体时根节点随表面移动，编辑器点击到达；Android 性能另验 | 进行中 |
| T-MOV-008 | 01-Movement | 修复贴箱形障碍后不能离开 | 功能/测试 | P1 | 1h | Codex | T-MOV-003 | 贴柱横移和退开可行，继续朝柱内仍受阻 | 完成（TC-MOV-008） |
| T-MOV-009 | 01-Movement | 调整摇杆、滑边与跑步反馈 | 功能/测试 | P1 | 2h | Codex | T-MOV-008 | 下一帧改向和停车，斜擦可沿边移动，三关连贯播放跑步 | 编辑器通过（TC-MOV-009） |
| T-MOV-010 | 01-Movement | 完善瞬移反馈与相机跟随 | 功能/测试 | P1 | 2h | Codex | T-MOV-009 | 就近落点、起终点反馈、冷却拦截与摇杆状态，分帧率检查 | 编辑器通过（TC-MOV-009） |
| T-MOV-011 | 01-Movement | 调校摇杆长拖回拨、短起跑和连续滑边 | 功能/测试 | P1 | 2h | Codex | T-MOV-009 | 60/30 FPS 等效步长可回拨、急转、停步并通过双墙接触 | 编辑器通过（TC-MOV-010） |
| T-MOV-012 | 01-Movement | 校正低速和急转脚掌支撑 | 动画/测试 | P1 | 3h | Codex | T-MOV-011 | 低速落脚稳定，转身能抬脚换向，瞬移与击飞不保留旧脚位 | 编辑器通过（TC-MOV-011） |

2026-11-03 进展：`TC-MOV-003` 已在 Gameplay 白盒场景以编辑器鼠标完成到达及 Idle 检查；移动中改向、响应时间、触屏、UI 拦截及零 GC 尚待验收，不将整组任务标记为完成。详见 `Docs/test/cases/01-Movement/TC-MOV-003.md` 和 `Docs/reviews/G4-2026-11-03.md` §11。

2026-11-03 补充：移动中改向行为及编辑器鼠标 UI 拦截已验证（见 TC-MOV-002、TC-MOV-006-EditorUI 和 G4 评审 §12）；完整点击到移动的 0.2 秒端到端时延、默认速度改向时延、Android 触屏和正式 UI 等仍待验收。
